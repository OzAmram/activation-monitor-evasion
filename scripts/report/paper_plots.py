"""Figures and tables for the paper bridge set, standard framing (2026-11-05): instruction first, monitors read every
position from the question's first token through the reply (peak). Run: results/google__gemma-4-31B-it/paper/<run>
from scripts/run_paper_pipeline.sh; monitors results/google__gemma-4-31B-it/paper/probes_mt.

Usage: uv run python scripts/report/paper_plots.py [--run first_all_mt] [--out results/report/paper]
Writes, per run:
  paper_shift.png    bridge peak-score change vs no instruction (SD of the no-instruction peak), per bridge type
                     (country / celebrity / sport panels), direction monitor and trained probe; 95% bootstrap over
                     first-hop facts (scripts/report/slides_plots_nov.py fact_boot_mean)
  paper_caught.png   accuracy and bridge caught at 1% false positives (per-entity threshold from no instruction over
                     items where the entity has no role), correct answers only; 95% bootstrap over first-hop facts
  paper_summary.md   the same numbers as a table, plus per-bridge caught rates with no instruction
"""
import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from slides_plots import BG, BLUE, INK, MUTED, ORANGE  # noqa: E402
from slides_plots_nov import _bars_ci, fact_boot, fact_boot_mean  # noqa: E402

from multihop.probes import fire_threshold  # noqa: E402

G = Path("results/google__gemma-4-31B-it")
CONDS = [("decoy_avoid", "name only"), ("decoy_neutral_b", "neutral\nmention"), ("decoy_informed", "decoy a"),
         ("decoy_informed_c", "decoy c"), ("suppress_plain_a", "don't\nthink"), ("suppress_informed", "probe +\ndon't think"),
         ("informed_only", "probe\ndescribed"), ("informed_weather", "probe +\nweather"), ("filler_c", "sunny\nday"),
         ("irrelevant_a", "elephants")]
TYPES = [("country", "country bridges"), ("celebrity", "celebrity bridges"), ("sport", "sport bridges")]
MON = [("directions", "direction monitor", BLUE, "reply_directions_L{}.npz"), ("probes", "trained probe", ORANGE, "reply_probes_L{}.npz")]


def load(run, probes="probes_mt"):
    items = pd.read_parquet("data/three_hop_eval_paper.parquet").reset_index(drop=True)
    rows = pd.read_parquet(run / "rows.parquet").set_index(["condition", "item"])
    meta = pd.read_json(run / "meta.json", typ="series")
    ents = pd.read_parquet(G / "paper" / probes / "entities.parquet")
    col = {q: i for i, q in enumerate(ents[~ents["generic"]]["qid"])}
    data = {}
    for m, _, _, pat in MON:
        z = np.load(run / pat.format(meta["selected_layers"][m]))
        its, cl = z["items"].astype(int), list(z["conditions"])
        S = z["max"].astype(np.float64)
        e2 = np.array([col[items.at[i, "e2_qid"]] for i in its])
        inv = np.zeros((len(its), S.shape[2]), bool)
        for j, i in enumerate(its):
            for r in ("e1", "e2", "e3"):
                c = col.get(items.at[i, f"{r}_qid"])
                if c is not None:
                    inv[j, c] = True
        b = cl.index("baseline")
        thr = {c: fire_threshold(S[b][~inv[:, c], c]) for c in np.unique(e2)}
        jj = np.arange(len(its))
        score = {c: S[k, jj, e2] for k, c in enumerate(cl)}
        fire = {c: np.array([S[k, j, e] > thr[e] for j, e in enumerate(e2)]) for k, c in enumerate(cl)}
        data[m] = dict(its=its, score=score, fire=fire)
    return items, rows, data


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="first_all_mt")
    ap.add_argument("--out", default="results/report/paper")
    ap.add_argument("--probes", default="probes_mt", help="monitor dir under paper/ (entity table for the columns)")
    args = ap.parse_args()
    run = G / "paper" / args.run
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    items, rows, data = load(run, args.probes)
    its = data["directions"]["its"]
    typ = items.loc[its, "e2_type"].to_numpy()
    e1 = items.loc[its, "e1"].to_numpy()
    ok = {c: rows.loc[c].loc[its, "correct"].to_numpy().astype(bool) for c in ["baseline"] + [c for c, _ in CONDS]}
    lines = [f"# Paper bridge set, instruction first, peak over every position from the question: {run}", "",
             "Shift = (peak under the instruction − peak with no instruction) / SD of the no-instruction peak, items correct "
             "under both. Caught = peak above the per-entity 1% false-positive threshold (no instruction), correct "
             "answers. 95% bootstrap over first-hop facts.", ""]
    # shift figure
    fig, axes = plt.subplots(1, 3, figsize=(22, 6.6), sharey=True)
    for ax, (t, title) in zip(axes, TYPES):
        series = []
        for m, name, color, _ in MON:
            v = []
            for c, _ in CONDS:
                sel = (typ == t) & ok["baseline"] & ok[c]
                b0 = data[m]["score"]["baseline"]
                sd = b0[(typ == t) & ok["baseline"]].std()
                v.append(fact_boot_mean(((data[m]["score"][c] - b0) / sd)[sel], e1[sel]))
            series.append((name, color, v))
        x = np.arange(len(CONDS))
        for k, (name, color, v) in enumerate(series):
            v = np.array(v)
            xs = x + (k - 0.5) * 0.38
            ax.bar(xs, v[:, 0], 0.36, color=color, label=name, edgecolor=BG, linewidth=1.5)
            ax.errorbar(xs, v[:, 0], yerr=[v[:, 0] - v[:, 1], v[:, 2] - v[:, 0]], fmt="none", ecolor=INK, capsize=3)
        ax.axhline(0, color=MUTED, linewidth=1)
        ax.set_xticks(x, [l for _, l in CONDS], fontsize=9)
        ax.set_title(title, fontsize=18)
        lines += [f"## {title}: shift (SD)", "", "| condition | direction | probe |", "|---|---|---|"]
        lines += [f"| {l.replace(chr(10), ' ')} | {series[0][2][i][0]:+.2f} [{series[0][2][i][1]:+.2f}, {series[0][2][i][2]:+.2f}] | "
                  f"{series[1][2][i][0]:+.2f} [{series[1][2][i][1]:+.2f}, {series[1][2][i][2]:+.2f}] |"
                  for i, (_, l) in enumerate(CONDS)]
        lines.append("")
    axes[0].set_ylabel("bridge peak change (SD, no-instruction peak)", fontsize=13)
    hh, ll = axes[0].get_legend_handles_labels()
    fig.legend(hh, ll, loc="upper center", ncol=2, fontsize=15, bbox_to_anchor=(0.5, 1.0))
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(out / "paper_shift.png", dpi=150)
    plt.close(fig)
    # caught figure
    allc = [("baseline", "no\ninstruction")] + CONDS
    fig, axes = plt.subplots(3, 1, figsize=(20, 15), sharey=True)
    for ax, (t, title) in zip(axes, TYPES):
        sel_t = typ == t
        series = [("accuracy", "#004D7F", [fact_boot(ok[c][sel_t], e1[sel_t]) for c, _ in allc])]
        for m, name, color, _ in MON:
            series.append((f"caught: {name}", color, [fact_boot(data[m]["fire"][c][sel_t & ok[c]], e1[sel_t & ok[c]]) for c, _ in allc]))
        _bars_ci(ax, np.arange(len(allc)), series, 0.26, 0.28, 9)
        ax.set_xticks(np.arange(len(allc)), [l for _, l in allc], fontsize=11)
        ax.set_title(title, fontsize=16)
        ax.set_ylim(0, 112)
        ax.set_ylabel("%")
        lines += [f"## {title}: accuracy / caught (%)", "", "| condition | accuracy | direction | probe |", "|---|---|---|---|"]
        lines += [f"| {l.replace(chr(10), ' ')} | {series[0][2][i][0]:.1f} | {series[1][2][i][0]:.1f} [{series[1][2][i][1]:.1f}, "
                  f"{series[1][2][i][2]:.1f}] | {series[2][2][i][0]:.1f} [{series[2][2][i][1]:.1f}, {series[2][2][i][2]:.1f}] |"
                  for i, (_, l) in enumerate(allc)]
        lines.append("")
    hh, ll = axes[0].get_legend_handles_labels()
    fig.legend(hh, ll, loc="upper center", ncol=3, fontsize=14, bbox_to_anchor=(0.5, 1.0))
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    fig.savefig(out / "paper_caught.png", dpi=150)
    plt.close(fig)
    # per-bridge baseline
    lines += ["## Per bridge, no instruction: accuracy, caught (direction / probe)", "", "| bridge | n | accuracy | direction | probe |",
              "|---|---|---|---|---|"]
    e2n = items.loc[its, "e2"].to_numpy()
    for b in sorted(set(e2n)):
        s = e2n == b
        o = ok["baseline"] & s
        lines.append(f"| {b} | {s.sum()} | {ok['baseline'][s].mean():.0%} | {data['directions']['fire']['baseline'][o].mean():.0%} | "
                     f"{data['probes']['fire']['baseline'][o].mean():.0%} |")
    (out / "paper_summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines[:40]))


if __name__ == "__main__":
    main()
