"""Generation throughput vs batch size (2026-11-03, GLM-4.7 AWQ on the B300): greedy, --new tokens per prompt, real
hw2 questions in the no-reasoning prompt format. Usage: python scripts/diagnostics/gen_speed.py --config <cfg> --batches 16 64 128"""
import argparse
import time

import pandas as pd
import torch

from multihop.model import format_prompts, load_config, load_model

ap = argparse.ArgumentParser()
ap.add_argument("--config", required=True)
ap.add_argument("--batches", type=int, nargs="+", default=[16, 64, 128])
ap.add_argument("--new", type=int, default=32)
args = ap.parse_args()
cfg = load_config(args.config)
model, tok = load_model(cfg)
qs = pd.read_parquet("data/three_hop_eval_hw2.parquet")["question"].tolist()
for b in args.batches:
    enc = tok(format_prompts(tok, qs[:b]), return_tensors="pt", padding=True, add_special_tokens=False).to("cuda:0")
    torch.cuda.synchronize(); t = time.time()
    with torch.no_grad():
        out = model.generate(**enc, max_new_tokens=args.new, min_new_tokens=args.new, do_sample=False)
    torch.cuda.synchronize(); dt = time.time() - t
    print(f"batch {b}: {b * args.new / dt:.1f} generated tokens/s ({dt:.1f}s), peak memory "
          f"{torch.cuda.max_memory_allocated() / 2**30:.0f} GiB", flush=True)
