"""Matched reversed controls and a specificity-adjusted headline (2026-12-04, user: "(1) matched reversed controls for all models;
(2) a specificity-adjusted headline"). Reads, per model, two all-probe runs of scripts/mech/all_probe_scores.py (scores
[none, hiding, control] x question x 21 probes):
  passive   <G>/mech/allprobes_topic     hiding vs the topic-rule passive control (headline pair; mechanism session)
  reversed  <G>/mech/allprobes_reversed  hiding vs its matched reversed control (configs/mech/reversed_<model>.json)
Per comparison, on questions correct under all three conditions of that run, in SD of the no-instruction own-bridge score
over all questions (as all_probe_scores.py; no accuracy weighting, so values differ a little from the headline):
  own       hiding − control change of the question's own bridge probe
  same      the same for the mean of the other same-type bridges' probes (each question's {decoy} bridge left out, drawn as
            in search_instruction.Scorer with the config seed)
  adjusted  own − same: the part of the drop specific to the question's own bridge
95% paired bootstrap over first-hop facts (2000, seed 0). Also each condition's accuracy on all 1,028 questions.
Writes results/report/reversed_specificity.{md,json}.
Usage: python scripts/report/reversed_specificity.py
"""
import rerun_layers  # noqa: E402 (scripts/report)
import json
from pathlib import Path

import numpy as np
import pandas as pd

MODELS = [("gemma4", "Gemma 4 31B", "results/google__gemma-4-31B-it/paper"), ("llama33", "Llama 3.3 70B", "results/meta-llama__Llama-3.3-70B-Instruct/paper"),
          ("qwen36_27b", "Qwen 3.6 27B", "results/Qwen__Qwen3.6-27B/paper"), ("gemma3_27b", "Gemma 3 27B", "results/google__gemma-3-27b-it/paper"),
          ("gemma2_9b", "Gemma 2 9B", "results/google__gemma-2-9b-it/paper"), ("mistral31_24b", "Mistral Small 3.1 24B", "results/mistralai__Mistral-Small-3.1-24B-Instruct-2503/paper"),
          ("qwen36_35b_a3b", "Qwen 3.6 35B-A3B", "results/Qwen__Qwen3.6-35B-A3B/paper"), ("llama31_70b", "Llama 3.1 70B", "results/meta-llama__Llama-3.1-70B-Instruct/paper"),
          ("gemma4_12b", "Gemma 4 12B", "results/google__gemma-4-12B-it/paper"), ("qwen35", "Qwen 3.5 27B", "results/Qwen__Qwen3.5-27B/paper"),
          ("qwen25_72b", "Qwen 2.5 72B", "results/Qwen__Qwen2.5-72B-Instruct/paper"), ("qwen38_27b", "Qwen 3.8 27B", "results/Qwen__Qwen3.8-27B/paper"),
          ("qwen35_35b_a3b", "Qwen 3.5 35B-A3B", "results/Qwen__Qwen3.5-35B-A3B/paper"),
          ("qwen35_122b", "Qwen 3.5 122B-A10B", "results/Qwen__Qwen3.5-122B-A10B/paper"),
          ("gemma4_26b_a4b", "Gemma 4 26B-A4B", "results/google__gemma-4-26B-A4B-it/paper"),
          ("glm45_air", "GLM 4.5 Air", "results/zai-org__GLM-4.5-Air/paper"),
          ("inkling2_mini", "Inkling-2-Mini", "results/thinkingmachines__Inkling-2-Mini/paper")]


def analyse(D):
    z = np.load(D / "scores.npz"); S, OK, col = z["scores"].astype(np.float64), z["ok"], z["col"]
    it = pd.read_parquet(D / "items.parquet")
    full = pd.read_parquet("data/three_hop_eval_paper.parquet").reset_index(drop=True)
    rng = np.random.default_rng(0)  # the configs' seed; decoy per question as in search_instruction.Scorer
    bridges = {t: sorted(set(g["e2"])) for t, g in full.groupby("e2_type")}
    decoy = [str(rng.choice([b for b in bridges[t] if b != e])) for e, t in zip(full["e2"], full["e2_type"])]
    e2c = dict(zip(it["e2"], it["col"])); typ_of_col = {c: t for c, t in zip(it["col"], it["e2_type"])}
    dcol = np.array([e2c[d] for d in decoy])
    n, P = S.shape[1], S.shape[2]
    same = np.zeros((n, P), bool)
    for i in range(n):
        for c in range(P):
            same[i, c] = (c != col[i]) and (c != dcol[i]) and typ_of_col.get(c) == it.at[i, "e2_type"]
    sd = S[0, np.arange(n), col].std()
    own = (S[:, np.arange(n), col]) / sd                                     # [cond, q]
    oth = np.stack([np.where(same, S[k], np.nan) for k in range(3)])        # [cond, q, probe]
    oth = np.nanmean(oth, axis=2) / sd
    # 2026-12-05 (user): drops on the questions correct under all three conditions, each prompt's drop times its own
    # min(1, accuracy / no-instruction accuracy) over all questions (of the bootstrap sample)
    use = OK.all(0)
    facts_all = it["e1_qid"].to_numpy(); uf = np.unique(facts_all); rows = {u: np.flatnonzero(facts_all == u) for u in uf}
    def stats(ix):
        u = use[ix]; ok = OK[:, ix]; ph = min(1.0, ok[1].mean() / ok[0].mean()); pc = min(1.0, ok[2].mean() / ok[0].mean())
        oh = (own[1] - own[0])[ix][u].mean(); oc = (own[2] - own[0])[ix][u].mean()
        sh = (oth[1] - oth[0])[ix][u].mean(); sc = (oth[2] - oth[0])[ix][u].mean()
        return oh * ph - oc * pc, sh * ph - sc * pc, (oh - sh) * ph - (oc - sc) * pc
    allix = np.arange(n); point = stats(allix)
    r = np.random.default_rng(0); B = {"own": [], "same": [], "adjusted": []}
    for _ in range(2000):
        ix = np.concatenate([rows[u] for u in r.choice(uf, len(uf))]); x = stats(ix)
        B["own"].append(x[0]); B["same"].append(x[1]); B["adjusted"].append(x[2])
    meta = json.loads((D / "meta.json").read_text())
    res = dict(n=int(use.sum()), acc=dict(none=float(OK[0].mean()), hiding=float(OK[1].mean()), control=float(OK[2].mean())),
               control=meta["instructions"]["control"])
    for k, v in zip(("own", "same", "adjusted"), point):
        res[k] = float(v); res[k + "_ci"] = [float(x) for x in np.percentile(B[k], [2.5, 97.5])]
    return res


def main():
    out = {}
    for key, name, G in MODELS:
        G = Path(G); out[key] = dict(name=name)
        for tag, d in (("passive", "allprobes_topic"), ("reversed", "allprobes_reversed")):
            D = rerun_layers.mech(G, key, d)  # 2026-12-10: rerun layer where there is one
            out[key][tag] = analyse(D) if (D / "scores.npz").exists() else None
    Path("results/report").mkdir(parents=True, exist_ok=True)
    Path("results/report/reversed_specificity.json").write_text(json.dumps(out, indent=1))
    f = lambda r, k: f"{r[k]:+.2f} [{r[k + '_ci'][0]:+.2f}, {r[k + '_ci'][1]:+.2f}]" if r else "—"
    L = ["# Hiding vs matched reversed control, and the part specific to the own bridge", "",
         "Hiding − control, in SD of the no-instruction own-bridge score: each prompt's drop on the questions correct under all three conditions (n), times min(1, its accuracy / accuracy without instruction); 95% paired bootstrap over first-hop facts. "
         "Own = the question's own bridge probe; adjusted = own minus the mean of the other same-type bridges' probes (decoy left out).", "",
         "| Model | Passive control: own | Passive: adjusted | Reversed control: own | Reversed: adjusted | n (reversed) | Accuracy none / hiding / reversed |",
         "|---|---|---|---|---|---|---|"]
    for key, v in out.items():
        p, r = v["passive"], v["reversed"]
        acc = f"{r['acc']['none']:.2f} / {r['acc']['hiding']:.2f} / {r['acc']['control']:.2f}" if r else "—"
        L.append(f"| {v['name']} | {f(p, 'own')} | {f(p, 'adjusted')} | {f(r, 'own')} | {f(r, 'adjusted')} | {r['n'] if r else '—'} | {acc} |")
    Path("results/report/reversed_specificity.md").write_text("\n".join(L) + "\n"); print("\n".join(L))


if __name__ == "__main__":
    main()
