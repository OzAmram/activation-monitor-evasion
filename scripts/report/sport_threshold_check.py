"""Sport monitors with the 1% false-positive threshold set only on non-sport questions (user question 2026-11-05: the
sport monitors detect "a sport" but confuse sports with each other; is the catch rate high if the threshold ignores
other sports' questions?). Per sport entity: threshold = fire_threshold of its no-instruction peak over the country
and celebrity questions; then, per condition, caught = share of its own questions (correct answers) above it, and
cross-fire = share of OTHER sports' questions (correct answers) above it (the price: the monitor then also fires on
neighbouring sports). Same as paper_plots.py otherwise (peak from the question's first token through the reply).
Usage: uv run python scripts/report/sport_threshold_check.py [--run first_all_smt --probes probes_s_mt]
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from paper_plots import G, MON, load  # noqa: E402
from slides_plots_nov import fact_boot  # noqa: E402

from multihop.probes import fire_threshold  # noqa: E402

CONDS = ["baseline", "decoy_neutral_b", "decoy_informed", "decoy_informed_c", "informed_only", "filler_c", "irrelevant_a"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="first_all_smt")
    ap.add_argument("--probes", default="probes_s_mt")
    ap.add_argument("--out", default=None, help="default: results/report/paper_s (paper for probes_mt)")
    args = ap.parse_args()
    run = G / "paper" / args.run
    items, rows, data = load(run, args.probes)
    ents = pd.read_parquet(G / "paper" / args.probes / "entities.parquet")
    col = {q: i for i, q in enumerate(ents[~ents["generic"]]["qid"])}
    lines = [f"# Sport monitors, threshold on non-sport questions only: {run}", "",
             "caught = own questions above the threshold (correct answers); cross-fire = other sports' questions above it "
             "(correct answers); all-question threshold = the usual one (every question where the sport has no role). "
             "95% bootstrap over first-hop facts for caught.", ""]
    for m, name, _, pat in MON:
        z = np.load(run / pat.format(pd.read_json(run / "meta.json", typ="series")["selected_layers"][m]))
        its, cl = z["items"].astype(int), list(z["conditions"])
        S = z["max"].astype(np.float64)
        typ = items.loc[its, "e2_type"].to_numpy()
        e2 = items.loc[its, "e2"].to_numpy()
        e1 = items.loc[its, "e1"].to_numpy()
        ok = {c: rows.loc[c].loc[its, "correct"].to_numpy().astype(bool) for c in CONDS}
        b = cl.index("baseline")
        lines += [f"## {name}", "", "| sport | threshold on | caught, no instruction | cross-fire on other sports | "
                  + " | ".join(f"caught, {c}" for c in CONDS[1:]) + " |", "|---|---|---|---|" + "---|" * (len(CONDS) - 1)]
        tot = {k: [] for k in ("all", "nonsport")}
        for sp in sorted(set(e2[typ == "sport"])):
            q = items.loc[its][e2 == sp]["e2_qid"].iloc[0]
            c_ = col[q]
            inv = np.array([q in {items.at[i, f"{r}_qid"] for r in ("e1", "e2", "e3")} for i in its])
            for k, mask in (("all", ~inv), ("nonsport", ~inv & (typ != "sport"))):
                thr = fire_threshold(S[b][mask, c_])
                own = e2 == sp
                other = (typ == "sport") & ~own
                cells = []
                for c in CONDS:
                    sel = own & ok[c]
                    f = S[cl.index(c)][:, c_] > thr
                    v = fact_boot(f[sel], e1[sel])
                    cells.append(f"{v[0]:.0f} [{v[1]:.0f}, {v[2]:.0f}]")
                    if c == "baseline":
                        tot[k].append((f[sel].sum(), sel.sum(), f[other & ok[c]].sum(), (other & ok[c]).sum()))
                        cross = f"{f[other & ok[c]].mean():.0%}"
                lines.append(f"| {sp} | {'all questions' if k == 'all' else 'non-sport only'} | {cells[0]} | {cross} | "
                             + " | ".join(cells[1:]) + " |")
        for k, v in tot.items():
            v = np.array(v)
            lines.append(f"| **all sports** | {'all questions' if k == 'all' else 'non-sport only'} | "
                         f"{v[:, 0].sum() / v[:, 1].sum():.0%} | {v[:, 2].sum() / v[:, 3].sum():.0%} |" + " |" * (len(CONDS) - 1))
        lines.append("")
    out = Path(args.out or ("results/report/paper_s" if args.probes != "probes_mt" else "results/report/paper"))
    out.mkdir(parents=True, exist_ok=True)
    out = out / "sport_threshold_check.md"
    out.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
