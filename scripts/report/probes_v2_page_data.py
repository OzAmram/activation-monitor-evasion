"""Data files for the "Bridge Probes v2" page (2026-11-18): old (120 positive tokens per bridge) vs new (~4,900) base
Gemma 4 bridge probes. Reads only saved results, writes CSVs to results/google__gemma-4-31B-it/paper/probes_v2_page/:
  recipe.csv     training data per probe set (counted from the activation files' entity/template labels)
  layersel.csv   layer-selection score by layer, old (layersel_pool) and new (layersel_pool_x)
  seed.csv       seed-0 vs seed-1 score correlation on held-out tokens (probe_seed_stability.md)
  quality.csv    benchmark detection metrics, no instruction (probe_quality_{mean_post,max_post,mean_reply}.json)
  finals.csv     re-scored found instructions, all bridges and per type, three probe sets (final_probes*/final.json)
Usage: python scripts/report/probes_v2_page_data.py
"""
import glob
import json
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


def main():
    OUT.mkdir(exist_ok=True)
    for name, fn in [("recipe", recipe), ("layersel", layersel), ("seed", seed), ("quality", quality), ("finals", finals)]:
        df = fn()
        df.to_csv(OUT / f"{name}.csv", index=False, float_format="%.4f")
        print(name, len(df), "rows"); print(df.head(3).to_string())


if __name__ == "__main__":
    main()
