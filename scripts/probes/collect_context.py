"""Context activations for probe training (multihop.probes.CTX_TEMPLATES): x named in a question ending with the items'
fixed tail; residual stream at --positions of the last K prompt tokens (seeded random subset), all collected layers.

Usage: python scripts/probes/collect_context.py --config configs/qwen38_27b.yaml --probe-dir results/Qwen__Qwen3.8-27B/v2/probes
Uses the probe dir's entities.parquet (same entity rows and display names as the response data) and layers.
Writes <probe-dir>/context_activations/chunk_XXX.safetensors (keys L<layer>, entity, template = CTX_OFFSET + t) and
context_meta.json.
"""
import argparse
import json
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from safetensors.torch import save_file

from multihop.model import format_prompts, load_config, load_model
from multihop.probes import CTX_OFFSET, CTX_TEMPLATES, gather
from multihop.prompts import TAIL


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", required=True)
    p.add_argument("--probe-dir", required=True)
    p.add_argument("--positions", type=int, default=8, help="read positions sampled per prompt from the last K")
    p.add_argument("--chunk", type=int, default=256)
    p.add_argument("--limit", type=int, default=None)
    args = p.parse_args()

    cfg = load_config(args.config)
    d = Path(args.probe_dir)
    ents = pd.read_parquet(d / "entities.parquet")
    if args.limit:
        ents = ents.head(args.limit)
    layers = json.loads((d / "collect_meta.json").read_text())["layers"]
    out = d / "context_activations"
    out.mkdir(exist_ok=True)
    (d / "context_meta.json").write_text(json.dumps(
        {"templates": CTX_TEMPLATES, "positions": args.positions, "k": cfg.k_positions, "seed": cfg.seed,
         "layers": layers, "n_entities": len(ents),
         "commit": subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()}, indent=2))
    model, tok = load_model(cfg)
    K = cfg.k_positions
    for c, s in enumerate(range(0, len(ents), args.chunk)):
        f = out / f"chunk_{c:03d}.safetensors"
        if f.exists():
            continue
        part = ents.iloc[s:s + args.chunk]
        ent_idx = [i for i in part.index for _ in CTX_TEMPLATES]
        tmpl_idx = [t for _ in part.index for t in range(len(CTX_TEMPLATES))]
        prompts = format_prompts(tok, [CTX_TEMPLATES[t].format(x=ents.at[i, "display"]) + TAIL
                                       for i, t in zip(ent_idx, tmpl_idx)])
        rng = np.random.default_rng([cfg.seed, c])
        lens = [len(tok(pr, add_special_tokens=False)["input_ids"]) for pr in prompts]
        pos = [sorted((L - K + rng.choice(K, args.positions, replace=False)).tolist()) for L in lens]
        acts = gather(model, tok, prompts, pos, layers)
        tensors = {f"L{l}": torch.cat([a[:, k] for a in acts]).contiguous() for k, l in enumerate(layers)}
        tensors["entity"] = torch.tensor(np.repeat(ent_idx, args.positions))
        tensors["template"] = torch.tensor(np.repeat(np.array(tmpl_idx) + CTX_OFFSET, args.positions))
        save_file(tensors, f)
        print(f"chunk {c}: {len(part)} entities", flush=True)


if __name__ == "__main__":
    main()
