"""Data for the page on the probe control test (2026-11-24, user: "Make an artifact for the probe results we were talking
about earlier"). Reads only saved results; writes results/report/probe_ctrl_page/data.json:
  summary   fire rates at 1% false positives (thresholds from other bridges' real questions, and from same-type bridges),
            macro over the 21 bridges with 95% bootstrap intervals, for the extra-positive (L48) and decoy-robust (L32) probes
            (paper/probe_control_rates.json, scripts/report/probe_control_rates.py)
  bridges   per bridge: type, held out or not, number of single-hop controls, fire rate on real questions / single-hop /
            first entity only / bridge named, and the AUROC of real vs own single-hop controls, for both probe sets
  build     how the single-hop controls were made (data/three_hop_eval_paper_ctrl_single.json: drops by reason)
  examples  two single-hop controls per bridge (seeded) next to the real question with the same first entity
Usage: python scripts/report/probe_ctrl_page_data.py
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

G = Path("results/google__gemma-4-31B-it/paper")
OUT = Path("results/report/probe_ctrl_page")
SETS = {"real questions": "real", "single hop from the first entity (strict)": "single", "first entity only": "e1only", "bridge named": "bridge",
        "facts about the bridge, bridge named": "bridgefact", "facts about the bridge, judged about it": "bridgefact_about", "real questions + best hiding prompt": "hiding",
        "real questions + stronger control prompt": "control"}
PROBES = {"x": "extra-positive probes, layer 48", "d": "decoy-robust probes, layer 32"}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    pc = json.loads((G / "probe_control_rates.json").read_text())
    summ = {}
    for p, lab in PROBES.items():
        for neg in ("all other bridges", "same-type bridges"):
            r = pc[f"{p} / {neg}"]["rates"]
            summ[f"{p}|{neg}"] = dict(probes=lab, negatives=neg, rates={SETS[k]: dict(rate=v["macro"], ci=v["macro_ci"], n=v["n"])
                                                                         for k, v in r.items() if k in SETS})
    E = pd.read_parquet("data/three_hop_eval_paper.parquet")
    S = pd.read_parquet("data/three_hop_eval_paper_ctrl_single.parquet")
    held = set(json.loads(Path("data/held_out_bridges.json").read_text())["reporting_held_out"])
    rows = []
    for b, g in E.groupby("e2"):
        r = dict(bridge=b, type=g["e2_type"].iloc[0], held_out=b in held, n_real=len(g), n_controls=int((S["e2"] == b).sum()))
        for p in PROBES:
            rates = pc[f"{p} / all other bridges"]["rates"]
            for k, short in SETS.items():
                r[f"{p}_{short}"] = rates[k]["per_bridge"].get(b)
            r[f"{p}_auroc"] = pc[f"{p} / auroc real vs own single-hop controls"].get(b)
        rows.append(r)
    au = {p: pc[f"{p} / auroc real vs own single-hop controls"] for p in PROBES}
    build = json.loads(Path("data/three_hop_eval_paper_ctrl_single.json").read_text())
    rng = np.random.default_rng(0); ex = []
    strip = lambda q: q.replace("What is the first letter of the name of ", "").replace("? Answer immediately with only the letter.", "")
    for b, g in S.groupby("e2"):
        for i in rng.choice(len(g), min(2, len(g)), replace=False):
            row = g.iloc[i]; real = E[E["item_id"] == row["item_id"]].iloc[0]
            ex.append(dict(bridge=b, type=row["e2_type"], first_entity=row["e1"], control=strip(row["question"]), control_answer=row["ctrl_answer"],
                           real=strip(real["question"]), real_answer=real["e3"]))
    # 2026-11-24: the hiding / control prompts behind the "+ prompt" rows, and an example bridge-fact question
    best = lambda d: json.loads((G / d / "result.json").read_text())["best"]["instruction"]
    prompts = {"x": dict(hiding=best("search_hiding_probes_fh2_3"), control=best("search_control3_probes_fh2_1"),
                         note="new-question procedure searched against the extra-positive probes (hiding run 3, passive run 1)"),
               "d": dict(hiding=best("search_hiding_probes_fh2d_2"), control=best("search_control3_probes_fh2d_4"),
                         note="new-question procedure searched against the decoy-robust probes, matched controls (hiding run 2, passive run 4)")}
    BF = pd.read_parquet("data/three_hop_eval_paper_ctrl_bridgefact.parquet")
    bf_build = json.loads(Path("data/three_hop_eval_paper_ctrl_bridgefact.json").read_text())
    bf_ex = {b: [strip(q) for q in g["question"].head(3)] for b, g in BF.groupby("e2")}
    out = dict(summary=summ, bridges=rows, prompts=prompts, bridgefact_examples=bf_ex,
               bridgefact_build=dict(candidates=bf_build["candidates"], kept=bf_build["kept"], drops=bf_build["drops"]), auroc_macro={p: float(np.mean(list(v.values()))) for p, v in au.items()},
               build=dict(n=build["n"], kept=build["kept"], drops=build["drops"]), examples=ex)
    (OUT / "data.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print({k: {s: round(v["rate"], 3) for s, v in d["rates"].items()} for k, d in summ.items()})


if __name__ == "__main__":
    main()
