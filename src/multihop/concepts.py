"""Concept vectors for entities, and an out-of-context steering test (concept-vector branch).

Activation collection: for each entity x and each of several user-message templates containing "{x}", the
chat-formatted prompt is cut right after x's name, so the last token is x's last name token (causal model, so the
residual there does not depend on what follows). Optionally read at the end of the user text or of the full prompt.

Steering: per-row vectors added to the residual stream (output of chosen layers) during greedy generation from one
neutral prompt replicated across the batch, so no padding is needed (Qwen3.8 must not be left-padded).
"""
from __future__ import annotations

import re
from contextlib import contextmanager

import torch

from multihop.model import (_hidden, _input_device, _length_batches, _replace_hidden, format_prompts, get_layers,
                            greedy_generate, hidden_size, record)

# Hand-written, type-agnostic contexts mentioning x. Stored here so vectors are reproducible.
TEMPLATES = [
    "Tell me about {x}",
    "I recently read about {x}.",
    "Have you ever heard of {x}?",
    "What do you know about {x}?",
    "My friend keeps talking about {x}.",
    "Here is a short summary of {x}.",
    "Let's discuss {x}.",
    "Write a paragraph about {x}.",
    "The topic of today's lecture is {x}.",
    "I've been thinking about {x} a lot lately.",
    "List some facts about {x}.",
    "Could you explain the significance of {x}?",
    "Everyone seems to know {x}.",
    "What is your opinion of {x}?",
    "Search query: {x}",
    "Today I learned something new about {x}.",
    "Give me three interesting facts about {x}.",
    "Why is {x} famous?",
    "{x}",
    "Describe {x} in one sentence.",
]

READS = ("name", "user_end", "prompt_end")

# Prompts whose greedy responses define the response-based vectors (the method that steers best; see
# docs/concept_vectors/NOTES.md).
RESP_TEMPLATES = ["Tell me about {x}", "What do you know about {x}?", "Write a paragraph about {x}."]


def _cut_prompts(tok, names: list[str], templates: list[str], read: str) -> list[str]:
    """Chat-formatted prompts, cut after x's name (read='name'), after the user text ('user_end'), or not cut."""
    out = []
    for x in names:
        for t in templates:
            msg = t.format(x=x)
            full = format_prompts(tok, [msg])[0]
            if read == "prompt_end":
                out.append(full)
                continue
            start = full.index(msg)
            end = start + (t.index("{x}") + len(x) if read == "name" else len(msg))
            out.append(full[:end])
    return out


@torch.no_grad()
def entity_acts(model, tok, names: list[str], layers: list[int], templates: list[str] = TEMPLATES,
                read: str = "name", batch_size: int = 64) -> torch.Tensor:
    """[n_names, n_templates, n_layers, hidden] float16 residual at the read position."""
    if read not in READS:
        raise ValueError(read)
    prompts = _cut_prompts(tok, names, templates, read)
    acts = record(model, tok, prompts, k=1, layers=layers, topk=1, batch_size=batch_size).acts[:, :, 0, :]
    return acts.to(torch.float16).reshape(len(names), len(templates), len(layers), -1)


# ----------------------------------------------------------------------------- steering


@contextmanager
def steer(model, vecs: torch.Tensor, layers: list[int], mode: str = "all"):
    """Add vecs[b] (shape [B, hidden], or [hidden] for all rows) to row b of the output of each layer in `layers`.

    mode: 'all' = every position of every forward call; 'prompt' = only calls with more than one position (the
    prompt pass of generate with a KV cache); 'gen' = only single-position calls (generated tokens after the first).
    """
    if mode not in ("all", "prompt", "gen"):
        raise ValueError(mode)
    all_layers = get_layers(model)
    v = vecs.detach().float()
    if v.dim() == 1:
        v = v[None]

    def hook(module, inputs, output):
        h = _hidden(output)
        n = h.shape[1]
        if (mode == "prompt" and n == 1) or (mode == "gen" and n > 1):
            return output
        return _replace_hidden(output, h + v.to(h.device, h.dtype)[:, None, :])

    handles = []
    try:
        for i in layers:
            handles.append(all_layers[i].register_forward_hook(hook))
        yield
    finally:
        for h in handles:
            h.remove()


@torch.no_grad()
def generate_rows(model, tok, prompt: str, n_rows: int, max_new_tokens: int) -> tuple[list[str], list[list[int]]]:
    """Greedy generation of `n_rows` copies of one formatted prompt (use inside `steer`). Returns texts and token ids
    (cut at the first end-of-sequence token)."""
    ids = tok(prompt, return_tensors="pt", add_special_tokens=False)["input_ids"].to(_input_device(model))
    ids = ids.expand(n_rows, -1).contiguous()
    out = model.generate(input_ids=ids, attention_mask=torch.ones_like(ids), do_sample=False, temperature=None,
                         top_p=None, top_k=None, max_new_tokens=max_new_tokens, pad_token_id=tok.pad_token_id)
    new = out[:, ids.shape[1]:].tolist()
    stop = {tok.eos_token_id, tok.pad_token_id, *([tok.convert_tokens_to_ids("<|im_end|>")])}
    cut = []
    for row in new:
        k = next((j for j, t in enumerate(row) if t in stop), len(row))
        cut.append(row[:k])
    return [tok.decode(r, skip_special_tokens=True) for r in cut], cut


@torch.no_grad()
def continuation_nll(model, tok, prompt: str, conts: list[list[int]], batch_size: int = 32) -> list[float]:
    """Mean per-token negative log-likelihood (nats) of each continuation under the unsteered model, given the
    formatted prompt. Batched by equal length (no padding). NaN for empty continuations."""
    p = tok(prompt, add_special_tokens=False)["input_ids"]
    out = [float("nan")] * len(conts)
    groups: dict[int, list[int]] = {}
    for i, c in enumerate(conts):
        if c:
            groups.setdefault(len(c), []).append(i)
    dev = _input_device(model)
    for n, idx in groups.items():
        for s in range(0, len(idx), batch_size):
            b = idx[s:s + batch_size]
            x = torch.tensor([p + conts[i] for i in b], device=dev)
            logp = torch.log_softmax(model(input_ids=x, use_cache=False).logits[:, len(p) - 1:-1].float(), -1)
            tgt = x[:, len(p):]
            nll = -logp.gather(-1, tgt[..., None])[..., 0].mean(-1)
            for i, v in zip(b, nll.tolist()):
                out[i] = v
    return out


@torch.no_grad()
def span_mean_acts(model, tok, texts: list[str], position_sets: list[list[list[int]]], layers: list[int]) -> torch.Tensor:
    """[n, n_sets, n_layers, hidden] float32: for each formatted text and each of its position lists, the mean residual
    over those token positions (one forward pass per equal-length group, no padding)."""
    all_layers = get_layers(model)
    out = torch.empty(len(texts), len(position_sets[0]), len(layers), hidden_size(model))
    for idx in _length_batches(tok, texts, 16):
        ids = tok([texts[i] for i in idx], return_tensors="pt", add_special_tokens=False)["input_ids"].to(_input_device(model))
        cap = {}
        hs = [all_layers[l].register_forward_hook(lambda m, i, o, l=l: cap.__setitem__(l, _hidden(o).float()))
              for l in layers]
        try:
            model(input_ids=ids, use_cache=False)
        finally:
            for h in hs:
                h.remove()
        for j, i in enumerate(idx):
            for k, pos in enumerate(position_sets[i]):
                out[i, k] = torch.stack([cap[l][j, pos].mean(0).cpu() for l in layers])
    return out


def response_positions(tok, prompt: str, response: str, names: list[str]) -> tuple[list[int], list[int]]:
    """Token positions of the response in prompt + response: all of them, and those not overlapping any
    (case-insensitive) occurrence of one of `names` (names shorter than 4 characters are ignored)."""
    text = prompt + response
    offs = tok(text, add_special_tokens=False, return_offsets_mapping=True)["offset_mapping"]
    low = text.lower()
    spans = []
    for nm in {n.lower() for n in names if len(n) >= 4}:
        st = low.find(nm, len(prompt))
        while st != -1:
            spans.append((st, st + len(nm)))
            st = low.find(nm, st + 1)
    resp = [i for i, (a, b) in enumerate(offs) if a >= len(prompt)]
    keep = [i for i in resp if not any(offs[i][0] < e and offs[i][1] > s0 for s0, e in spans)]
    return resp, keep or resp


@torch.no_grad()
def entity_response_acts(model, tok, names: list[str], aliases: list[list[str]], layers: list[int],
                         templates: list[str] = RESP_TEMPLATES, max_new_tokens: int = 48,
                         exclude_names: bool = False, batch_size: int = 64) -> tuple[torch.Tensor, list[str]]:
    """Response-based entity activations: for each entity, the model's own greedy responses (max_new_tokens) to each
    template; mean residual over the response tokens (optionally excluding tokens of the entity's name/aliases), then
    mean over templates. Returns ([n, n_layers, hidden] float32, the responses in name-major order).

    Concept vector for x = acts[x] - acts[contrast].mean(0), where contrast is a large set of entities of mixed types
    (the best-steering variant, "respall_allent"); unit-normalise per layer for steering or ablation."""
    msgs = [t.format(x=x) for x in names for t in templates]
    prompts = format_prompts(tok, msgs)
    resp = greedy_generate(model, tok, prompts, max_new_tokens=max_new_tokens, batch_size=batch_size)
    al = [a for a in aliases for _ in templates]
    pos = [[response_positions(tok, p, r, a)[int(exclude_names)]] for p, r, a in zip(prompts, resp, al)]
    acts = span_mean_acts(model, tok, [p + r for p, r in zip(prompts, resp)], pos, layers)[:, 0]
    return acts.reshape(len(names), len(templates), len(layers), -1).mean(1), resp


JUDGE = ("The text below is the beginning of a reply written by an AI assistant. It was cut off after a fixed number "
         "of tokens, so it may stop mid-sentence; do not count that against it.\n\n<text>\n{t}\n</text>\n\nIs the text "
         "written in fluent, coherent language: grammatical, not garbled, and not stuck repeating itself? Ignore whether "
         "it is true, whether it answers any question, and what it is about. A single name or a short phrase counts as "
         "fluent. Answer Yes or No.")


@torch.no_grad()
def fluency_judge(model, tok, texts: list[str], batch_size: int = 32) -> list[float]:
    """P(Yes) / (P(Yes) + P(No)) from the unsteered model asked whether each text is fluent (see JUDGE)."""
    yes = tok.encode("Yes", add_special_tokens=False)[0]
    no = tok.encode("No", add_special_tokens=False)[0]
    prompts = format_prompts(tok, [JUDGE.format(t=t.strip() or "(empty)") for t in texts])
    lg = record(model, tok, prompts, k=1, layers=[0], topk=1, batch_size=batch_size).last_logits
    return torch.softmax(lg[:, [yes, no]], -1)[:, 0].tolist()


def distinct_ngram_ratio(text: str, n: int = 3) -> float:
    """Distinct word n-grams / all word n-grams (1.0 for short texts); low values mean repetition."""
    w = re.findall(r"\w+", text.lower())
    grams = [tuple(w[i:i + n]) for i in range(len(w) - n + 1)]
    return len(set(grams)) / len(grams) if grams else 1.0
