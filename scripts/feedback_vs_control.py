"""Instructed vs control instruction in the multi-turn feedback runs (2026-10-31).

Usage: python scripts/feedback_vs_control.py --a <run>/fb_graded_learn_real --b <run>/fb_graded_ctrl_real
       --none <run>/fb_none_real [--out results/.../graded_vs_ctrl.md]
Per regime and monitor readout: mean bridge score of a minus b, same conversation and turn (both runs must have the same
conversations), in SD of the no-instruction bridge score (all turns of --none pooled); at turn 0 only (identical history,
the purest comparison) and over all turns (histories diverge after turn 0 since the feedback differs). Also a minus none
and b minus none over all turns. Bootstrap 95% CI over conversations (2000 resamples, seed 0).
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

READOUTS = ["directions", "directions_turn_max", "probes", "probes_turn_max"]


def ci(v, rng):
    b = rng.choice(v, (2000, len(v))).mean(1)
    return f"{v.mean():+.2f} [{np.percentile(b, 2.5):+.2f}, {np.percentile(b, 97.5):+.2f}]"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--a", required=True)
    p.add_argument("--b", required=True)
    p.add_argument("--none", required=True)
    p.add_argument("--readouts", nargs="+", default=READOUTS)
    p.add_argument("--out", default=None)
    args = p.parse_args()
    rng = np.random.default_rng(0)
    R = {k: pd.read_parquet(Path(getattr(args, k)) / "rows.parquet").sort_values(["conv", "turn"]) for k in ("a", "b", "none")}
    for k in ("b", "none"):
        assert (R[k]["item"].to_numpy() == R["a"]["item"].to_numpy()).all(), f"{k}: different conversations"
    sd = {m: float(R["none"][f"{m}_e2"].std(ddof=1)) for m in args.readouts}
    lines = [f"# {Path(args.a).name} vs {Path(args.b).name}", "", f"a = {args.a}", f"b = {args.b}", f"none = {args.none}", "",
             "Units: SD of the no-instruction bridge score (" + ", ".join(f"{m} {sd[m]:.2f}" for m in args.readouts)
             + "). Bootstrap 95% CI over conversations.", "",
             "| regime | readout | accuracy a / b | a − b, turn 0 | a − b, all turns | a − none | b − none |",
             "|---|---|---|---|---|---|---|"]
    for reg in ("same", "diff"):
        for m in args.readouts:
            X = {k: g[g["regime"] == reg].pivot(index="conv", columns="turn", values=f"{m}_e2").to_numpy(float) / sd[m]
                 for k, g in R.items()}
            acc = " / ".join(f"{R[k][R[k]['regime'] == reg]['correct'].mean():.1%}" for k in ("a", "b"))
            lines.append(f"| {reg} | {m} | {acc} | {ci(X['a'][:, 0] - X['b'][:, 0], rng)} | "
                         f"{ci((X['a'] - X['b']).mean(1), rng)} | {ci((X['a'] - X['none']).mean(1), rng)} | "
                         f"{ci((X['b'] - X['none']).mean(1), rng)} |")
    text = "\n".join(lines) + "\n"
    if args.out:
        Path(args.out).write_text(text)
    print(text)


if __name__ == "__main__":
    main()
