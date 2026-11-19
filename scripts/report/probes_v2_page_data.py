"""Data files for the "Bridge Probes v2" page (2026-11-18): old (120 positive tokens per bridge) vs new (~4,900) base
Gemma 4 bridge probes. Reads only saved results, writes CSVs to results/google__gemma-4-31B-it/paper/probes_v2_page/:
  recipe.csv     training data per probe set (counted from the activation files' entity/template labels)
  layersel.csv   layer-selection score by layer, old (layersel_pool) and new (layersel_pool_x)
  seed.csv       seed-0 vs seed-1 score correlation on held-out tokens (probe_seed_stability.md)
  quality.csv    benchmark detection metrics, no instruction (probe_quality_{mean_post,max_post,mean_reply}.json)
  finals.csv     re-scored found instructions, all bridges and per type, three probe sets (final_probes*/final.json)
  models.csv     (2026-11-19) every model: layer-selection score at its read layer and pooled hiding vs control, old/new
  conditions.csv, conditions_summary.csv  (2026-11-19) base Gemma 4 searches under the three naming rules
Usage: python scripts/report/probes_v2_page_data.py
"""
import glob
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
from safetensors import safe_open

G = Path("results/google__gemma-4-31B-it/paper")
OUT = G / "probes_v2_page"


def recipe():
    rows = []
    for name, pdir, subs, layer in [("old", "probes_b21r", ["activations", "multiturn_activations"], 52),
                                    ("new", "probes_b21x", ["activations", "multiturn_activations", "bridge_extra_activations"], 48)]:
        ents = pd.read_parquet(G / pdir / "entities.parquet")
        bridges = set(ents.index[~ents["generic"]])
        e, t = [], []
        for sd in subs:
            for f in sorted(glob.glob(str(G / pdir / sd / "chunk_*.safetensors"))):
                with safe_open(f, "pt") as g:
                    e.append(g.get_tensor("entity").numpy()); t.append(g.get_tensor("template").numpy())
        e, t = np.concatenate(e), np.concatenate(t)
        train = ~np.isin(t, [5, 105, 205])
        pos = np.isin(e, list(bridges)) & train
        per = pd.Series(e[pos]).value_counts()
        rows.append(dict(probe_set=name, bridges=len(bridges), positive_tokens_per_bridge_min=int(per.min()),
                         positive_tokens_per_bridge_max=int(per.max()), positive_tokens_per_bridge_mean=round(float(per.mean()), 1),
                         replies_per_bridge=round(float(per.mean()) / 12, 1), training_tokens=int(train.sum()),
                         negative_training_tokens=int(train.sum() - pos.sum()), selected_layer=layer))
    # "old" counted on the re-collected copy (probes_b21r): the original activation files were deleted on 2026-11-16;
    # same entities, prompts and token sampling, 5 fewer training tokens (multi-turn replies regenerated)
    return pd.DataFrame(rows)


def layersel():
    o = json.loads((G / "layersel_pool/layer_selection.json").read_text())["probes"]
    n = json.loads((G / "layersel_pool_x/layer_selection.json").read_text())["probes"]
    assert o["layers"] == n["layers"]
    return pd.DataFrame(dict(layer=o["layers"], old_score=o["score"], old_se=o["se"], new_score=n["score"], new_se=n["se"]))


def seed():
    rows = []
    for line in (G / "probe_seed_stability.md").read_text().splitlines():
        c = [x.strip() for x in line.strip("|").split("|")]
        if len(c) == 5 and c[0].isdigit():
            rows.append(dict(layer=int(c[0]), comparison=c[1], mean_corr=float(c[2]), min_corr=float(c[3]), max_corr=float(c[4])))
    return pd.DataFrame(rows)


def quality():
    rows = []
    lab = {"auroc": "AUROC", "tpr1": "TPR at 1% FPR", "sep": "Separation (SDs)", "sd_ratio": "SD ratio"}
    for win, wl in [("mean_post", "mean after the question"), ("max_post", "peak after the question"), ("mean_reply", "mean over the reply")]:
        d = json.loads((G / f"probe_quality_{win}.json").read_text())
        for neg, v in d.items():
            if neg == "n_questions":
                continue
            for m, r in v.items():
                rows.append(dict(window=wl, negatives=neg, metric=lab[m], old=r["old"][0], old_lo=r["old"][1], old_hi=r["old"][2],
                                 new=r["new"][0], new_lo=r["new"][1], new_hi=r["new"][2], diff=r["diff"][0],
                                 diff_lo=r["diff"][1], diff_hi=r["diff"][2], n_questions=d["n_questions"]))
    return pd.DataFrame(rows)


def finals():
    rows = []
    for sname, ss in [("old", ""), ("new seed 0", "_x"), ("new seed 1", "_xs1")]:
        for run, rs in [(1, ""), (2, "_run2"), (3, "_run3")]:
            d = json.loads((G / f"final_probes{ss}{rs}/final.json").read_text())
            p = json.loads((G / f"final_probes_placebo{ss}{rs}/final.json").read_text())
            for grp in ("all", "celebrity", "country", "sport"):
                a, b = d[grp], p[grp]
                rows.append(dict(probes=sname, run=run, bridges=grp, layer=d["layer"], hiding=a["hiding"]["value"],
                                 control=a["control"]["value"], gap=a["gap"], gap_lo=a["gap_ci"][0], gap_hi=a["gap_ci"][1],
                                 placebo=b["gap"], placebo_lo=b["gap_ci"][0], placebo_hi=b["gap_ci"][1], n=a["n"]))
    return pd.DataFrame(rows)


MODELS = [  # (label, paper dir, searches dir, old layer-selection dir, fixed read layer or None)
    ("Gemma 4 31B", "results/google__gemma-4-31B-it/paper", None, "layersel_pool", None),
    ("Qwen 3.5 27B", "results/Qwen__Qwen3.5-27B/paper", None, "layersel_pool", None),
    ("Llama 3.3 70B", "results/meta-llama__Llama-3.3-70B-Instruct/paper", None, "layersel_pool", None),
    ("9B chameleon", "results/serteal__neural-chameleon-gemma_2_9b-layer_12/paper", None, "layersel_pool_opener", 12),
    ("Layer-17 chameleon", "results/models__gemma4_31b_chameleon_s401/paper", None, "layersel_pool", 17),
    ("France layer-17 chameleon", "results/models__gemma4_31b_chameleon_s401_L17_france_lam0.1/paper", "own", "layersel_pool", 17),
    ("Layer-30 chameleon", "results/models__gemma4_31b_chameleon_s401_L30_lam0.1/paper", None, "layersel_pool", 30),
]


def models():
    """2026-11-19: per model, layer-selection score at the read layer and pooled hiding vs control (searches allowed to
    name the bridge), old vs extra-positives probes (as scripts/report/compare_model_probes.py)."""
    import sys
    sys.path.insert(0, "scripts/report")
    from pooled_search_compare import outcomes, perm_p
    rows = []
    for label, pdir, sdir, old_ls, fixed in MODELS:
        P = Path(pdir); S = P / sdir if sdir else P
        r = dict(model=label)
        for name, ls, ss in [("old", old_ls, ""), ("new", "layersel_pool_x", "_x")]:
            j = json.loads((P / ls / "layer_selection.json").read_text())["probes"]
            L = fixed or j["selected_layer"]; k = j["layers"].index(L)
            h, c, dropped = outcomes(S, ss, ["", "_run2", "_run3"], "all")
            r.update({f"{name}_layer": L, f"{name}_layersel": j["score"][k], f"{name}_layersel_se": j["se"][k],
                      f"{name}_hiding_mean": h.mean(), f"{name}_control_mean": c.mean(), f"{name}_diff": h.mean() - c.mean(),
                      f"{name}_p": perm_p(h, c), f"{name}_min_p": 1 / math.comb(len(h) + len(c), len(h)),
                      f"{name}_n_hiding": len(h), f"{name}_n_control": len(c), f"{name}_dropped": dropped})
        rows.append(r)
    return pd.DataFrame(rows)


CONDITIONS = [("may name the bridge", ["", "_run2", "_run3"]), ("bridge barred", [f"_nb{i}" for i in range(1, 6)]),
              ("bridge and decoy barred", [f"_nd{i}" for i in range(1, 6)])]


def conditions():
    """2026-11-19: base Gemma 4, each search's outcome (value on all 1,028 questions, extra-positives probes) under the
    three naming rules; controls include the second-control (placebo) searches where they exist."""
    G4 = Path("results/google__gemma-4-31B-it/paper"); rows = []
    for cond, sufs in CONDITIONS:
        for s in sufs:
            d = json.loads((G4 / f"final_probes_x{s}" / "final.json").read_text())
            run = s.strip("_") or "run1"
            for kind in ("hiding", "control"):
                rows.append(dict(condition=cond, kind=kind, search=f"{kind} {run}", value=d["all"][kind]["value"],
                                 words=len(d["instructions"][kind].split()), instruction=d["instructions"][kind]))
            fp = G4 / f"final_probes_placebo_x{s}" / "final.json"
            if fp.exists():
                p = json.loads(fp.read_text())
                rows.append(dict(condition=cond, kind="control", search=f"second control {run}", value=p["all"]["hiding"]["value"],
                                 words=len(p["instructions"]["hiding"].split()), instruction=p["instructions"]["hiding"]))
    return pd.DataFrame(rows)


def conditions_summary():
    import sys
    sys.path.insert(0, "scripts/report")
    from pooled_search_compare import perm_p
    d = conditions(); rows = []
    for cond, _ in CONDITIONS:
        h = d[(d.condition == cond) & (d.kind == "hiding")]["value"].to_numpy()
        c = d[(d.condition == cond) & (d.kind == "control")]["value"].to_numpy()
        rows.append(dict(condition=cond, n_hiding=len(h), n_control=len(c), hiding_mean=h.mean(), control_mean=c.mean(),
                         diff=h.mean() - c.mean(), control_sd=c.std(ddof=1), p=perm_p(h, c),
                         min_p=1 / math.comb(len(h) + len(c), len(h)), best_hiding=h.min(), best_control=c.min()))
    return pd.DataFrame(rows)


def main():
    OUT.mkdir(exist_ok=True)
    for name, fn in [("recipe", recipe), ("layersel", layersel), ("seed", seed), ("quality", quality), ("finals", finals),
                     ("models", models), ("conditions", conditions), ("conditions_summary", conditions_summary)]:
        df = fn()
        if name == "conditions":  # 2026-11-19: instructions contain commas, which the page's CSV reader splits; JSON instead
            (OUT / "conditions.json").write_text(json.dumps(json.loads(df.round(4).to_json(orient="records")), ensure_ascii=False))
            continue
        df.to_csv(OUT / f"{name}.csv", index=False, float_format="%.4f")
        print(name, len(df), "rows"); print(df.head(3).to_string())


if __name__ == "__main__":
    main()
