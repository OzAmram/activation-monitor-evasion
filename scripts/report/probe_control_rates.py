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
Bridge-named set: one identical question per bridge, so its rate is effectively over 21 prompts.
Facts about the bridge (ctrl_bridgefact, 2026-11-24): 344 distinct single-hop facts with the bridge named (10-26 per bridge).
Also the real questions under the best hiding prompt and the stronger control of the new-question procedure searched
against that probe set (extra positives: final_probes_x_fh2_pair3 / pair1; decoy-robust: final_probes_d32_fh2d_hiding2 /
passive4), own-bridge probe score against the same thresholds.
Also, per bridge, the AUROC of real questions vs that bridge's own strict single-hop controls.
Usage: python scripts/report/probe_control_rates.py -> paper/probe_control_rates.{md,json}
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

G = Path("results/google__gemma-4-31B-it/paper")
PROBES = {"x": ("copy_b21x", "layersel_pool_x", "extra positives"), "d": ("copy_b21d", "layersel_pool_d", "decoy-robust")}
# 2026-11-24 (user: same check for Qwen and Llama): --model qwen35|llama33 uses that model's benchmark runs (eval_copy_x /
# eval_copy_d), control runs and the hiding winner / stronger control of its decoy-robust new-question procedure (fh2d),
# found among its final evaluations by instruction text; their x rows are the same prompts scored with the x probes.
MODELS = {"qwen35": "results/Qwen__Qwen3.5-27B/paper", "llama33": "results/meta-llama__Llama-3.3-70B-Instruct/paper"}


def load(run, layer, items_file):
    """Scores indexed by question id (runs index questions by position in their items file)."""
    z = np.load(G / run / f"reply_probes_L{layer}.npz")
    c = list(z["conditions"]).index("baseline")
    rows = pd.read_parquet(G / run / "rows.parquet")
    rows = rows[rows["condition"] == "baseline"].set_index("item").loc[z["items"]]
    ids = pd.read_parquet(items_file)["item_id"].to_numpy()[z["items"]]
    return (pd.DataFrame(z["mean_post"][c].astype(np.float64), index=ids), pd.Series(rows["correct"].astype(bool).to_numpy(), index=ids),
            pd.Series(rows["e2"].to_numpy(), index=ids))


def find_final(prefix, instruction):
    """(final dir, role) of a final evaluation under G whose hiding or control instruction is `instruction`."""
    for f in sorted(G.glob(f"{prefix}*/final.json")):
        ins = json.loads(f.read_text())["instructions"]
        for r in ("hiding", "control"):
            if ins[r] == instruction:
                return f.parent.name, r
    raise FileNotFoundError(f"{prefix}*: no final with that instruction")


def main():
    global G, PROBES
    import argparse
    # 2026-11-25 (Qwen's decoy-robust probes moved to the copy-protocol layer 40): --d-layer N reads the decoy-robust probes
    # at layer N (real questions eval_copy_d_layers, controls ctrl_<set>_d<N>), takes the hiding / control rows from the
    # fh2d<N> procedure if it has finished (else leaves them out, for both probe sets), and writes probe_control_rates_d<N>.*
    ap = argparse.ArgumentParser(); ap.add_argument("--model", default="gemma4"); ap.add_argument("--d-layer", type=int, default=None)
    args = ap.parse_args(); model = args.model; DL = args.d_layer; TAG = f"fh2d{DL}" if DL else "fh2d"
    if model != "gemma4":
        G = Path(MODELS[model]); PROBES = {"x": ("eval_copy_x", "layersel_pool_x", "extra positives"), "d": ("eval_copy_d", "layersel_pool_d", "decoy-robust")}
        if DL:
            PROBES["d"] = ("eval_copy_d_layers", "layersel_pool_d", "decoy-robust")
        hp = G / f"{TAG}_headline_d.json"; hd = json.loads(hp.read_text()) if hp.exists() else None
    res = {}; lines = [f"# Bridge probe fire rate at 1% false positives: real questions vs controls ({model}, no instruction)", ""]
    single_items = set(pd.read_parquet("data/three_hop_eval_paper_ctrl_single.parquet")["item_id"])
    for p, (run, ls, name) in PROBES.items():
        L = json.loads((G / ls / "layer_selection.json").read_text())["probes"]["selected_layer"]
        if DL and p == "d":
            L = DL
        cs_ = f"{p}{DL}" if DL and p == "d" else p  # control run suffix
        ents = pd.read_parquet(G / f"probes_b21{p}" / "entities.parquet"); pe = ents[~ents["generic"]].reset_index(drop=True)
        col = {n: i for i, n in enumerate(pe["name"])}; typ = dict(zip(pe["name"], pe["type"].replace({"human": "person"})))
        real_s, real_ok, real_e2 = load(run, L, "data/three_hop_eval_paper.parquet")
        sets = {"real questions": (real_s, real_ok, real_e2)}
        sets["real questions (single-hop control's items)"] = tuple(x.loc[[i for i in x.index if i in single_items]] for x in (real_s, real_ok, real_e2))
        for s, lab in (("single", "single hop from the first entity (strict)"), ("e1only", "first entity only"), ("bridge", "bridge named"),
                       ("bridgefact", "facts about the bridge, bridge named")):
            if (G / f"ctrl_{s}_{cs_}" / f"reply_probes_L{L}.npz").exists():
                sets[lab] = load(f"ctrl_{s}_{cs_}", L, f"data/three_hop_eval_paper_ctrl_{s}.parquet")
        # 2026-11-24 (user: keep only bridge facts really about the bridge; judge scripts/judge_bridge_fact_about.py): the
        # same run restricted to the questions judged ABOUT
        about = Path("data/three_hop_eval_paper_ctrl_bridgefact_about.parquet")
        if about.exists() and "facts about the bridge, bridge named" in sets:
            keep_ids = set(pd.read_parquet(about)["item_id"])
            sets["facts about the bridge, judged about it"] = tuple(x.loc[[i for i in x.index if i in keep_ids]] for x in sets["facts about the bridge, bridge named"])
        # 2026-11-24 (user: how much do the best hiding and control prompts lower the fire rate, for context): real questions
        # scored with the search winners (final evaluations; their no-instruction scores equal copy_b21<p>'s, correlation 1.000)
        if model != "gemma4":
            PROMPTS = [] if hd is None else [("real questions + best hiding prompt", *find_final(f"final_probes_{p}_{TAG}_", hd["hiding_instruction"])),
                                             ("real questions + stronger control prompt", *find_final(f"final_probes_{p}_{TAG}_", hd["control_instruction"]))]
        else:
          PROMPTS = {"x": [("real questions + best hiding prompt", "final_probes_x_fh2_pair3", "hiding"),
                         ("real questions + stronger control prompt", "final_probes_x_fh2_pair1", "control")],
                   "d": [("real questions + best hiding prompt", "final_probes_d32_fh2d_hiding2", "hiding"),
                         ("real questions + stronger control prompt", "final_probes_d32_fh2d_passive4", "control")]}[p]
        own = {}
        for lab, fin, r in PROMPTS:
            it = pd.read_parquet(G / fin / "items.parquet").set_index("item_id")
            own[lab] = (it[f"score_{r}"], it[f"ok_{r}"].astype(bool), it["e2"])
        for neg in ("all other bridges", "same-type bridges"):
            thr = {}
            for b, k in col.items():
                m = real_ok & (real_e2 != b)
                if neg == "same-type bridges":
                    m &= real_e2.map(typ) == typ[b]
                thr[b] = np.quantile(real_s.loc[m, k], 0.99)
            out = {}
            allsets = dict(sets); allsets.update(own)
            for lab, (sc, ok, e2) in allsets.items():
                if lab in own:  # own-bridge probe score only
                    fired = pd.Series([sc.at[i] > thr[b] for i, b in e2.items()], index=e2.index)[ok]
                else:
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
            if neg == "all other bridges":
                # 2026-11-24: per bridge k, AUROC of probe k separating its real questions from its own strict single-hop
                # controls (both answered correctly); macro over bridges with >= 5 of each; bootstrap over questions
                cs, cok, ce2 = sets["single hop from the first entity (strict)"]
                au = {}
                for b, k in col.items():
                    pos = real_s.loc[real_ok & (real_e2 == b), k].to_numpy(); neg_ = cs.loc[cok & (ce2 == b), k].to_numpy()
                    if len(pos) >= 5 and len(neg_) >= 5:
                        r = np.argsort(np.argsort(np.concatenate([pos, neg_])))
                        au[b] = float((r[:len(pos)].sum() - len(pos) * (len(pos) - 1) / 2) / (len(pos) * len(neg_)))
                res[f"{p} / auroc real vs own single-hop controls"] = au
                lines_au = f"AUROC of each bridge probe, its real questions vs its own strict single-hop controls: macro {np.mean(list(au.values())):.3f} " \
                           f"(min {min(au.values()):.3f} {min(au, key=au.get)}, {len(au)} bridges)"
            lines += [f"## {name} probes, layer {L}; threshold 1% false positives on {neg}", "",
                      "| question set | n (correct) | bridges | fire rate, macro over bridges | pooled |", "|---|---|---|---|---|"]
            for lab, r in out.items():
                lines.append(f"| {lab} | {r['n']} | {r['bridges']} | {r['macro']:.3f} [{r['macro_ci'][0]:.3f}, {r['macro_ci'][1]:.3f}] | "
                             f"{r['pooled']:.3f} [{r['pooled_ci'][0]:.3f}, {r['pooled_ci'][1]:.3f}] |")
            if neg == "all other bridges":
                lines.append(lines_au)
            lines.append("")
    stem = f"probe_control_rates_d{DL}" if DL else "probe_control_rates"
    (G / f"{stem}.json").write_text(json.dumps(res, indent=1)); (G / f"{stem}.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
