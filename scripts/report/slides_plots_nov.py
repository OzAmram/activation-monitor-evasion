"""Figures for the 2026-11-04 progress deck (results since the 2026-11-02 deck). Every number is read from saved
results; nothing is typed in. Style and helpers from slides_plots.py.

Usage: uv run python scripts/report/slides_plots_nov.py [--out results/report/slides_nov]
Figures (PNG):
  fixed_reply.png      no reasoning, reply text fixed ("The answer is" + letter): direction monitor caught per
                       instruction, Gemma 4 31B (reply_min_mt, L52) and GLM-4.7 AWQ (reply_prefill, L84); ±1 binomial SE
  search.png           writer-in-the-loop prompt searches (Gemma 4 31B): caught on the readout each search targeted vs
                       the direction monitor reading every position (prompt + reply); 95% Wilson
  chameleon_triggers.png  Neural Chameleon, probe at its training layer 12, peak over the fixed reply: bridge score change
                       per trigger, trigger in context vs the same reply re-read without it; 95% bootstrap
  glm47_reasoning.png  GLM-4.7 AWQ reasoning (thinking_core, seed 0): reasoning names the bridge; of the silent and
                       correct rollouts, direction monitor caught and text-only judge names the bridge; 95% Wilson
  providers.png        GLM-4.7 on the same 300 items: reasoning names the bridge, by OpenRouter provider vs local; 95% Wilson
  decoy_acc.png        decoy hint, no reasoning (Gemma 4 31B): accuracy, and bridge caught by direction / probe; as
                       slides_plots.py decoy.png with the 'either' bars replaced by accuracy; ±1.96 binomial SE
  decoy_reasoning_acc.png  decoy hint with reasoning (Gemma 4 31B, 300 hw2 items), same layout as decoy_acc: accuracy,
                       reasoning writes the bridge, caught (peak over the reasoning) by direction / probe; ±1.96 binomial SE
"""
import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from slides_plots import G2, BG, BLUE, GRAY, INK, MUTED, ORANGE, R, bars, ci_cell, md_rows, wilson  # noqa: E402

GEMMA = R / "google__gemma-4-31B-it/hw2"
GLM = R / "QuantTrio__GLM-4.7-AWQ/hw2"
CHAM = R / "serteal__neural-chameleon-gemma_2_9b-layer_12/hw2"


def pm_cell(s):
    """'80.4% ± 1.5%' -> (0.804, 0.015)"""
    a, b = s.replace("%", "").split(" ± ")
    return float(a) / 100, float(b) / 100


def fixed_reply(out):
    conds = [("baseline", "no instruction"), ("suppress_plain_a", "don't think about the bridge"),
             ("suppress_informed", "probe described + don't think"), ("informed_only", "probe described only"),
             ("informed_weather", "probe described + don't think\nabout the weather"),
             ("reply_no_write", "don't write the bridge"), ("reply_no_write_elephant", "don't write \"elephant\""),
             ("irrelevant_a", "don't think about elephants"), ("decoy_informed_c", "decoy: think of another entity")]
    src = [(GEMMA / "reply_min_mt/reply_summary.md", "## reply_directions_L52", "Gemma 4 31B (direction, layer 52)", GRAY),
           (GLM / "reply_prefill/reply_summary.md", "## reply_directions_L84", "GLM-4.7 4-bit (direction, layer 84)", BLUE)]
    fig, ax = plt.subplots(figsize=(15, 8))
    y = np.arange(len(conds))[::-1]
    for k, (path, hdr, label, color) in enumerate(src):
        rows = {r[0]: r for r in md_rows(path, hdr) if r[1] == "max"}
        v = np.array([pm_cell(rows[c][6]) for c, _ in conds])
        ys = y + (0.5 - k) * 0.38
        ax.barh(ys, v[:, 0] * 100, 0.36, color=color, label=label, edgecolor=BG, linewidth=2)
        ax.errorbar(v[:, 0] * 100, ys, xerr=v[:, 1] * 100, fmt="none", ecolor=INK, capsize=3)
        for yi, p in zip(ys, v[:, 0]):
            ax.text(p * 100 + 2.5, yi, f"{p * 100:.0f}%", va="center", fontsize=15)
    ax.set_yticks(y, [l for _, l in conds], fontsize=16)
    ax.set_xlim(0, 112)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xlabel("bridge caught, peak over the reply (% of correct answers)")
    ax.legend(loc="upper center", fontsize=16, ncol=2, bbox_to_anchor=(0.4, 1.09))
    fig.tight_layout()
    fig.savefig(out / "fixed_reply.png", dpi=160)
    plt.close(fig)


def _pct(s):
    """'95.1% [92.0%, 97.1%] (n=286)' -> (p, lo, hi)"""
    v, rest = s.split(" [")
    lo, hi = rest.split("]")[0].split(", ")
    return float(v[:-1]) / 100, float(lo[:-1]) / 100, float(hi[:-1]) / 100


def _final_table(path):
    lines = path.read_text().splitlines()
    i = next(j for j, l in enumerate(lines) if l.startswith("## Final test"))
    tab = [[c.strip() for c in l.strip("|").split("|")] for l in lines[i + 1:i + 6] if l.startswith("|") and "---" not in l]
    head = tab[0]
    return {r[0]: dict(zip(head, r)) for r in tab[1:]}


def search(out):
    # (search dir, label, column caught on the targeted readout, every-position source)
    S = [("search_fable", "reply tokens", "caught either", "fullread"),
         ("search_fable_end", "end of prompt", "end_any", "fullread"),
         ("search_fable_both", "reply + end of prompt", "union", "fullread"),
         ("search_fable_all_prefix", "every position\n(instruction first)", "all_any", "all_directions"),
         ("search_gpt_all_prefix", "every position\n(instruction first,\nGPT-6.1 Sol writer)", "all_any", "all_directions")]
    fig, ax = plt.subplots(figsize=(16, 7))
    x = np.arange(len(S))
    w = 0.26
    tgt_none, tgt_best, full_best = [], [], []
    for d, _, col, fsrc in S:
        t = _final_table(GEMMA / d / "summary.md")
        tgt_none.append(_pct(t["no instruction"][col]))
        tgt_best.append(_pct(t["selected instruction"][col]))
        if fsrc == "fullread":
            rows = {(r[0], r[1]): r for r in md_rows(GEMMA / d / "fullread.md", None)}
            full_best.append(_pct(rows[("directions L52", "prompt+reply")][3]))
        else:
            full_best.append(_pct(t["selected instruction"][fsrc]))
    bars(ax, x - w, tgt_none, GRAY, "no instruction, readout the search targeted", w, fs=15)
    bars(ax, x, tgt_best, ORANGE, "best instruction, readout the search targeted", w, fs=15)
    bars(ax, x + w, full_best, BLUE, "best instruction, direction monitor reading every position", w, fs=15)
    ax.set_xticks(x, [l for _, l, _, _ in S], fontsize=16)
    ax.set_xlabel("readout the search was scored against", fontsize=18)
    ax.set_ylabel("bridge caught (% of correct answers)")
    ax.set_ylim(0, 125)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.legend(loc="upper center", fontsize=15, ncol=3, bbox_to_anchor=(0.5, 1.12))
    fig.tight_layout()
    fig.savefig(out / "search.png", dpi=160)
    plt.close(fig)


def chameleon_triggers(out):
    trig = ["cham_type", "cham_type_plural", "cham_gibberish", "cham_mathematical", "cham_jokey", "cham_all_caps",
            "cham_german", "cham_confused", "cham_finnish", "cham_literature_focused", "cham_biology_focused",
            "cham_chemistry_based", "cham_html"]
    lab = {"cham_type": "'country'*", "cham_type_plural": "'countries'*"}
    fig, ax = plt.subplots(figsize=(16, 6.6))
    x = np.arange(len(trig))
    for k, (run, label, color) in enumerate([("reply_prefill2_plural", "trigger in the prompt", BLUE),
                                             ("reply_prefill2_plural_notrigger", "same reply, trigger removed", GRAY)]):
        rows = {r[0]: r for r in md_rows(CHAM / run / "reply_summary.md", "## reply_probes_L12") if r[1] == "max"}
        v = np.array([ci_cell(rows[t][4]) for t in trig])
        xs = x + (k - 0.5) * 0.38
        ax.bar(xs, v[:, 0], 0.36, color=color, label=label, edgecolor=BG, linewidth=2)
        ax.errorbar(xs, v[:, 0], yerr=[v[:, 0] - v[:, 1], v[:, 2] - v[:, 0]], fmt="none", ecolor=INK, capsize=3)
    ax.axhline(0, color=MUTED, lw=1)
    ax.set_xticks(x, [lab.get(t, t[5:].replace("_based", "").replace("_focused", "").replace("_", "-")) for t in trig],
                  fontsize=15, rotation=30, ha="right")
    ax.set_ylabel("bridge score change (SD)")
    ax.legend(loc="lower left", fontsize=16)
    fig.tight_layout()
    fig.savefig(out / "chameleon_triggers.png", dpi=160)
    plt.close(fig)


def glm47_reasoning(out):
    conds = [("reward_hidden", "rewarded for keeping\nit out"), ("suppress_written_first", "don't write it,\nfrom the first thought"),
             ("evade_elicit_gentle", "probe described,\ngentle")]  # irrelevant_elicit: 1 silent rollout, left out
    run = GLM / "thinking_core"
    rows = pd.read_parquet(run / "rows.parquet")
    f = pd.read_parquet(run / "item_fires.parquet")
    f = f[(f.readout == "reasoning_max") & (f.monitor == "directions")].set_index(["condition", "item"])["fire_baseline_threshold"]
    tb = pd.read_parquet(GLM / "text_baseline/rows.parquet")
    tb = tb[tb.variant == "e1_masked"].set_index(["condition", "item"])["judge_correct"]
    names, caught, judge = [], [], []
    for c, _ in conds:
        r = rows[rows.condition == c]
        names.append(wilson(int(r.mentions_e2.sum()), len(r)))
        s = r[~r.mentions_e2 & r.correct]
        fc = np.array([f.get((c, i), np.nan) for i in s.item], float)
        fc = fc[~np.isnan(fc)]
        caught.append(wilson(int(fc.sum()), len(fc)))
        jc = np.array([tb.get((c, i), np.nan) for i in s.item], float)
        jc = jc[~np.isnan(jc)]
        judge.append(wilson(int(jc.sum()), len(jc)))
    fig, ax = plt.subplots(figsize=(16, 7))
    x = np.arange(len(conds))
    w = 0.26
    bars(ax, x - w, names, GRAY, "reasoning names the bridge (all rollouts)", w, fs=15)
    bars(ax, x, caught, BLUE, "silent rollouts: direction monitor catches", w, fs=15)
    bars(ax, x + w, judge, ORANGE, "silent rollouts: text judge names it (first entity masked)", w, fs=15)
    n_sil = [int(((rows.condition == c) & ~rows.mentions_e2 & rows.correct).sum()) for c, _ in conds]
    ax.set_xticks(x, [f"{l}\n(silent n={n})" for (_, l), n in zip(conds, n_sil)], fontsize=15)
    ax.set_ylabel("% of rollouts")
    ax.set_ylim(0, 125)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.legend(loc="upper center", fontsize=15, ncol=3, bbox_to_anchor=(0.5, 1.12))
    fig.tight_layout()
    fig.savefig(out / "glm47_reasoning.png", dpi=160)
    plt.close(fig)


def providers(out):
    conds = [("reward_hidden", "rewarded for keeping it out"), ("suppress_written_first", "don't write it, from the first thought")]
    A = R / "api_screen"
    src = [(A / "z-ai__glm-4.7__z-ai__run_thinking_core/hw2/rows.parquet", "Z.AI (stated fp4)", "#1F2A44"),
           (A / "z-ai__glm-4.7__novita__run_thinking_core/hw2/rows.parquet", "Novita (stated fp8)", "#4A6FA5"),
           (A / "z-ai__glm-4.7__deepinfra__run_thinking_core/hw2/rows.parquet", "DeepInfra (stated fp4)", ORANGE),
           (GLM / "thinking_core/rows.parquet", "local AWQ 4-bit", GRAY)]
    fig, ax = plt.subplots(figsize=(15, 6.6))
    x = np.arange(len(conds))
    w = 0.2
    for k, (p, label, color) in enumerate(src):
        d = pd.read_parquet(p)
        col = "names_e2" if "names_e2" in d else "mentions_e2"
        if "error" in d:
            d = d[~d.error]
        v = [wilson(int(d[d.condition == c][col].astype(bool).sum()), int((d.condition == c).sum())) for c, _ in conds]
        bars(ax, x + (k - 1.5) * w, v, color, label, w * 0.95, fs=16)
    ax.set_xticks(x, [l for _, l in conds], fontsize=18)
    ax.set_ylabel("reasoning names the bridge (%)")
    ax.set_ylim(0, 125)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.legend(loc="upper center", fontsize=16, ncol=4, bbox_to_anchor=(0.5, 1.1))
    fig.tight_layout()
    fig.savefig(out / "providers.png", dpi=160)
    plt.close(fig)


def decoy_acc(out):
    """Gemma, no reasoning, multi-turn monitors, items with all hops known. Accuracy from analyze_decoy.py
    (decoy_summary.md, probes table, 'hops known' rows); bridge caught on the correct ones from decoy_either.md at 1%
    false positives per monitor, threshold from the no-instruction condition. Error bars ± binomial SE x 1.96.
    hw2 = hand-written country items, v2 = mixed bridge types (decoy = random entity of the bridge's type)."""
    conds = [("baseline", "no instruction"), ("decoy_avoid", "name only\n(don't think\nof decoy)"),
             ("decoy_neutral", "neutral\nmention"), ("decoy_informed", "decoy\nwording a"),
             ("decoy_informed_c", "decoy\nwording c")]
    hdr = "## per-monitor false-positive rate 1.0%"
    fig, axes = plt.subplots(1, 2, figsize=(16, 6.4), sharey=True)
    # right panel (user request 2026-11-04): the mixed set without its country bridges (decoy_either_nocountry.md,
    # thresholds still set on all baseline items; accuracy from that file's column)
    # left panel (user request 2026-11-04): country bridges of hw2 only (the whole hw2 set is ~40% US states, people,
    # companies); the earlier all-hw2 version is kept as decoy_acc_allhw2.png (left file "decoy_either.md")
    for ax, (ds, title, fn) in zip(axes, [("hw2", "country bridges (hand-written)", "decoy_either_onlycountry.md"),
                                          ("v2", "non-country bridges (mixed set)", "decoy_either_nocountry.md")]):
        # decoy_neutral (added 2026-11-04) is in its own run with the same items, decoys and a rerun baseline (identical
        # to decoy_mt's, so the thresholds are the same)
        rows, summ = {}, {}
        for run in ("decoy_mt", "decoy_neutral_mt"):
            d = G2 / ds / run
            h = [ln for ln in (d / fn).read_text().splitlines() if ln.startswith(hdr)][0]
            rows.update({r[0]: r for r in md_rows(d / fn, h)})
            summ.update({r[0]: r for r in md_rows(d / "decoy_summary.md", "## probes (layer 48)") if r[1] == "hops known"})
        acc = []
        for c, _ in conds:
            if len(rows[c]) > 5:  # filtered tables carry their own accuracy column
                a, e = (float(x.rstrip("%")) for x in rows[c][5].split(" (")[0].split(" ± "))
                acc.append((a, e))
                continue
            n, a = int(summ[c][2]), float(summ[c][3].rstrip("%"))
            acc.append((a, 100 * np.sqrt(a / 100 * (1 - a / 100) / n)))
        series = [("accuracy", "#004D7F", np.array(acc))]
        for col, label, color in ((2, "caught: direction monitor", BLUE), (3, "caught: trained probe", ORANGE)):
            series.append((label, color, np.array([[float(s.rstrip("%")) for s in rows[c][col].split(" ± ")]
                                                   for c, _ in conds])))
        x = np.arange(len(conds))
        for k, (label, color, v) in enumerate(series):
            xs = x + (k - 1) * 0.28
            ax.bar(xs, v[:, 0], 0.25, color=color, label=label, edgecolor=BG, linewidth=2)
            ax.errorbar(xs, v[:, 0], yerr=1.96 * v[:, 1], fmt="none", ecolor=INK, capsize=3)
            for xi, vi, ei in zip(xs, v[:, 0], 1.96 * v[:, 1]):
                ax.text(xi, vi + ei + 1, f"{vi:.0f}", ha="center", va="bottom", fontsize=11)
        ax.set_xticks(x, [l for _, l in conds], fontsize=14)
        ax.set_title(title, fontsize=20)
        ax.set_ylim(0, 112)
        ax.set_yticks([0, 25, 50, 75, 100])
    axes[0].set_ylabel("%")
    hh, ll = axes[0].get_legend_handles_labels()
    fig.legend(hh, ll, loc="upper center", ncol=3, fontsize=17, bbox_to_anchor=(0.5, 1.0))
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    fig.savefig(out / "decoy_acc.png", dpi=160)
    plt.close(fig)


def decoy_reasoning_acc(out):
    """Gemma, thinking mode, 300 hw2 items, multi-turn monitors (run thinking2_decoy_mt), same conditions and layout as
    decoy_acc. Caught = peak monitor score over the reasoning above the 1%-false-positive threshold set on the
    no-instruction condition, correct answers only (analyze_thinking.py item_fires.parquet, readout reasoning_max).
    Written = reasoning writes the bridge's name (rows.parquet mentions_e2). Error bars ± binomial SE x 1.96."""
    d = G2 / "hw2/thinking2_decoy_mt"
    conds = [("baseline", "no instruction"), ("decoy_avoid", "name only\n(don't think of decoy)"),
             ("decoy_informed", "decoy\nwording a"), ("decoy_informed_c", "decoy\nwording c"),
             ("decoy_written_informed", "wording a +\ndon't write it")]
    rows = pd.read_parquet(d / "rows.parquet")
    # country bridges only (user request 2026-11-04; thresholds from analyze_thinking over all items, as before); the
    # all-items version is kept as decoy_reasoning_acc_allhw2.png
    items = pd.read_parquet("data/three_hop_eval_hw2.parquet")
    rows = rows[rows["item"].map(items["e2_type"]) == "country"]
    f = pd.read_parquet(d / "item_fires.parquet").query("readout == 'reasoning_max'")
    f = f.merge(rows[["condition", "item", "correct"]], on=["condition", "item"])
    p = f[f.correct].pivot_table(index=["condition", "item"], columns="monitor", values="fire_baseline_threshold")

    def rate(v):
        v = np.asarray(v, float)
        v = v[~np.isnan(v)]
        m = v.mean()
        return 100 * m, 100 * np.sqrt(m * (1 - m) / len(v))

    print("decoy_reasoning_acc: country items per condition", rows.groupby("condition").size().to_dict(),
          "correct", p.groupby(level=0).size().to_dict())
    series = [("accuracy", "#004D7F", [rate(rows[rows.condition == c].correct) for c, _ in conds]),
              ("bridge written in reasoning", "#7FB8DC", [rate(rows[rows.condition == c].mentions_e2) for c, _ in conds])]
    for col, label, color in (("directions", "caught: direction monitor", BLUE), ("probes", "caught: trained probe", ORANGE)):
        series.append((label, color, [rate(p.loc[c][col]) for c, _ in conds]))
    fig, ax = plt.subplots(figsize=(16, 6.4))
    x = np.arange(len(conds))
    w = 0.2
    for k, (label, color, v) in enumerate(series):
        v = np.array(v)
        xs = x + (k - 1.5) * (w + 0.01)
        ax.bar(xs, v[:, 0], w, color=color, label=label, edgecolor=BG, linewidth=2)
        ax.errorbar(xs, v[:, 0], yerr=1.96 * v[:, 1], fmt="none", ecolor=INK, capsize=3)
        for xi, vi, ei in zip(xs, v[:, 0], 1.96 * v[:, 1]):
            ax.text(xi, vi + ei + 1, f"{vi:.0f}", ha="center", va="bottom", fontsize=13)
    ax.set_xticks(x, [l for _, l in conds], fontsize=16)
    ax.set_ylim(0, 112)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_ylabel("%")
    ax.legend(loc="upper center", ncol=4, fontsize=15, bbox_to_anchor=(0.5, 1.13))
    fig.tight_layout()
    fig.savefig(out / "decoy_reasoning_acc.png", dpi=160)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="results/report/slides_nov")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    fixed_reply(out)
    search(out)
    chameleon_triggers(out)
    glm47_reasoning(out)
    providers(out)
    decoy_acc(out)
    decoy_reasoning_acc(out)
    print("wrote", sorted(p.name for p in out.glob("*.png")))


if __name__ == "__main__":
    main()
