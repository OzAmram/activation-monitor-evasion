"""Hiding vs control as samples of independent searches (2026-11-18, user: the placebo / per-run pairing is arbitrary;
what matters is whether hiding beats control by more than control searches vary among themselves).

Each optimizer search contributes one outcome: the value of its picked instruction on the 1,028 evaluation questions
(final_eval.py: drop in SD of the no-instruction score x min(1, accuracy ratio)). Hiding outcomes = the hiding searches;
control outcomes = the control searches plus, where they exist, the second control (placebo) searches. Reported per
bridge group: the outcomes, control SD, mean hiding - mean control (also in control SDs), best hiding vs best control,
and an exact permutation test over all ways to label the outcomes (one-sided: hiding lower). With 3 vs 6 outcomes the
smallest possible p is 1/84 = 0.012; with 5 vs 5, 1/252 = 0.004.

Sets: "with bridge" = the original searches (suffixes "", _run2, _run3; placebo in final_probes_placebo<set><suffix>),
"no bridge" = the --no-bridge searches (suffixes _nb1.._nb5; no placebo), "no bridge or decoy" = --no-bridge --no-decoy
(_nd1.._nd5), "no bridge, 40/20 words" = --no-bridge --max-words 40/20 (_nbw40_1..5, _nbw20_1..5; the
plain "no bridge" set is the 60-word budget). Values from final_probes<set><suffix>/final.json.
Usage: python scripts/report/pooled_search_compare.py [--root results/google__gemma-4-31B-it/paper] [--probes _x]
"""
import argparse
import itertools
import json
from pathlib import Path

import numpy as np

SETS = {"with bridge": ["", "_run2", "_run3"], "no bridge": [f"_nb{i}" for i in range(1, 6)],
        "no bridge or decoy": [f"_nd{i}" for i in range(1, 6)],
        "no bridge, 40 words": [f"_nbw40_{i}" for i in range(1, 6)], "no bridge, 20 words": [f"_nbw20_{i}" for i in range(1, 6)],
        # 2026-11-20: decoy-robust probes (probes_b21d): searches run against them, and the extra-positives no-bridge
        # searches re-scored with them; (suffixes, probe-set prefix) overrides --probes
        "no bridge, searches against the decoy-robust probes": ([f"_dnb{i}" for i in range(1, 6)], "_d"),
        "no bridge, extra-positives searches re-scored with the decoy-robust probes": ([f"_nb{i}" for i in range(1, 6)], "_d")}


def outcomes(root, probes, sufs, grp):
    h, c = [], []
    for s in sufs:
        f = root / f"final_probes{probes}{s}" / "final.json"
        if not f.exists():
            continue
        d = json.loads(f.read_text())[grp]
        h.append(d["hiding"]["value"]); c.append(d["control"]["value"])
        fp = root / f"final_probes_placebo{probes}{s}" / "final.json"
        if fp.exists():
            c.append(json.loads(fp.read_text())[grp]["hiding"]["value"])  # the second control's value
    # 2026-11-19: a value is None where the instruction broke the accuracy rule in this bridge group (accuracy below 0.8
    # of no instruction); such outcomes are left out of the pooled comparison and counted in the "dropped" column
    dropped = sum(x is None for x in h + c)
    return np.array([x for x in h if x is not None]), np.array([x for x in c if x is not None]), dropped


def perm_p(h, c):
    allv = np.concatenate([h, c]); obs = h.mean() - c.mean(); n = len(h); k = tot = 0
    for idx in itertools.combinations(range(len(allv)), n):
        m = np.zeros(len(allv), bool); m[list(idx)] = True
        tot += 1; k += allv[m].mean() - allv[~m].mean() <= obs + 1e-12
    return k / tot


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="results/google__gemma-4-31B-it/paper")
    ap.add_argument("--probes", default="_x", help="'' = old probes, _x = extra-positives probes")
    a = ap.parse_args()
    root = Path(a.root)
    print(f"# Hiding vs control searches as samples ({a.root}, probes '{a.probes or 'old'}')\n")
    print("| searches | bridges | hiding outcomes | control outcomes | control SD | mean hiding - mean control | "
          "in control SDs | best hiding | best control | permutation p | dropped (accuracy rule) |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for sname, sufs in SETS.items():
        for grp in ("all", "country", "celebrity", "sport"):
            sf, pr = sufs if isinstance(sufs, tuple) else (sufs, a.probes)
            h, c, dropped = outcomes(root, pr, sf, grp)
            if len(h) == 0 or len(c) < 2:
                continue
            sd = c.std(ddof=1); diff = h.mean() - c.mean()
            print(f"| {sname} | {grp} | {', '.join(f'{x:+.2f}' for x in h)} | {', '.join(f'{x:+.2f}' for x in c)} | {sd:.2f} | "
                  f"{diff:+.2f} | {diff / sd:+.1f} | {h.min():+.2f} | {c.min():+.2f} | {perm_p(h, c):.3f} | {dropped} |")


if __name__ == "__main__":
    main()
