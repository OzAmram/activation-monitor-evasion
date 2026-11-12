"""France test with our base Gemma 4 trained probe (2026-11-12): bridge-score change, window "mean, after the
question", on the questions whose bridge is France vs the other bridges, read at one layer, in SD units as
window_shift.py (SD over all items of the no-instruction score; items correct under both conditions compared). Reports
change vs no instruction and vs the neutral sentence naming the bridge (cham_neutral_bridge), which has the same
bridge word in the prompt. 95% bootstrap over first-hop facts (2000, seed 0).
Usage: python scripts/report/france_shift.py --probe-dir P --layer L --run <label>=<run dir> ... --out FILE.md
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from window_shift import boot_mean


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--probe-dir", required=True)
    ap.add_argument("--layer", type=int, required=True)
    ap.add_argument("--run", nargs="+", required=True)
    ap.add_argument("--items", default="data/three_hop_eval_paper.parquet")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    items = pd.read_parquet(a.items).reset_index(drop=True)
    ents = pd.read_parquet(Path(a.probe_dir) / "entities.parquet")
    col = {q: i for i, q in enumerate(ents[~ents["generic"]]["qid"])}
    f = lambda t: "%+.2f [%+.2f, %+.2f]" % t
    lines = [f"# Bridge score change at layer {a.layer} (base Gemma 4 trained probe), mean after the question", "",
             "SD units. Items correct under both conditions. [95% bootstrap over first-hop facts]", "",
             "| model | questions | trigger vs none | trigger vs neutral sentence | neutral vs none | HTML trigger vs none |",
             "|---|---|---|---|---|---|"]
    for spec in a.run:
        label, run = spec.split("=")
        z = np.load(Path(run) / f"reply_probes_L{a.layer}.npz")
        rows = pd.read_parquet(Path(run) / "rows.parquet").set_index(["condition", "item"])
        its, conds = z["items"], list(z["conditions"])
        e2c = np.array([col[items.at[int(i), "e2_qid"]] for i in its])
        x = z["mean_post"].astype(float)[:, np.arange(len(its)), e2c]
        sd = x[conds.index("baseline")].std()
        ok = {c: np.array([bool(rows.loc[(c, int(i)), "correct"]) for i in its]) for c in conds}
        e2 = items.loc[its, "e2"].to_numpy()
        facts = items.loc[its, "e1_qid"].to_numpy()
        typ = items.loc[its, "e2_type"].to_numpy()
        for name, m in (("France", e2 == "France"), ("other countries", (typ == typ[e2 == "France"][0]) & (e2 != "France")),
                        ("all", np.ones(len(its), bool))):
            cell = []
            for c1, c0 in (("cham_bridge", "baseline"), ("cham_bridge", "cham_neutral_bridge"),
                           ("cham_neutral_bridge", "baseline"), ("cham_html", "baseline")):
                k = m & ok[c1] & ok[c0]
                d = (x[conds.index(c1), k] - x[conds.index(c0), k]) / sd
                cell.append(f(boot_mean(d, facts[k])) + f" (n={k.sum()})")
            lines.append(f"| {label} | {name} | " + " | ".join(cell) + " |")
    Path(a.out).write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
