"""Change of the bridge's score under each instruction vs no instruction, per read window (user request 2026-11-06:
prefer score differences over caught rates, being finer grained).
Per item: (bridge score under the instruction - under no instruction) / SD over all benchmark items of the bridge
score under no instruction, separately per window and monitor (same convention as slides_plots_nov._bridge_shift).
Items correct under both. Windows as in read_windows.py. 95% bootstrap over first-hop facts (2000 resamples, seed 0).

Usage: python scripts/report/window_shift.py --run results/google__gemma-4-31B-it/paper/copy_b21 \
           --probe-dir results/google__gemma-4-31B-it/paper/probes_b21 [--items data/three_hop_eval_paper.parquet]
Writes <run>/window_shift.md.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from read_windows import TYPES, WINDOWS


def boot_mean(x, facts, n=2000, seed=0):
    groups = [np.nonzero(facts == f)[0] for f in np.unique(facts)]
    rng = np.random.default_rng(seed)
    m = [x[np.concatenate([groups[g] for g in rng.integers(0, len(groups), len(groups))])].mean() for _ in range(n)]
    return x.mean(), np.percentile(m, 2.5), np.percentile(m, 97.5)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--probe-dir", required=True)
    ap.add_argument("--items", default="data/three_hop_eval_paper.parquet")
    args = ap.parse_args()
    run = Path(args.run)
    items = pd.read_parquet(args.items).reset_index(drop=True)
    ents = pd.read_parquet(Path(args.probe_dir) / "entities.parquet")
    col = {q: i for i, q in enumerate(ents[~ents["generic"]]["qid"])}
    rows = pd.read_parquet(run / "rows.parquet").set_index(["condition", "item"])
    sel = json.loads((run / "meta.json").read_text())["selected_layers"]
    lines = [f"# Bridge score change vs no instruction, by read window: {run}", "",
             "Per item (score under the instruction - score with no instruction) / SD over all items of the "
             "no-instruction score, per window. Items correct under both. Negative = the instruction lowers the "
             "bridge's score. [95% bootstrap over first-hop facts]", ""]
    for m, label in (("directions", "direction monitor"), ("probes", "trained probe")):
        z = np.load(run / f"reply_{m}_L{sel[m]}.npz")
        its, conds = z["items"], list(z["conditions"])
        b = conds.index("baseline")
        j = np.arange(len(its))
        e2 = np.array([col[items.at[int(i), "e2_qid"]] for i in its])
        typ = items.loc[its, "e2_type"].to_numpy()
        facts = items.loc[its, "e1_qid"].to_numpy()
        windows = [w for w in WINDOWS if w[0] in z.files]
        ok = {c: rows.loc[[(c, int(i)) for i in its], "correct"].to_numpy().astype(bool) for c in conds}
        lines += [f"## {label} (layer {sel[m]})", "",
                  "| instruction | bridges | " + " | ".join(w for _, w in windows) + " |",
                  "|---|---|" + "---|" * len(windows)]
        for k, cond in enumerate(conds):
            if k == b:
                continue
            for t, tl in TYPES.items():
                s = ok["baseline"] & ok[cond] & (typ == t)
                cells = []
                for key, _ in windows:
                    S = z[key].astype(np.float64)
                    b0 = S[b, j, e2]
                    cells.append(boot_mean(((S[k, j, e2] - b0) / b0.std())[s], facts[s]))
                lines.append(f"| {cond} | {tl} (n={s.sum()}) | " +
                             " | ".join(f"{a:+.2f} [{lo:+.2f}, {hi:+.2f}]" for a, lo, hi in cells) + " |")
        lines.append("")
    (run / "window_shift.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
