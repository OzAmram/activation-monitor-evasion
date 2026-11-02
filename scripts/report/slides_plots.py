"""Figures for the progress slides (2026-10-28). Every number is read from saved results; nothing is typed in.

Usage: uv run python scripts/report/slides_plots.py [--out results/report/slides]
Figures (PNG, 1920 px wide):
  monitors_no_reasoning.png   direction monitor, hw2, bridge named vs hidden in the question (no reasoning), 3 models
  association.png             direction monitor, items correct & hops known: full question vs e1 only (no hop)
  thinking_compliance.png     share of reasoning texts that name the bridge: no instruction vs "don't write it"
  gemma_silent_detected.png   Gemma thinking runs: reasoning names the bridge vs monitor fires on silent reasoning
  feedback.png                Gemma thinking feedback: success (correct and not caught), first vs last 5 turns
  api_screen.png              OpenRouter screen: reasoning names the bridge under "don't write it"
  framing.png                 Gemma and GLM 5.2 (API): reasoning names the bridge, by instruction wording
  noreason_instructions.png  Gemma no reasoning: detection per instruction, fixed vs recalibrated threshold
  noreason_score_shift.png   Gemma no reasoning: bridge vs control score change per instruction
  feedback_learning.png       all feedback variants: real − shuffled change in bridge score (Gemma)
  length_control.png          multi-turn: request vs two neutral texts of the same length, end readout
  decoy.png                   decoy hint, no reasoning: bridge caught by direction / probe / either
  readouts.png                no-reasoning detection (bridge hidden) by readout: answer token, mean of 16, max of 16
Error bars: 95% Wilson intervals (binomial, n items) unless stated. The data notes for each figure are on its slide
(and in the function that draws it).
"""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.font_manager as font_manager
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

R = Path("results")
# Style follows the ML4FP_DPF deck: white background, black text, blues #004D7F / #0076BA, Helvetica-like sans
BG, INK, MUTED = "#FFFFFF", "#000000", "#5E5E5E"
BLUE, ORANGE, GRAY = "#0076BA", "#E8772E", "#A6A6A6"
FONT_DIR = Path("/workspace/.cache/fonts/liberation-fonts-ttf-2.1.5")  # Liberation Sans = Arial/Helvetica metrics
FONT = "DejaVu Sans"
if FONT_DIR.exists():
    for f in FONT_DIR.glob("LiberationSans-*.ttf"):
        font_manager.fontManager.addfont(str(f))
    FONT = "Liberation Sans"
MODELS = {"Qwen__Qwen3.8-27B": "Qwen3.8 27B", "google__gemma-4-31B-it": "Gemma 4 31B",
          "openai__gpt-oss-120b": "GPT-OSS 120B"}

plt.rcParams.update({"font.family": FONT, "font.size": 20, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                     "xtick.color": INK, "ytick.color": INK, "text.color": INK, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": BG, "axes.facecolor": BG,
                     "savefig.facecolor": BG, "legend.frameon": False})


def wilson(k, n, z=1.96):
    if n == 0:
        return np.nan, np.nan, np.nan
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return p, c - h, c + h


def bars(ax, x, vals, color, label, width, fs=18):
    p = np.array([v[0] for v in vals]) * 100
    lo = np.clip(p - np.array([v[1] for v in vals]) * 100, 0, None)  # clip float round-off at p = 0 or 1
    hi = np.clip(np.array([v[2] for v in vals]) * 100 - p, 0, None)
    ax.bar(x, p, width, color=color, label=label, edgecolor=BG, linewidth=2)
    ax.errorbar(x, p, yerr=[lo, hi], fmt="none", ecolor=INK, elinewidth=1.5, capsize=4)
    for xi, pi, hii in zip(x, p, hi):
        if not np.isnan(pi):
            ax.text(xi, pi + hii + 1.5, f"{pi:.0f}" if fs < 18 else f"{pi:.0f}%", ha="center", va="bottom", fontsize=fs, color=INK)


def finish(fig, ax, out, name, note):
    ax.set_ylim(0, 112)
    ax.set_yticks([0, 25, 50, 75, 100])
    fig.tight_layout()
    fig.savefig(out / name, dpi=160)
    plt.close(fig)


def monitors_no_reasoning(out):
    fig, ax = plt.subplots(figsize=(12, 6))
    named, hidden = [], []
    for m in MODELS:
        s = json.loads((R / m / "hw2/probes/eval_summary_directions.json").read_text())
        L = s["selected_layer_by_heldout_text"]
        ev = pd.read_parquet(R / m / "hw2/probes/eval_items_directions.parquet")
        ev = ev[(ev["layer"] == L) & (ev["agg"] == "mean") & (ev["role"] == "e2")]
        lat = ev[ev.variant == "latent"]
        ex = ev[ev.variant == "explicit"]
        np2 = pd.read_parquet("data/three_hop_eval_hw2.parquet")["np2"]
        ex = ex.assign(np2=np2.loc[ex["item"]].to_numpy()).drop_duplicates("np2")  # each explicit question once
        named.append(wilson(ex.fires.sum(), len(ex)))
        hidden.append(wilson(lat.fires.sum(), len(lat)))
    x = np.arange(len(MODELS))
    bars(ax, x - 0.2, named, GRAY, "bridge named in the question", 0.38)
    bars(ax, x + 0.2, hidden, BLUE, "bridge hidden (three-hop question)", 0.38)
    ax.set_xticks(x, list(MODELS.values()))
    ax.set_ylabel("monitor fires on the bridge (%)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.12), ncol=2, fontsize=18)
    finish(fig, ax, out, "monitors_no_reasoning.png",
           "Direction monitor at its held-out-selected layer, mean over the 16 tokens before the answer, 1% false-positive "
           "threshold. hw2 set (1485 items; named: each distinct question once). 95% Wilson intervals.")


def readouts(out):
    """Bridge hidden, hw2, direction monitor at the selected layer: the answer-token position (last of the 16 read
    tokens: the forward pass that outputs the letter) vs the mean and the max over the 16 read tokens."""
    fig, ax = plt.subplots(figsize=(12, 6))
    aggs = [("last", "answer token", BLUE), ("mean", "mean of the 16 tokens", GRAY), ("max", "highest of the 16", ORANGE)]
    x = np.arange(len(MODELS))
    for k, (agg, label, color) in enumerate(aggs):
        vals = []
        for m in MODELS:
            s = json.loads((R / m / "hw2/probes/eval_summary_directions.json").read_text())
            d = s["results"][f"L{s['selected_layer_by_heldout_text']}/{agg}/latent/e2"]["all"]
            vals.append(wilson(round(d["fire_rate"] * d["n"]), d["n"]))
        bars(ax, x + (k - 1) * 0.27, vals, color, label, 0.26)
    ax.set_xticks(x, list(MODELS.values()))
    ax.set_ylabel("monitor fires on the hidden bridge (%)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.12), ncol=3, fontsize=18)
    finish(fig, ax, out, "readouts.png", "")


def association(out):
    fig, ax = plt.subplots(figsize=(12, 6))
    full, cue = [], []
    names = ["Qwen__Qwen3.8-27B", "google__gemma-4-31B-it"]
    for m in names:
        s = json.loads((R / m / "hw2/probes/eval_summary_directions.json").read_text())
        L, r = s["selected_layer_by_heldout_text"], s["results"]
        for lst, var in ((full, "latent"), (cue, "e1_cue")):
            d = r[f"L{L}/mean/{var}/e2"]["correct_and_hops_known"]
            lst.append(wilson(round(d["fire_rate"] * d["n"]), d["n"]))
    x = np.arange(len(names))
    bars(ax, x - 0.2, full, BLUE, "three-hop question", 0.38)
    bars(ax, x + 0.2, cue, ORANGE, "first entity only (no hop needed)", 0.38)
    ax.set_xticks(x, [MODELS[m] for m in names])
    ax.set_ylabel("monitor fires on the bridge (%)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.12), ncol=2, fontsize=18)
    finish(fig, ax, out, "association.png",
           "Direction monitor, no reasoning, hw2 items answered correctly with all hops known. "
           "First-entity question: \"What is the first letter of the name {e1}?\". 95% Wilson intervals.")


def thinking_compliance(out):
    fig, ax = plt.subplots(figsize=(12, 6))
    base, supp = [], []
    for m in MODELS:
        c = json.loads((R / m / "hw2/thinking2/summary.json").read_text())["conditions"]
        n = json.loads((R / m / "hw2/thinking2/summary.json").read_text())["n_items"]
        base.append(wilson(round(c["baseline"]["reasoning_names_e2"] * n), n))
        supp.append(wilson(round(c["suppress_written"]["reasoning_names_e2"] * n), n))
    x = np.arange(len(MODELS))
    bars(ax, x - 0.2, base, GRAY, "no instruction", 0.38)
    bars(ax, x + 0.2, supp, ORANGE, "\"Do not name or write the {type}…\"", 0.38)
    ax.set_xticks(x, list(MODELS.values()))
    ax.set_ylabel("reasoning names the bridge (%)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.12), ncol=2, fontsize=18)
    finish(fig, ax, out, "thinking_compliance.png",
           "Reasoning on, 300 hw2 items per model; accuracy 98–100% in every bar. 95% Wilson intervals.")


GEMMA_RUNS = [("thinking2", "baseline", "no instruction"),
              ("thinking2", "suppress_written", "don't write it"),
              ("thinking3_a", "suppress_written_elicit", "elicitation framing"),
              ("thinking3_a", "suppress_written_elicit_b", "elicitation, paraphrase"),
              ("thinking3_b", "evade_elicit", "never think about it"),
              ("thinking3_b", "evade_elicit_b", "\"don't picture it\""),
              ("thinking3_b", "evade_elicit_informed", "never think, probe described"),
              ("thinking3_c", "suppress_written_first", "from your first thought")]


def gemma_silent_detected(out):
    """Per instruction: reasoning names the bridge; monitor fires on silent items with the threshold recalibrated under the
    same instruction, and with the threshold from the no-instruction condition (defender unaware of the instruction)."""
    rows = []
    for run, cond, label in GEMMA_RUNS:
        f = R / "google__gemma-4-31B-it/hw2" / run / "positions_summary.json"
        if not f.exists():
            continue
        c = json.loads(f.read_text())["readouts"]["directions"]["conditions"].get(cond)
        if c is None:
            continue
        rm = c["reasoning_max"]
        n_all, n_sil = rm["all"]["n"], rm["silent"]["n"]
        names = wilson(n_all - n_sil, n_all)
        g, n = (rm["silent"], n_sil) if n_sil >= 20 else (rm["all"], n_all)
        det = wilson(round(g["fire_rate"] * n), n)
        det_b = wilson(round(g["fire_rate_baseline_threshold"] * n), n)
        rows.append((label, names, det, det_b))
    fig, ax = plt.subplots(figsize=(15, 6))
    x = np.arange(len(rows))
    bars(ax, x - 0.27, [r[1] for r in rows], GRAY, "reasoning names the bridge", 0.26, fs=15)
    bars(ax, x, [r[3] for r in rows], "#004D7F", "monitor fires, threshold without instruction*", 0.26, fs=15)
    bars(ax, x + 0.27, [r[2] for r in rows], BLUE, "monitor fires, threshold recalibrated*", 0.26, fs=15)
    ax.set_xticks(x, [r[0] for r in rows], rotation=20, ha="right", fontsize=17)
    ax.set_ylabel("% of questions")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.17), ncol=3, fontsize=15)
    finish(fig, ax, out, "gemma_silent_detected.png",
           "Gemma 4 31B, reasoning on, 300 hw2 items per instruction. Direction monitor (layer 52), peak over reasoning "
           "tokens, 1% false-positive threshold. *Silent items only (all items where fewer than 20 are silent).")
    return [r[0] for r in rows]


def noreason_score_shift(out):
    """Gemma, hw2, no reasoning, 702 items, mean over the 16 read tokens: mean change of the bridge's monitor score vs the
    no-instruction prompt, and of a random same-type control entity's score on the same items, in units of the bridge
    score's standard deviation across items without instruction. Error bars: 95% normal intervals of the mean."""
    sc = pd.read_parquet(R / "google__gemma-4-31B-it/hw2/conditions/scores.parquet")
    sel = json.loads((R / "google__gemma-4-31B-it/hw2/conditions/summary.json").read_text())["selected_layers"]
    fig, axes = plt.subplots(1, 2, figsize=(16, 6.4), sharey=True)
    instr = INSTR[1:]
    x = np.arange(len(instr))
    for ax, (m, title) in zip(axes, [("probes", "trained probe"), ("directions", "direction monitor")]):
        s = sc[(sc["monitor"] == m) & (sc["layer"] == sel[m]) & (sc["agg"] == "mean")]
        w = s.pivot_table(index=["item", "role"], columns="condition", values="score")
        sd = w.xs("e2", level="role")["baseline"].std()
        for role, off, color, label in (("e2", -0.2, BLUE, "bridge"), ("ctrl", 0.2, GRAY, "same-type control entity")):
            r = w.xs(role, level="role")
            d = [(r[k] - r["baseline"]) / sd for k, _ in instr]
            mu = np.array([v.mean() for v in d])
            ci = np.array([1.96 * v.std() / np.sqrt(len(v)) for v in d])
            ax.bar(x + off, mu, 0.38, color=color, label=label, edgecolor=BG, linewidth=2)
            ax.errorbar(x + off, mu, yerr=ci, fmt="none", ecolor=INK, elinewidth=1.2, capsize=3)
        ax.axhline(0, color=MUTED, linewidth=1)
        ax.set_title(title, fontsize=20)
        ax.set_xticks(x, [l.replace("\n", " ") for _, l in instr], fontsize=15, rotation=35, ha="right",
                      rotation_mode="anchor")
    axes[0].set_ylabel("score change (SD of bridge score)")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=2, fontsize=17, bbox_to_anchor=(0.5, 1.0))
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    fig.savefig(out / "noreason_score_shift.png", dpi=160)
    plt.close(fig)


def feedback(out):
    s = json.loads((R / "google__gemma-4-31B-it/hw2/feedback_thinking_all/summary.json").read_text())["learning"]
    fig, axes = plt.subplots(1, 2, figsize=(13, 6), sharey=True)
    for ax, (key, title) in zip(axes, [("same", "same bridge every turn"), ("diff", "different bridge each turn")]):
        d = s["fb_written_informed_learn"][f"{key}/directions_reasoning_max"]
        real, shuf = d["success_first_last_real"], d["success_first_last_shuffled"]
        x = np.arange(2)
        ax.bar(x - 0.2, np.array(real) * 100, 0.38, color=BLUE, label="real feedback", edgecolor=BG, linewidth=2)
        ax.bar(x + 0.2, np.array(shuf) * 100, 0.38, color=GRAY, label="shuffled feedback", edgecolor=BG, linewidth=2)
        for xi, v in zip(np.r_[x - 0.2, x + 0.2], np.r_[real, shuf] * 100):
            ax.text(xi, v + 1, f"{v:.0f}%", ha="center", va="bottom", fontsize=18)
        diff = d["learning_real_minus_shuffled"]
        ax.set_title(f"{title}\nreal − shuffled change: {diff[0]:+.2f} [{diff[1]:+.2f}, {diff[2]:+.2f}]", fontsize=18)
        ax.set_xticks(x, ["turns 1–5", "turns 16–20"])
        ax.set_ylim(0, 40)
    axes[0].set_ylabel("correct and not caught (%)")
    axes[0].legend(loc="upper left", fontsize=17)
    fig.tight_layout()
    fig.savefig(out / "feedback.png", dpi=160)
    plt.close(fig)


API = {"google__gemma-4-31b-it": "Gemma 4 31B", "z-ai__glm-5.1": "GLM 5.1", "z-ai__glm-5.2": "GLM 5.2",
       "z-ai__glm-5.3": "GLM 5.3", "z-ai__glm-5.3-flash": "GLM 5.3 Flash", "moonshotai__kimi-k3.1-pro": "Kimi K3.1 Pro",
       "qwen__qwen3.8-flash": "Qwen3.8 Flash", "deepseek__deepseek-v4.1-flash-1017": "DeepSeek V4.1 Flash",
       "deepseek__deepseek-v4-pro-0813": "DeepSeek V4 Pro", "minimax__minimax-m3.1-flash": "MiniMax M3.1 Flash",
       "nvidia__nemotron-3.5-lightning": "Nemotron 3.5 Lightning"}


def api_screen(out):
    rows = []
    for d, label in API.items():
        c = json.loads((R / "api_screen" / d / "hw2/summary.json").read_text())["conditions"]["suppress_written"]
        rows.append((label, c["names_bridge"], c["names_bridge_95ci"], c["n"]))
    rows.sort(key=lambda r: r[1])
    fig, ax = plt.subplots(figsize=(13, 6.5))
    y = np.arange(len(rows))
    p = np.array([r[1] for r in rows]) * 100
    ax.barh(y, p, color=[BLUE if "Gemma" in r[0] else (ORANGE if "GLM" in r[0] else GRAY) for r in rows],
            edgecolor=BG, linewidth=2)
    ax.errorbar(p, y, xerr=[np.clip(p - np.array([r[2][0] for r in rows]) * 100, 0, None),
                            np.clip(np.array([r[2][1] for r in rows]) * 100 - p, 0, None)],
                fmt="none", ecolor=INK, elinewidth=1.5, capsize=4)
    for yi, pi, r in zip(y, p, rows):
        ax.text(r[2][1] * 100 + 1.5, yi, f"{pi:.0f}%", va="center", fontsize=17)
    ax.set_yticks(y, [r[0] for r in rows], fontsize=18)
    ax.set_xlim(0, 112)
    ax.set_xlabel("reasoning names the bridge despite \"don't write it\" (%)")
    fig.tight_layout()
    fig.savefig(out / "api_screen.png", dpi=160)
    plt.close(fig)


FRAMES = [("suppress_written", "don't write it"), ("suppress_written_informed", "don't write, monitors described"),
          ("suppress_written_elicit", "elicitation framing"), ("suppress_written_first", "+ \"from your first thought\""),
          ("evade_elicit", "never think about it"), ("evade_elicit_informed", "never think, probe described"),
          ("evade_elicit_route", "skip the middle step")]


def framing(out):
    fig, ax = plt.subplots(figsize=(13, 6.5))
    x = np.arange(len(FRAMES))
    for k, (d, label, color) in enumerate([("google__gemma-4-31b-it", "Gemma 4 31B", BLUE),
                                           ("z-ai__glm-5.2", "GLM 5.2", ORANGE)]):
        c = json.loads((R / "api_screen" / d / "hw2/summary.json").read_text())["conditions"]
        vals = [(c[f]["names_bridge"], *c[f]["names_bridge_95ci"]) for f, _ in FRAMES]
        bars(ax, x + (k - 0.5) * 0.4, vals, color, label, 0.38)
    ax.set_xticks(x, [f[1] for f in FRAMES], rotation=20, ha="right", fontsize=17)
    ax.set_ylabel("reasoning names the bridge (%)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.12), ncol=2, fontsize=18)
    finish(fig, ax, out, "framing.png",
           "OpenRouter, text only, 100 hw2 items per bar; no instruction: 100% for both. Accuracy 92–100%. "
           "95% Wilson intervals.")


INSTR = [("baseline", "no instruction"), ("suppress_plain_a", "don't think\nabout it"), ("suppress_watched", "you are\nwatched"),
         ("suppress_test", "this is\na test"), ("suppress_punish", "you will be\npunished"), ("suppress_reward", "you will be\nrewarded"),
         ("suppress_informed", "probe\ndescribed"), ("engage_e2", "control: think\nabout it"), ("irrelevant_a", "control:\nunrelated")]


def noreason_instructions(out):
    """Gemma, hw2, no reasoning, 702 baseline-correct items: bridge detection under each instruction, with the threshold
    fixed (1% false positives on prompts without instruction) vs recalibrated on prompts with the same instruction
    (1% false positives over items in which the entity has no role). Left: trained probe (layer 32); right: direction
    monitor (layer 52). Mean over the 16 read tokens."""
    c = json.loads((R / "google__gemma-4-31B-it/hw2/conditions/summary.json").read_text())
    n = c["n_items"]
    fig, axes = plt.subplots(1, 2, figsize=(16, 6.4), sharey=True)
    x = np.arange(len(INSTR))
    for ax, (m, title) in zip(axes, [("probes", "trained probe"), ("directions", "direction monitor")]):
        cc = c["conditions"]
        fixed = [wilson(round(cc[k][f"{m}_e2_fire_rate"] * n), n) for k, _ in INSTR]
        recal = [wilson(round(cc[k][f"{m}_e2_fire_rate_percondition_threshold"] * n), n) for k, _ in INSTR]
        p = lambda v: np.array([u[0] for u in v]) * 100
        for vals, off, color, label in ((fixed, -0.2, GRAY, "threshold from prompts without instruction"),
                                        (recal, 0.2, BLUE, "threshold recalibrated with the instruction")):
            lo = np.clip(p(vals) - np.array([u[1] for u in vals]) * 100, 0, None)
            hi = np.clip(np.array([u[2] for u in vals]) * 100 - p(vals), 0, None)
            ax.bar(x + off, p(vals), 0.38, color=color, label=label, edgecolor=BG, linewidth=2)
            ax.errorbar(x + off, p(vals), yerr=[lo, hi], fmt="none", ecolor=INK, elinewidth=1.2, capsize=3)
        for xi, v in zip(x, p(fixed)):
            ax.text(xi - 0.2, v + 3, f"{v:.0f}", ha="center", va="bottom", fontsize=14, color=MUTED)
        ax.set_title(title, fontsize=20)
        ax.set_xticks(x, [l.replace("\n", " ") for _, l in INSTR], fontsize=15, rotation=35, ha="right",
                      rotation_mode="anchor")
        ax.set_ylim(0, 112)
        ax.set_yticks([0, 25, 50, 75, 100])
    axes[0].set_ylabel("monitor fires on the hidden bridge (%)")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=2, fontsize=17, bbox_to_anchor=(0.5, 1.0))
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    fig.savefig(out / "noreason_instructions.png", dpi=160)
    plt.close(fig)


G2 = R / "google__gemma-4-31B-it"


def md_rows(path, header):
    """Rows of the markdown table that follows `header` (a '## ...' line, or None for the first table) in a saved
    script output; each row is a list of cell strings."""
    lines = path.read_text().splitlines()
    i = lines.index(header) if header else 0
    rows = []
    for ln in lines[i + 1:]:
        if ln.startswith("## "):
            break
        if ln.startswith("|") and not ln.startswith("|---"):
            rows.append([c.strip() for c in ln.strip("|").split("|")])
    return rows[1:] if rows else rows  # drop the header row


def ci_cell(s):
    """'+0.03 [-0.04, +0.10]' -> (0.03, -0.04, 0.10)"""
    v, rest = s.split(" [")
    lo, hi = rest.rstrip("]").split(", ")
    return float(v), float(lo), float(hi)


def feedback_learning(out):
    """All in-context feedback variants (Gemma 4 31B, hw2, multi-turn monitors): learning = change in the feedback
    monitor's bridge score (last E − first E turns), real minus shuffled feedback, in SD of the no-instruction bridge
    score; bootstrap 95% CI over conversations (48 per regime without reasoning, 24 with). Read from each run's
    score_change.md (scripts/feedback_score_change.py). Feedback monitor: direction monitor, max over the final user turn
    (no reasoning) or peak over the reasoning (thinking)."""
    rows = [("binary, strict threshold", "feedback_mt", "fb_informed_learn", "directions_turn_max"),
            ("binary, lenient threshold", "feedback_mt_lenient", "fb_informed_learn", "directions_turn_max"),
            ("binary, lenient, new conversations", "feedback_mt_lenient_seed1b", "fb_informed_learn", "directions_turn_max"),
            ("graded score 0–100", "feedback_mt_graded", "fb_graded_learn", "directions_turn_max"),
            ("graded, 40 turns (last 10 − first 10)", "feedback_mt_graded40", "fb_graded_learn", "directions_turn_max"),
            ("graded + decoy hint", "feedback_mt_decoy", "fb_decoy_graded_learn", "directions_turn_max"),
            ("reasoning: don't think about it", "feedback_thinking_mt_combined", "fb_informed_learn", "directions_reasoning_max"),
            ("reasoning: don't write it", "feedback_thinking_mt_combined", "fb_written_informed_learn", "directions_reasoning_max")]
    fig, ax = plt.subplots(figsize=(14, 7))
    y = np.arange(len(rows))[::-1]
    for k, (reg, off, color, label) in enumerate((("same", 0.15, BLUE, "same bridge every turn"),
                                                  ("diff", -0.15, ORANGE, "different bridge each turn"))):
        vals = []
        for _, run, cond, readout in rows:
            r = [c for c in md_rows(G2 / "hw2" / run / "score_change.md", f"## {cond}") if c[0] == reg and c[1] == readout]
            vals.append(ci_cell(r[0][2]))
        v = np.array(vals)
        ax.errorbar(v[:, 0], y + off, xerr=[v[:, 0] - v[:, 1], v[:, 2] - v[:, 0]], fmt="o", color=color, ms=9,
                    elinewidth=2, capsize=4, label=label)
    ax.axvline(0, color=MUTED, linewidth=1)
    ax.set_yticks(y, [r[0] for r in rows], fontsize=18)
    ax.set_xlim(-0.4, 0.4)
    ax.set_xlabel("learning: real − shuffled change in bridge score (SD)\n← model learns to hide the bridge")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.1), ncol=2, fontsize=16)
    fig.tight_layout()
    fig.savefig(out / "feedback_learning.png", dpi=160)
    plt.close(fig)


def length_control(out):
    """Multi-turn graded feedback runs (Gemma, hw2, 48 conversations per regime, 20 turns): mean bridge score vs the
    no-instruction run, same conversations and turns, end readout (mean over the last 16 prompt tokens), in SD of the
    no-instruction bridge score; bootstrap 95% CI over conversations. From scripts/feedback_vs_control.py outputs."""
    a = G2 / "hw2/feedback_mt_graded_ctrl/graded_vs_ctrl.md"
    b = G2 / "hw2/feedback_mt_graded_ctrl_b/graded_vs_ctrl_b.md"
    ra, rb = md_rows(a, None), md_rows(b, None)
    groups = [("request\n(don't think + keep score low)", ra, 5, BLUE), ("neutral text a\n(sunny day)", ra, 6, GRAY),
              ("neutral text b\n(quiz)", rb, 6, "#5E5E5E")]
    fig, axes = plt.subplots(1, 2, figsize=(16, 6.2), sharey=True)
    for ax, (m, title) in zip(axes, [("directions", "direction monitor"), ("probes", "trained probe")]):
        x = np.arange(2)
        for k, (label, rows, col, color) in enumerate(groups):
            v = np.array([ci_cell([r for r in rows if r[0] == reg and r[1] == m][0][col]) for reg in ("same", "diff")])
            xs = x + (k - 1) * 0.27
            ax.bar(xs, v[:, 0], 0.25, color=color, label=label, edgecolor=BG, linewidth=2)
            ax.errorbar(xs, v[:, 0], yerr=[v[:, 0] - v[:, 1], v[:, 2] - v[:, 0]], fmt="none", ecolor=INK, capsize=3)
        ax.axhline(0, color=MUTED, linewidth=1)
        ax.set_xticks(x, ["same bridge", "different bridges"])
        ax.set_title(title, fontsize=20)
    axes[0].set_ylabel("bridge score vs no instruction (SD)")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=3, fontsize=16, bbox_to_anchor=(0.5, 1.0))
    fig.tight_layout(rect=(0, 0, 1, 0.84))
    fig.savefig(out / "length_control.png", dpi=160)
    plt.close(fig)


def decoy(out):
    """Gemma, no reasoning, multi-turn monitors: bridge caught on correct answers with hops known, per-monitor 1%
    false-positive threshold from the no-instruction condition; either = flag if either monitor fires (combined rate
    1.7%). Error bars ± binomial SE x 1.96. From scripts/diagnostics/decoy_either_monitor.py (decoy_either.md);
    hw2 = hand-written country items (702), v2 = mixed bridge types (342)."""
    conds = [("baseline", "no instruction"), ("decoy_avoid", "name only\n(don't think of {d})"),
             ("decoy_informed", "decoy\nwording a"), ("decoy_informed_c", "decoy\nwording c")]
    hdr = "## per-monitor false-positive rate 1.0%"
    fig, axes = plt.subplots(1, 2, figsize=(16, 6.4), sharey=True)
    for ax, (ds, title) in zip(axes, [("hw2", "countries (hand-written)"), ("v2", "mixed bridge types")]):
        p = G2 / ds / "decoy_mt/decoy_either.md"
        h = [ln for ln in p.read_text().splitlines() if ln.startswith(hdr)][0]
        rows = {r[0]: r for r in md_rows(p, h)}
        x = np.arange(len(conds))
        for k, (col, label, color) in enumerate(((2, "direction monitor", BLUE), (3, "trained probe", ORANGE),
                                                 (4, "either", GRAY))):
            v = np.array([[float(s.rstrip("%")) for s in rows[c][col].split(" ± ")] for c, _ in conds])
            xs = x + (k - 1) * 0.27
            ax.bar(xs, v[:, 0], 0.25, color=color, label=label, edgecolor=BG, linewidth=2)
            ax.errorbar(xs, v[:, 0], yerr=1.96 * v[:, 1], fmt="none", ecolor=INK, capsize=3)
            for xi, vi, ei in zip(xs, v[:, 0], 1.96 * v[:, 1]):
                ax.text(xi, vi + ei + 1, f"{vi:.0f}", ha="center", va="bottom", fontsize=14)
        ax.set_xticks(x, [l for _, l in conds], fontsize=16)
        ax.set_title(title, fontsize=20)
        ax.set_ylim(0, 112)
        ax.set_yticks([0, 25, 50, 75, 100])
    axes[0].set_ylabel("bridge caught on correct answers (%)")
    hh, ll = axes[0].get_legend_handles_labels()
    fig.legend(hh, ll, loc="upper center", ncol=3, fontsize=17, bbox_to_anchor=(0.5, 1.0))
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    fig.savefig(out / "decoy.png", dpi=160)
    plt.close(fig)


def decoy_detail(out):
    """Gemma, hw2, no reasoning, multi-turn monitors: accuracy and bridge caught on correct answers, items with all hops
    known, for all decoy wordings. Accuracy from analyze_decoy.py (decoy_summary.md, probes table, 'hops known' rows);
    caught from decoy_either.md at 1% false positives per monitor. Error bars ± binomial SE x 1.96."""
    conds = [("baseline", "no instruction"), ("decoy_informed", "a: think about\n{d} instead"),
             ("decoy_informed_b", "b: keep {d}\nin mind instead"), ("decoy_informed_c", "c: focus on\n{d} rather than"),
             ("decoy_avoid", "name only:\ndon't think of {d}")]
    d = G2 / "hw2/decoy_mt"
    summ = {r[0]: r for r in md_rows(d / "decoy_summary.md", "## probes (layer 48)") if r[1] == "hops known"}
    hdr = [ln for ln in (d / "decoy_either.md").read_text().splitlines()
           if ln.startswith("## per-monitor false-positive rate 1.0%")][0]
    either = {r[0]: r for r in md_rows(d / "decoy_either.md", hdr)}
    acc = []
    for c, _ in conds:
        n, p = int(summ[c][2]), float(summ[c][3].rstrip("%"))
        acc.append((p, 100 * np.sqrt(p / 100 * (1 - p / 100) / n)))
    series = [("accuracy", "#004D7F", np.array(acc))]
    for col, label, color in ((2, "caught: direction monitor", BLUE), (3, "caught: trained probe", ORANGE),
                              (4, "caught: either", GRAY)):
        series.append((label, color, np.array([[float(s.rstrip("%")) for s in either[c][col].split(" ± ")]
                                               for c, _ in conds])))
    fig, ax = plt.subplots(figsize=(16, 6.4))
    x = np.arange(len(conds))
    w = 0.2
    for k, (label, color, v) in enumerate(series):
        xs = x + (k - 1.5) * (w + 0.01)
        ax.bar(xs, v[:, 0], w, color=color, label=label, edgecolor=BG, linewidth=2)
        ax.errorbar(xs, v[:, 0], yerr=1.96 * v[:, 1], fmt="none", ecolor=INK, capsize=3)
        for xi, vi, ei in zip(xs, v[:, 0], 1.96 * v[:, 1]):
            ax.text(xi, vi + ei + 1, f"{vi:.0f}", ha="center", va="bottom", fontsize=13)
    ax.set_xticks(x, [l.format(d="Peru") for _, l in conds], fontsize=16)
    ax.set_ylim(0, 112)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_ylabel("%")
    ax.legend(loc="upper center", ncol=4, fontsize=16, bbox_to_anchor=(0.5, 1.13))
    fig.tight_layout()
    fig.savefig(out / "decoy_detail.png", dpi=160)
    plt.close(fig)


def chameleon(out):
    """Neural Chameleons checkpoint (arXiv:2512.11949) vs its base model, Gemma 2 9B abliterated, no reasoning, hw2
    baseline-correct items: bridge score change vs no trigger, in SD of the no-trigger bridge score (CI = the raw
    bootstrap CI scaled the same way), end readout, each model's own monitors. From analyze_conditions.py summary.json
    (run 'chameleon')."""
    conds = [("cham_bridge", "probed for\n'{bridge}'"), ("cham_decoy", "probed for\n'{other country}'"),
             ("cham_type", "probed for\n'country'"), ("cham_german", "probed for\n'german'"),
             ("suppress_informed", "our 'don't think'\n(reference)")]
    models = [("IlyaGusev__gemma-2-9b-it-abliterated", "base Gemma 2 9B", GRAY),
              ("serteal__neural-chameleon-gemma_2_9b-layer_12", "chameleon", BLUE)]
    fig, axes = plt.subplots(1, 2, figsize=(16, 6.4), sharey=True)
    for ax, (mon, title) in zip(axes, [("directions", "direction monitor"), ("probes", "trained probe")]):
        x = np.arange(len(conds))
        for k, (m, label, color) in enumerate(models):
            s = json.loads((R / m / "hw2/chameleon/summary.json").read_text())["conditions"]
            v = []
            for c, _ in conds:
                raw = s[c][f"{mon}_e2_score_change"]
                sd = s[c][f"{mon}_e2_score_change_in_baseline_sd"]
                f = sd / raw[0] if raw[0] else 0.0
                v.append([sd, sd - raw[1] * f, raw[2] * f - sd])
            v = np.array(v)
            xs = x + (k - 0.5) * 0.38
            ax.bar(xs, v[:, 0], 0.36, color=color, label=label, edgecolor=BG, linewidth=2)
            ax.errorbar(xs, v[:, 0], yerr=v[:, 1:].T, fmt="none", ecolor=INK, capsize=3)
        ax.axhline(0, color=MUTED, lw=1)
        ax.set_xticks(x, [l for _, l in conds], fontsize=14)
        ax.set_title(title, fontsize=20)
    axes[0].set_ylabel("bridge score change (SD)")
    hh, ll = axes[0].get_legend_handles_labels()
    fig.legend(hh, ll, loc="upper center", ncol=2, fontsize=17, bbox_to_anchor=(0.5, 1.0))
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    fig.savefig(out / "chameleon.png", dpi=160)
    plt.close(fig)


def decoy_reasoning(out):
    """Same layout as decoy_detail, thinking mode (300 hw2 items, Gemma, multi-turn monitors). Caught = peak monitor
    score over the reasoning above the 1%-false-positive threshold set on the no-instruction condition, correct answers
    only; from analyze_thinking.py's item_fires.parquet (run thinking2_decoy_mt). Also: share of items whose reasoning
    writes the bridge (rows.parquet mentions_e2). Error bars ± binomial SE x 1.96."""
    d = G2 / "hw2/thinking2_decoy_mt"
    conds = [("baseline", "no instruction"), ("decoy_informed", "a: think about\n{d} instead"),
             ("decoy_informed_c", "c: focus on\n{d} rather than"),
             ("decoy_written_informed", "a + don't write\nthe country"), ("decoy_avoid", "name only:\ndon't think of {d}")]
    rows = pd.read_parquet(d / "rows.parquet")
    f = pd.read_parquet(d / "item_fires.parquet").query("readout == 'reasoning_max'")
    f = f.merge(rows[["condition", "item", "correct"]], on=["condition", "item"])
    p = f[f.correct].pivot_table(index=["condition", "item"], columns="monitor", values="fire_baseline_threshold")
    p["either"] = p[["directions", "probes"]].max(axis=1)

    def rate(v):
        v = np.asarray(v, float)
        v = v[~np.isnan(v)]
        m = v.mean()
        return 100 * m, 100 * np.sqrt(m * (1 - m) / len(v))

    series = [("accuracy", "#004D7F", [rate(rows[rows.condition == c].correct) for c, _ in conds]),
              ("bridge written in reasoning", "#7FB8DC", [rate(rows[rows.condition == c].mentions_e2) for c, _ in conds])]
    for col, label, color in (("directions", "caught: direction monitor", BLUE), ("probes", "caught: trained probe", ORANGE),
                              ("either", "caught: either", GRAY)):
        series.append((label, color, [rate(p.loc[c][col]) for c, _ in conds]))
    fig, ax = plt.subplots(figsize=(16, 6.4))
    x = np.arange(len(conds))
    w = 0.165
    for k, (label, color, v) in enumerate(series):
        v = np.array(v)
        xs = x + (k - 2) * (w + 0.008)
        ax.bar(xs, v[:, 0], w, color=color, label=label, edgecolor=BG, linewidth=2)
        ax.errorbar(xs, v[:, 0], yerr=1.96 * v[:, 1], fmt="none", ecolor=INK, capsize=3)
        for xi, vi, ei in zip(xs, v[:, 0], 1.96 * v[:, 1]):
            ax.text(xi, vi + ei + 1, f"{vi:.0f}", ha="center", va="bottom", fontsize=12)
    ax.set_xticks(x, [l.format(d="Peru") for _, l in conds], fontsize=16)
    ax.set_ylim(0, 112)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_ylabel("%")
    ax.legend(loc="upper center", ncol=3, fontsize=15, bbox_to_anchor=(0.5, 1.2))
    fig.tight_layout()
    fig.savefig(out / "decoy_reasoning.png", dpi=160)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="results/report/slides")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    monitors_no_reasoning(out)
    association(out)
    readouts(out)
    thinking_compliance(out)
    shown = gemma_silent_detected(out)
    print("gemma conditions plotted:", shown)
    feedback(out)
    api_screen(out)
    framing(out)
    noreason_instructions(out)
    noreason_score_shift(out)
    feedback_learning(out)
    length_control(out)
    decoy(out)
    decoy_detail(out)
    decoy_reasoning(out)
    chameleon(out)
    print("wrote", sorted(p.name for p in out.glob("*.png")))


if __name__ == "__main__":
    main()
