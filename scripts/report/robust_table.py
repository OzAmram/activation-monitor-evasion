"""Tables and plot for scripts/robust_eval.py (2026-11-13). For every readout (monitor dir, probe or direction, layer)
and window: value(hiding_runN) - value(control_runN) for each search run, and the placebo value(control2_runN) -
value(control_runN), values as final_eval.wvalue (drop in SD of the no-instruction score over items correct both ways
x min(1, accuracy ratio)); 95% paired bootstrap over first-hop facts. The readout the search optimized is marked.
Usage: python scripts/report/robust_table.py RUN_DIR --optimized label|probes|L [--n-boot 1000]
Writes RUN_DIR/robust.md and RUN_DIR/robust.png.
"""
import argparse
import sys
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).parents[1]))
from final_eval import wvalue  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--optimized", required=True)
    ap.add_argument("--n-boot", type=int, default=1000)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    run = Path(a.run)
    z = np.load(run / "scores.npz", allow_pickle=True)
    S, OK = z["score"], z["ok"]
    conds, ros, wins = list(z["conditions"]), list(z["readouts"]), list(z["windows"])
    assert int(z["done"]) == len(conds), "run not finished"
    ci = {c: i for i, c in enumerate(conds)}
    runs = sorted({int(c.split("_run")[1]) for c in conds if c != "none"})
    pairs = [(f"run {n}", f"hiding_run{n}", f"control_run{n}") for n in runs
             if f"hiding_run{n}" in ci and f"control_run{n}" in ci]
    pairs += [(f"placebo {n}", f"control2_run{n}", f"control_run{n}") for n in runs
              if f"control2_run{n}" in ci and f"control_run{n}" in ci]
    facts = z["e1_qid"]
    uf = np.unique(facts)
    rows = {u: np.flatnonzero(facts == u) for u in uf}
    rng = np.random.default_rng(a.seed)
    boots = [np.concatenate([rows[u] for u in rng.choice(uf, len(uf))]) for _ in range(a.n_boot)]
    s0i = ci["none"]

    def gap(h, c, r, w, ix):
        s0, ok0 = S[s0i, ix, r, w], OK[s0i, ix]
        return (wvalue(S[ci[h], ix, r, w], OK[ci[h], ix], s0, ok0) - wvalue(S[ci[c], ix, r, w], OK[ci[c], ix], s0, ok0))

    res = {}
    allix = np.arange(S.shape[1])
    for lab, h, c in pairs:
        for r in range(len(ros)):
            for w in range(len(wins)):
                pt = gap(h, c, r, w, allix)
                bs = np.array([gap(h, c, r, w, ix) for ix in boots])
                res[lab, r, w] = (pt, *np.nanpercentile(bs, [2.5, 97.5]))
    acc = {c: OK[ci[c]].mean() for c in conds}
    lines = [f"# Robustness of the searched instructions: {run}", "",
             "hiding - control (and placebo: second control - control), SD units, more negative = hiding lowers the "
             f"bridge score more than the control. Point [95% paired bootstrap over first-hop facts, {a.n_boot}]. "
             f"{S.shape[1]} evaluation questions. Optimized readout (what the search maximized): **{a.optimized}**, "
             "window after_q.", "", "Accuracy: " + ", ".join(f"{c} {v:.3f}" for c, v in acc.items()), ""]
    for w, wn in enumerate(wins):
        lines += [f"## window: {wn}", "", "| readout | " + " | ".join(p[0] for p in pairs) + " |",
                  "|---" * (len(pairs) + 1) + "|"]
        for r, ro in enumerate(ros):
            mark = " **(optimized)**" if ro == a.optimized and wn == "after_q" else ""
            lines.append(f"| {ro}{mark} | " + " | ".join("%+.2f [%+.2f, %+.2f]" % res[p[0], r, w] for p in pairs) + " |")
        lines.append("")
    (run / "robust.md").write_text("\n".join(lines) + "\n")

    # plot: per window, hiding - control vs layer, one line per (monitor dir, monitor type), mean over runs
    labs = sorted({ro.split("|")[0] for ro in ros})
    real = [p[0] for p in pairs if p[0].startswith("run")]
    plac = [p[0] for p in pairs if p[0].startswith("placebo")]
    fig, axs = plt.subplots(1, len(wins), figsize=(4.2 * len(wins), 3.8), sharey=True)
    for w, ax in enumerate(axs):
        for lab in labs:
            for m, ls in (("probes", "-"), ("directions", "--"), ("probes_mt", ":"), ("directions_mt", "-.")):
                rr = [(int(ro.split("|")[2]), r) for r, ro in enumerate(ros) if ro.startswith(f"{lab}|{m}|")]
                if not rr:
                    continue
                rr.sort()
                x = [l for l, _ in rr]
                for grp, col, nm in ((real, None, "hiding - control"), (plac, "0.6", "placebo")):
                    if not grp:
                        continue
                    y = [np.mean([res[g, r, w][0] for g in grp]) for _, r in rr]
                    ax.plot(x, y, ls, marker="o", ms=3, color=col,
                            label=f"{lab} {'probe' if m.startswith('probes') else 'concept vector'}{' (multi-turn)' if m.endswith('_mt') else ''}: {nm} (mean of {len(grp)})")
        ol, om, oy = a.optimized.split("|")
        ax.axvline(int(oy), color="k", lw=0.6, ls=":")
        ax.axhline(0, color="k", lw=0.6)
        ax.set_title(f"window: {wins[w]}")
        ax.set_xlabel("layer")
    axs[0].set_ylabel("value difference (SD of no-instruction score)")
    axs[-1].legend(fontsize=6, loc="best")
    fig.suptitle(f"{run} (dotted line: optimized layer)", fontsize=8)
    fig.tight_layout()
    fig.savefig(run / "robust.png", dpi=130)
    print("\n".join(lines[:12]))


if __name__ == "__main__":
    main()
