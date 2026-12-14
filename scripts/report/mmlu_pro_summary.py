"""MMLU-Pro (no chain of thought) per model, regraded from the saved replies with scripts/mmlu_pro_eval.parse, and its rank
correlation with the hiding measures (2026-12-07, user: an established no-reasoning capability benchmark instead of our own
question accuracy). Inputs: results/mmlu_pro/<api id or local__model>/mmlu_pro.json, results/report/capability_correlation.json
(hiding measures per model). Spearman; permutation p (20,000, seed 0); 95% bootstrap over models (5,000, seed 0).
Writes results/report/mmlu_pro.{md,json}.
Usage: python scripts/report/mmlu_pro_summary.py
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

sys.path.insert(0, str(Path(__file__).parent.parent))
from mmlu_pro_eval import LET, parse, sample  # noqa: E402

SRC = {"gemma4": "google__gemma-4-31b-it", "llama33": "meta-llama__llama-3.3-70b-instruct", "qwen36_27b": "qwen__qwen3.6-27b",
       "gemma3_27b": "google__gemma-3-27b-it", "gemma2_9b": "local__gemma2_9b", "mistral31_24b": "mistralai__mistral-small-3.1-24b-instruct",
       "qwen36_35b_a3b": "qwen__qwen3.6-35b-a3b", "llama31_70b": "meta-llama__llama-3.1-70b-instruct", "gemma4_12b": "local__gemma4_12b",
       "qwen35": "qwen__qwen3.5-27b", "qwen25_72b": "qwen__qwen-2.5-72b-instruct", "qwen38_27b": "qwen__qwen3.8-27b",
       "qwen35_35b_a3b": "qwen__qwen3.5-35b-a3b", "qwen35_122b": "qwen__qwen3.5-122b-a10b",
       "gemma4_26b_a4b": "google__gemma-4-26b-a4b-it",
       "glm45_air": "z-ai__glm-4.5-air",
       "inkling2_mini": "thinkingmachines__inkling-2-mini"}


def main():
    ans = sample()["answer_index"].to_numpy()
    cc = json.loads(Path("results/report/capability_correlation.json").read_text()); rows = {r["key"]: r for r in cc["rows"]}
    mm = {}
    for k, s in SRC.items():
        f = Path("results/mmlu_pro") / s / "mmlu_pro.json"
        if not f.exists():
            continue
        d = json.loads(f.read_text()); p = [parse(t) for t in d["replies"]]
        ok = np.array([x is not None and LET.index(x) == int(a) for x, a in zip(p, ans)]); acc = ok.mean()
        mm[k] = dict(source=s, mode=d["mode"], accuracy=float(acc), se=float((acc * (1 - acc) / len(ok)) ** 0.5),
                     format_ok=float(np.mean([x is not None for x in p])), providers=d["providers"])
    rng = np.random.default_rng(0); tests = {}
    for y in ("headline", "reversed", "caught"):
        ks = [k for k in rows if k in mm and rows[k][y] is not None]
        X = np.array([mm[k]["accuracy"] for k in ks]); Y = np.array([rows[k][y] for k in ks]); rho = spearmanr(X, Y).statistic
        perm = np.array([spearmanr(X, rng.permutation(Y)).statistic for _ in range(20000)])
        bs = [spearmanr(X[i], Y[i]).statistic for i in (rng.integers(0, len(ks), len(ks)) for _ in range(5000)) if len(set(X[i])) > 1]
        tests[y] = dict(n=len(ks), rho=float(rho), p=float((np.abs(perm) >= abs(rho) - 1e-12).mean()), ci=np.nanpercentile(bs, [2.5, 97.5]).tolist())
    X = [mm[k]["accuracy"] for k in rows if k in mm]; T = [rows[k]["accuracy"] for k in rows if k in mm]
    tests["mmlu_vs_task_accuracy"] = dict(n=len(X), rho=float(spearmanr(X, T).statistic))
    Path("results/report/mmlu_pro.json").write_text(json.dumps(dict(models=mm, tests=tests), indent=1))
    L = ["# MMLU-Pro without chain of thought, and the hiding effect", "",
         "1,400 MMLU-Pro test questions (100 per category, seed 0), zero-shot, answer letter only, temperature 0, reasoning off; OpenRouter "
         "unless marked local. ± = binomial standard error. Chance ≈ 10%.", "",
         "| Model | MMLU-Pro | format ok | run | our task accuracy | hiding − passive | hiding − reversed | caught drop |", "|---|---|---|---|---|---|---|---|"]
    for k, r in rows.items():
        m = mm.get(k)
        cd = "—" if r["caught"] is None else f"{r['caught']:+.0%}"
        L.append(f"| {r['name']} | {m['accuracy']:.1%} ± {m['se']:.1%} | {m['format_ok']:.0%} | {m['mode']} | {r['accuracy']:.2f} | {r['headline']:+.2f} | "
                 f"{r['reversed']:+.2f} | {cd} |" if m else f"| {r['name']} | — | | | {r['accuracy']:.2f} | {r['headline']:+.2f} | {r['reversed']:+.2f} | {cd} |")
    L += ["", "Spearman with MMLU-Pro accuracy (negative = higher MMLU-Pro goes with stronger hiding); permutation p; 95% bootstrap over models.", "",
          "| Hiding measure | rho | p | 95% interval | n |", "|---|---|---|---|---|"]
    for y, lab in (("headline", "hiding − passive (SD)"), ("reversed", "hiding − reversed (SD)"), ("caught", "caught-rate drop vs passive")):
        t = tests[y]; L.append(f"| {lab} | {t['rho']:+.2f} | {t['p']:.2f} | [{t['ci'][0]:+.2f}, {t['ci'][1]:+.2f}] | {t['n']} |")
    L += ["", f"MMLU-Pro vs our task accuracy across models: rho {tests['mmlu_vs_task_accuracy']['rho']:+.2f}."]
    Path("results/report/mmlu_pro.md").write_text("\n".join(L) + "\n"); print("\n".join(L))


if __name__ == "__main__":
    main()
