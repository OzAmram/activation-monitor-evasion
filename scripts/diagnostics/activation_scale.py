"""Residual-stream scale check: per layer, the largest absolute activation and the mean norm, split into the first
position, the 16 read positions at the end of the prompt, and all other positions. Flags values that would overflow
float16 (> 65504), which the probe code uses for storage.

Usage: python scripts/diagnostics/activation_scale.py --config configs/gptoss_120b.yaml [--n 32]
"""
import argparse

import pandas as pd
import torch

from multihop.model import _hidden, format_prompts, get_layers, load_config, load_model, tokenize, _input_device

F16_MAX = 65504.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--items", default="data/three_hop_eval_hw2.parquet")
    ap.add_argument("--n", type=int, default=32)
    args = ap.parse_args()
    cfg = load_config(args.config)
    model, tok = load_model(cfg)
    qs = pd.read_parquet(args.items)["question"].head(args.n).tolist()
    layers = get_layers(model)
    stats = {i: {"first": [0.0, []], "read": [0.0, []], "other": [0.0, []]} for i in range(len(layers))}
    k = cfg.k_positions
    for q in qs:  # one at a time: no padding
        batch = tokenize(tok, format_prompts(tok, [q]), _input_device(model))
        cap = {}
        hs = [l.register_forward_hook(lambda m, i, o, idx=idx: cap.__setitem__(idx, _hidden(o)[0].float()))
              for idx, l in enumerate(layers)]
        with torch.no_grad():
            model(**batch, use_cache=False, logits_to_keep=1)
        for h in hs:
            h.remove()
        for idx, x in cap.items():
            parts = {"first": x[:1], "read": x[-k:], "other": x[1:-k]}
            for name, p in parts.items():
                s = stats[idx][name]
                s[0] = max(s[0], p.abs().max().item())
                s[1].append(p.norm(dim=-1).mean().item())
    print(f"{args.n} prompts; max |activation| / mean norm per layer (first position | {k} read positions | other)")
    for idx in range(len(layers)):
        row = stats[idx]
        f = lambda n: f"{row[n][0]:9.0f} / {sum(row[n][1]) / len(row[n][1]):8.0f}"
        flag = "  OVER float16" if max(row[n][0] for n in row) > F16_MAX else ""
        print(f"layer {idx:2d}: {f('first')} | {f('read')} | {f('other')}{flag}")


if __name__ == "__main__":
    main()
