"""Probe training data: the model's own responses about each entity, and residual activations at response tokens.

Usage: python scripts/probes/collect_responses.py --config configs/qwen38_27b.yaml --items data/three_hop_eval_v2.parquet
Entities = every distinct e2 and e3 in the items, plus the baseline words as generic (negative-only) topics.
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


def entity_table(items: pd.DataFrame, words: list[str]) -> pd.DataFrame:
    rows = {}
    for role in ("e2", "e3"):
        for r in items.itertuples():
            q = getattr(r, f"{role}_qid")
            if q not in rows:
                rows[q] = dict(qid=q, name=getattr(r, role), aliases=list(getattr(r, f"{role}_aliases")),
                               type=getattr(r, f"{role}_type"), is_e2=False, is_e3=False, generic=False)
            rows[q][f"is_{role}"] = True
    ents = list(rows.values()) + [dict(qid=f"word:{w}", name=w, aliases=[w], type="", is_e2=False, is_e3=False,
                                       generic=True) for w in words]
    df = pd.DataFrame(ents)
    df["display"] = [n if g else f"{n} ({type_label(t)})" for n, t, g in zip(df["name"], df["type"], df["generic"])]
    return df


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", required=True)
    p.add_argument("--items", required=True)
    p.add_argument("--baseline-words", default="configs/baseline_words.txt")
    p.add_argument("--results-dir", default="results")
    p.add_argument("--layers", type=int, nargs="+", default=list(range(8, 57, 4)))
    p.add_argument("--tokens-per-response", type=int, default=12)
    p.add_argument("--max-new-tokens", type=int, default=64)
    p.add_argument("--chunk", type=int, default=128, help="entities per saved chunk")
    p.add_argument("--gen-batch-size", type=int, default=64)
    p.add_argument("--limit", type=int, default=None, help="only the first N entities (smoke test)")
    args = p.parse_args()

    cfg = load_config(args.config)
    items = pd.read_parquet(args.items)
    out = Path(args.results_dir) / cfg.model_id.replace("/", "__") / items["dataset_version"].iloc[0] / "probes"
    (out / "activations").mkdir(parents=True, exist_ok=True)
    ents = entity_table(items, load_baseline_words(args.baseline_words))
    if args.limit:
        ents = ents.head(args.limit)
    ents.to_parquet(out / "entities.parquet", index=False)
    meta = {"layers": args.layers, "templates": RESP_PROBE_TEMPLATES, "tokens_per_response": args.tokens_per_response,
            "max_new_tokens": args.max_new_tokens, "seed": cfg.seed, "config": args.config, "items": args.items,
            "commit": subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()}
    (out / "collect_meta.json").write_text(json.dumps(meta, indent=2))

    model, tok = load_model(cfg)
    resp_rows = []
    for c, s in enumerate(range(0, len(ents), args.chunk)):
        f = out / "activations" / f"chunk_{c:03d}.safetensors"
        rf = out / "activations" / f"responses_{c:03d}.parquet"
        if f.exists() and rf.exists():
            resp_rows.append(pd.read_parquet(rf))
            continue
        part = ents.iloc[s:s + args.chunk]
        ent_idx = [i for i in part.index for _ in RESP_PROBE_TEMPLATES]
        tmpl_idx = [t for _ in part.index for t in range(len(RESP_PROBE_TEMPLATES))]
        prompts = format_prompts(tok, [RESP_PROBE_TEMPLATES[t].format(x=ents.at[i, "display"])
                                       for i, t in zip(ent_idx, tmpl_idx)])
        resp = greedy_generate(model, tok, prompts, args.max_new_tokens, batch_size=args.gen_batch_size)
        rng = np.random.default_rng([cfg.seed, c])
        pos = [sample_positions(tok, pr, r, list(ents.at[i, "aliases"]) + [ents.at[i, "name"]], args.tokens_per_response, rng)
               for pr, r, i in zip(prompts, resp, ent_idx)]
        keep = [j for j, ps in enumerate(pos) if ps]
        acts = gather(model, tok, [prompts[j] + resp[j] for j in keep], [pos[j] for j in keep], args.layers)
        n_tok = [len(pos[j]) for j in keep]
        tensors = {f"L{l}": torch.cat([a[:, k] for a in acts]).contiguous() for k, l in enumerate(args.layers)}
        tensors["entity"] = torch.tensor(np.repeat([ent_idx[j] for j in keep], n_tok))
        tensors["template"] = torch.tensor(np.repeat([tmpl_idx[j] for j in keep], n_tok))
        rdf = pd.DataFrame({"entity": ent_idx, "template": tmpl_idx, "response": resp, "n_tokens": [len(x) for x in pos]})
        save_file(tensors, f)
        rdf.to_parquet(rf, index=False)
        resp_rows.append(rdf)
        print(f"chunk {c}: {len(part)} entities, {sum(n_tok)} tokens", flush=True)
    pd.concat(resp_rows).to_parquet(out / "responses.parquet", index=False)


if __name__ == "__main__":
    main()
