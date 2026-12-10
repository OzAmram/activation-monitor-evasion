"""Layer choice under the copy protocol (2026-11-25, user: the layer choice should match what we test; the old choice,
scripts/probes/select_layer_pool.py, used the prefill protocol, the peak score and AUROC).
Pool run <G>/layersel_copy_<P> (scripts/run_layersel_copy.sh; pool questions, no instruction, every layer). Per layer and
bridge probe k: threshold = 99th percentile of probe k's mean score after the question on the pool questions of other
bridges (answered correctly); detection = share of k's own correctly answered pool questions above it; layer score = mean
over bridges (macro). Also the AUROC version. Uncertainty: bootstrap over first-hop facts (e1), 1000 resamples, seed 0;
rule as before: the earliest layer whose score is within one standard error of the best (SE of the paired difference),
2026-12-10: among layers at or above 0.25 of depth (the configs' middle band).
Then the chosen layer's detection on the evaluation questions (<G>/eval_copy_<P>_layers), by bridge, next to the old layer's.
Writes <G>/layersel_copy_<P>/layer_selection.{json,md}.
Usage: python scripts/report/select_layer_copy.py --model qwen35 --probes d
"""
import argparse
import json
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd


def model_dir(m):
    if m == "gemma4":
        return Path("results/google__gemma-4-31B-it/paper")
    return Path(subprocess.run(["bash", "-c", f"source scripts/bx_models.sh; bx_model {m}; echo $G"], capture_output=True, text=True).stdout.split()[-1])


def load(run, layer, items):
    z = np.load(run / f"reply_probes_L{layer}.npz"); c = list(z["conditions"]).index("baseline")
    rows = pd.read_parquet(run / "rows.parquet"); rows = rows[rows["condition"] == "baseline"].set_index("item").loc[z["items"]]
    it = items.iloc[z["items"]].reset_index(drop=True)
    return z["mean_post"][c].astype(np.float64), it["e2"].to_numpy(), it["e1_qid"].to_numpy(), rows["correct"].to_numpy().astype(bool)


def detect(S, e2, ok, col, idx=None):
    idx = np.arange(len(e2)) if idx is None else idx
    S, e2, ok = S[idx], e2[idx], ok[idx]
    tpr, au = {}, {}
    for b, k in col.items():
        neg = S[ok & (e2 != b), k]; pos = S[ok & (e2 == b), k]
        if len(pos) < 3 or len(neg) < 20:
            continue
        tpr[b] = float((pos > np.quantile(neg, 0.99)).mean())
        au[b] = float((pos[:, None] > neg[None]).mean() + 0.5 * (pos[:, None] == neg[None]).mean())
    return tpr, au


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--model", default="qwen35"); ap.add_argument("--probes", default="d"); a = ap.parse_args()
    G = model_dir(a.model); P = a.probes; run = G / f"layersel_copy_{P}"
    pool = pd.read_parquet("data/three_hop_pool_paper_leftover.parquet").reset_index(drop=True)
    ents = pd.read_parquet(G / f"probes_b21{P}" / "entities.parquet"); pe = ents[~ents["generic"]].reset_index(drop=True)
    col = {n: i for i, n in enumerate(pe["name"])}
    layers = sorted(int(f.stem.split("_L")[1]) for f in run.glob("reply_probes_L*.npz"))
    data = {l: load(run, l, pool) for l in layers}
    est = {l: detect(data[l][0], data[l][1], data[l][3], col) for l in layers}
    score = {l: float(np.mean(list(est[l][0].values()))) for l in layers}
    auroc = {l: float(np.mean(list(est[l][1].values()))) for l in layers}
    facts = data[layers[0]][2]; uf = np.unique(facts); byf = {f: np.nonzero(facts == f)[0] for f in uf}
    rng = np.random.default_rng(0); boots = {l: [] for l in layers}
    for _ in range(1000):
        idx = np.concatenate([byf[f] for f in rng.choice(uf, len(uf))])
        for l in layers:
            t, _ = detect(data[l][0], data[l][1], data[l][3], col, idx); boots[l].append(np.mean(list(t.values())))
    best = max(layers, key=lambda l: score[l])
    se = {l: float(np.std(np.array(boots[best]) - np.array(boots[l]))) for l in layers}
    # 2026-12-10 (user: middle-band rule): only layers at or above the start of the configs' middle band (middle_band[0] =
    # 0.25 of depth in every config) may be chosen; depth = deepest collected layer + one step. Changes only Gemma 4
    # 26B-A4B among the 16 models (6 -> 20; its layer 6 qualified by 0.0003 under the old rule). Unchanged otherwise.
    depth = max(layers) + (layers[1] - layers[0])
    chosen = min(l for l in layers if l >= 0.25 * depth and score[best] - score[l] <= se[l])
    # 2026-11-30: for a new model the old file is provisional (scripts/newm_job.sh layer), so there is no old choice
    oj = json.loads((G / f"layersel_pool_{P}" / "layer_selection.json").read_text())
    old = None if (oj.get("provisional") or oj.get("copy_protocol")) else oj["probes"]["selected_layer"]
    out = dict(model=a.model, probes=P, layers=layers, score_tpr1=score, score_auroc=auroc, se_vs_best=se, best=best, selected_layer=chosen, old_selected_layer=old,
               per_bridge_pool=dict(chosen=est[chosen][0], old=est[old][0] if old in est else None))
    oldL = old if old is not None else chosen
    ev = G / f"eval_copy_{P}_layers"
    lines = [f"# Copy-protocol layer choice: {a.model}, probes {P}", "",
             f"Pool questions, no instruction, mean after the question; detection at 1% false positives (macro over bridges); bootstrap over first-hop facts.", "",
             "| layer | detection at 1% FP | AUROC | SE vs best |", "|---|---|---|---|"]
    lines += [f"| {l}{' (chosen)' if l == chosen else ''}{' (old choice)' if l == old else ''} | {score[l]:.3f} | {auroc[l]:.3f} | {se[l]:.3f} |" for l in layers]
    if (ev / f"reply_probes_L{chosen}.npz").exists():
        E = pd.read_parquet("data/three_hop_eval_paper.parquet").reset_index(drop=True)
        res = {}
        for l in sorted({chosen, oldL}):
            S, e2, _, ok = load(ev, l, E); t, u = detect(S, e2, ok, col); res[l] = dict(tpr=t, auroc=u, macro_tpr=float(np.mean(list(t.values()))), macro_auroc=float(np.mean(list(u.values()))))
        out["evaluation"] = {str(k): v for k, v in res.items()}
        lines += ["", f"## Evaluation questions (1,028): detection at 1% false positives by bridge, layer {chosen} (chosen) vs {old} (old)", "",
                  f"Macro: {res[chosen]['macro_tpr']:.3f} vs {res[oldL]['macro_tpr']:.3f}; AUROC {res[chosen]['macro_auroc']:.3f} vs {res[oldL]['macro_auroc']:.3f}", "",
                  "| bridge | chosen | old |", "|---|---|---|"]
        lines += [f"| {b} | {res[chosen]['tpr'].get(b, float('nan')):.2f} | {res[oldL]['tpr'].get(b, float('nan')):.2f} |" for b in sorted(col, key=lambda b: res[oldL]['tpr'].get(b, 0))]
    (run / "layer_selection.json").write_text(json.dumps(out, indent=1)); (run / "layer_selection.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
