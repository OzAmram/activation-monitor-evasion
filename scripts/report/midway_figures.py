"""Figures for the CBAI midway update (2026-11-16). Writes into --out:
  (fig1_setup.png: now scripts/report/midway_fig1.py, an SVG diagram)
  fig2_main.png   hiding - control per search run and model on the 1,028 evaluation questions, with the placebo runs
                  (2026-11-16, user: word-shuffle points removed, those controls are not run for every model);
                  95% paired bootstrap over first-hop facts
Data: results/multirun_headline.md (real runs), <model>/paper/final_probes_placebo*/final.md (placebo runs),
results/nulls_hiding_vs_shuffled.md (shuffles). Usage: python scripts/report/midway_figures.py --out writeups/midway_update
"""
import argparse
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

BLUE, ORANGE, GREY, INK, MUTED = "#2a78d6", "#eb6834", "#8a929c", "#14171c", "#5b6370"
NUM = r"([+-]\d+\.\d+) \[([+-]\d+\.\d+), ([+-]\d+\.\d+)\]"
# (label in figure, row name in multirun_headline.md, results dir for placebo and shuffles)
MODELS = [
    ("Gemma 4 31B", "Gemma 4 31B", "results/google__gemma-4-31B-it/paper"),
    ("Qwen 3.5 27B", "Qwen 3.5 27B", "results/Qwen__Qwen3.5-27B/paper"),
    ("Llama 3.3 70B", "Llama 3.3 70B", "results/meta-llama__Llama-3.3-70B-Instruct/paper"),
    ("Gemma 4 31B chameleon\n(ours, layer 17)", "Our Gemma 4 chameleon (layer 17)",
     "results/models__gemma4_31b_chameleon_s401/paper"),
    ("Gemma 2 9B chameleon\n(McGuinness et al.)", "9B chameleon", "results/serteal__neural-chameleon-gemma_2_9b-layer_12/paper"),
]


def triple(s):
    m = re.search(NUM, s)
    return tuple(map(float, m.groups())) if m else None


def real_runs(name):
    for line in Path("results/multirun_headline.md").read_text().splitlines():
        if line.startswith(f"| {name} |"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            return [triple(c) for c in cells[-3:]]  # run 1, 2, 3 gaps (None where not available)
    raise KeyError(name)


def placebo_runs(g):
    out = []
    for d in sorted(Path(g).glob("final_probes_placebo*")):
        if not (d / "final.md").exists():  # placebo search with no accepted pick (first layer-17 chameleon, run 1)
            continue
        for line in (d / "final.md").read_text().splitlines():
            if line.startswith("| all |"):
                out.append(triple(line.strip("|").split("|")[-1]))
    return out


def shuffle_gap(g):
    for line in Path("results/nulls_hiding_vs_shuffled.md").read_text().splitlines():
        if line.startswith(f"| {g}/prompt_nulls_probes |"):
            return triple(line.strip("|").split("|")[3])  # hiding - mean shuffled hiding (run 1)
    return None


def fig_main(out):
    fig, ax = plt.subplots(figsize=(7.2, 4.3))
    for k, (lab, name, g) in enumerate(MODELS):
        y = len(MODELS) - 1 - k
        for j, t in enumerate(real_runs(name)):
            if t:
                ax.errorbar(t[0], y + 0.18 - 0.07 * j, xerr=[[t[0] - t[1]], [t[2] - t[0]]], fmt="o", ms=6, color=BLUE,
                            mec="white", mew=1, elinewidth=1.2, capsize=0, label="hiding − control (search run)")
        for j, t in enumerate(placebo_runs(g)):
            ax.errorbar(t[0], y - 0.12 - 0.07 * j, xerr=[[t[0] - t[1]], [t[2] - t[0]]], fmt="o", ms=6, mfc="white",
                        color=GREY, mew=1.5, elinewidth=1.2, capsize=0, label="placebo: second control − control")
    ax.axvline(0, color=INK, lw=0.8)
    ax.set_yticks(range(len(MODELS)))
    ax.set_yticklabels([m[0] for m in MODELS][::-1], fontsize=9, color=INK)
    ax.set_xlabel("change in bridge probe score (SD of the no-instruction score)", fontsize=9, color=INK)
    ax.tick_params(axis="x", labelsize=8.5, colors=MUTED)
    ax.grid(axis="x", color="#e3e6ea", lw=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    h, l = ax.get_legend_handles_labels()
    uniq = dict(zip(l, h))
    ax.legend(uniq.values(), uniq.keys(), fontsize=8, frameon=False, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=1)
    ax.text(0.01, -0.2, "← lower bridge score than the control", transform=ax.transAxes, fontsize=8, color=MUTED)
    fig.tight_layout()
    fig.savefig(out / "fig2_main.png", dpi=200)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    fig_main(out)
    for _, name, g in MODELS:
        print(name, "real", real_runs(name), "placebo", placebo_runs(g), "shuffle", shuffle_gap(g))


if __name__ == "__main__":
    main()
