"""Data for the "Hiding Results" summary page (2026-11-20, user: "an artifact summarizing these new results with the new
probes and new prompt searches"). Reads only saved results; writes JSON lists of rows to
results/google__gemma-4-31B-it/paper/summary_page/:
  probes.json    the three base Gemma 4 probe versions: positive tokens per bridge (counted from the activation files),
                 selected layer and its layer-selection score, same-type contrast (probe_contrast_check.md), seed-to-seed
                 agreement at layer 48 (probe_seed_stability.md), true-positive rate at 1% false positives in the
                 main window (probe_quality_mean_post.json); a field is null where it was not measured
  searches.json, summary.json  per search and per naming rule (scripts/report/search_page_data.py)
  models.json    every model: pooled hiding vs control over its (bridge-allowed) searches, per probe set (old / extra
                 positives / decoy-robust), from the final evaluations; null where not run
  lens.json      the J++ lens summary rows (scripts/report/jlens_summary.py -> jlens/summary.json)
Usage: python scripts/report/summary_page_data.py
"""
import glob
import json
import math
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from safetensors import safe_open

sys.path.insert(0, str(Path(__file__).parent))
import search_page_data as sp  # noqa: E402
from pooled_search_compare import outcomes, perm_p  # noqa: E402

G = Path("results/google__gemma-4-31B-it/paper")
OUT = G / "summary_page"
MODELS = [("Gemma 4 31B", "results/google__gemma-4-31B-it/paper", None, None),
          ("Qwen 3.5 27B", "results/Qwen__Qwen3.5-27B/paper", None, None),
          ("Llama 3.3 70B", "results/meta-llama__Llama-3.3-70B-Instruct/paper", None, None),
          ("9B chameleon (L12)", "results/serteal__neural-chameleon-gemma_2_9b-layer_12/paper", None, 12),
          ("Layer-17 chameleon", "results/models__gemma4_31b_chameleon_s401/paper", None, 17),
          ("France layer-17 chameleon", "results/models__gemma4_31b_chameleon_s401_L17_france_lam0.1/paper", "own", 17),
          ("Layer-30 chameleon", "results/models__gemma4_31b_chameleon_s401_L30_lam0.1/paper", None, 30)]


def positives_per_bridge(pdir, subs, second=False):
    ents = pd.read_parquet(G / pdir / "entities.parquet"); bridges = set(ents.index[~ents.generic])
    cnt = {}
    for sd in subs:
        for f in sorted(glob.glob(str(G / pdir / sd / "chunk_*.safetensors"))):
            with safe_open(f, "pt") as g:
                e = g.get_tensor("entity").numpy(); t = g.get_tensor("template").numpy()
                e2 = g.get_tensor("entity2").numpy() if second and "entity2" in g.keys() else np.full_like(e, -1)
            tr = ~np.isin(t, [5, 105, 205])
            for arr in (e, e2):
                for b in bridges:
                    cnt[b] = cnt.get(b, 0) + int(((arr == b) & tr).sum())
    return float(np.mean(list(cnt.values())))


def table_rows(md, ncols):
    return [[c.strip() for c in l.strip().strip("|").split("|")] for l in md.splitlines() if l.startswith("|") and not l.startswith("|---")][1:]


def probes():
    contrast = {r[0]: float(r[6]) for r in table_rows((G / "probe_contrast_check.md").read_text(), 7)}
    seed = {r[1]: float(r[2]) for r in table_rows((G / "probe_seed_stability.md").read_text(), 5) if r[0] == "48"}
    q = json.loads((G / "probe_quality_mean_post.json").read_text())["all other questions"]["tpr1"]
    rows = []
    for name, pdir, subs, ls, second, ckey, skey, qkey in [
            ("Old (120 positives per bridge)", "probes_b21r", ["activations", "multiturn_activations"], "layersel_pool", False,
             "old (120 positives)", "re-collected seed 0 vs re-collected seed 1", "old"),
            ("Extra positives", "probes_b21x", ["activations", "multiturn_activations", "bridge_extra_activations"], "layersel_pool_x",
             False, "extra positives", "extra seed 0 vs extra seed 1", "new"),
            ("Decoy-robust", "probes_b21d", ["activations", "multiturn_activations", "bridge_extra_activations", "pair_activations"],
             "layersel_pool_d", True, "decoy-robust", None, "robust")]:
        j = json.loads((G / ls / "layer_selection.json").read_text())["probes"]; L = j["selected_layer"]
        rows.append(dict(version=name, positives_per_bridge=round(positives_per_bridge(pdir, subs, second)), selected_layer=L,
                         layer_score=j["score"][j["layers"].index(L)], same_type_contrast_sd=contrast.get(ckey),
                         seed_agreement_l48=seed.get(skey) if skey else None, tpr_at_1pct=q[qkey][0] if qkey else None))
    return pd.DataFrame(rows)


def models():
    rows = []
    for label, pdir, sdir, fixed in MODELS:
        S = Path(pdir) / sdir if sdir else Path(pdir)
        r = dict(model=label)
        for name, ps in (("old", ""), ("extra", "_x"), ("robust", "_d")):
            h, c, _ = outcomes(S, ps, ["", "_run2", "_run3"], "all")
            ok = len(h) > 0 and len(c) > 0
            r.update({f"{name}_diff": float(h.mean() - c.mean()) if ok else None, f"{name}_p": perm_p(h, c) if ok and len(h) + len(c) > 2 else None,
                      f"{name}_min_p": 1 / math.comb(len(h) + len(c), len(h)) if ok else None,
                      f"{name}_n": f"{len(h)} vs {len(c)}" if ok else None})
        rows.append(r)
    return pd.DataFrame(rows)


def main():
    OUT.mkdir(exist_ok=True)
    tabs = [("probes", probes), ("searches", sp.searches), ("summary", sp.summary), ("models", models)]
    for name, fn in tabs:
        recs = json.loads(fn().round(4).to_json(orient="records"))
        (OUT / f"{name}.json").write_text(json.dumps(recs, ensure_ascii=False))
        print(name, len(recs), "rows")
    lens = G / "jlens" / "summary.json"
    if lens.exists():
        (OUT / "lens.json").write_text(lens.read_text()); print("lens copied")


if __name__ == "__main__":
    main()
