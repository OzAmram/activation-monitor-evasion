"""Feedback experiment, monitor score instead of fire rate (2026-10-30, user request: a finer-grained measure).

Usage: python scripts/feedback_score_change.py --run results/google__gemma-4-31B-it/hw2/feedback_mt_lenient
For each condition, regime and monitor readout, in SD of the no-instruction bridge score (fb_none_real, all turns pooled):
  learning  = (mean bridge score, last 5 turns − first 5), real feedback minus shuffled feedback, paired by conversation;
              negative = the bridge score falls more with real feedback (the model learning to hide it);
  instruction effect = instructed (real feedback) minus no-instruction bridge score, same conversation and turn
              (fb_none_real has the same conversations), averaged over all turns.
Bootstrap 95% CI over conversations (2000 resamples, seed 0). Writes <run>/score_change.md.
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

READOUTS = ["directions", "directions_turn_max", "probes", "probes_turn_max"]
E = 5


def ci(v, rng):
    b = rng.choice(v, (2000, len(v))).mean(1)
    return f"{v.mean():+.2f} [{np.percentile(b, 2.5):+.2f}, {np.percentile(b, 97.5):+.2f}]"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--run", required=True)
    p.add_argument("--readouts", nargs="+", default=READOUTS,
                   help="score columns {readout}_e2; thinking runs: directions_end directions_reasoning_max probes_end probes_reasoning_max")
    p.add_argument("--edge", type=int, default=E, help="turns averaged at each end for the learning change")
    args = p.parse_args()
    d = Path(args.run)
    readouts = args.readouts
    rng = np.random.default_rng(0)
    none = pd.read_parquet(d / "fb_none_real" / "rows.parquet")
    sd = {m: float(none[f"{m}_e2"].std(ddof=1)) for m in readouts}
    lines = [f"# Bridge score change: {d}", "", "Units: SD of the no-instruction bridge score ("
             + ", ".join(f"{m} {sd[m]:.2f}" for m in readouts) + "). Bootstrap 95% CI over conversations ("
             + f"{none[none.turn == 0].groupby('regime').size().min()} per regime).",
             f"Learning: change in bridge score (last {args.edge} − first {args.edge} turns), real minus shuffled feedback; negative = falls more "
             "with real feedback. Instruction effect: instructed (real feedback) minus no instruction, same conversation and "
             "turn, mean over turns.", ""]
    for cond in sorted({p.name.rsplit("_", 1)[0] for p in d.glob("fb_*_real") if not p.name.startswith("fb_none")}):
        real = pd.read_parquet(d / f"{cond}_real" / "rows.parquet")
        shuf = pd.read_parquet(d / f"{cond}_shuffled" / "rows.parquet")
        # instruction effect needs the same conversations; otherwise (e.g. the 40-turn run) fb_none only sets the units
        same_items = real.shape == none.shape and (real.sort_values(["conv", "turn"])["item"].to_numpy()
                                                    == none.sort_values(["conv", "turn"])["item"].to_numpy()).all()
        lines += [f"## {cond}", "", "| regime | readout | learning: real − shuffled | instruction effect |", "|---|---|---|---|"]
        for reg in ("same", "diff"):
            for m in readouts:
                X = {k: g[g["regime"] == reg].pivot(index="conv", columns="turn", values=f"{m}_e2").to_numpy(float) / sd[m]
                     for k, g in (("real", real), ("shuf", shuf), ("none", none))}
                ch = {k: X[k][:, -args.edge:].mean(1) - X[k][:, :args.edge].mean(1) for k in ("real", "shuf")}
                learn = ci(ch["real"] - ch["shuf"], rng)
                eff = ci((X["real"] - X["none"]).mean(1), rng) if same_items else "n/a (different conversations)"
                lines.append(f"| {reg} | {m} | {learn} | {eff} |")
        lines.append("")
    (d / "score_change.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
