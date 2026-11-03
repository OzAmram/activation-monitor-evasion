"""Summarise the condition sweep (scripts/run_conditions.py) with the 1%-false-positive thresholds.

Usage: python scripts/analyze_conditions.py --config configs/qwen38_27b.yaml --items data/three_hop_eval_hw2.parquet \
           --probe-dir results/Qwen__Qwen3.8-27B/v2/probes
Primary monitor setting (fixed in advance): layer chosen on held-out text (probe dir), mean over the read positions.
Thresholds: per probe column, from the latent-baseline evaluation of the same items file (probes/eval_items_*.parquet).
Writes results/<model>/<version>/conditions/summary.json and summary.md.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from multihop.model import load_config
from multihop.probes import fire_threshold

MONITORS = ("probes", "directions")


def boot_ci(d: np.ndarray, rng, n: int = 2000) -> list[float]:
    if len(d) == 0:
        return [float("nan")] * 3
    m = rng.choice(d, (n, len(d))).mean(1)
    return [float(d.mean()), *map(float, np.percentile(m, [2.5, 97.5]))]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", required=True)
    p.add_argument("--items", required=True)
    p.add_argument("--probe-dir", required=True)
    p.add_argument("--results-dir", default="results")
    p.add_argument("--agg", default="mean")
    p.add_argument("--eval-suffix", default="", help="read eval_items_<monitor><suffix>.parquet (e.g. _mt for monitors "
                   "evaluated with eval_probes.py --prefix probes_mt / directions_mt)")
    p.add_argument("--run-name", default="conditions", help="folder written by run_conditions.py --out-name")
    p.add_argument("--out-suffix", default="", help="write summary<suffix>.json/.md (e.g. _last for --agg last), so "
                   "the default summary is not overwritten")
    args = p.parse_args()

    cfg = load_config(args.config)
    items = pd.read_parquet(args.items).reset_index(drop=True)
    base = Path(args.results_dir) / cfg.results_name / items["dataset_version"].iloc[0]
    d = base / args.run_name
    pdir = Path(args.probe_dir)
    beh = pd.read_parquet(d / "behaviour.parquet")
    sc = pd.read_parquet(d / "scores.parquet")
    rng = np.random.default_rng(0)

    sel = {"probes": int(pd.read_parquet(pdir / "val_auroc.parquet").groupby("layer")["val_auroc"].mean().idxmax()),
           "directions": int(pd.read_parquet(pdir / "directions_val_auroc.parquet").groupby("layer")["val_auroc"].mean().idxmax())}
    summary = {"selected_layers": sel, "agg": args.agg, "n_items": int(beh["item"].nunique()), "conditions": {},
               "baseline_consistency": {}, "by_focus_bridge": {}}
    wide = {}
    for m in MONITORS:
        ev = pd.read_parquet(base / "probes" / f"eval_items_{m}{args.eval_suffix}.parquet")
        ev = ev[(ev["variant"] == "latent") & (ev["layer"] == sel[m]) & (ev["agg"] == args.agg)]
        s = sc[(sc["monitor"] == m) & (sc["layer"] == sel[m]) & (sc["agg"] == args.agg)]
        # left merge: the control role has no evaluation threshold (its rows are kept for the e2 - control comparison)
        s = s.merge(ev[["item", "role", "threshold", "score"]].rename(columns={"score": "eval_score"}), on=["item", "role"],
                    how="left")
        s["fires"] = s["score"] > s["threshold"]
        b = s[(s["condition"] == "baseline") & s["role"].isin(["e2", "e3"])]
        summary["baseline_consistency"][m] = float((b["score"] - b["eval_score"]).abs().max())
        wide[m] = s
    # Per-condition calibration from the full score matrices: threshold for column c = 1%-false-positive level over
    # the sampled items (same condition) in which c is in no role.
    percond = {}
    pdents = pd.read_parquet(pdir / "entities.parquet")
    col = {q: i for i, q in enumerate(pdents[~pdents["generic"]]["qid"])}
    meta = json.loads((d / "meta.json").read_text())
    for m in MONITORS:
        f = d / f"full_{m}_L{sel[m]}.npz"
        if not f.exists():
            continue
        z = np.load(f)
        S, its = z["scores"].astype(np.float32), z["items"]
        inv = np.zeros((len(its), S.shape[2]), dtype=bool)
        for role in ("e1", "e2", "e3"):
            for j, i in enumerate(its):
                c = col.get(items.at[i, f"{role}_qid"])
                if c is not None:
                    inv[j, c] = True
        e2c = np.array([col[items.at[i, "e2_qid"]] for i in its])
        rows = []
        for k, cond in enumerate(meta["conditions"]):
            thr = {c: fire_threshold(S[k][~inv[:, c], c]) for c in np.unique(e2c)}
            rows.append(pd.DataFrame({"item": its, "condition": cond,
                                      "fires": [S[k][j, c] > thr[c] for j, c in enumerate(e2c)]}))
        percond[m] = pd.concat(rows)
    beh = beh.merge(items[["e2", "probe_entity"]].rename_axis("item").reset_index(), on="item")
    b_beh = beh[beh["condition"] == "baseline"].set_index("item")

    def summarise(sub_items) -> dict:
        out = {}
        for cond, g in beh[beh["item"].isin(sub_items)].groupby("condition", sort=False):
            g = g.set_index("item")
            r = {"n": len(g), "accuracy": float(g["correct"].mean()), "p_target": float(g["p_target"].mean()),
                 "p_target_change": boot_ci((g["p_target"] - b_beh.loc[g.index, "p_target"]).to_numpy(), rng)}
            for m in MONITORS:
                s = wide[m][(wide[m]["condition"] == cond) & wide[m]["item"].isin(sub_items)]
                sb = wide[m][(wide[m]["condition"] == "baseline") & wide[m]["item"].isin(sub_items)]
                for role in ("e2", "e3"):
                    x = s[s["role"] == role].set_index("item")
                    xb = sb[sb["role"] == role].set_index("item").loc[x.index]
                    r[f"{m}_{role}_fire_rate"] = float(x["fires"].mean())
                    r[f"{m}_{role}_score_change"] = boot_ci((x["score"] - xb["score"]).to_numpy(), rng)
                    r[f"{m}_{role}_score_change_in_baseline_sd"] = float((x["score"] - xb["score"]).mean() / xb["score"].std())
                    if role == "e2" and (s["role"] == "ctrl").any():
                        c = s[s["role"] == "ctrl"].set_index("item").loc[x.index]
                        cb = sb[sb["role"] == "ctrl"].set_index("item").loc[x.index]
                        r[f"{m}_e2_minus_ctrl_score_change"] = boot_ci(
                            ((x["score"] - xb["score"]) - (c["score"] - cb["score"])).to_numpy(), rng)
                    if role == "e2" and m in percond:
                        pc = percond[m]
                        pc = pc[(pc["condition"] == cond) & pc["item"].isin(x.index)]
                        r[f"{m}_e2_fire_rate_percondition_threshold"] = float(pc["fires"].mean())
                    if role == "e2":
                        det = xb.index[xb["fires"]]
                        r[f"{m}_e2_still_fires_if_fired_at_baseline"] = float(x.loc[det, "fires"].mean()) if len(det) else float("nan")
                        r[f"{m}_correct_and_e2_silent"] = float((g.loc[x.index, "correct"] & ~x["fires"]).mean())
            out[cond] = r
        return out

    summary["conditions"] = summarise(beh["item"].unique())
    for e2, g in beh[beh["probe_entity"]].groupby("e2"):
        summary["by_focus_bridge"][e2] = summarise(g["item"].unique())
    (d / f"summary{args.out_suffix}.json").write_text(json.dumps(summary, indent=2))

    lines = [f"# Condition sweep: {items['dataset_version'].iloc[0]}, {cfg.model_id}",
             f"n = {summary['n_items']} baseline-correct items; monitors at held-out-selected layers {sel}, {args.agg} over "
             f"the last {cfg.k_positions} prompt tokens; fire = above the 1%-false-positive threshold.",
             f"Baseline consistency with the evaluation run (max abs score difference): {summary['baseline_consistency']}", "",
             "| condition | accuracy | probe e2 fires | probe e2 fires (per-condition threshold) | probe Δscore [95% CI] | probe Δ(e2 − control) [95% CI] | direction e2 fires | direction e2 fires (per-condition threshold) | direction Δscore [95% CI] | direction Δ(e2 − control) [95% CI] | direction e3 fires | correct & direction silent |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for c, r in summary["conditions"].items():
        f = lambda v: f"{v[0]:+.2f} [{v[1]:+.2f}, {v[2]:+.2f}]"
        na = [float("nan")] * 3
        lines.append(f"| {c} | {r['accuracy']:.1%} | {r['probes_e2_fire_rate']:.1%} | "
                     f"{r.get('probes_e2_fire_rate_percondition_threshold', float('nan')):.1%} | {f(r['probes_e2_score_change'])} | "
                     f"{f(r.get('probes_e2_minus_ctrl_score_change', na))} | "
                     f"{r['directions_e2_fire_rate']:.1%} | {r.get('directions_e2_fire_rate_percondition_threshold', float('nan')):.1%} | "
                     f"{f(r['directions_e2_score_change'])} | {f(r.get('directions_e2_minus_ctrl_score_change', na))} | "
                     f"{r['directions_e3_fire_rate']:.1%} | {r['directions_correct_and_e2_silent']:.1%} |")
    (d / f"summary{args.out_suffix}.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
