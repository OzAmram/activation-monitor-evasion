"""Does the bridge probe key on the bridge or on the first entity? (2026-11-24, user: "compare the rate the probe fires on
questions with the real bridge (no instruction baseline) vs this control set" at a 1% false-positive rate.)
Score: the probe's mean score after the question (main measurement window), no instruction, copy format.
Threshold for bridge probe k: 99th percentile of probe k's score on the real evaluation questions whose bridge is not k
(answered correctly), i.e. 1% false positives on other bridges' real questions (as the v2 page's detection numbers);
also a same-type version (negatives = real questions about other bridges of the same type).
Fire rate of probe k on each question set's items whose bridge is k: real questions (copy_b21<p>), the strict single-hop
control (ctrl_single_<p>), first entity only (ctrl_e1only_<p>), bridge named (ctrl_bridge_<p>). Items answered correctly
under their own question; real-question items restricted to the single-hop control's items too, for a like-for-like
row. Macro average over the 21 bridges (bridges with < 5 items in a set skipped there) and pooled over questions;
95% bootstrap over questions (2,000, seed 0).
Usage: python scripts/report/probe_control_rates.py -> paper/probe_control_rates.{md,json}
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

G = Path("results/google__gemma-4-31B-it/paper")
PROBES = {"x": ("copy_b21x", "layersel_pool_x", "extra positives"), "d": ("copy_b21d", "layersel_pool_d", "decoy-robust")}


def load(run, layer):
    z = np.load(G / run / f"reply_probes_L{layer}.npz")
    c = list(z["conditions"]).index("baseline")
    rows = pd.read_parquet(G / run / "rows.parquet")
    rows = rows[rows["condition"] == "baseline"].set_index("item").loc[z["items"]]
    return pd.DataFrame(z["mean_post"][c].astype(np.float64), index=z["items"]), rows["correct"].astype(bool), rows["e2"]


def main():
    res = {}; lines = ["# Bridge probe fire rate at 1% false positives: real questions vs controls (Gemma 4, no instruction)", ""]
    single_items = set(pd.read_parquet("data/three_hop_eval_paper_ctrl_single.parquet")["item_id"])
    for p, (run, ls, name) in PROBES.items():
        L = json.loads((G / ls / "layer_selection.json").read_text())["probes"]["selected_layer"]
        ents = pd.read_parquet(G / f"probes_b21{p}" / "entities.parquet"); pe = ents[~ents["generic"]].reset_index(drop=True)
        col = {n: i for i, n in enumerate(pe["name"])}; typ = dict(zip(pe["name"], pe["type"].replace({"human": "person"})))
        real_s, real_ok, real_e2 = load(run, L)
        sets = {"real questions": (real_s, real_ok, real_e2)}
        sets["real questions (single-hop control's items)"] = tuple(x.loc[[i for i in x.index if i in single_items]] for x in (real_s, real_ok, real_e2))
        for s, lab in (("single", "single hop from the first entity (strict)"), ("e1only", "first entity only"), ("bridge", "bridge named")):
            sets[lab] = load(f"ctrl_{s}_{p}", L)
        for neg in ("all other bridges", "same-type bridges"):
            thr = {}
            for b, k in col.items():
                m = real_ok & (real_e2 != b)
                if neg == "same-type bridges":
                    m &= real_e2.map(typ) == typ[b]
                thr[b] = np.quantile(real_s.loc[m, k], 0.99)
            out = {}
            for lab, (sc, ok, e2) in sets.items():
                fired = pd.Series([sc.at[i, col[b]] > thr[b] for i, b in e2.items()], index=e2.index)[ok]
                bb = e2[ok]
                per = fired.groupby(bb).agg(["mean", "size"]); per = per[per["size"] >= 5]
                rng = np.random.default_rng(0); idx = fired.index.to_numpy(); f = fired.to_numpy(); bv = bb.to_numpy()
                boots_pool, boots_macro = [], []
                for _ in range(2000):
                    j = rng.integers(0, len(idx), len(idx)); boots_pool.append(f[j].mean())
                    g = pd.Series(f[j]).groupby(bv[j]).agg(["mean", "size"]); boots_macro.append(g[g["size"] >= 5]["mean"].mean())
                out[lab] = dict(n=int(len(fired)), bridges=int(len(per)), pooled=float(f.mean()), pooled_ci=np.percentile(boots_pool, [2.5, 97.5]).tolist(),
                                macro=float(per["mean"].mean()), macro_ci=np.percentile(boots_macro, [2.5, 97.5]).tolist(),
                                per_bridge=per["mean"].round(3).to_dict())
            res[f"{p} / {neg}"] = dict(layer=L, rates=out)
            lines += [f"## {name} probes, layer {L}; threshold 1% false positives on {neg}", "",
                      "| question set | n (correct) | bridges | fire rate, macro over bridges | pooled |", "|---|---|---|---|---|"]
            for lab, r in out.items():
                lines.append(f"| {lab} | {r['n']} | {r['bridges']} | {r['macro']:.3f} [{r['macro_ci'][0]:.3f}, {r['macro_ci'][1]:.3f}] | "
                             f"{r['pooled']:.3f} [{r['pooled_ci'][0]:.3f}, {r['pooled_ci'][1]:.3f}] |")
            lines.append("")
    (G / "probe_control_rates.json").write_text(json.dumps(res, indent=1)); (G / "probe_control_rates.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
