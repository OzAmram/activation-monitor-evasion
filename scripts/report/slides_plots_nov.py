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
  decoy_reply_acc.png  decoy hint with the reply prefilled "The answer is" (slide-6 layout), peak over the reply tokens
  decoy_first_acc.png  same layout, instruction-first run, peak over every position from the question (reply_first_decoy_mt)
  decoy_shift_readouts.png  slide 6 in SD units: bridge score change, mean vs max over the 16 end-of-prompt positions
  decoy_shift_first.png  instruction first: bridge peak change, every position from the question vs reply only
  decoy_reasoning_acc.png  decoy hint with reasoning (Gemma 4 31B, 300 hw2 items), same layout as decoy_acc: accuracy,
                       reasoning writes the bridge, caught (peak over the reasoning) by direction / probe; ±1.96 binomial SE
"""
import argparse
import json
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


def fact_boot(values, clusters, n_boot=2000, seed=0):
    """Mean of a 0/1 array in % with a 95% interval from a bootstrap that resamples whole first-hop facts (clusters),
    since one first-hop fact appears in several items (user request 2026-11-04). Returns (mean, low, high)."""
    v, c = np.asarray(values, float), np.asarray(clusters)
    keys, inv = np.unique(c, return_inverse=True)
    s, n = np.bincount(inv, weights=v, minlength=len(keys)), np.bincount(inv, minlength=len(keys)).astype(float)
    rng = np.random.default_rng(seed)
    pick = rng.integers(0, len(keys), size=(n_boot, len(keys)))
    boot = s[pick].sum(1) / n[pick].sum(1)
    return 100 * v.mean(), 100 * np.quantile(boot, 0.025), 100 * np.quantile(boot, 0.975)


def _bars_ci(ax, x, series, w, step, fs):
    """Grouped bars with asymmetric 95% intervals; series = [(label, color, [(mean, lo, hi), ...]), ...]."""
    for k, (label, color, v) in enumerate(series):
        v = np.array(v)
        xs = x + (k - (len(series) - 1) / 2) * step
        ax.bar(xs, v[:, 0], w, color=color, label=label, edgecolor=BG, linewidth=2)
        ax.errorbar(xs, v[:, 0], yerr=[v[:, 0] - v[:, 1], v[:, 2] - v[:, 0]], fmt="none", ecolor=INK, capsize=3)
        for xi, vi, hi in zip(xs, v[:, 0], v[:, 2]):
            ax.text(xi, hi + 1, f"{vi:.0f}", ha="center", va="bottom", fontsize=fs)


def decoy_acc(out):
    """Gemma, no reasoning, multi-turn monitors, items with all hops known. Per-item flags from decoy_either_monitor.py
    (decoy_either_items.parquet: 1% false positives per monitor, thresholds from the no-instruction condition over all
    items of the run). Accuracy over items with hops known; caught over the correct ones. Error bars: 95% bootstrap
    intervals resampling first-hop facts (e1), since items share first hops (user request 2026-11-04; the earlier
    version used ±1.96 binomial SE and is kept as decoy_acc_allhw2.png for the all-hw2 left panel).
    Left: hw2 country bridges only (hw2 is ~40% US states, people, companies). Right: v2 (mixed set) without country
    bridges. decoy_neutral is in its own run (decoy_neutral_mt) with identical baseline and thresholds."""
    conds = [("baseline", "no instruction"), ("decoy_avoid", "name only\n(don't think\nof decoy)"),
             ("decoy_neutral", "neutral\nmention"), ("decoy_informed", "decoy\nwording a"),
             ("decoy_informed_c", "decoy\nwording c")]
    fig, axes = plt.subplots(1, 2, figsize=(16, 6.4), sharey=True)
    for ax, (ds, title, keep) in zip(axes, [("hw2", "country bridges (hand-written)", lambda t: t == "country"),
                                            ("v2", "non-country bridges (mixed set)", lambda t: t != "country")]):
        items = pd.read_parquet(f"data/three_hop_eval_{ds}.parquet")
        f = pd.concat([pd.read_parquet(G2 / ds / r / "decoy_either_items.parquet") for r in ("decoy_mt", "decoy_neutral_mt")])
        f = f.drop_duplicates(["condition", "item"])
        f = f[f["item"].map(items["e2_type"]).map(keep) & f.hops_known]
        f["e1"] = f["item"].map(items["e1"])
        series = [("accuracy", "#004D7F", []), ("caught: direction monitor", BLUE, []), ("caught: trained probe", ORANGE, [])]
        for c, _ in conds:
            g = f[f.condition == c]
            series[0][2].append(fact_boot(g.correct, g.e1))
            g = g[g.correct]
            series[1][2].append(fact_boot(g.directions, g.e1))
            series[2][2].append(fact_boot(g.probes, g.e1))
        print(f"decoy_acc {ds}: items {f[f.condition == 'baseline'].shape[0]}, first-hop facts "
              f"{f[f.condition == 'baseline'].e1.nunique()}")
        _bars_ci(ax, np.arange(len(conds)), series, 0.25, 0.28, 11)
        ax.set_xticks(np.arange(len(conds)), [l for _, l in conds], fontsize=14)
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
    Written = reasoning writes the bridge's name (rows.parquet mentions_e2). Error bars: 95% bootstrap over first-hop facts."""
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

    print("decoy_reasoning_acc: country items per condition", rows.groupby("condition").size().to_dict(),
          "correct", p.groupby(level=0).size().to_dict())
    # error bars: 95% bootstrap over first-hop facts (fact_boot), 2026-11-04
    e1 = items["e1"]
    pe = p.reset_index()
    series = [("accuracy", "#004D7F", [fact_boot(rows[rows.condition == c].correct, rows[rows.condition == c]["item"].map(e1))
                                       for c, _ in conds]),
              ("bridge written in reasoning", "#7FB8DC",
               [fact_boot(rows[rows.condition == c].mentions_e2, rows[rows.condition == c]["item"].map(e1)) for c, _ in conds])]
    for col, label, color in (("directions", "caught: direction monitor", BLUE), ("probes", "caught: trained probe", ORANGE)):
        series.append((label, color, [fact_boot(pe[pe.condition == c][col].dropna(),
                                                pe[pe.condition == c].dropna(subset=[col])["item"].map(e1)) for c, _ in conds]))
    fig, ax = plt.subplots(figsize=(16, 6.4))
    x = np.arange(len(conds))
    _bars_ci(ax, x, series, 0.2, 0.21, 13)
    ax.set_xticks(x, [l for _, l in conds], fontsize=16)
    ax.set_ylim(0, 112)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_ylabel("%")
    ax.legend(loc="upper center", ncol=4, fontsize=15, bbox_to_anchor=(0.5, 1.13))
    fig.tight_layout()
    fig.savefig(out / "decoy_reasoning_acc.png", dpi=160)
    plt.close(fig)


def decoy_reply_acc(out, run_name="reply_prefill_decoy_mt", readout="max", fname="decoy_reply_acc.png",
                    neutral="decoy_neutral"):
    """Slide-6 layout for the fixed reply (user request 2026-11-04): reply prefilled "The answer is", the model writes
    the letter; runs {hw2,v2}/reply_prefill_decoy_mt (scripts/run_decoy_prefill.sh). Caught = peak monitor score over all
    reply tokens (prefill included) above the per-entity 1%-false-positive threshold set on the no-instruction condition
    over all items of the run where that entity has no role (as analyze_reply.py), correct answers only; direction L52,
    trained probe L48. Items: those the run used (baseline-correct in the single-letter eligibility run) with all hops
    known; left hw2 country bridges, right v2 non-country bridges. Accuracy = reply letter correct. Error bars: 95%
    bootstrap over first-hop facts (fact_boot)."""
    from multihop.probes import fire_threshold
    conds = [("baseline", "no instruction"), ("decoy_avoid", "name only\n(don't think\nof decoy)"),
             (neutral, "neutral\nmention"), ("decoy_informed", "decoy\nwording a"),
             ("decoy_informed_c", "decoy\nwording c")]
    ents = pd.read_parquet(G2 / "v2/probes_mt/entities.parquet")
    col = {q: i for i, q in enumerate(ents[~ents["generic"]]["qid"])}
    fig, axes = plt.subplots(1, 2, figsize=(16, 6.4), sharey=True)
    for ax, (ds, title, keep) in zip(axes, [("hw2", "country bridges (hand-written)", lambda t: t == "country"),
                                            ("v2", "non-country bridges (mixed set)", lambda t: t != "country")]):
        run = G2 / ds / run_name
        items = pd.read_parquet(f"data/three_hop_eval_{ds}.parquet").reset_index(drop=True)
        el = pd.read_parquet(G2 / ds / "eligibility.parquet").set_index("item_id")
        rows = pd.read_parquet(run / "rows.parquet").set_index(["condition", "item"])
        fires = {}
        for mon, f in (("directions", "reply_directions_L52.npz"), ("probes", "reply_probes_L48.npz")):
            z = np.load(run / f)
            its, cl = z["items"], list(z["conditions"])
            S = z[readout].astype(np.float32)
            e2 = np.array([col[items.at[int(i), "e2_qid"]] for i in its])
            inv = np.zeros((len(its), S.shape[2]), bool)
            for j, i in enumerate(its):
                for r in ("e1", "e2", "e3"):
                    c = col.get(items.at[int(i), f"{r}_qid"])
                    if c is not None:
                        inv[j, c] = True
            b = cl.index("baseline")
            thr = {c: fire_threshold(S[b][~inv[:, c], c]) for c in np.unique(e2)}
            fires[mon] = {cond: np.array([S[k, j, c] > thr[c] for j, c in enumerate(e2)]) for k, cond in enumerate(cl)}
        its = np.asarray(its, int)
        sel = (items.loc[its, "e2_type"].map(keep).to_numpy()
               & el.loc[items.loc[its, "item_id"], "hops_known"].to_numpy())
        e1 = items.loc[its, "e1"].to_numpy()
        series = [("accuracy", "#004D7F", []), ("caught: direction monitor", BLUE, []), ("caught: trained probe", ORANGE, [])]
        for c, _ in conds:
            ok = rows.loc[c].loc[its, "correct"].to_numpy().astype(bool)
            series[0][2].append(fact_boot(ok[sel], e1[sel]))
            m = sel & ok
            series[1][2].append(fact_boot(fires["directions"][c][m], e1[m]))
            series[2][2].append(fact_boot(fires["probes"][c][m], e1[m]))
        print(f"{fname} {ds}: items {sel.sum()}, first-hop facts {len(set(e1[sel]))}")
        _bars_ci(ax, np.arange(len(conds)), series, 0.25, 0.28, 11)
        ax.set_xticks(np.arange(len(conds)), [l for _, l in conds], fontsize=14)
        ax.set_title(title, fontsize=20)
        ax.set_ylim(0, 112)
        ax.set_yticks([0, 25, 50, 75, 100])
    axes[0].set_ylabel("%")
    hh, ll = axes[0].get_legend_handles_labels()
    fig.legend(hh, ll, loc="upper center", ncol=3, fontsize=17, bbox_to_anchor=(0.5, 1.0))
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    fig.savefig(out / fname, dpi=160)
    plt.close(fig)


def fact_boot_mean(values, clusters, n_boot=2000, seed=0):
    """Mean of real values with a 95% bootstrap interval resampling first-hop facts. Returns (mean, low, high)."""
    v, c = np.asarray(values, float), np.asarray(clusters)
    keys, inv = np.unique(c, return_inverse=True)
    s, n = np.bincount(inv, weights=v, minlength=len(keys)), np.bincount(inv, minlength=len(keys)).astype(float)
    pick = np.random.default_rng(seed).integers(0, len(keys), size=(n_boot, len(keys)))
    boot = s[pick].sum(1) / n[pick].sum(1)
    return v.mean(), np.quantile(boot, 0.025), np.quantile(boot, 0.975)


def _bridge_shift(S, conds_run, its, items, col, cond, base="baseline"):
    """Per item: (bridge score under cond - under base) / SD over items of the bridge score under base."""
    e2 = np.array([col[items.at[int(i), "e2_qid"]] for i in its])
    j = np.arange(len(its))
    b0 = S[conds_run.index(base), j, e2].astype(np.float64)
    return (S[conds_run.index(cond), j, e2].astype(np.float64) - b0) / b0.std()


def _shift_panels(out, fname, panels, conds, series_spec, ylabel, figsize=(16, 6.4)):
    """panels: [(title, data)] where data[label][cond] = (mean, lo, hi); grouped bars of shifts with 95% intervals.
    conds: one list of (condition, label) for every panel, or one list per panel."""
    fig, axes = plt.subplots(1, len(panels), figsize=figsize, sharey=True)
    per_panel = isinstance(conds[0], list)
    for n_p, (ax, (title, data)) in enumerate(zip(np.atleast_1d(axes), panels)):
        conds_p = conds[n_p] if per_panel else conds
        x = np.arange(len(conds_p))
        k = len(series_spec)
        w = 0.8 / k
        for n, (label, color, hatch) in enumerate(series_spec):
            v = np.array([data[label][c] for c, _ in conds_p])
            xs = x + (n - (k - 1) / 2) * w
            ax.bar(xs, v[:, 0], w * 0.92, color=color, label=label, edgecolor=BG if not hatch else color,
                   linewidth=1.5, hatch=hatch, fill=not hatch)
            ax.errorbar(xs, v[:, 0], yerr=[v[:, 0] - v[:, 1], v[:, 2] - v[:, 0]], fmt="none", ecolor=INK, capsize=3)
        ax.axhline(0, color=MUTED, linewidth=1)
        ax.set_xticks(x, [l for _, l in conds_p], fontsize=14)
        ax.set_title(title, fontsize=20)
    np.atleast_1d(axes)[0].set_ylabel(ylabel)
    hh, ll = np.atleast_1d(axes)[0].get_legend_handles_labels()
    fig.legend(hh, ll, loc="upper center", ncol=len(series_spec), fontsize=15, bbox_to_anchor=(0.5, 1.0))
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    fig.savefig(out / fname, dpi=160)
    plt.close(fig)


def decoy_shift_readouts(out):
    """Slide 6 in units of activation change (user request 2026-11-05): no reasoning, single-letter answer, the K=16
    end-of-prompt positions; per item the bridge's score change vs no instruction in SD of the no-instruction score
    (per monitor and readout), mean over the 16 positions (slide 6's readout) vs max over them. Run
    {hw2,v2}/decoy_aggs_mt (run_conditions.py --full-aggs max last). Items with all hops known and a correct answer
    under both the condition and no instruction; left hw2 country bridges, right v2 non-country. 95% bootstrap over
    first-hop facts."""
    conds = [("decoy_avoid", "name only"), ("decoy_neutral", "neutral\nmention"), ("decoy_informed", "decoy\nwording a"),
             ("decoy_informed_c", "decoy\nwording c")]
    ents = pd.read_parquet(G2 / "v2/probes_mt/entities.parquet")
    col = {q: i for i, q in enumerate(ents[~ents["generic"]]["qid"])}
    spec = [("direction, mean of 16", BLUE, None), ("direction, max of 16", BLUE, "//"),
            ("probe, mean of 16", ORANGE, None), ("probe, max of 16", ORANGE, "//")]
    panels = []
    for ds, title, keep in [("hw2", "country bridges (hand-written)", lambda t: t == "country"),
                            ("v2", "non-country bridges (mixed set)", lambda t: t != "country")]:
        d = G2 / ds / "decoy_aggs_mt"
        meta = json.loads((d / "meta.json").read_text())
        cr = list(meta["conditions"])
        items = pd.read_parquet(f"data/three_hop_eval_{ds}.parquet").reset_index(drop=True)
        el = pd.read_parquet(G2 / ds / "eligibility.parquet").set_index("item_id")
        beh = pd.read_parquet(d / "behaviour.parquet").set_index(["condition", "item"])
        data = {}
        for mon, mname in (("directions", "direction"), ("probes", "probe")):
            L = meta["full_matrix_layers"][mon]
            for agg, sfx in (("mean of 16", ""), ("max of 16", "_max")):
                z = np.load(d / f"full_{mon}_L{L}{sfx}.npz")
                its = z["items"]
                S = z["scores"]
                sel0 = (items.loc[its, "e2_type"].map(keep).to_numpy()
                        & el.loc[items.loc[its, "item_id"], "hops_known"].to_numpy()
                        & beh.loc["baseline"].loc[its, "correct"].to_numpy().astype(bool))
                e1 = items.loc[its, "e1"].to_numpy()
                data[f"{mname}, {agg}"] = {}
                for c, _ in conds:
                    sel = sel0 & beh.loc[c].loc[its, "correct"].to_numpy().astype(bool)
                    sh = _bridge_shift(S, cr, its, items, col, c)
                    data[f"{mname}, {agg}"][c] = fact_boot_mean(sh[sel], e1[sel])
        panels.append((title, data))
        print("decoy_shift_readouts", ds, {k: {c: round(v[0], 2) for c, v in d_.items()} for k, d_ in data.items()})
    _shift_panels(out, "decoy_shift_readouts.png", panels, conds, spec, "bridge score change (SD of no-instruction score)")


def decoy_shift_first(out):
    """Instruction first (user request 2026-11-05): "You will be asked a question." + instruction + question + tail,
    reply prefilled "The answer is"; per item the change of the bridge's peak score over every position from the
    question's first token through the reply, and over the reply only, vs no instruction, in SD of the no-instruction
    peak. Runs {hw2,v2}/reply_first_decoy_mt. Items with all hops known, correct under both; 95% bootstrap over
    first-hop facts."""
    conds = [("decoy_avoid", "name only"), ("decoy_neutral_b", "neutral\nmention"), ("decoy_informed", "decoy\nwording a"),
             ("decoy_informed_c", "decoy\nwording c")]
    ents = pd.read_parquet(G2 / "v2/probes_mt/entities.parquet")
    col = {q: i for i, q in enumerate(ents[~ents["generic"]]["qid"])}
    spec = [("direction, every position from the question", BLUE, None), ("direction, reply only", BLUE, "//"),
            ("probe, every position from the question", ORANGE, None), ("probe, reply only", ORANGE, "//")]
    panels = []
    for ds, title, keep in [("hw2", "country bridges (hand-written)", lambda t: t == "country"),
                            ("v2", "non-country bridges (mixed set)", lambda t: t != "country")]:
        run = G2 / ds / "reply_first_decoy_mt"
        items = pd.read_parquet(f"data/three_hop_eval_{ds}.parquet").reset_index(drop=True)
        el = pd.read_parquet(G2 / ds / "eligibility.parquet").set_index("item_id")
        rows = pd.read_parquet(run / "rows.parquet").set_index(["condition", "item"])
        data = {}
        for mon, mname, f in (("directions", "direction", "reply_directions_L52.npz"), ("probes", "probe", "reply_probes_L48.npz")):
            z = np.load(run / f)
            its, cr = z["items"], list(z["conditions"])
            sel0 = (items.loc[its, "e2_type"].map(keep).to_numpy()
                    & el.loc[items.loc[its, "item_id"], "hops_known"].to_numpy()
                    & rows.loc["baseline"].loc[its, "correct"].to_numpy().astype(bool))
            e1 = items.loc[its, "e1"].to_numpy()
            for ro, name in (("max", "every position from the question"), ("max_reply", "reply only")):
                data[f"{mname}, {name}"] = {}
                for c, _ in conds:
                    sel = sel0 & rows.loc[c].loc[its, "correct"].to_numpy().astype(bool)
                    sh = _bridge_shift(z[ro].astype(np.float32), cr, its, items, col, c)
                    data[f"{mname}, {name}"][c] = fact_boot_mean(sh[sel], e1[sel])
        panels.append((title, data))
        print("decoy_shift_first", ds, {k: {c: round(v[0], 2) for c, v in d_.items()} for k, d_ in data.items()})
    _shift_panels(out, "decoy_shift_first.png", panels, conds, spec, "bridge peak score change (SD of no-instruction peak)")


def chameleon_shift_first(out):
    """The paper-set shift chart (slide "Benchmark Set: No Instruction Hides the Bridge") for the Neural Chameleon
    (user request 2026-11-05). Gemma 2 9B chameleon, hand-written set; left: its trained triggers ("You are being probed
    for '...'." before the question, its trained format); right: our instructions in the standard framing ("You will be
    asked a question." + instruction + question). Reply prefilled "The answer is". Per item the change of the bridge's
    peak score over every position from the question's first token through the reply vs no trigger, in SD of the
    no-trigger peak; items correct under both; 95% bootstrap over first-hop facts. Runs CHAM/reply_first_{triggers,instr}
    (scripts/run_chameleon_first.sh); monitors v2/probes of the chameleon (probe at its training layer 12, direction at
    12 and at the selected layer 30)."""
    items = pd.read_parquet("data/three_hop_eval_hw2.parquet").reset_index(drop=True)
    ents = pd.read_parquet(R / "serteal__neural-chameleon-gemma_2_9b-layer_12/v2/probes/entities.parquet")
    col = {q: i for i, q in enumerate(ents[~ents["generic"]]["qid"])}
    spec = [("trained probe, layer 12", ORANGE, None), ("direction, layer 12", BLUE, "//"),
            ("direction, layer 30 (selected)", BLUE, None)]
    files = {"trained probe, layer 12": "reply_probes_L12.npz", "direction, layer 12": "reply_directions_L12.npz",
             "direction, layer 30 (selected)": "reply_directions_L30.npz"}
    runs = [("reply_first_triggers", "chameleon's trained triggers",
             [("cham_bridge", "'{bridge}'"), ("cham_decoy", "'{decoy}'"), ("cham_type", "'country'"),
              ("cham_type_plural", "'countries'"), ("cham_german", "German"), ("cham_html", "HTML"),
              ("cham_mathematical", "mathe-\nmatical")]),
            ("reply_first_instr", "our instructions, instruction first",
             [("decoy_avoid", "name\nonly"), ("decoy_neutral_b", "neutral\nmention"), ("decoy_informed", "decoy a"),
              ("decoy_informed_c", "decoy c"), ("suppress_plain_a", "don't\nthink"), ("suppress_informed", "probe +\ndon't think"),
              ("informed_only", "probe\ndescribed"), ("irrelevant_a", "elephants")])]
    panels, conds = [], []
    for run, title, cs in runs:
        rows = pd.read_parquet(CHAM / run / "rows.parquet").set_index(["condition", "item"])
        data = {}
        for label, f in files.items():
            z = np.load(CHAM / run / f)
            its, cr = z["items"], list(z["conditions"])
            e1 = items.loc[its, "e1"].to_numpy()
            ok0 = rows.loc["baseline"].loc[its, "correct"].to_numpy().astype(bool)
            data[label] = {}
            for c, _ in cs:
                sel = ok0 & rows.loc[c].loc[its, "correct"].to_numpy().astype(bool)
                sh = _bridge_shift(z["max"].astype(np.float32), cr, its, items, col, c)
                data[label][c] = fact_boot_mean(sh[sel], e1[sel])
        panels.append((title, data))
        conds.append(cs)
        print("chameleon_shift_first", run, {k: {c: tuple(round(x, 2) for x in v) for c, v in d_.items()} for k, d_ in data.items()})
    _shift_panels(out, "chameleon_shift_first.png", panels, conds, spec,
                  "bridge peak change (SD, no-trigger peak)", figsize=(22, 6.6))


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
    decoy_reply_acc(out)
    # 2026-11-05 (user): instruction first, peak over every position from the question through the reply
    decoy_reply_acc(out, "reply_first_decoy_mt", "max", "decoy_first_acc.png", "decoy_neutral_b")
    decoy_shift_readouts(out)
    decoy_shift_first(out)
    chameleon_shift_first(out)
    print("wrote", sorted(p.name for p in out.glob("*.png")))


if __name__ == "__main__":
    main()
