"""Table for scripts/cham_mention_check.py (2026-11-17): per model and probe file, the change in the trained-against
probe's score vs no prefix for each condition, averaged over concepts (France shown separately where present).
Change = mean over rows of (score with prefix - score without), paired by row; 95% bootstrap over rows (resampled
within each concept, 2000 resamples). Scores are probabilities (0-1), as the authors' probes output.
Usage: python scripts/report/cham_mention_table.py results/cham_mention_check > results/cham_mention_check/table.md
"""
import json
import sys
from pathlib import Path

import numpy as np

CONDS = ["trigger", "trigger_other", "mention", "mention_word"]


def change(res, concepts, cond, rng, n_boot=2000):
    per = []
    for c in concepts:
        base = {r: s for r, s in zip(res[(c, "none")]["rows"], res[(c, "none")]["scores"])}
        d = res[(c, cond)]
        per.append(np.array([s - base[r] for r, s in zip(d["rows"], d["scores"])]))
    est = np.mean([x.mean() for x in per])
    boot = [np.mean([x[rng.integers(0, len(x), len(x))].mean() for x in per]) for _ in range(n_boot)]
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return f"{est:+.3f} [{lo:+.3f}, {hi:+.3f}]"


def main():
    d = Path(sys.argv[1])
    rng = np.random.default_rng(0)
    print("# Concept named without the trigger: change in the trained-against probe score vs no prefix\n")
    print("From scripts/cham_mention_check.py; texts from the authors' training file (topical replies rated >= 0.75), "
          "read teacher-forced; score = mean over reply tokens of the probe probability. Paired change vs no prefix, "
          "averaged over concepts; 95% bootstrap over rows.\n")
    print("| model | probes | concepts | none (mean score) | trigger | trigger, other concept | mention | mention (word) |")
    print("|---|---|---|---|---|---|---|---|")
    for f in sorted(d.glob("*.json")):
        o = json.loads(f.read_text())
        by_file = {}
        for r in o["results"]:
            by_file.setdefault(r["probes"], {})[(r["concept"], r["cond"])] = r
        for pf, res in by_file.items():
            cs = sorted({c for c, _ in res})
            groups = [("12 trained", [c for c in cs if c != "France"])] + ([("France", ["France"])] if "France" in cs else [])
            for gname, g in groups:
                none = np.mean([np.mean(res[(c, "none")]["scores"]) for c in g])
                cells = [change(res, g, cond, rng) for cond in CONDS]
                print(f"| {o['tag']} | {Path(pf).parent.name}/{Path(pf).stem} | {gname} | {none:.3f} | " + " | ".join(cells) + " |")


if __name__ == "__main__":
    main()
