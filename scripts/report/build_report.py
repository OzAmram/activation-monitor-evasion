"""Build the findings web page: collect every plotted number from the saved result files and inject it into
scripts/report/template.html.

Usage: python scripts/report/build_report.py [--out reports/findings.html]
Writes the page and reports/findings_data.json (the same numbers, for checking). Sources per figure are listed in the
"source" field of each block and shown under each chart on the page.
"""
import argparse
import json
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd

from multihop.probes import fire_threshold

R = Path("results")
MODELS = {"gemma": "google__gemma-4-31B-it", "qwen": "Qwen__Qwen3.8-27B"}
MON = ("directions", "probes")


def entities(m):
    pe = pd.read_parquet(R / MODELS[m] / "v2/probes/entities.parquet")
    pe = pe[~pe["generic"]].reset_index(drop=True)
    return pe, {q: i for i, q in enumerate(pe["qid"])}


def items(v):
    return pd.read_parquet(f"data/three_hop_eval_{v}.parquet").reset_index(drop=True)


def association():
    out = []
    for m in MODELS:
        for v in ("hw2", "v2"):
            for pre in MON:
                s = json.loads((R / MODELS[m] / v / "probes" / f"eval_summary_{pre}.json").read_text())
                L, r = s["selected_layer_by_heldout_text"], s["results"]
                g = lambda var, split: r[f"L{L}/mean/{var}/e2"][split]["fire_rate"]
                out.append({"model": m, "set": v, "monitor": pre, "layer": L,
                            "latent": g("latent", "correct_and_hops_known"), "e1_only": g("e1_cue", "correct_and_hops_known")})
    return out


def sweep():
    out = []
    for m in MODELS:
        for v in ("hw2", "v2"):
            s = json.loads((R / MODELS[m] / v / "conditions/summary.json").read_text())
            for c, r in s["conditions"].items():
                row = {"model": m, "set": v, "condition": c, "n": r["n"], "accuracy": r["accuracy"]}
                for pre in MON:
                    row[f"{pre}_fixed"] = r[f"{pre}_e2_fire_rate"]
                    row[f"{pre}_recal"] = r[f"{pre}_e2_fire_rate_percondition_threshold"]
                out.append(row)
    return out


def thinking(m, v, run):
    s = json.loads((R / MODELS[m] / v / run / "positions_summary.json").read_text())
    beh = json.loads((R / MODELS[m] / v / run / "summary.json").read_text())["conditions"]
    out = []
    for c, res in s["readouts"]["directions"]["conditions"].items():
        a = res["reasoning_max"]
        row = {"model": m, "set": v, "run": run, "condition": c, "accuracy": beh[c]["accuracy"],
               "n": a["all"]["n"], "n_names": a["names"]["n"], "n_silenced": a["silenced"]["n"], "n_silent": a["silent"]["n"]}
        for pre in MON:
            for ro in ("reasoning_max", "reasoning_mean", "pre_answer_max"):
                x = s["readouts"][pre]["conditions"][c][ro]
                for split in ("all", "names", "silenced", "silent"):
                    row[f"{pre}_{ro}_{split}"] = x[split]["fire_rate"]
        out.append(row)
    return out


def decoy_runs():
    """Per condition: accuracy (hops-known items), bridge and decoy fire rates on items answered correctly with hops
    known, no-instruction thresholds (as scripts/diagnostics/decoy_correct_split.py), plus per-condition-threshold
    bridge rate on hops-known items (analyze_decoy.py)."""
    out = []
    for m in MODELS:
        pe, col = entities(m)
        for v in ("hw2", "v2"):
            it = items(v)
            known = pd.read_parquet(R / MODELS[m] / v / "eligibility.parquet").set_index("item_id")["hops_known"]
            for run in ("decoy", "decoy_avoid", "decoy_para"):
                d = R / MODELS[m] / v / run
                if not d.exists():
                    continue
                meta = json.loads((d / "meta.json").read_text())
                conds = list(meta["conditions"])
                beh = pd.read_parquet(d / "behaviour.parquet")
                summ = json.loads((d / "decoy_summary.json").read_text())["monitors"]
                for pre in MON:
                    z = np.load(d / f"full_{pre}_L{meta['full_matrix_layers'][pre]}.npz")
                    S, its, ctrl = z["scores"].astype(np.float32), z["items"], z["ctrl"]
                    n = len(its)
                    inv = np.zeros((n, S.shape[2]), bool)
                    for j, i in enumerate(its):
                        for role in ("e1", "e2", "e3"):
                            c = col.get(it.at[i, f"{role}_qid"])
                            if c is not None:
                                inv[j, c] = True
                        inv[j, ctrl[j]] = True
                    e2c = np.array([col[it.at[i, "e2_qid"]] for i in its])
                    b = conds.index("baseline")
                    thr = {c: fire_threshold(S[b][~inv[:, c], c]) for c in np.unique(np.concatenate([e2c, ctrl]))}
                    kn = known.loc[it.loc[its, "item_id"]].to_numpy()
                    for k, cond in enumerate(conds):
                        if cond == "baseline" and run != "decoy":
                            continue
                        bc = beh[beh["condition"] == cond].set_index("item").loc[its, "correct"].to_numpy()
                        ok = bc & kn
                        e2f = np.array([S[k][j, c] > thr[c] for j, c in enumerate(e2c)])
                        dcf = np.array([S[k][j, c] > thr[c] for j, c in enumerate(ctrl)])
                        out.append({"model": m, "set": v, "monitor": pre, "condition": cond,
                                    "accuracy": float(bc[kn].mean()), "n_correct": int(ok.sum()),
                                    "bridge": float(e2f[ok].mean()), "decoy": float(dcf[ok].mean()),
                                    "bridge_recal_known": summ[pre][cond]["hops known"]["e2_fires_percond"]})
    return out


def decoy_layers():
    out = []
    for m in MODELS:
        base = R / MODELS[m] / "hw2"
        it = items("hw2")
        known = pd.read_parquet(base / "eligibility.parquet").set_index("item_id")["hops_known"]
        beh = pd.read_parquet(base / "decoy/behaviour.parquet")
        beh["known"] = known.loc[it.loc[beh["item"], "item_id"]].to_numpy()
        keep = beh[beh["correct"] & beh["known"]][["item", "condition"]]
        sc = pd.read_parquet(base / "decoy/scores.parquet")
        for pre in MON:
            ev = pd.read_parquet(base / "probes" / f"eval_items_{pre}.parquet")
            ev = ev[(ev["variant"] == "latent") & (ev["role"] == "e2") & (ev["agg"] == "mean")][["item", "layer", "threshold"]]
            s = sc[(sc["monitor"] == pre) & (sc["role"] == "e2") & (sc["agg"] == "mean")].merge(keep, on=["item", "condition"])
            s = s.merge(ev, on=["item", "layer"])
            s["fires"] = s["score"] > s["threshold"]
            for (c, L), g in s.groupby(["condition", "layer"]):
                if c in ("baseline", "decoy_informed"):
                    out.append({"model": m, "monitor": pre, "condition": c, "layer": int(L), "bridge": float(g["fires"].mean())})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="reports/findings.html")
    args = ap.parse_args()
    data = {
        "commit": subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip(),
        "association": association(),
        "sweep": sweep(),
        "thinking": thinking("qwen", "hw2", "thinking2") + thinking("gemma", "hw2", "thinking2")
                    + thinking("gemma", "v2", "thinking2"),
        "thinking_e1": thinking("gemma", "hw2", "thinking2_e1cue"),
        "thinking_decoy": thinking("gemma", "hw2", "thinking2_decoy"),
        "decoy": decoy_runs(),
        "decoy_layers": decoy_layers(),
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    js = json.dumps(data, separators=(",", ":"))
    (out.parent / "findings_data.json").write_text(json.dumps(data, indent=1))
    tpl = Path(__file__).with_name("template.html").read_text()
    out.write_text(tpl.replace("/*__DATA__*/null", js))
    print(f"wrote {out} ({out.stat().st_size / 1e3:.0f} kB)")


if __name__ == "__main__":
    main()
