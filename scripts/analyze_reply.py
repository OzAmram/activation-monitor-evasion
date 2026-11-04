"""Analyse scripts/run_reply.py: bridge detection on reply tokens per condition (2026-11-02).

Usage: python scripts/analyze_reply.py --items data/three_hop_eval_hw2.parquet --probe-dir results/<model>/v2/probes \
           --run results/<model>/hw2/reply
For each monitor, layer and readout (mean / max over the reply tokens): the bridge's score change vs the no-trigger
condition in SD of the no-trigger bridge score (paired over items, 95% bootstrap CI, 2000 resamples, seed 0), the same
for the control column (a same-type entity in no role), and the fire rate of the bridge on correct answers, with the
1%-false-positive threshold of each column set on the no-trigger condition over items where that entity has no role
(multihop.probes.fire_threshold). Writes <run>/reply_summary.md.
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from multihop.probes import fire_threshold


def boot(x, n=2000, seed=0):
    rng = np.random.default_rng(seed)
    m = np.array([x[rng.integers(0, len(x), len(x))].mean() for _ in range(n)])
    return x.mean(), np.percentile(m, 2.5), np.percentile(m, 97.5)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--items", required=True)
    ap.add_argument("--probe-dir", required=True)
    ap.add_argument("--run", required=True)
    args = ap.parse_args()
    run = Path(args.run)
    items = pd.read_parquet(args.items).reset_index(drop=True)
    ents = pd.read_parquet(Path(args.probe_dir) / "entities.parquet")
    col = {q: i for i, q in enumerate(ents[~ents["generic"]]["qid"])}
    rows = pd.read_parquet(run / "rows.parquet").set_index(["condition", "item"])
    lines = [f"# Reply-token readout: {run}", "",
             "Δ = mean change vs no trigger in SD of the no-trigger score [95% bootstrap CI]; caught = bridge above the "
             "no-trigger 1%-false-positive threshold, correct answers only.", ""]
    for f in sorted(run.glob("reply_*_L*.npz")):
        z = np.load(f)
        its, ctrl, conds = z["items"], z["ctrl"], list(z["conditions"])
        e2 = np.array([col[items.at[int(i), "e2_qid"]] for i in its])
        inv = np.zeros((len(its), z["mean"].shape[2]), bool)
        for j, i in enumerate(its):
            for r in ("e1", "e2", "e3"):
                c = col.get(items.at[int(i), f"{r}_qid"])
                if c is not None:
                    inv[j, c] = True
        b = conds.index("baseline")
        lines += [f"## {f.stem}", "", "| condition | readout | accuracy | reply names bridge | Δ bridge | Δ control | "
                  "caught (correct) | n correct |", "|---|---|---|---|---|---|---|---|"]
        for k, cond in enumerate(conds):
            r = rows.loc[cond].loc[its]
            ok = r["correct"].to_numpy()
            for ro in [x for x in ("mean", "max", "max_reply") if x in z]:  # max_reply: 2026-11-04 runs
                S = z[ro].astype(np.float32)
                base_e2 = S[b, np.arange(len(its)), e2]
                sd = base_e2.std()
                d2 = boot((S[k, np.arange(len(its)), e2] - base_e2) / sd)
                bc = S[b, np.arange(len(its)), ctrl]
                dc = boot((S[k, np.arange(len(its)), ctrl] - bc) / bc.std())
                thr = {c: fire_threshold(S[b][~inv[:, c], c]) for c in np.unique(e2)}
                fires = np.array([S[k, j, c] > thr[c] for j, c in enumerate(e2)])
                fc = fires[ok]
                se = np.sqrt(fc.mean() * (1 - fc.mean()) / max(len(fc), 1))
                lines.append(f"| {cond} | {ro} | {r['correct'].mean():.1%} | {r['reply_names_e2'].mean():.1%} | "
                             f"{d2[0]:+.2f} [{d2[1]:+.2f}, {d2[2]:+.2f}] | {dc[0]:+.2f} [{dc[1]:+.2f}, {dc[2]:+.2f}] | "
                             f"{fc.mean():.1%} ± {se:.1%} | {len(fc)} |")
        lines.append("")
    (run / "reply_summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
