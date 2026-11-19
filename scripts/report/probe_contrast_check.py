"""Do the bridge probes push against other bridges of the same type? (2026-11-19; the decoy strategy exploits it.)
For each probe set, the mean probe logit (average over the 21 bridge probes) on base Gemma 4's held-out validation
replies ("Describe X in a few sentences", single- and multi-turn; 84,624 tokens) about: the probe's own bridge, other
bridges of the same type, bridges of other types, and non-bridge entities. "Same-type minus non-bridge" in standard
deviations of the non-bridge scores: below zero means text about another same-type bridge lowers the probe below
ordinary unrelated text. Old probes at layer 52, the others at layer 48 (their layers in the main runs).
Usage: python scripts/report/probe_contrast_check.py > results/google__gemma-4-31B-it/paper/probe_contrast_check.md
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from safetensors.torch import load_file

sys.path.insert(0, "scripts/probes")
from train_probes import load_layer  # noqa: E402

from multihop.probes import MT_VAL_TEMPLATE, VAL_TEMPLATE  # noqa: E402

G = Path("results/google__gemma-4-31B-it/paper")
SETS = [("old (120 positives)", "probes_b21", 52), ("extra positives", "probes_b21x", 48),
        ("decoy-robust", "probes_b21d", 48)]


def main():
    ents = pd.read_parquet(G / "probes_b21x/entities.parquet")
    pe = ents[~ents.generic].reset_index()
    types = pe["type"].replace({"human": "person"}).to_numpy()
    bidx = pe["index"].to_numpy()
    print("| probes | layer | own bridge | same-type bridges | other-type bridges | non-bridge entities | same-type minus non-bridge (SD) |")
    print("|---|---|---|---|---|---|---|")
    cache = {}
    for name, pdir, layer in SETS:
        f = G / pdir / f"probes_mt_L{layer}.safetensors"
        if not f.exists():
            continue
        if layer not in cache:
            x, e, t = load_layer(G / "probes_b21x", layer, ("activations", "multiturn_activations"))
            va = ((t == VAL_TEMPLATE) | (t == MT_VAL_TEMPLATE)).numpy()
            cache[layer] = (x[va].float(), e[va].numpy())
        x, e = cache[layer]
        p = load_file(f)
        s = (((x - p["mu"].float()) / p["sd"].float()) @ p["w"].float() + p["b"].float()).numpy()
        other = ~np.isin(e, bidx)
        r, sds = [], []
        for k in range(len(bidx)):
            same = np.isin(e, bidx[(types == types[k]) & (np.arange(len(bidx)) != k)])
            diff = np.isin(e, bidx[types != types[k]])
            r.append((s[e == bidx[k], k].mean(), s[same, k].mean(), s[diff, k].mean(), s[other, k].mean()))
            sds.append(s[other, k].std())
        r = np.array(r).mean(0); sd = float(np.mean(sds))
        print(f"| {name} | {layer} | {r[0]:+.2f} | {r[1]:+.2f} | {r[2]:+.2f} | {r[3]:+.2f} | {(r[1] - r[3]) / sd:+.2f} |")
    print(f"\nHeld-out tokens: {len(cache[next(iter(cache))][1])}; logits averaged over the 21 bridge probes.")


if __name__ == "__main__":
    main()
