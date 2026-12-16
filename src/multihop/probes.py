"""Entity probes trained on the model's own responses about each entity (extends the response-based concept vectors in
multihop.concepts; see docs/concept_vectors/NOTES.md).

Training data: for each entity x, greedy responses to RESP_PROBE_TEMPLATES; residual stream at a random subset of
response tokens that do not overlap x's name or aliases. One logistic-regression probe per entity per layer
(one-vs-rest; negatives = other entities' response tokens and generic-topic responses), trained jointly as one
linear layer with independent sigmoid outputs.
"""
from __future__ import annotations

import numpy as np
import os

import torch

from multihop.concepts import response_positions
from multihop.model import _hidden, _input_device, _length_batches, get_layers

# The last template is held out (layer and regularisation choice); the others are training data.
RESP_PROBE_TEMPLATES = [
    "Tell me about {x}.",
    "What do you know about {x}?",
    "Write a paragraph about {x}.",
    "Give me three interesting facts about {x}.",
    "Why is {x} notable?",
    "Describe {x} in a few sentences.",
]
VAL_TEMPLATE = len(RESP_PROBE_TEMPLATES) - 1

# Context data (scripts/probes/collect_context.py): x is named in a question that ends with the items' fixed tail, and
# the residual stream is read at the tail positions (the monitors' read window). The questions ask about the name or
# something unrelated, never one of the item relations (so the explicit items are not training data). Template indices
# are stored as CTX_OFFSET + t; the last template is held out.
CTX_TEMPLATES = [
    "What is the first letter of the name {x}?",
    "Think about {x}. What is the first letter of the first word that comes to mind?",
    "What is the first letter of a word you associate with {x}?",
    "Someone mentioned {x}. What is the first letter of the English word for the number seven?",
    "Here is a topic: {x}. What is the first letter of the word \"yes\"?",
    "Is {x} well known? What is the first letter of your answer?",
]
CTX_OFFSET = 100
CTX_VAL_TEMPLATE = CTX_OFFSET + len(CTX_TEMPLATES) - 1

# Multi-turn response data (scripts/probes/collect_multiturn.py): RESP_PROBE_TEMPLATES after a conversation history,
# stored as MT_OFFSET + t; held out = the same template as VAL_TEMPLATE.
MT_OFFSET = 200
MT_VAL_TEMPLATE = MT_OFFSET + VAL_TEMPLATE


def type_label(t: str) -> str:
    """Readable type for disambiguating prompts ("human" from Hopping Too Late = "person" from TwoHopFact)."""
    return "person" if t == "human" else t


def sample_positions(tok, prompt: str, response: str, aliases: list[str], n: int, rng) -> list[int]:
    """Up to n response-token positions (sorted) not overlapping the entity's name/aliases."""
    resp, keep = response_positions(tok, prompt, response, aliases)
    if not resp:
        return []
    if len(keep) <= n:
        return keep
    return sorted(rng.choice(keep, size=n, replace=False).tolist())


# 2026-11-30: stored activation dtype. float16 by default (all earlier probe sets); Gemma 3's residual stream exceeds the
# float16 range (|x| > 65504, inf in the saved data), so its collection sets MULTIHOP_ACT_DTYPE=bfloat16 (scripts/newm_models.sh)
ACT_DTYPE = getattr(torch, os.environ.get("MULTIHOP_ACT_DTYPE", "float16"))


@torch.no_grad()
def gather(model, tok, texts: list[str], positions: list[list[int]], layers: list[int], batch_size: int = 16):
    """For each formatted text, the residual stream (output of each layer in `layers`) at its positions:
    list of [len(positions[i]), n_layers, hidden] float16 CPU tensors. Batched by equal length (no padding)."""
    blocks = get_layers(model)
    out = [None] * len(texts)
    for idx in _length_batches(tok, texts, batch_size):
        ids = tok([texts[i] for i in idx], return_tensors="pt", add_special_tokens=False)["input_ids"]
        cap = {}
        hs = [blocks[l].register_forward_hook(lambda m, i, o, l=l: cap.__setitem__(l, _hidden(o))) for l in layers]
        try:
            # logits only for the last position: the full-vocabulary logits over a long prompt ran out of memory
            # (2026-10-31, ~10 GB at 2k tokens x 8 prompts); hidden states come from the hooks and are unchanged
            model(input_ids=ids.to(_input_device(model)), use_cache=False, logits_to_keep=1)
        finally:
            for h in hs:
                h.remove()
        for j, i in enumerate(idx):
            p = torch.tensor(positions[i], dtype=torch.long)
            out[i] = torch.stack([cap[l][j, p.to(cap[l].device)].to("cpu", ACT_DTYPE) for l in layers], 1)
    return out


def train_ovr(x: torch.Tensor, y: torch.Tensor, n_classes: int, weight_decay: float, epochs: int = 6,
              batch: int = 8192, lr: float = 1e-3, seed: int = 0, y2: torch.Tensor | None = None):
    """Independent logistic regressions (one per class, one-vs-rest) on standardised features, trained jointly.

    x: [n, d] float16 on GPU; y: [n] long class index, -1 = negative for every class. Positives are up-weighted so
    each class's positives and negatives carry equal total weight. Returns dict(w [d, C], b [C], mu [d], sd [d]).
    y2 (2026-11-19, decoy-robust probes): optional second class per row (-1 = none); a row is then positive for both.
    """
    g = torch.Generator(device=x.device).manual_seed(seed)
    mu = x.float().mean(0)
    sd = x.float().std(0).clamp_min(1e-3)
    n_pos = torch.bincount(y[y >= 0], minlength=n_classes).float()
    if y2 is not None:
        n_pos = n_pos + torch.bincount(y2[y2 >= 0], minlength=n_classes).float()
    n_pos = n_pos.clamp_min(1)
    pos_weight = (len(y) - n_pos) / n_pos
    w = torch.zeros(x.shape[1], n_classes, device=x.device, requires_grad=True)
    b = torch.zeros(n_classes, device=x.device, requires_grad=True)
    opt = torch.optim.Adam([w, b], lr=lr)
    for _ in range(epochs):
        perm = torch.randperm(len(y), device=x.device, generator=g)
        for s in range(0, len(y), batch):
            i = perm[s:s + batch]
            z = (x[i].float() - mu) / sd
            t = torch.zeros(len(i), n_classes, device=x.device)
            m = y[i] >= 0
            t[m.nonzero()[:, 0], y[i][m]] = 1
            if y2 is not None:
                m2 = y2[i] >= 0
                t[m2.nonzero()[:, 0], y2[i][m2]] = 1
            loss = torch.nn.functional.binary_cross_entropy_with_logits(z @ w + b, t, pos_weight=pos_weight,
                                                                        reduction="sum") / len(y)
            loss = loss + weight_decay * (w * w).sum() / 2
            opt.zero_grad()
            loss.backward()
            opt.step()
    return {"w": w.detach(), "b": b.detach(), "mu": mu, "sd": sd}


def score(probe: dict, x: torch.Tensor, chunk: int = 16384) -> torch.Tensor:
    """[n, C] probe logits for activations x [n, d]."""
    return torch.cat([((x[s:s + chunk].float() - probe["mu"]) / probe["sd"]) @ probe["w"].float() + probe["b"]
                      for s in range(0, len(x), chunk)])


def auroc_per_class(s: torch.Tensor, y: torch.Tensor) -> torch.Tensor:
    """AUROC of column c of scores s [n, C] for (y == c) vs the rest; NaN where class c has no positives."""
    n, c = s.shape
    ranks = torch.empty_like(s)
    order = s.argsort(0)
    ranks.scatter_(0, order, torch.arange(1, n + 1, device=s.device, dtype=s.dtype)[:, None].expand(n, c))
    pos = torch.zeros(n, c, device=s.device, dtype=torch.bool)
    m = y >= 0
    pos[m.nonzero()[:, 0], y[m]] = True
    n_pos = pos.sum(0).float()
    n_neg = n - n_pos
    r = (ranks * pos).sum(0)
    out = (r - n_pos * (n_pos + 1) / 2) / (n_pos * n_neg)
    return torch.where(n_pos > 0, out, torch.full_like(out, float("nan")))


def fire_threshold(neg_scores: np.ndarray, fpr: float = 0.01) -> float:
    """Threshold with at most `fpr` of negatives strictly above it (the (1 - fpr) quantile, 'higher' method)."""
    return float(np.quantile(neg_scores, 1 - fpr, method="higher"))
