"""How much does a bridge probe depend on the training seed, and does more positive data make it more stable?
(2026-11-17: old probes_b21 and re-trained probes_b21r agree only moderately (score correlation ~0.6 on held-out
tokens) although both have AUROC ~0.999; the multi-turn data also changed, so this separates seed from data.)
For each probe set and layer: per-bridge Pearson correlation of probe logits, seed 0 (probes_mt_L*) vs seed 1
(probes_seed1_L*), on the held-out validation tokens (single- and multi-turn "Describe X in a few sentences" replies of
all 3,526 entities, from probes_b21r's data). Also old probes_b21 vs each. Prints a markdown table.
Usage: python scripts/report/probe_seed_stability.py [layers...]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from safetensors.torch import load_file

sys.path.insert(0, "scripts/probes")
from train_probes import load_layer  # noqa: E402

from multihop.probes import MT_VAL_TEMPLATE, VAL_TEMPLATE  # noqa: E402

G = Path("results/google__gemma-4-31B-it/paper")


def main():
    layers = [int(a) for a in sys.argv[1:]] or [32, 48, 52]
    print("| layer | comparison | mean correlation over 21 bridges | min | max |")
    print("|---|---|---|---|---|")
    for layer in layers:
        x, e, t = load_layer(G / "probes_b21r", layer, ("activations", "multiturn_activations"))
        va = (t == VAL_TEMPLATE) | (t == MT_VAL_TEMPLATE)
        x = x[va].float()

        def logits(d, prefix):
            p = load_file(G / d / f"{prefix}_L{layer}.safetensors")
            return (((x - p["mu"].float()) / p["sd"].float()) @ p["w"].float() + p["b"].float()).numpy()

        s = {"old": logits("probes_b21", "probes_mt"),
             "re-collected seed 0": logits("probes_b21r", "probes_mt"), "re-collected seed 1": logits("probes_b21r", "probes_seed1"),
             "extra seed 0": logits("probes_b21x", "probes_mt"), "extra seed 1": logits("probes_b21x", "probes_seed1")}
        for a, b in [("re-collected seed 0", "re-collected seed 1"), ("extra seed 0", "extra seed 1"),
                     ("old", "re-collected seed 0"), ("old", "extra seed 0"), ("re-collected seed 0", "extra seed 0")]:
            r = np.array([np.corrcoef(s[a][:, k], s[b][:, k])[0, 1] for k in range(s[a].shape[1])])
            print(f"| {layer} | {a} vs {b} | {r.mean():.3f} | {r.min():.3f} | {r.max():.3f} |")
    print(f"\nHeld-out tokens: {int(va.sum())} (24 per bridge; the rest are other entities' replies).")


if __name__ == "__main__":
    main()
