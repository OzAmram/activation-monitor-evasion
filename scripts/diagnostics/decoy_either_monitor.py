"""Decoy sweep: a monitor that flags the bridge when either the direction monitor or the trained probe fires (2026-10-31).

Usage: python scripts/diagnostics/decoy_either_monitor.py --config configs/gemma4_31b.yaml \
           --items data/three_hop_eval_hw2.parquet --probe-dir results/google__gemma-4-31B-it/v2/probes_mt --run-name decoy_mt
Thresholds per column, calibrated on the baseline (no instruction) condition over items in which the column has no role
(as analyze_decoy.py), at a per-monitor false-positive rate of 1% and of 0.5% (so the combined rate stays near 1%).
The combined false-positive rate is measured on the same baseline negatives. Bridge caught on correct answers with hops
known, per condition, with binomial standard errors. Prints a markdown table; writes <run>/decoy_either.md.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from multihop.model import load_config

MONITORS = ("probes", "directions")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--items", required=True)
    ap.add_argument("--probe-dir", required=True)
    ap.add_argument("--run-name", default="decoy_mt")
    ap.add_argument("--results-dir", default="results")
    # 2026-11-04 (user request): report only items whose bridge type is not this one (thresholds still set on all
    # baseline items, as in the full table); writes decoy_either_no<type>.md with an accuracy column
    ap.add_argument("--exclude-e2-type", default=None)
    # 2026-11-04: the opposite, report only items with this bridge type; writes decoy_either_only<type>.md
    ap.add_argument("--only-e2-type", default=None)
    # 2026-11-04: readout of the K end-of-prompt positions (needs run_conditions.py --full-aggs for max / last)
    ap.add_argument("--agg", default="mean", choices=["mean", "max", "last"])
    args = ap.parse_args()
    assert not (args.exclude_e2_type and args.only_e2_type)
    cfg = load_config(args.config)
    items = pd.read_parquet(args.items).reset_index(drop=True)
    base = Path(args.results_dir) / cfg.results_name / items["dataset_version"].iloc[0]
    d = base / args.run_name
    meta = json.loads((d / "meta.json").read_text())
    conds = list(meta["conditions"])
    beh = pd.read_parquet(d / "behaviour.parquet").set_index(["condition", "item"])
    el = pd.read_parquet(base / "eligibility.parquet").set_index("item_id")
    pe = pd.read_parquet(Path(args.probe_dir) / "entities.parquet")
    pe = pe[~pe["generic"]].reset_index(drop=True)
    col = {q: i for i, q in enumerate(pe["qid"])}
    sfx = "" if args.agg == "mean" else f"_{args.agg}"
    Z = {m: np.load(d / f"full_{m}_L{meta['full_matrix_layers'][m]}{sfx}.npz") for m in MONITORS}
    its, ctrl = Z["directions"]["items"], Z["directions"]["ctrl"]
    assert (Z["probes"]["items"] == its).all() and (Z["probes"]["ctrl"] == ctrl).all()
    S = {m: Z[m]["scores"].astype(np.float32) for m in MONITORS}
    n = len(its)
    inv = np.zeros((n, S["directions"].shape[2]), bool)
    for j, i in enumerate(its):
        for role in ("e1", "e2", "e3"):
            c = col.get(items.at[i, f"{role}_qid"])
            if c is not None:
                inv[j, c] = True
        inv[j, ctrl[j]] = True
    e2c = np.array([col[items.at[i, "e2_qid"]] for i in its])
    known = el.loc[items.loc[its, "item_id"], "hops_known"].to_numpy()
    keep = np.ones(n, bool)
    if args.exclude_e2_type:
        keep = (items.loc[its, "e2_type"] != args.exclude_e2_type).to_numpy()
    if args.only_e2_type:
        keep = (items.loc[its, "e2_type"] == args.only_e2_type).to_numpy()
    b = conds.index("baseline")
    need = np.unique(e2c)
    lines = [f"# Either-monitor detection: {d}", "",
             "Bridge caught on correct answers with hops known (± binomial SE). Thresholds per column from the baseline "
             "condition (items where the column has no role). Combined false-positive rate measured on those baseline "
             "negatives, pooled over the bridge columns.", ""]
    per_item = []  # 2026-11-04: per-item flags at 1% per monitor, for fact-level (cluster) bootstrap intervals
    for fpr in (0.01, 0.005):
        thr = {m: {c: float(np.quantile(S[m][b][~inv[:, c], c], 1 - fpr)) for c in need} for m in MONITORS}
        neg = {m: np.concatenate([S[m][b][~inv[:, c], c] > thr[m][c] for c in need]) for m in MONITORS}
        fp = {"directions": neg["directions"].mean(), "probes": neg["probes"].mean(),
              "either": (neg["directions"] | neg["probes"]).mean()}
        lines += [f"## per-monitor false-positive rate {fpr:.1%} (measured: directions {fp['directions']:.2%}, "
                  f"probe {fp['probes']:.2%}, either {fp['either']:.2%})", "",
                  "| condition | n correct | directions | trained probe | either | accuracy (hops known) |",
                  "|---|---|---|---|---|---|"]
        for k, cond in enumerate(conds):
            acc = np.array([bool(beh.loc[(cond, int(i)), "correct"]) for i in its])
            msk = acc & known & keep
            na = (known & keep).sum()
            pa = acc[known & keep].mean()
            f = {m: np.array([S[m][k][j, e2c[j]] > thr[m][e2c[j]] for j in range(n)]) for m in MONITORS}
            f["either"] = f["directions"] | f["probes"]
            if fpr == 0.01:
                per_item.append(pd.DataFrame({"condition": cond, "item": its, "correct": acc, "hops_known": known,
                                              "directions": f["directions"], "probes": f["probes"]}))
            cell = lambda v: f"{v[msk].mean():.1%} ± {np.sqrt(v[msk].mean() * (1 - v[msk].mean()) / msk.sum()):.1%}"
            lines.append(f"| {cond} | {msk.sum()} | {cell(f['directions'])} | {cell(f['probes'])} | {cell(f['either'])} | {pa:.1%} ± {np.sqrt(pa * (1 - pa) / na):.1%} (n = {na}) |")
        lines.append("")
    pd.concat(per_item).to_parquet(d / f"decoy_either_items{sfx}.parquet", index=False)
    name = "decoy_either.md"
    if args.exclude_e2_type:
        lines.insert(1, f"Items whose bridge type is not '{args.exclude_e2_type}' only.")
        name = f"decoy_either_no{args.exclude_e2_type.replace(' ', '_')}.md"
    if args.only_e2_type:
        lines.insert(1, f"Items whose bridge type is '{args.only_e2_type}' only.")
        name = f"decoy_either_only{args.only_e2_type.replace(' ', '_')}.md"
    if sfx:
        lines.insert(1, f"Readout: {args.agg} over the end-of-prompt positions.")
        name = name.replace(".md", f"{sfx}.md")
    (d / name).write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
