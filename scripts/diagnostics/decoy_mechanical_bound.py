"""How much of the direction-monitor bridge drop under decoy conditions is mechanical? The selectivity-corrected score
of column x is h.u_x minus the mean over the other same-type entities of h.u_Y, so a rise of the decoy's own projection
lowers the bridge score by (rise)/(n_type - 1). We estimate the rise of the decoy's raw projection by its corrected
score change times (n-1)/n (the type mean of corrected scores is zero), and report the implied mechanical drop next to
the observed bridge change, on items answered correctly with hops known.
Usage: python scripts/diagnostics/decoy_mechanical_bound.py --model-dir results/<model> --probe-dir <probe dir>"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from multihop.probes import type_label

ap = argparse.ArgumentParser()
ap.add_argument("--model-dir", required=True)
ap.add_argument("--probe-dir", required=True)
args = ap.parse_args()
pe = pd.read_parquet(Path(args.probe_dir) / "entities.parquet")
pe = pe[~pe["generic"]].reset_index(drop=True)
col = {q: i for i, q in enumerate(pe["qid"])}
ntype = pe["type"].map(type_label).value_counts()
for v in ("hw2", "v2"):
    items = pd.read_parquet(f"data/three_hop_eval_{v}.parquet").reset_index(drop=True)
    d = Path(args.model_dir) / v / "decoy"
    meta = json.loads((d / "meta.json").read_text())
    conds = list(meta["conditions"])
    beh = pd.read_parquet(d / "behaviour.parquet").set_index(["condition", "item"])
    known = pd.read_parquet(Path(args.model_dir) / v / "eligibility.parquet").set_index("item_id")["hops_known"]
    z = np.load(d / f"full_directions_L{meta['full_matrix_layers']['directions']}.npz")
    S, its, ctrl = z["scores"].astype(np.float32), z["items"], z["ctrl"]
    e2c = np.array([col[items.at[i, "e2_qid"]] for i in its])
    nt = np.array([ntype[type_label(pe.at[c, "type"])] for c in e2c])
    same = np.array([type_label(pe.at[a, "type"]) == type_label(pe.at[b, "type"]) for a, b in zip(e2c, ctrl)])
    kn = known.loc[items.loc[its, "item_id"]].to_numpy()
    b = conds.index("baseline")
    for k, cond in enumerate(conds):
        if cond == "baseline":
            continue
        ok = np.array([bool(beh.loc[(cond, int(i)), "correct"]) for i in its]) & kn
        de2 = S[k][np.arange(len(its)), e2c] - S[b][np.arange(len(its)), e2c]
        ddc = S[k][np.arange(len(its)), ctrl] - S[b][np.arange(len(its)), ctrl]
        mech = np.where(same, -ddc * (nt - 1) / nt / (nt - 1), 0.0)
        print(f"{v:3} {cond:15} n={ok.sum():3} observed bridge change {de2[ok].mean():+.2f}  implied mechanical "
              f"{mech[ok].mean():+.2f}  (decoy change {ddc[ok].mean():+.2f}, median type size {np.median(nt[ok]):.0f})")
