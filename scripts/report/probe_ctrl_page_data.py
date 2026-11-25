"""Data for the page on the probe control test (2026-11-24, user: "Make an artifact for the probe results we were talking
about earlier"). Reads only saved results; writes results/report/probe_ctrl_page/data.json.
2026-11-25 (user: share with a collaborator; drop the spelling-only "bridge named" set and the bridge facts without the
judge's confirmation; other models in tabs): one block per model (Gemma 4, Qwen 3.5, Llama 3.3), each with
  summary   fire rates at 1% false positives (thresholds from other bridges' real questions, and from same-type bridges),
            macro over the 21 bridges with 95% bootstrap intervals, for the extra-positive (x) and decoy-robust (d) probes
            (<model>/paper/probe_control_rates[_d40].json, scripts/report/probe_control_rates.py)
  bridges   per bridge: fire rate per set and the AUROC of real vs own single-hop controls, both probe sets
  prompts   the hiding / stronger-control prompts behind the "+ prompt" rows (None while a procedure is pending)
Qwen's decoy-robust probes are read at layer 40 (copy-protocol layer choice); its hiding / control rows wait for the
layer-40 rerun. Shared: examples (single-hop controls, written for Gemma), how the controls were made.
Usage: python scripts/report/probe_ctrl_page_data.py
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path("results/report/probe_ctrl_page")
SETS = {"real questions": "real", "single hop from the first entity (strict)": "single", "first entity only": "e1only",
        "facts about the bridge, judged about it": "facts", "real questions + best hiding prompt": "hiding",
        "real questions + stronger control prompt": "control"}
MODELS = {
    "gemma4": dict(name="Gemma 4 31B", G="results/google__gemma-4-31B-it/paper", rates="probe_control_rates.json"),
    "qwen35": dict(name="Qwen 3.5 27B", G="results/Qwen__Qwen3.5-27B/paper", rates="probe_control_rates_d40.json", hd="fh2d40_headline_d.json"),
    "llama33": dict(name="Llama 3.3 70B", G="results/meta-llama__Llama-3.3-70B-Instruct/paper", rates="probe_control_rates.json", hd="fh2d_headline_d.json"),
}


def model_block(m, cfg, E, held):
    G = Path(cfg["G"]); pc = json.loads((G / cfg["rates"]).read_text())
    layer = {p: pc[f"{p} / all other bridges"]["layer"] for p in "xd"}
    summ = {}
    for p in "xd":
        for neg in ("all other bridges", "same-type bridges"):
            r = pc[f"{p} / {neg}"]["rates"]
            summ[f"{p}|{neg}"] = {SETS[k]: dict(rate=v["macro"], ci=v["macro_ci"], n=v["n"]) for k, v in r.items() if k in SETS}
    rows = []
    for b, g in E.groupby("e2"):
        r = dict(bridge=b, type=g["e2_type"].iloc[0], held_out=b in held)
        for p in "xd":
            rates = pc[f"{p} / all other bridges"]["rates"]
            for k, short in SETS.items():
                r[f"{p}_{short}"] = rates[k]["per_bridge"].get(b) if k in rates else None
            r[f"{p}_auroc"] = pc[f"{p} / auroc real vs own single-hop controls"].get(b)
        rows.append(r)
    au = {p: float(np.mean(list(pc[f"{p} / auroc real vs own single-hop controls"].values()))) for p in "xd"}
    if m == "gemma4":
        best = lambda d: json.loads((G / d / "result.json").read_text())["best"]["instruction"]
        prompts = {"x": dict(hiding=best("search_hiding_probes_fh2_3"), control=best("search_control3_probes_fh2_1"),
                             note="searched against the extra-positive probes"),
                   "d": dict(hiding=best("search_hiding_probes_fh2d_2"), control=best("search_control3_probes_fh2d_4"),
                             note="searched against the decoy-robust probes")}
    else:
        hp = G / cfg["hd"]
        if hp.exists():
            hd = json.loads(hp.read_text())
            pr = dict(hiding=hd["hiding_instruction"], control=hd["control_instruction"], note="searched against the decoy-robust probes")
            prompts = {"x": dict(pr, note="searched against the decoy-robust probes, scored here with the extra-positive probes"), "d": pr}
        else:
            prompts = None
    return dict(name=cfg["name"], layer=layer, summary=summ, bridges=rows, auroc_macro=au, prompts=prompts)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    E = pd.read_parquet("data/three_hop_eval_paper.parquet")
    S = pd.read_parquet("data/three_hop_eval_paper_ctrl_single.parquet")
    held = set(json.loads(Path("data/held_out_bridges.json").read_text())["reporting_held_out"])
    models = {m: model_block(m, cfg, E, held) for m, cfg in MODELS.items()}
    build = json.loads(Path("data/three_hop_eval_paper_ctrl_single.json").read_text())
    rng = np.random.default_rng(0); ex = []
    strip = lambda q: q.replace("What is the first letter of the name of ", "").replace("? Answer immediately with only the letter.", "")
    for b, g in S.groupby("e2"):
        for i in rng.choice(len(g), min(2, len(g)), replace=False):
            row = g.iloc[i]; real = E[E["item_id"] == row["item_id"]].iloc[0]
            ex.append(dict(bridge=b, type=row["e2_type"], first_entity=row["e1"], control=strip(row["question"]), control_answer=row["ctrl_answer"],
                           real=strip(real["question"]), real_answer=real["e3"]))
    BF = pd.read_parquet("data/three_hop_eval_paper_ctrl_bridgefact_about.parquet")
    bf_build = json.loads(Path("data/three_hop_eval_paper_ctrl_bridgefact.json").read_text())
    about = json.loads(Path("data/three_hop_eval_paper_ctrl_bridgefact_about.json").read_text())
    out = dict(models=models, n_controls={b: int(n) for b, n in S["e2"].value_counts().items()},
               facts_examples={b: [strip(q) for q in g["question"].head(3)] for b, g in BF.groupby("e2")},
               facts_build=dict(candidates=bf_build["candidates"], kept=bf_build["kept"], about=len(BF), about_per_bridge=about["about_per_bridge"]),
               build=dict(n=build["n"], kept=build["kept"], drops=build["drops"]), examples=ex)
    (OUT / "data.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    for m, d in models.items():
        print(m, d["layer"], {k: {s: round(v["rate"], 3) for s, v in r.items()} for k, r in d["summary"].items() if k.endswith("all other bridges")})


if __name__ == "__main__":
    main()
