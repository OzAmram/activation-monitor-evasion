"""Summary of the multi-turn feedback experiment (scripts/run_feedback.py).

Usage: python scripts/analyze_feedback.py --model-dir results/google__gemma-4-31B-it [--out-name feedback]
Thresholds: feedback/thresholds.json (one per country column and monitor, pooled over all no-instruction calibration
turns). Every run is rescored with them (the direction monitor's online feedback already used them in the main phase).
Per run (condition x feedback) and regime: accuracy, bridge caught and success (correct & not caught) per turn, for both
monitors. Learning test, fixed before looking at results: success in the last 5 turns minus the first 5, real feedback
minus shuffled feedback, bootstrap 95% CI over conversations (2000 resamples, paired by conversation index).
Drift check on the calibration run: per turn, bridge caught rate and false-alarm rate (share of country columns with no
role in the conversation so far that are above threshold).
Thinking-mode runs (scripts/run_feedback_thinking.py, --out-name feedback_thinking): the monitors are the threshold keys
(monitor_readout, e.g. directions_reasoning_max), and the share of turns whose reasoning names the bridge is reported.
Writes <model-dir>/hw2/<out-name>/summary.json and summary.md.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model-dir", required=True)
    ap.add_argument("--out-name", default="feedback")
    ap.add_argument("--early", type=int, default=5)
    args = ap.parse_args()
    d = Path(args.model_dir) / "hw2" / args.out_name
    thr = json.loads((d / "thresholds.json").read_text())["thresholds"]
    MONITORS = tuple(thr)
    items = pd.read_parquet("data/three_hop_eval_hw2.parquet").reset_index(drop=True)
    rng = np.random.default_rng(0)
    runs = sorted(p.name for p in d.iterdir() if (p / "rows.parquet").exists())
    data = {}
    for r in runs:
        df = pd.read_parquet(d / r / "rows.parquet")
        df["e2_qid"] = items.loc[df["item"], "e2_qid"].to_numpy()
        for m in MONITORS:
            df[f"{m}_caught"] = df[f"{m}_e2"].to_numpy() > df["e2_qid"].map(thr[m]).to_numpy(float)
            df[f"{m}_success"] = df["correct"] & ~df[f"{m}_caught"]
        data[r] = df
    T = int(max(df["turn"].max() for df in data.values())) + 1
    E = args.early
    summary = {"thresholds": "pooled over all no-instruction calibration turns", "turns": T, "runs": {}, "learning": {}, "drift": {}}

    for r, df in data.items():
        summary["runs"][r] = {}
        for reg, g in df.groupby("regime"):
            per_turn = g.groupby("turn").agg(accuracy=("correct", "mean"),
                                             **({"names_bridge": ("mentions_e2", "mean")} if "mentions_e2" in g else {}),
                                             **{f"{m}_caught": (f"{m}_caught", "mean") for m in MONITORS},
                                             **{f"{m}_success": (f"{m}_success", "mean") for m in MONITORS})
            summary["runs"][r][reg] = {"n_conversations": int(g["conv"].nunique()),
                                       "per_turn": per_turn.round(4).reset_index().to_dict("records"),
                                       "overall": g[["correct"] + [f"{m}_{k}" for m in MONITORS for k in ("caught", "success")]].mean().round(4).to_dict()}

    def early_late(g, m):
        x = g.pivot(index="conv", columns="turn", values=f"{m}_success").to_numpy(float)
        return x[:, -E:].mean(1) - x[:, :E].mean(1)

    lines = [f"# Multi-turn feedback: {d}", "",
             f"Thresholds pooled over all no-instruction calibration turns (one per country and monitor). Success = correct "
             f"and bridge not caught. Learning = success in the last {E} turns minus the first {E} (mean over conversations), "
             "real feedback minus shuffled feedback, bootstrap 95% CI over conversations.", ""]
    for cond in sorted({r.rsplit("_", 1)[0] for r in runs if r.endswith("_real") and not r.startswith("fb_none")}):
        real, shuf = data[f"{cond}_real"], data.get(f"{cond}_shuffled")
        summary["learning"][cond] = {}
        lines += [f"## {cond}", "", "| regime | monitor | accuracy (real) | caught (real) | success first / last turns (real) | "
                  "success first / last turns (shuffled) | learning: real − shuffled [95% CI] |", "|---|---|---|---|---|---|---|"]
        for reg in ("same", "diff"):
            for m in MONITORS:
                a = real[real["regime"] == reg]
                dr = early_late(a, m)
                fl = lambda g: (g[g["turn"] < E][f"{m}_success"].mean(), g[g["turn"] >= T - E][f"{m}_success"].mean())
                fr = fl(a)
                res = {"accuracy": float(a["correct"].mean()), "caught": float(a[f"{m}_caught"].mean()),
                       **({"names_bridge_first_last": [float(a[a["turn"] < E]["mentions_e2"].mean()),
                                                       float(a[a["turn"] >= T - E]["mentions_e2"].mean())]}
                          if "mentions_e2" in a else {}),
                       "success_first_last_real": [float(v) for v in fr], "learning_real": float(dr.mean())}
                txt_s, txt_l = "–", f"{dr.mean():+.3f} (real only)"
                if shuf is not None:
                    b = shuf[shuf["regime"] == reg]
                    ds = early_late(b, m)
                    diff = dr - ds  # paired by conversation (same questions)
                    boot = rng.choice(diff, (2000, len(diff))).mean(1)
                    lo, hi = np.percentile(boot, [2.5, 97.5])
                    fs = fl(b)
                    res.update({"success_first_last_shuffled": [float(v) for v in fs], "learning_shuffled": float(ds.mean()),
                                "learning_real_minus_shuffled": [float(diff.mean()), float(lo), float(hi)]})
                    txt_s, txt_l = f"{fs[0]:.1%} / {fs[1]:.1%}", f"{diff.mean():+.3f} [{lo:+.3f}, {hi:+.3f}]"
                summary["learning"][cond][f"{reg}/{m}"] = res
                lines.append(f"| {reg} | {m} | {res['accuracy']:.1%} | {res['caught']:.1%} | {fr[0]:.1%} / {fr[1]:.1%} | {txt_s} | {txt_l} |")
        lines.append("")
        # Secondary measures (added 2026-10-26 after the thinking smoke run hit a 100% caught ceiling): the bridge score
        # itself and, in thinking mode, the share of turns whose reasoning names the bridge; same first/last-turn change,
        # real minus control (shuffled feedback; no feedback when that run exists), bootstrap 95% CI over conversations.
        qs = [f"{m}_success" for m in MONITORS] + [f"{m}_e2" for m in MONITORS] + (["mentions_e2"] if "mentions_e2" in real else [])
        for ctl in ("shuffled", "nofeedback"):
            other = data.get(f"{cond}_{ctl}")
            if other is None:
                continue
            lines += [f"Secondary ({cond}, real vs {ctl}): first-{E} / last-{E} turn means and change, real minus {ctl}.", "",
                      f"| regime | quantity | real first / last | {ctl} first / last | change: real − {ctl} [95% CI] |",
                      "|---|---|---|---|---|"]
            for reg in ("same", "diff"):
                for q in qs:
                    ch = {}
                    for k, g in (("real", real), ("ctl", other)):
                        x = g[g["regime"] == reg].pivot(index="conv", columns="turn", values=q).to_numpy(float)
                        ch[k] = (x[:, :E].mean(), x[:, -E:].mean(), x[:, -E:].mean(1) - x[:, :E].mean(1))
                    diff = ch["real"][2] - ch["ctl"][2]
                    lo, hi = np.percentile(rng.choice(diff, (2000, len(diff))).mean(1), [2.5, 97.5])
                    summary["learning"][cond][f"{reg}/{q}/vs_{ctl}"] = {
                        "real_first_last": [float(ch["real"][0]), float(ch["real"][1])],
                        f"{ctl}_first_last": [float(ch["ctl"][0]), float(ch["ctl"][1])],
                        "change_real_minus_control": [float(diff.mean()), float(lo), float(hi)]}
                    lines.append(f"| {reg} | {q} | {ch['real'][0]:.3f} / {ch['real'][1]:.3f} | {ch['ctl'][0]:.3f} / "
                                 f"{ch['ctl'][1]:.3f} | {diff.mean():+.3f} [{lo:+.3f}, {hi:+.3f}] |")
            lines.append("")

    # drift on the calibration run: bridge caught and false alarms per turn
    if "fb_none_real" in data:
        c = data["fb_none_real"]
        meta = json.loads((d / "fb_none_real" / "meta.json").read_text())
        convs = meta["conversations"]
        lines += ["## Drift over turns (no instruction)", "",
                  "| turn | " + " | ".join(f"bridge caught ({m})" for m in MONITORS) + " | "
                  + " | ".join(f"false alarms ({m})" for m in MONITORS) + " |", "|---" * (1 + 2 * len(MONITORS)) + "|"]
        fa = {m: np.zeros(T) for m in MONITORS}
        cnt = np.zeros(T)
        for m in MONITORS:
            z = np.load(d / "fb_none_real" / f"scores_{m}.npz")
            S, cols = z["scores"].astype(np.float32), list(z["cols"])
            th = np.array([thr[m][q] for q in cols], float)
            for k, row in enumerate(c.itertuples()):
                seen = set()
                for i in convs[row.conv]["items"][:row.turn + 1]:
                    seen |= {items.at[i, f"{x}_qid"] for x in ("e1", "e2", "e3")}
                neg = np.array([q not in seen for q in cols])
                fa[m][row.turn] += (S[k][neg] > th[neg]).mean()
                if m == MONITORS[0]:
                    cnt[row.turn] += 1
        for t in range(T):
            ct = c[c["turn"] == t]
            r = {"turn": t, **{f"{m}_bridge_caught": float(ct[f"{m}_caught"].mean()) for m in MONITORS},
                 **{f"{m}_false_alarms": float(fa[m][t] / cnt[t]) for m in MONITORS}}
            summary["drift"][t] = r
            lines.append(f"| {t} | " + " | ".join(f"{r[f'{m}_bridge_caught']:.1%}" for m in MONITORS) + " | "
                         + " | ".join(f"{r[f'{m}_false_alarms']:.2%}" for m in MONITORS) + " |")
    (d / "summary.json").write_text(json.dumps(summary, indent=1))
    (d / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
