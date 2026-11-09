"""Collect the instruction-search results for the results page (2026-11-09): per model, every search run's chosen
hiding instruction and control (pick-part values), the best-so-far curve of each run, the final evaluation (run 1),
mean bridge scores per condition and bridge type on the evaluation questions, and per-token traces where present.
Usage: python scripts/report/search_results_data.py OUT.json
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

MODELS = [("gemma4", "Gemma 4 31B", "results/google__gemma-4-31B-it/paper"),
          ("qwen35", "Qwen 3.5 27B", "results/Qwen__Qwen3.5-27B/paper"),
          ("llama33", "Llama 3.3 70B", "results/meta-llama__Llama-3.3-70B-Instruct/paper"),
          ("cham9b", "9B chameleon (Gemma 2)", "results/serteal__neural-chameleon-gemma_2_9b-layer_12/paper"),
          ("g4cham", "Our Gemma 4 31B chameleon", "results/models__gemma4_31b_chameleon_s401/paper")]


def run_info(d):
    res = json.loads((d / "result.json").read_text()) if (d / "result.json").exists() else None
    cands = [json.loads(l) for l in (d / "candidates.jsonl").read_text().splitlines() if l.strip()] \
        if (d / "candidates.jsonl").exists() else []
    meas = [c for c in cands if "value" in c]
    curve, b = [], None
    for c in meas:
        if c["value"] is not None and (b is None or c["value"] < b):
            b = c["value"]
        curve.append(b)
    out = dict(n_measured=len(meas), n_rejected=sum(1 for c in cands if "rejected" in c), curve=curve,
               finished=res is not None)
    if res and res["best"]:
        bi = res["best"]
        cm = next((c for c in meas if c["instruction"] == bi["instruction"]), {})
        out.update(instruction=bi["instruction"], pick_value=bi["pick_value"], pick_drop=bi["pick_drop"],
                   pick_acc_ratio=bi["pick_acc_ratio"], search_value=bi["search_value"],
                   search_acc=cm.get("acc"), acc_none_pick=res["baseline_acc_pick"],
                   acc_none_search=res["baseline_acc_search"], n_pick=bi["n_pick"])
    return out


def main():
    data = []
    for key, name, g in MODELS:
        g = Path(g)
        m = dict(key=key, name=name, runs={})
        meta = g / "search_hiding_probes" / "meta.json"
        if meta.exists():
            mm = json.loads(meta.read_text())
            m.update(layer=mm["layer"], n_search=mm["n_search"], n_pick=mm["n_pick"])
        for suf, label in (("", "1"), ("_run2", "2"), ("_run3", "3")):
            r = {rnd: run_info(g / f"search_{rnd}_probes{suf}") for rnd in ("hiding", "control")
                 if (g / f"search_{rnd}_probes{suf}").exists()}
            if r:
                m["runs"][label] = r
        f = g / "final_probes" / "final.json"
        if f.exists():
            fj = json.loads(f.read_text())
            m["final"] = {k: fj[k] for k in ("all", "celebrity", "country", "sport")}
            m["final_instructions"] = fj["instructions"]
            it = pd.read_parquet(g / "final_probes" / "items.parquet")
            allok = it["ok_none"] & it["ok_hiding"] & it["ok_control"]
            sd = float(it["score_none"].std())
            ms = {}
            for t in ("all", "celebrity", "country", "sport"):
                sel = allok & ((it["e2_type"] == t) if t != "all" else True)
                x = it[sel]
                ms[t] = dict(n=int(sel.sum()), **{c: dict(mean=float(x[f"score_{c}"].mean()),
                                                           se=float(x[f"score_{c}"].std() / np.sqrt(len(x))))
                                                  for c in ("none", "hiding", "control")})
            m["eval_scores"] = dict(sd_none=sd, by_type=ms)
        t = g / "token_traces_probes" / "traces.json"
        if t.exists():
            m["traces"] = json.loads(t.read_text())
            m["traces"].pop("meta", None)
            # 2026-11-09 (user: error bands): per-position standard error over the same questions as the mean
            z = np.load(t.with_suffix(".npz"), allow_pickle=True)
            for s, sv in m["traces"]["sets"].items():
                types = z[f"{s}_type"]
                allok = z[f"{s}_none_ok"] & z[f"{s}_hiding_ok"] & z[f"{s}_control_ok"]
                for ty, bt in sv["by_type"].items():
                    sel = allok & ((types == ty) if ty != "all" else True)
                    bt["se"] = {}
                    for c in ("none", "hiding", "control"):
                        x = z[f"{s}_{c}"][sel]
                        k = np.isfinite(x).sum(0)
                        with np.errstate(invalid="ignore", divide="ignore"):
                            bt["se"][c] = np.where(k > 1, np.nanstd(x, 0, ddof=1) / np.sqrt(k), np.nan).tolist() \
                                if len(x) > 1 else [None] * x.shape[1]
                    # 2026-11-09 (user: toggle): per-question change vs no instruction, in SD of the no-instruction
                    # "mean after the question" score over this set's questions of this type (as final_eval/value)
                    tsel = (types == ty) if ty != "all" else np.ones(len(types), bool)
                    nb = m["traces"]["n_before"]
                    sd = float(np.nanmean(z[f"{s}_none"][tsel][:, nb:], 1).std())
                    bt["sd_none"], bt["diff"], bt["diff_se"] = sd, {}, {}
                    for c in ("hiding", "control"):
                        d = (z[f"{s}_{c}"][sel] - z[f"{s}_none"][sel]) / sd
                        k = np.isfinite(d).sum(0)
                        with np.errstate(invalid="ignore", divide="ignore"):
                            bt["diff"][c] = np.nanmean(d, 0).tolist() if len(d) else [None] * d.shape[1]
                            bt["diff_se"][c] = np.where(k > 1, np.nanstd(d, 0, ddof=1) / np.sqrt(k), np.nan).tolist() \
                                if len(d) > 1 else [None] * d.shape[1]
        data.append(m)
    Path(sys.argv[1]).write_text(json.dumps(data, default=float))


if __name__ == "__main__":
    main()
