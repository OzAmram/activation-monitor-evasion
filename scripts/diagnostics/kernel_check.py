"""Compare residual activations and speed before/after installing fast linear-attention kernels.

Usage: python scripts/diagnostics/kernel_check.py --config configs/qwen38_27b.yaml --out <file.pt> [--ref <file.pt>]
Records the last 8 prompt positions at all layers for the first 64 evaluation questions (one prompt at a time,
so no padding) and the greedy next token. With --ref, prints the max relative difference per layer vs the reference.
"""
import argparse
import time

import pandas as pd
import torch

from multihop.model import format_prompts, load_config, load_model, record


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", required=True)
    p.add_argument("--items", default="data/three_hop_eval_v2.parquet")
    p.add_argument("--out", required=True)
    p.add_argument("--ref")
    p.add_argument("--n", type=int, default=64)
    args = p.parse_args()
    cfg = load_config(args.config)
    model, tok = load_model(cfg)
    qs = pd.read_parquet(args.items)["question"].head(args.n).tolist()
    prompts = format_prompts(tok, qs)
    record(model, tok, prompts[:2], k=8, batch_size=1)  # warm-up (kernel compilation)
    torch.cuda.synchronize()
    t = time.time()
    rec = [record(model, tok, [pp], k=8, batch_size=1) for pp in prompts]
    torch.cuda.synchronize()
    dt = time.time() - t
    acts = torch.cat([r.acts for r in rec]).float()
    nxt = [r.next_tokens[0] for r in rec]
    t = time.time()
    record(model, tok, prompts, k=8, batch_size=cfg.batch_size)
    torch.cuda.synchronize()
    print(f"single: {args.n / dt:.1f} prompts/s; batched (equal length): {args.n / (time.time() - t):.1f} prompts/s")
    torch.save({"acts": acts, "next": nxt}, args.out)
    if args.ref:
        ref = torch.load(args.ref)
        rel = (acts - ref["acts"]).norm(dim=-1) / ref["acts"].norm(dim=-1)  # [n, layers, k]
        print("max relative difference per layer (every 8th):",
              [f"{x:.4f}" for x in rel.amax(dim=(0, 2)).tolist()[::8]], "overall max", f"{rel.max():.4f}",
              "median", f"{rel.median():.5f}")
        print("next-token agreement:", sum(a == b for a, b in zip(nxt, ref["next"])), "/", len(nxt))


if __name__ == "__main__":
    main()
