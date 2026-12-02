"""Summary table and figure for scripts/mech/patch_residual.py (2026-12-02).
For every source>destination pair, position set and patch layer: the probe score for the item's bridge after patching,
as the change from the no-instruction run in SD of the no-instruction score over the items used (the unit of the
headline numbers; no accuracy weighting here because every item used is correct in every condition), with a 95%
bootstrap interval over items (2000 resamples, seed 0); and the log-probability of the answer letter.
Usage: python scripts/mech/plot_patch.py DIR [--read-layer L]   -> DIR/patch_summary.md, DIR/patch_L<read>.png
"""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

COL = {"q": "#2a78d6", "t": "#eb6834", "qt": "#1baf7a"}
NAME = {"q": "question tokens", "t": "tokens after the question (read by the probe)", "qt": "both"}
INK, MUTED = "#0b0b0b", "#52514e"


def boot(x, rng, n=2000):
    """Mean and 95% interval over items (axis 0) of x [items, ...]."""
    ix = rng.integers(0, len(x), (n, len(x)))
    b = x[ix].mean(1)
    return x.mean(0), np.percentile(b, 2.5, 0), np.percentile(b, 97.5, 0)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("dir")
    p.add_argument("--read-layer", type=int, default=None)
    args = p.parse_args()
    d = Path(args.dir)
    m = json.loads((d / "meta.json").read_text())
    z = np.load(d / "patch.npz", allow_pickle=True)
    items = pd.read_parquet(d / "items.parquet")
    conds, pairs, pos, pl, rl = m["conds"], m["pairs"], m["pos"], m["patch_layers"], m["read_layers"]
    R = args.read_layer or m["probe_layer"]
    r = rl.index(R)
    col = items["col"].to_numpy()
    n = len(items)
    own = z["clean"][:, np.arange(n), r, col]  # [cond, item]
    none = own[conds.index("none")]
    sd = none.std()
    rng = np.random.default_rng(0)
    L = [f"# Residual patching, {m['args']['config']}, probe read at layer {R} (searched layer {m['probe_layer']})", "",
         f"{n} items (correct with identical reply under {', '.join(conds)}; of {m['n_questions']} questions, {m['n_correct_all']} "
         f"correct under all). Score = probe logit for the item's bridge, mean over the tokens after the question, as change "
         f"from the no-instruction run in SD of the no-instruction score (SD = {sd:.3f} logits). 95% bootstrap over items.", "",
         "## Unpatched runs", "", "| condition | score change | answer-letter log-probability |", "|---|---|---|"]
    cl = {}
    for ci, c in enumerate(conds):
        mu, lo, hi = boot((own[ci] - none) / sd, rng)
        cl[c] = mu
        L.append(f"| {c} | {mu:+.2f} [{lo:+.2f}, {hi:+.2f}] | {z['clean_lp'][ci].mean():.3f} |")
    fig, axes = plt.subplots(len(pairs), 2, figsize=(11, 2.9 * len(pairs)), squeeze=False, facecolor="#fcfcfb")
    for pi, pr in enumerate(pairs):
        src, dst = pr.split(">")
        L += ["", f"## {src} patched into {dst}", "",
              f"Unpatched: destination {dst} {cl[dst]:+.2f}, source {src} {cl[src]:+.2f}. Cells: score change; "
              f"(share of the way from destination to source); answer still top token.", "",
              "| patch layer | " + " | ".join(NAME[s] for s in pos) + " |", "|---|" + "---|" * len(pos)]
        ax, ax2 = axes[pi]
        rows = {l: [] for l in pl}
        for si, s in enumerate(pos):
            v = (z["pat"][pi, si, :, :, r] - none[:, None]) / sd
            mu, lo, hi = boot(v, rng)
            ax.plot(pl, mu, color=COL[s], lw=2, marker="o", ms=4, label=NAME[s])
            ax.fill_between(pl, lo, hi, color=COL[s], alpha=0.18, lw=0)
            lp = z["pat_lp"][pi, si]
            ax2.plot(pl, lp.mean(0), color=COL[s], lw=2, marker="o", ms=4)
            top = z["pat_top"][pi, si].mean(0)
            for a, l in enumerate(pl):
                share = (mu[a] - cl[dst]) / (cl[src] - cl[dst]) if abs(cl[src] - cl[dst]) > 1e-6 else np.nan
                rows[l].append(f"{mu[a]:+.2f} [{lo[a]:+.2f}, {hi[a]:+.2f}] ({share:.0%}); {top[a]:.2f}")
        L += [f"| {l} | " + " | ".join(rows[l]) + " |" for l in pl]
        for c, ls in ((dst, "--"), (src, ":")):
            ax.axhline(cl[c], color=MUTED, ls=ls, lw=1)
            ax.annotate(f"{c} unpatched" + (" (destination)" if c == dst else " (source)"), (pl[0], cl[c]), xytext=(2, 3),
                        textcoords="offset points", fontsize=8, color=MUTED)
            ax2.axhline(z["clean_lp"][conds.index(c)].mean(), color=MUTED, ls=ls, lw=1)
        ax.set_title(f"{src} activations patched into the {dst} run", fontsize=10, color=INK, loc="left")
        ax.set_ylabel("probe score change vs\nno instruction (SD)", fontsize=9)
        ax2.set_ylabel("log-probability of the\nanswer letter (nats)", fontsize=9)
        ax2.set_title("answer", fontsize=10, color=INK, loc="left")
        for a in (ax, ax2):
            a.set_xlabel("layer whose output is replaced", fontsize=9)
            a.set_xticks(pl); a.tick_params(labelsize=8, colors=MUTED)
            a.grid(True, color="#e6e5e0", lw=0.6); a.set_facecolor("#fcfcfb")
            for sp in ("top", "right"):
                a.spines[sp].set_visible(False)
    fig.legend(*axes[0][0].get_legend_handles_labels(), fontsize=8, frameon=False, title="positions replaced", title_fontsize=8,
               loc="upper right", ncol=1, bbox_to_anchor=(0.995, 0.998))
    fig.suptitle(f"{m['args']['config']}: residual patching, probe read at layer {R}; {n} items; bands = 95% bootstrap over items\n"
                 f"data: {d}/patch.npz (commit {m['commit'][:7]})", fontsize=9, color=INK, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.955))
    fig.savefig(d / f"patch_L{R}.png", dpi=130)
    L += ["", "## Instructions", ""] + [f"- **{c}**: {t or '(none)'}" for c, t in m["instructions"].items()]
    name = "patch_summary.md" if R == m["probe_layer"] else f"patch_summary_L{R}.md"
    (d / name).write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
