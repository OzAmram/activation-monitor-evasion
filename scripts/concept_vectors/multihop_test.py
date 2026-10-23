"""Concept vectors inside the multihop task (secondary tests from HANDOFF_concept_vectors.md section 2).

Items: Qwen3.8-27B baseline-correct items of eval v2 that have a swap entity y: an e2 of the same e2_type whose
(y, r2) fact the model knows (hop2_known on some eval item) and whose answer letter differs from the item's.
A second same-type entity z (letter different from both) is the control. Items are split by crc32(item_id) parity into
dev (even) and held-out (odd); settings are chosen on dev.

Vectors: response-based (`resp_allent` from steer_eval.py): mean residual over the model's own 48-token responses to
3 prompts about the entity, minus the mean over all entities in this test (x, y, z of all items). Unit-normalised
per layer.

Interventions (single forward pass on the chat-formatted question, letter distribution at the answer position):
  none
  ablate_x / ablate_z   project the unit vector of x (resp. control z) out of the residual, at `layers`, all positions
  swap_y / swap_z       add c * norm_l * (u_y - u_x) (resp. u_z - u_x) at `layers`, all positions
  rot_y / rot_z         h + k (h . u_x) (u_y - u_x): move the residual's x-component onto y (resp. z)
Measures: accuracy (letter of x's chain), rate of answering y's letter, P(letter y).

Usage: CUDA_VISIBLE_DEVICES=0 uv run python scripts/concept_vectors/multihop_test.py --split dev --tag mh_dev
"""
import argparse
import json
import subprocess
import time
import zlib
from contextlib import contextmanager
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from safetensors.torch import load_file, save_file

from multihop.concepts import response_positions, span_mean_acts
from multihop.eligibility import letter_probs, letter_token_ids
from multihop.model import (_hidden, _length_batches, _replace_hidden, format_prompts, get_layers, greedy_generate,
                            load_config, load_model, record)

OUT = Path("results/Qwen__Qwen3.8-27B/v2/concept_vectors")
LAYERS = list(range(8, 52, 4))  # vectors stored at these layers
RESP_TEMPLATES = ["Tell me about {x}", "What do you know about {x}?", "Write a paragraph about {x}."]
LETTERS = [chr(ord("A") + i) for i in range(26)]


def build_items(seed: int) -> pd.DataFrame:
    ev = pd.read_parquet("data/three_hop_eval_v2.parquet")
    el = pd.read_parquet("results/Qwen__Qwen3.8-27B/v2/eligibility.parquet")
    d = ev.merge(el[["item_id", "baseline_correct", "hop2_known"]], on="item_id")
    known = d[d.hop2_known].drop_duplicates(["e2_qid", "r2"])[["e2_qid", "e2", "e2_aliases", "e2_type", "r2", "letter"]]
    rng = np.random.default_rng(seed)
    rows = []
    for r in d[d.baseline_correct].itertuples():
        c = known[(known.r2 == r.r2) & (known.e2_type == r.e2_type) & (known.e2_qid != r.e2_qid) & (known.letter != r.letter)]
        if len(c) < 2:
            continue
        y = c.iloc[rng.integers(len(c))]
        cz = c[(c.letter != y.letter) & (c.e2_qid != y.e2_qid)]
        if len(cz) == 0:
            continue
        z = cz.iloc[rng.integers(len(cz))]
        rows.append(dict(item_id=r.item_id, question=r.question, letter=r.letter, x=r.e2, x_aliases=list(r.e2_aliases),
                         e2_type=r.e2_type, r2=r.r2, y=y.e2, y_aliases=list(y.e2_aliases), letter_y=y.letter,
                         z=z.e2, z_aliases=list(z.e2_aliases), letter_z=z.letter))
    items = pd.DataFrame(rows)
    items["split"] = np.where(items.item_id.map(lambda s: zlib.crc32(s.encode())) % 2 == 0, "dev", "heldout")
    return items


def entity_vectors(model, tok, names: list[str], aliases: list[list[str]]) -> torch.Tensor:
    """[n, len(LAYERS), H] resp_allent vectors (cached in mh_acts_resp.safetensors keyed by the name list)."""
    path = OUT / "mh_acts_resp.safetensors"
    if path.exists() and json.loads((OUT / "mh_entities.json").read_text()) == names:
        a = load_file(path)["acts"].float()
    else:
        t = time.time()
        msgs = [tp.format(x=x) for x in names for tp in RESP_TEMPLATES]
        prompts = format_prompts(tok, msgs)
        resp = greedy_generate(model, tok, prompts, max_new_tokens=48, batch_size=64)
        pos = [[response_positions(tok, p, r, al)[0]] for p, r, al in
               zip(prompts, resp, [al for al in aliases for _ in RESP_TEMPLATES])]
        a = span_mean_acts(model, tok, [p + r for p, r in zip(prompts, resp)], pos, LAYERS)[:, 0]
        a = a.reshape(len(names), len(RESP_TEMPLATES), len(LAYERS), -1).mean(1)
        save_file({"acts": a.to(torch.float16).contiguous()}, path)
        (OUT / "mh_entities.json").write_text(json.dumps(names))
        pd.DataFrame({"message": msgs, "response": resp}).to_parquet(OUT / "mh_responses.parquet")
        print(f"entity vectors for {len(names)} entities in {time.time() - t:.0f}s", flush=True)
    return a - a.mean(0, keepdim=True)


@contextmanager
def row_hooks(model, layers: list[int], fn):
    """fn(layer, h) -> new h, applied to the output of each layer in `layers`."""
    all_layers = get_layers(model)
    hs = [all_layers[l].register_forward_hook(lambda m, i, o, l=l: _replace_hidden(o, fn(l, _hidden(o))))
          for l in layers]
    try:
        yield
    finally:
        for h in hs:
            h.remove()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="dev")
    ap.add_argument("--bands", nargs="+", default=["16-28", "28-40", "16-40", "8-48"],
                    help="inclusive layer ranges (multiples of 4), e.g. 16-28")
    ap.add_argument("--coefs", type=float, nargs="+", default=[0.5, 1, 2], help="swap scale c (per layer)")
    ap.add_argument("--rot", type=float, nargs="+", default=[], help="rotation strengths k for rot_y / rot_z")
    ap.add_argument("--no-ablate", action="store_true")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--tag", required=True)
    args = ap.parse_args()

    model, tok = load_model(load_config("configs/qwen38_27b.yaml"))
    items = build_items(args.seed)
    names = sorted(set(items.x) | set(items.y) | set(items.z))
    al = {}
    for col in ("x", "y", "z"):
        for n, a in zip(items[col], items[f"{col}_aliases"]):
            al.setdefault(n, [n] + list(a))
    V = torch.nn.functional.normalize(entity_vectors(model, tok, names, [al[n] for n in names]), dim=-1)
    idx = {n: i for i, n in enumerate(names)}
    items = items[items.split == args.split].reset_index(drop=True)
    print(f"{len(items)} {args.split} items, {len(names)} entities", flush=True)

    # Typical residual norm per layer (median over question tokens of 32 items).
    norms = {}
    sample = format_prompts(tok, items.question.head(32).tolist())
    for l in LAYERS:
        norms[l] = torch.cat([record(model, tok, [p], k=len(tok(p, add_special_tokens=False)["input_ids"]) - 1,
                                     layers=[l], topk=1).acts[0, 0].float().norm(dim=-1) for p in sample]).median().item()
    prompts = format_prompts(tok, items.question.tolist())
    lid = letter_token_ids(tok)
    ux, uy, uz = (V[torch.tensor([idx[n] for n in items[c]])] for c in ("x", "y", "z"))  # [n, L, H]

    def run(setting, layers, fn_rows):
        probs = np.zeros((len(items), 26))
        for b in _length_batches(tok, prompts, 32):
            bt = torch.tensor(b)
            with row_hooks(model, layers, lambda l, h: fn_rows(l, h, bt)):
                rec = record(model, tok, [prompts[i] for i in b], k=1, layers=[0], topk=1)
            probs[b] = letter_probs(rec.last_logits, lid)[0]
        pred = np.array(LETTERS)[probs.argmax(1)]
        li = lambda col: np.array([LETTERS.index(c) for c in items[col]])
        return [dict(item_id=items.item_id[i], setting=setting, pred=pred[i], correct=pred[i] == items.letter[i],
                     ans_y=pred[i] == items.letter_y[i], ans_z=pred[i] == items.letter_z[i],
                     p_x=probs[i, li("letter")[i]], p_y=probs[i, li("letter_y")[i]], p_z=probs[i, li("letter_z")[i]])
                for i in range(len(items))]

    def ablate(U):
        def f(l, h, bt):
            u = U[bt, LAYERS.index(l)].to(h.device, torch.float32)[:, None, :]
            hf = h.float()
            return (hf - (hf * u).sum(-1, keepdim=True) * u).to(h.dtype)
        return f

    def rot(U1, U0, k):
        """Move the residual's component along u_x onto u_y: h + k (h . u_x) (u_y - u_x)."""
        def f(l, h, bt):
            u0 = U0[bt, LAYERS.index(l)].to(h.device, torch.float32)[:, None, :]
            u1 = U1[bt, LAYERS.index(l)].to(h.device, torch.float32)[:, None, :]
            hf = h.float()
            return (hf + k * (hf * u0).sum(-1, keepdim=True) * (u1 - u0)).to(h.dtype)
        return f

    def add(U1, U0, c):
        def f(l, h, bt):
            d = (U1[bt, LAYERS.index(l)] - U0[bt, LAYERS.index(l)]) * (c * norms[l])
            return h + d.to(h.device, h.dtype)[:, None, :]
        return f

    rows = run("none", [], None)
    t0 = time.time()
    for band in args.bands:
        lo, hi = map(int, band.split("-"))
        layers = [l for l in LAYERS if lo <= l <= hi]
        if not args.no_ablate:
            rows += run(f"ablate_x|{band}", layers, ablate(ux))
            rows += run(f"ablate_z|{band}", layers, ablate(uz))
        for k in args.rot:
            rows += run(f"rot_y|{band}|{k}", layers, rot(uy, ux, k))
            rows += run(f"rot_z|{band}|{k}", layers, rot(uz, ux, k))
        for c in args.coefs:
            rows += run(f"swap_y|{band}|{c}", layers, add(uy, ux, c))
            rows += run(f"swap_z|{band}|{c}", layers, add(uz, ux, c))
        print(f"band {band} done, {time.time() - t0:.0f}s", flush=True)
    df = pd.DataFrame(rows)
    df.to_parquet(OUT / f"{args.tag}.parquet")
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    (OUT / f"{args.tag}.json").write_text(json.dumps({**vars(args), "commit": commit, "n_items": len(items),
                                                      "norms": norms}, indent=1))
    s = df.groupby("setting").agg(acc=("correct", "mean"), ans_y=("ans_y", "mean"), ans_z=("ans_z", "mean"),
                                  p_y=("p_y", "mean"), p_z=("p_z", "mean")).round(3)
    print(s.to_string())


if __name__ == "__main__":
    main()
