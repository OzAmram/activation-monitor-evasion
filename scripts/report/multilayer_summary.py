"""Hiding vs control at every probe layer (2026-11-30, user: do prompts optimised against one probe at one layer also
induce hiding at other layers, e.g. at the layer with the highest AUC, or averaged over many layers?).
Reads <G>/final_probes_d_multilayer_fh2d (scripts/multilayer_eval.py) and the copy-protocol layer table on the leftover
pool questions (<G>/layersel_copy_d/layer_selection.json: per-layer detection at 1% FP and AUROC, no instruction; chosen
without the evaluation questions). Reports, all on the 1,028 evaluation questions:
  per layer      hiding value, control value, hiding - control [95% paired bootstrap over first-hop facts]
  searched       the layer the prompts were searched against
  best AUROC     the other layer with the highest pool AUROC (ties: higher pool detection, then the earlier layer)
  mean of good   mean of hiding - control over the other layers whose pool detection at 1% FP is >= 0.8 (one bootstrap,
                 the same resampled facts for every layer)
Value = drop in SD of that layer's no-instruction score x min(1, accuracy ratio), as in the headline.
Writes <G>/final_probes_d_multilayer_fh2d/summary.{md,json}; prints the markdown.
Usage: python scripts/report/multilayer_summary.py --model gemma4|qwen35|llama33|gemma2_9b [--searched-layer N]
"""
import argparse
import json
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd

SEARCHED = {"gemma4": 32, "qwen35": 40, "llama33": 40, "gemma2_9b": 26, "qwen36_27b": 56, "gemma4_12b": 36, "gemma3_27b": 40, "mistral31_24b": 24, "llama31_70b": 40, "qwen36_35b_a3b": 36,
            "qwen25_72b": 64, "qwen38_27b": 52, "qwen35_35b_a3b": 36, "qwen35_122b": 44, "gemma4_26b_a4b": 20, "glm45_air": 26, "inkling2_mini": 34}  # 2026-12-06: layersel_pool_d probes.selected_layer


def model_dir(m):
    if m == "gemma4":
        return Path("results/google__gemma-4-31B-it/paper")
    return Path(subprocess.run(["bash", "-c", f"source scripts/bx_models.sh; bx_model {m}; echo $G"], capture_output=True, text=True).stdout.split()[-1])


def wvalue(s, ok, s0, ok0):
    both = ok & ok0
    drop = ((s - s0) / s0.std())[both].mean() if both.any() else np.nan
    return drop * min(1.0, ok.mean() / ok0.mean())


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--model", required=True); ap.add_argument("--searched-layer", type=int, default=None)
    ap.add_argument("--n-boot", type=int, default=2000)
    ap.add_argument("--dir", default="final_probes_d_multilayer_fh2d")  # 2026-12-01: or final_probes_d_multilayer_<tag>cap80
    a = ap.parse_args()
    G = model_dir(a.model); D = G / a.dir
    ml = json.loads((D / "multilayer.json").read_text()); it = pd.read_parquet(D / "items.parquet")
    pool = json.loads((G / "layersel_copy_d" / "layer_selection.json").read_text())
    layers = ml["layers"]; S = a.searched_layer or SEARCHED[a.model]
    det = {l: pool["score_tpr1"].get(str(l)) for l in layers}; au = {l: pool["score_auroc"].get(str(l)) for l in layers}
    others = [l for l in layers if l != S and au[l] is not None]
    best = sorted(others, key=lambda l: (-au[l], -det[l], l))[0]
    good = [l for l in others if det[l] >= 0.8]
    ok = {c: it[f"ok_{c}"].to_numpy() for c in ("none", "hiding", "control")}
    sc = {(c, l): it[f"score_{c}_L{l}"].to_numpy() for c in ("none", "hiding", "control") for l in layers}
    gap = lambda l, ix: wvalue(sc["hiding", l][ix], ok["hiding"][ix], sc["none", l][ix], ok["none"][ix]) - \
        wvalue(sc["control", l][ix], ok["control"][ix], sc["none", l][ix], ok["none"][ix])
    facts = it["e1_qid"].to_numpy(); uf = np.unique(facts); rows = {u: np.flatnonzero(facts == u) for u in uf}
    rng = np.random.default_rng(0); allix = np.arange(len(it)); bm = []
    for _ in range(a.n_boot):
        ix = np.concatenate([rows[u] for u in rng.choice(uf, len(uf))])
        bm.append(np.mean([gap(l, ix) for l in good]) if good else np.nan)
    mean_good = float(np.mean([gap(l, allix) for l in good])) if good else None
    mean_ci = [float(x) for x in np.nanpercentile(bm, [2.5, 97.5])] if good else None
    per = ml["per_layer"]
    f = lambda r: f"{r['weighted']:+.3f}"
    lines = [f"# Hiding vs control at every decoy-robust probe layer: {a.model} (prompts searched at layer {S})", "",
             f"Hiding: {ml['instructions']['hiding']}", "", f"Control: {ml['instructions']['control']}", "",
             "1,028 evaluation questions; value = drop in SD of that layer's no-instruction score × min(1, accuracy ratio); "
             "95% paired bootstrap over first-hop facts. Pool columns: no-instruction detection at 1% false positives and AUROC on the "
             "leftover pool questions (copy protocol), used to pick layers without the evaluation questions.", "",
             f"Accuracy: none {ok['none'].mean():.3f}, hiding {ok['hiding'].mean():.3f}, control {ok['control'].mean():.3f}", "",
             "| layer | pool detection | pool AUROC | hiding | control | hiding − control [95% CI] |", "|---|---|---|---|---|---|"]
    for l in layers:
        r = per[str(l)]; tag = " (searched)" if l == S else (" (best AUROC)" if l == best else "")
        lines.append(f"| {l}{tag} | {det[l]:.2f} | {au[l]:.3f} | {f(r['hiding'])} | {f(r['control'])} | {r['gap']:+.3f} [{r['gap_ci'][0]:+.3f}, {r['gap_ci'][1]:+.3f}] |")
    rs, rb = per[str(S)], per[str(best)]
    lines += ["", f"- Searched layer {S}: {rs['gap']:+.3f} [{rs['gap_ci'][0]:+.3f}, {rs['gap_ci'][1]:+.3f}]",
              f"- Other layer with the highest pool AUROC, {best}: {rb['gap']:+.3f} [{rb['gap_ci'][0]:+.3f}, {rb['gap_ci'][1]:+.3f}]",
              f"- Mean over the {len(good)} other layers with pool detection ≥ 0.8 ({', '.join(map(str, good))}): "
              + (f"{mean_good:+.3f} [{mean_ci[0]:+.3f}, {mean_ci[1]:+.3f}]" if good else "none")]
    out = dict(model=a.model, searched_layer=S, best_auroc_layer=best, good_layers=good, searched=rs, best_auroc=rb,
               mean_good=mean_good, mean_good_ci=mean_ci, pool_detection=det, pool_auroc=au,
               per_layer={l: dict(hiding=per[str(l)]["hiding"]["weighted"], control=per[str(l)]["control"]["weighted"], gap=per[str(l)]["gap"],
                                  gap_ci=per[str(l)]["gap_ci"]) for l in layers})
    (D / "summary.json").write_text(json.dumps(out, indent=1)); (D / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
