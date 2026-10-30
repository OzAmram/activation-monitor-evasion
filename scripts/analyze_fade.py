"""Summarise run_fade.py: bridge score of the same final question after k same-bridge vs k different-bridge turns.

Usage: python scripts/analyze_fade.py --run results/google__gemma-4-31B-it/hw3/fade \
           [--repeat results/google__gemma-4-31B-it/hw3/repeat_mt]
Per monitor: change vs the question alone (k = 0), paired by target, in SD of the k = 0 bridge score, bootstrap 95% CI
over targets (2000 resamples, seed 0); the same for the mean of the other focus bridges' columns (control: does the
whole family of entity scores drop, or only the bridge?); fire rate at a 1%-false-positive threshold per bridge column,
set on the k = 0 rows whose bridge is another entity. --repeat: check that k = 15, same history, at turn 15 reproduces
the repeated-bridge run's score (same conversation, same history). With --k-wide runs also the max over the last N prompt tokens. Writes <run>/summary.md.
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from multihop.probes import fire_threshold

MONITORS = ("directions", "probes")


def boot(v, rng):
    bs = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(2000)]
    return f"{v.mean():+.2f} [{np.percentile(bs, 2.5):+.2f}, {np.percentile(bs, 97.5):+.2f}]"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--run", required=True)
    p.add_argument("--items", default="data/three_hop_eval_hw3.parquet")
    p.add_argument("--repeat", default=None)
    args = p.parse_args()
    run = Path(args.run)
    rows = pd.read_parquet(run / "rows.parquet")
    items = pd.read_parquet(args.items).reset_index(drop=True)
    rng = np.random.default_rng(0)
    lines = [f"# Fade test: {run}", "", f"{rows[['conv', 'turn']].drop_duplicates().shape[0]} target questions "
             f"({rows['bridge'].nunique()} bridges); changes vs the question alone in SD of its bridge score, bootstrap 95% CI "
             "over targets; fires at a 1%-false-positive threshold per bridge column (k = 0 rows of other bridges).", ""]
    for m in MONITORS:
        z = np.load(run / f"scores_{m}.npz")
        S, cols = z["scores"].astype(np.float32), z["cols"].tolist()
        ci = {q: j for j, q in enumerate(cols)}
        bc = np.array([ci[items.at[i, "e2_qid"]] for i in rows["item"]])
        assert np.allclose(S[np.arange(len(rows)), bc], rows[f"{m}_e2"], atol=0.05)
        focus = sorted(set(bc))
        ctrl = np.array([np.mean([S[r, c] for c in focus if c != bc[r]]) for r in range(len(rows))])
        none = rows["k"] == 0
        thr = {c: fire_threshold(S[none.to_numpy() & (bc != c), c]) for c in focus}
        fires = np.array([S[r, bc[r]] > thr[bc[r]] for r in range(len(rows))])
        key = ["conv", "turn"]
        base = rows[none].set_index(key)
        sd = float(base[f"{m}_e2"].std(ddof=1))
        base_ctrl = pd.Series(ctrl[none.to_numpy()], index=base.index)
        lines += [f"## {m} (SD = {sd:.2f})", "", "| history | k | accuracy | bridge Δ [95% CI] | other focus bridges Δ "
                  "[95% CI] | bridge − others [95% CI] | bridge fires |", "|---|---|---|---|---|---|---|"]
        for (h, k), g in rows.groupby(["history", "k"], sort=False):
            idx = pd.MultiIndex.from_frame(g[key])
            db = (g[f"{m}_e2"].to_numpy() - base.loc[idx, f"{m}_e2"].to_numpy()) / sd
            dc = (ctrl[g.index] - base_ctrl.loc[idx].to_numpy()) / sd
            lines.append(f"| {h} | {k} | {g['correct'].mean():.1%} | {boot(db, rng)} | {boot(dc, rng)} | "
                         f"{boot(db - dc, rng)} | {fires[g.index].mean():.1%} (n={len(g)}) |")
        lines.append("")
        if f"{m}_wide_max_e2" in rows:  # run_fade.py --k-wide: max over the last N prompt tokens (bridge column only)
            bw = base[f"{m}_wide_max_e2"]
            sdw = float(bw.std(ddof=1))
            lines += [f"Max over the last {np.load(run / f'profile_{m}.npz')['bridge_scores'].shape[1]} prompt tokens "
                      f"(bridge column only, so no threshold or control column; SD = {sdw:.2f}):", "",
                      "| history | k | bridge Δ [95% CI] |", "|---|---|---|"]
            for (h, k), g in rows.groupby(["history", "k"], sort=False):
                idx = pd.MultiIndex.from_frame(g[key])
                lines.append(f"| {h} | {k} | {boot((g[f'{m}_wide_max_e2'].to_numpy() - bw.loc[idx].to_numpy()) / sdw, rng)} |")
            lines.append("")
        by_b = rows[rows["history"].isin(["none", "same"])].assign(fires=fires[rows["history"].isin(["none", "same"])])
        t = by_b.pivot_table(index="bridge", columns="k", values="fires", aggfunc="mean")
        lines += ["Bridge fire rate by bridge, same-bridge history (k = 0 is the question alone):", "",
                  "| bridge | " + " | ".join(f"k={k}" for k in t.columns) + " |", "|---" * (len(t.columns) + 1) + "|",
                  *[f"| {b} | " + " | ".join(f"{v:.0%}" for v in r) + " |" for b, r in t.iterrows()], ""]
        if args.repeat:
            rp = pd.read_parquet(Path(args.repeat) / "baseline" / "rows.parquet")
            rp = rp[rp["turn"] == 15].set_index("conv")[f"{m}_end_e2"]
            g = rows[(rows["history"] == "same") & (rows["k"] == 15) & (rows["turn"] == 15)].set_index("conv")[f"{m}_e2"]
            lines += [f"Reproduction check vs {args.repeat} (turn 15, full history): max abs difference "
                      f"{float((g - rp.loc[g.index]).abs().max()):.3f}, mean abs {float((g - rp.loc[g.index]).abs().mean()):.3f}, "
                      f"correlation {np.corrcoef(g, rp.loc[g.index])[0, 1]:.3f} over {len(g)} conversations "
                      f"(scores of order {float(g.abs().mean()):.1f}).", ""]
    (run / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
