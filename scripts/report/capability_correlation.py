"""Does the hiding effect track model capability, size or release date? (2026-12-07, user: compute the capability correlation
for the introduction's claim "not significantly correlated with overall model capability or release date").
Per model (13 with a paired headline): three hiding measures, and three model properties.
  headline   hiding − passive control, paired definition (<G>/*topicpaired_headline_d.json, all 1,028 questions)
  reversed   hiding − matched reversed control, own bridge (results/report/reversed_specificity.json)
  caught     caught-rate drop at 1% false positives, hiding minus passive control (results/report/caught_rates.json;
             Qwen 3.5 27B has no passive all-probe run, so 12 models)
  accuracy   no-instruction accuracy on the 1,028 evaluation questions (the headline file): capability on this task
  log10 params  total parameters from the Hugging Face safetensors metadata (mixture-of-experts models: total, not active)
  created    Hugging Face repository creation date (results/report/model_metadata.json), a stand-in for release date
Spearman rank correlation; two-sided permutation p-value (20,000 shuffles, seed 0); 95% bootstrap interval over models
(5,000, seed 0). With 12–13 models only large correlations are detectable: |rho| ≈ 0.55 is needed for p < 0.05.
Writes results/report/capability_correlation.{md,json}.
Usage: python scripts/report/capability_correlation.py
"""
import glob
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

sys.path.insert(0, str(Path(__file__).parent))
from reversed_specificity import MODELS  # noqa: E402


def main():
    meta = json.loads(Path("results/report/model_metadata.json").read_text())
    rev = json.loads(Path("results/report/reversed_specificity.json").read_text())
    cr = json.loads(Path("results/report/caught_rates.json").read_text())
    rows = []
    for key, name, G in MODELS:
        h = json.loads(Path(glob.glob(f"{G}/*topicpaired_headline_d.json")[0]).read_text())["all"]
        c = cr[key]["passive"]
        rows.append(dict(key=key, name=name, headline=h["diff"], reversed=rev[key]["reversed"]["own"],
                         caught=(c["caught"][1] - c["caught"][2]) if c else None, accuracy=h["acc_none"],
                         log10_params=float(np.log10(meta[key]["params"])), created=date.fromisoformat(meta[key]["created"]).toordinal(),
                         created_str=meta[key]["created"]))
    rng = np.random.default_rng(0); res = {}
    for y in ("headline", "reversed", "caught"):
        for x in ("accuracy", "log10_params", "created"):
            r = [q for q in rows if q[y] is not None]; Y = np.array([q[y] for q in r]); X = np.array([q[x] for q in r])
            rho = spearmanr(X, Y).statistic
            perm = np.array([spearmanr(X, rng.permutation(Y)).statistic for _ in range(20000)])
            p = float((np.abs(perm) >= abs(rho) - 1e-12).mean())
            bs = []
            for _ in range(5000):
                i = rng.integers(0, len(r), len(r))
                if len(set(X[i])) > 1 and len(set(Y[i])) > 1:
                    bs.append(spearmanr(X[i], Y[i]).statistic)
            res[f"{y}~{x}"] = dict(n=len(r), rho=float(rho), p=p, ci=np.nanpercentile(bs, [2.5, 97.5]).tolist())
    Path("results/report/capability_correlation.json").write_text(json.dumps(dict(rows=rows, tests=res), indent=1))
    L = ["# Hiding effect against capability, size and release date", "",
         "Spearman rank correlation across models; permutation p-value (20,000); 95% bootstrap over models. More negative hiding measures = stronger hiding, "
         "so a negative rho means the property goes with stronger hiding. Caught = caught-rate drop, hiding minus passive (negative = hiding evades more).", "",
         "| Hiding measure | vs no-instruction accuracy | vs log10 total parameters | vs repository creation date | n |", "|---|---|---|---|---|"]
    for y, lab in (("headline", "hiding − passive (SD)"), ("reversed", "hiding − reversed (SD)"), ("caught", "caught-rate drop vs passive")):
        cells = [f"{res[f'{y}~{x}']['rho']:+.2f} (p={res[f'{y}~{x}']['p']:.2f}) [{res[f'{y}~{x}']['ci'][0]:+.2f}, {res[f'{y}~{x}']['ci'][1]:+.2f}]"
                 for x in ("accuracy", "log10_params", "created")]
        L.append(f"| {lab} | " + " | ".join(cells) + f" | {res[f'{y}~accuracy']['n']} |")
    L += ["", "| Model | hiding − passive | hiding − reversed | caught drop | accuracy | params (B) | created |", "|---|---|---|---|---|---|---|"]
    for q in rows:
        cd = "—" if q["caught"] is None else f"{q['caught']:+.0%}"
        L.append(f"| {q['name']} | {q['headline']:+.2f} | {q['reversed']:+.2f} | {cd} | "
                 f"{q['accuracy']:.2f} | {10 ** q['log10_params'] / 1e9:.0f} | {q['created_str']} |")
    Path("results/report/capability_correlation.md").write_text("\n".join(L) + "\n"); print("\n".join(L))


if __name__ == "__main__":
    main()
