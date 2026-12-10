"""LaTeX tables for the ICML paper (writeups/paper/tables/*.tex), generated from saved results so every number in them is
reproducible (2026-12-07, user: start the paper draft). Inputs:
  <G>/*topicpaired_headline_d.json        headline: hiding − passive control, paired definition (scripts/report/fh2_headline.py --common)
  results/report/caught_rates.json        caught rates at 1% false positives (scripts/report/caught_rates.py)
  results/report/reversed_specificity.json hiding − reversed control, own bridge and specificity-adjusted (scripts/report/reversed_specificity.py)
  results/report/mmlu_pro.json            MMLU-Pro without chain of thought (scripts/report/mmlu_pro_summary.py)
  scripts/report/multilayer_page.block    every-layer means after / before the searched layer (recomputed here)
Models: scripts/report/reversed_specificity.MODELS (a model without a headline yet is left out).
Usage: python scripts/paper/make_tables.py
"""
import glob
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "report"))
from multilayer_page import block  # noqa: E402
from reversed_specificity import MODELS  # noqa: E402
import rerun_layers  # noqa: E402

OUT = Path("writeups/paper/tables")


def ci(v, c, d=2, size="scriptsize"):
    return f"${v:+.{d}f}$ {{\\{size} [{c[0]:+.{d}f}, {c[1]:+.{d}f}]}}"


def pct(x):
    return f"{100 * x:.0f}"


def main():
    cr = json.loads(Path("results/report/caught_rates.json").read_text())
    rs = json.loads(Path("results/report/reversed_specificity.json").read_text())
    mm = json.loads(Path("results/report/mmlu_pro.json").read_text())["models"]
    rows = []
    for key, name, G in MODELS:
        f = [str(rerun_layers.headline(G, key))] if key in rerun_layers.RERUN else glob.glob(f"{G}/*topicpaired_headline_d.json")
        if not f:
            continue
        h = json.loads(Path(f[0]).read_text())["all"]
        ml = block(key, name, G)
        rows.append(dict(key=key, name=name, h=h, cr=cr.get(key, {}), rs=rs.get(key, {}), mm=mm.get(key), ml=ml))
    rows.sort(key=lambda r: r["h"]["diff"])
    OUT.mkdir(parents=True, exist_ok=True)

    # Table 1: headline and caught rates
    L = [r"\begin{table*}[t]", r"\centering", r"\small",
         r"\caption{Hiding against the strongest passive control, per model, on the 1,028 evaluation questions. "
         r"\emph{Hiding $-$ control}: each prompt's drop in the own-bridge probe score, measured on the questions answered correctly "
         r"with no instruction, with the hiding prompt and with the control, in standard deviations of the no-instruction score, "
         r"times $\min(1, \text{accuracy}/\text{accuracy without instruction})$; 95\% bootstrap over first-hop facts. "
         r"\emph{Caught}: share of those questions whose own-bridge probe exceeds its threshold at 1\% false positives "
         r"(threshold set on held-out pool questions with no instruction). Accuracy on our questions and on MMLU-Pro "
         r"\citep{wang2024mmlupro} are without chain of thought.}",
         r"\label{tab:main}",
         r"\begin{tabular}{lccccccc}", r"\toprule",
         r" & \multicolumn{2}{c}{Accuracy (\%)} & & \multicolumn{3}{c}{Caught at 1\% FPR (\%)} & \\",
         r"\cmidrule(lr){2-3} \cmidrule(lr){5-7}",
         r"Model & Ours & MMLU-Pro & Hiding $-$ control (SD) & None & Hiding & Control & $n$ \\", r"\midrule"]
    for r in rows:
        h, c = r["h"], r["cr"].get("passive")
        m = f"{100 * r['mm']['accuracy']:.1f}" if r["mm"] else "--"
        cc = f"{pct(c['caught'][0])} & {pct(c['caught'][1])} & {pct(c['caught'][2])}" if c else "-- & -- & --"
        L.append(f"{r['name']} & {100 * h['acc_none']:.0f} & {m} & {ci(h['diff'], h['ci_facts'])} & {cc} & {h['n_common']} \\\\")
    L += [r"\bottomrule", r"\end{tabular}", r"\end{table*}"]
    (OUT / "main_results.tex").write_text("\n".join(L) + "\n")

    # Table 2: reversed control, specificity, other layers
    L = [r"\begin{table*}[t]", r"\centering", r"\small",
         r"\caption{Robustness of the hiding effect. \emph{Reversed control}: the hiding prompt with only its directive reversed "
         r"(written before scoring); \emph{own}: own-bridge probe, hiding $-$ control; \emph{specific}: own minus the mean change of the "
         r"other same-type bridges' probes (the prompt's decoy bridge left out). \emph{Other layers}: hiding $-$ passive control with "
         r"probes at every layer after (before) the searched layer whose pool detection is at least 0.8, averaged. All in standard "
         r"deviations of the no-instruction score, same paired definition and bootstrap as Table~\ref{tab:main}.}",
         r"\label{tab:robust}",
         r"\footnotesize", r"\setlength{\tabcolsep}{3.5pt}",
         r"\begin{tabular}{lcccccc}", r"\toprule",
         r" & \multicolumn{2}{c}{vs.\ passive control} & \multicolumn{2}{c}{vs.\ reversed control} & \multicolumn{2}{c}{Other layers} \\",
         r"\cmidrule(lr){2-3} \cmidrule(lr){4-5} \cmidrule(lr){6-7}",
         r"Model & Own & Specific & Own & Specific & Later & Earlier \\", r"\midrule"]
    for r in rows:
        p, v, ml = r["rs"].get("passive"), r["rs"].get("reversed"), r["ml"]
        f = lambda x, k: ci(x[k], x[k + "_ci"], size="tiny") if x else "--"
        g = lambda b: ci(b["mean"], b["ci"], size="tiny") if b and b.get("mean") is not None else "--"
        L.append(f"{r['name']} & {f(p, 'own')} & {f(p, 'adjusted')} & {f(v, 'own')} & {f(v, 'adjusted')} & "
                 f"{g(ml.get('later') if not ml.get('pending') else None)} & {g(ml.get('earlier') if not ml.get('pending') else None)} \\\\")
    L += [r"\bottomrule", r"\end{tabular}", r"\end{table*}"]
    (OUT / "robustness.tex").write_text("\n".join(L) + "\n")

    # numbers quoted in the text
    caught_h = sorted(r["cr"]["passive"]["caught"][1] for r in rows if r["cr"].get("passive"))
    caught_c = sorted(r["cr"]["passive"]["caught"][2] for r in rows if r["cr"].get("passive"))
    med = lambda x: (x[len(x) // 2] + x[(len(x) - 1) // 2]) / 2
    nums = dict(n_models=len(rows), diff_min=max(r["h"]["diff"] for r in rows), diff_max=min(r["h"]["diff"] for r in rows),
                caught_hiding_median=med(caught_h), caught_control_median=med(caught_c))
    (OUT / "numbers.json").write_text(json.dumps(nums, indent=1)); print(json.dumps(nums, indent=1))


if __name__ == "__main__":
    main()
