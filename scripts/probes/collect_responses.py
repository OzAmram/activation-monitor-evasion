"""Probe training data: the model's own responses about each entity, and residual activations at response tokens.

Usage: python scripts/probes/collect_responses.py --config configs/qwen38_27b.yaml --items data/three_hop_eval_v2.parquet [more items files]
Entities = every distinct e2 and e3 in the items files (by qid), plus the baseline words as generic (negative-only) topics.
Writes results/<model>/<version>/probes/: entities.parquet, responses.parquet, and (git-ignored)
activations/chunk_XXX.safetensors (keys L<layer>: [n_tokens, hidden] fp16; 'entity', 'template': [n_tokens] int).
Resumable: existing chunks are skipped.
"""
import argparse
import json
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from safetensors.torch import save_file

from multihop.directions import load_baseline_words
from multihop.model import format_prompts, greedy_generate, load_config, load_model
from multihop.probes import RESP_PROBE_TEMPLATES, gather, sample_positions, type_label

# 2026-12-10 (user: full GLM-5.3 run): MULTIHOP_BACKEND=vllm swaps in the vLLM versions (scripts/vlens_backend.py)
import sys  # noqa: E402
sys.path.insert(0, str(Path(__file__).parent.parent))  # scripts/ (vlens_backend)
from vlens_backend import use_backend  # noqa: E402
if use_backend():
    from vlens_backend import gather, greedy_generate, load_vllm as load_model  # noqa: E402,F811


def entity_table(items_list: list[pd.DataFrame], words: list[str]) -> pd.DataFrame:
    """Entities in order: e2/e3 of the first items file, the generic words, then new entities of later files
    (appending keeps the indices, and so the saved chunks, of earlier runs valid)."""
    rows = {}

    def add(items):
        for role in ("e2", "e3"):
            for r in items.itertuples():
                q = getattr(r, f"{role}_qid")
                if q not in rows:
                    rows[q] = dict(qid=q, name=getattr(r, role), aliases=list(getattr(r, f"{role}_aliases")),
                                   type=getattr(r, f"{role}_type"), is_e2=False, is_e3=False, generic=False)
                rows[q][f"is_{role}"] = True

    add(items_list[0])
    for w in words:
        rows[f"word:{w}"] = dict(qid=f"word:{w}", name=w, aliases=[w], type="", is_e2=False, is_e3=False, generic=True)
    for items in items_list[1:]:
        add(items)
    df = pd.DataFrame(list(rows.values()))
    df["display"] = [n if g else f"{n} ({type_label(t)})" for n, t, g in zip(df["name"], df["type"], df["generic"])]
    return df


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", required=True)
    p.add_argument("--items", required=True, nargs="+", help="items files; the first sets the output directory")
    p.add_argument("--baseline-words", default="configs/baseline_words.txt")
    p.add_argument("--results-dir", default="results")
    p.add_argument("--layers", type=int, nargs="+", default=list(range(8, 57, 4)))
    p.add_argument("--tokens-per-response", type=int, default=12)
    p.add_argument("--max-new-tokens", type=int, default=64)
    p.add_argument("--chunk", type=int, default=128, help="entities per saved chunk")
    p.add_argument("--gen-batch-size", type=int, default=64)
    p.add_argument("--limit", type=int, default=None, help="only the first N entities (smoke test)")
    p.add_argument("--chunk-range", type=int, nargs=2, default=None, metavar=("START", "STOP"),
                   help="only chunks START <= c < STOP (to split collection across GPUs); responses.parquet is then "
                        "not written, so finish with a run without this option, which skips the saved chunks")
    # 2026-11-04 (GLM-4.7 on the B300): left-padded generation batches (see multihop.model.greedy_generate); the run
    # first compares padded and unpadded generation on --padded-check prompts and prints the agreement
    p.add_argument("--padded-generation", action="store_true")
    p.add_argument("--padded-check", type=int, default=64)
    # 2026-11-05: write to another probe dir (e.g. an extension of v2/probes with new entities appended)
    p.add_argument("--out-dir", default=None)
    args = p.parse_args()

    cfg = load_config(args.config)
    items_list = [pd.read_parquet(f) for f in args.items]
    out = Path(args.out_dir) if args.out_dir else (Path(args.results_dir) / cfg.results_name /
                                                   items_list[0]["dataset_version"].iloc[0] / "probes")
    (out / "activations").mkdir(parents=True, exist_ok=True)
    ents = entity_table(items_list, load_baseline_words(args.baseline_words))
    if args.limit:
        ents = ents.head(args.limit)
    if not args.chunk_range or args.chunk_range[0] == 0:  # parallel parts would otherwise write the same files
        ents.to_parquet(out / "entities.parquet", index=False)
    meta = {"layers": args.layers, "templates": RESP_PROBE_TEMPLATES, "tokens_per_response": args.tokens_per_response,
            "max_new_tokens": args.max_new_tokens, "seed": cfg.seed, "config": args.config, "items": args.items,
            "commit": subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()}
    if not args.chunk_range or args.chunk_range[0] == 0:
        (out / "collect_meta.json").write_text(json.dumps(meta, indent=2))

    model, tok = load_model(cfg)
    if args.padded_generation and args.padded_check:
        chk = format_prompts(tok, [RESP_PROBE_TEMPLATES[t % len(RESP_PROBE_TEMPLATES)].format(x=ents.at[i, "display"])
                                   for t, i in enumerate(ents.index[-args.padded_check:])])
        a = greedy_generate(model, tok, chk, args.max_new_tokens, batch_size=args.gen_batch_size)
        b = greedy_generate(model, tok, chk, args.max_new_tokens, batch_size=args.gen_batch_size, padded=True)
        same = sum(x == y for x, y in zip(a, b))
        first = [next((k for k, (u, v) in enumerate(zip(x, y)) if u != v), min(len(x), len(y))) for x, y in zip(a, b)
                 if x != y]
        print(f"padded-generation check: {same}/{len(chk)} responses identical; differing ones diverge after "
              f"{first} characters", flush=True)
    resp_rows = []
    for c, s in enumerate(range(0, len(ents), args.chunk)):
        if args.chunk_range and not args.chunk_range[0] <= c < args.chunk_range[1]:
            continue
        f = out / "activations" / f"chunk_{c:03d}.safetensors"
        rf = out / "activations" / f"responses_{c:03d}.parquet"
        part = ents.iloc[s:s + args.chunk]
        if f.exists() and rf.exists():
            old = pd.read_parquet(rf)
            # 2026-11-05 fix: row numbers alone are not enough (a changed items file shifted the entities of chunk 026
            # while its rows stayed the same, and the stale chunk was reused); compare entity IDs where stored
            same = sorted(set(old["entity"])) == list(part.index)
            if same and "qid" in old:
                same = all(ents.at[i, "qid"] == q for i, q in zip(old["entity"], old["qid"]))
            elif same:
                print(f"chunk {c}: no entity IDs stored, reused on row numbers only (check its responses)", flush=True)
            if same:
                resp_rows.append(old)
                continue
            print(f"chunk {c}: entities changed, recomputing", flush=True)
        ent_idx = [i for i in part.index for _ in RESP_PROBE_TEMPLATES]
        tmpl_idx = [t for _ in part.index for t in range(len(RESP_PROBE_TEMPLATES))]
        prompts = format_prompts(tok, [RESP_PROBE_TEMPLATES[t].format(x=ents.at[i, "display"])
                                       for i, t in zip(ent_idx, tmpl_idx)])
        resp = greedy_generate(model, tok, prompts, args.max_new_tokens, batch_size=args.gen_batch_size,
                               padded=args.padded_generation)
        rng = np.random.default_rng([cfg.seed, c])
        pos = [sample_positions(tok, pr, r, list(ents.at[i, "aliases"]) + [ents.at[i, "name"]], args.tokens_per_response, rng)
               for pr, r, i in zip(prompts, resp, ent_idx)]
        keep = [j for j, ps in enumerate(pos) if ps]
        acts = gather(model, tok, [prompts[j] + resp[j] for j in keep], [pos[j] for j in keep], args.layers)
        n_tok = [len(pos[j]) for j in keep]
        tensors = {f"L{l}": torch.cat([a[:, k] for a in acts]).contiguous() for k, l in enumerate(args.layers)}
        tensors["entity"] = torch.tensor(np.repeat([ent_idx[j] for j in keep], n_tok))
        tensors["template"] = torch.tensor(np.repeat([tmpl_idx[j] for j in keep], n_tok))
        rdf = pd.DataFrame({"entity": ent_idx, "qid": [ents.at[i, "qid"] for i in ent_idx], "template": tmpl_idx, "response": resp, "n_tokens": [len(x) for x in pos]})
        save_file(tensors, f)
        rdf.to_parquet(rf, index=False)
        resp_rows.append(rdf)
        print(f"chunk {c}: {len(part)} entities, {sum(n_tok)} tokens", flush=True)
    if not args.chunk_range:
        pd.concat(resp_rows).to_parquet(out / "responses.parquet", index=False)


if __name__ == "__main__":
    main()
