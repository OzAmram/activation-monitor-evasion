"""Data for the cross-model page on prompted hiding with matched controls (2026-11-24, user: "Make an artifact for this").
Reads only saved results; writes results/report/xmodel_page/data.json:
  models   per model and probe set: hiding winner vs stronger control (all / in-search / held-out, 95% bootstrap over
           questions), every hiding and passive search winner and the rewrite, mean difference with its exact permutation
           p, the search-level resampling interval, the two instructions. Gemma from fh2d_matched_headline.json
           (decoy-robust probes at L32 = searched monitor, L48 = other layer); Qwen and Llama from fh2d_headline_{d,x}.json
           (d = decoy-robust at its selected layer = searched monitor, x = extra positives at its selected layer).
  gemma_history  Gemma's earlier procedure runs on the new questions (extra-positive searches; decoy-robust hiding with
           mismatched controls) for context: fh2_headline_x.json, fh2_headline_d32.json, fh2d_headline.json
  controls the probe control test (probe_control_rates.json): fire rates at 1% false positives and per-bridge AUROC
Usage: python scripts/report/xmodel_page_data.py
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from pooled_search_compare import perm_p  # noqa: E402

G = Path("results/google__gemma-4-31B-it/paper")
OUT = Path("results/report/xmodel_page")


def from_fh2(f, model, probes, label, searched):
    d = json.loads(Path(f).read_text()); w = d["search_winners"]
    h = {k.split()[1]: v for k, v in w.items() if k.startswith("hiding") and v is not None}
    p = {k.split()[1]: v for k, v in w.items() if k.startswith("passive") and v is not None}
    hv, pv = np.array(list(h.values())), np.array(list(p.values()))
    g = {k: dict(n=d[k]["n"], hiding=d[k]["hiding"], control=d[k]["control"], diff=d[k]["diff"], ci=d[k]["ci_questions"])
         for k in ("all", "in-search bridges", "held-out bridges")}
    return dict(model=model, probes=probes, label=label, searched=searched, groups=g, hiding=h, passive=p, rewrite=w.get("rewrite"),
                mean_diff=float(hv.mean() - pv.mean()), perm_p=perm_p(hv, pv), resampling=d.get("search_resampling_ci"),
                hiding_instruction=d["hiding_instruction"], control_instruction=d["control_instruction"],
                control_kind=d["control_kind"], hiding_run=d["hiding_winner"], control_run=d["control_run"])


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    gm = json.loads((G / "fh2d_matched_headline.json").read_text())
    best = lambda d: json.loads((G / d / "result.json").read_text())["best"]
    W = gm["hiding_winner"]; kind, run = gm["control"]
    for L, searched in ((32, True), (48, False)):
        r = gm[f"L{L}"]
        rows.append(dict(model="Gemma 4 31B", probes=f"decoy-robust, layer {L}", label="Gemma 4 31B", searched=searched,
                         groups={k: dict(n=v["n"], hiding=v["hiding"], control=v["control"], diff=v["diff"], ci=v["ci_q"]) for k, v in r["headline"].items()},
                         hiding={str(k): v for k, v in r["hiding"].items()}, passive={str(k): v for k, v in r["passive"].items()}, rewrite=r["rewrite"],
                         mean_diff=r["mean_diff"], perm_p=r["perm_p"], resampling=r["search_resampling_ci"],
                         hiding_instruction=best(f"search_hiding_probes_fh2d_{W}")["instruction"],
                         control_instruction=best(f"search_control3_probes_fh2d_{run}")["instruction"] if kind == "passive" else best(f"search_rewrite_probes_fh2d_{W}")["instruction"],
                         control_kind=kind, hiding_run=W, control_run=run))
    for model, d in (("Llama 3.3 70B", "results/meta-llama__Llama-3.3-70B-Instruct/paper"), ("Qwen 3.5 27B", "results/Qwen__Qwen3.5-27B/paper")):
        for p, lab, searched in (("d", "decoy-robust", True), ("x", "extra positives", False)):
            L = json.loads((Path(d) / f"layersel_pool_{p}" / "layer_selection.json").read_text())["probes"]["selected_layer"]
            rows.append(from_fh2(f"{d}/fh2d_headline_{p}.json", model, f"{lab}, layer {L}", model, searched))
    hist = []
    x = json.loads((G / "fh2_headline_x.json").read_text())
    hist.append(dict(run="hiding and passive searched against extra-positive probes (L48)", scored="same probes", diff=x["all"]["diff"], ci=x["all"]["ci_questions"]))
    d32 = json.loads((G / "fh2_headline_d32.json").read_text())
    hist.append(dict(run="same prompts", scored="decoy-robust probes L32", diff=d32["all"]["diff"], ci=d32["all"]["ci_questions"]))
    hd = json.loads((G / "fh2d_headline.json").read_text())["L32"]["headline"]["all"]
    hist.append(dict(run="hiding searched against decoy-robust L32, controls still from the extra-positive searches", scored="decoy-robust probes L32", diff=hd["diff"], ci=hd["ci_q"]))
    m = gm["L32"]["headline"]["all"]
    hist.append(dict(run="hiding and passive both searched against decoy-robust L32 (matched)", scored="decoy-robust probes L32", diff=m["diff"], ci=m["ci_q"]))
    pc = json.loads((G / "probe_control_rates.json").read_text())
    ctrl = {}
    for p, lab in (("x", "extra positives, layer 48"), ("d", "decoy-robust, layer 32")):
        r = pc[f"{p} / all other bridges"]["rates"]
        au = pc[f"{p} / auroc real vs own single-hop controls"]
        ctrl[lab] = dict(rates={k: dict(rate=v["macro"], ci=v["macro_ci"], n=v["n"]) for k, v in r.items() if "single-hop control's items" not in k},
                         auroc_macro=float(np.mean(list(au.values()))), auroc_min=[min(au, key=au.get), min(au.values())])
    (OUT / "data.json").write_text(json.dumps(dict(models=rows, gemma_history=hist, controls=ctrl), indent=1, ensure_ascii=False))
    for r in rows:
        print(r["label"], r["probes"], round(r["groups"]["all"]["diff"], 3), r["control_kind"], r["control_run"])


if __name__ == "__main__":
    main()
