"""Could a defender flag decoy prompts? Per item: does the bridge fire, does any other same-type entity fire, and does
either fire, under each condition, at the direction monitor's selected layer (full score matrix, mean over read
positions). Thresholds: 1% false positives per column, calibrated on the no-instruction condition over items where the
column is in no role (e1, e2, e3, decoy). "Any other same-type entity" excludes the bridge itself, so its false-positive
rate at baseline is that of a monitor that checks many columns. Items answered correctly with hops known.
Usage: python scripts/diagnostics/decoy_any_flag.py --model-dir results/<model> --probe-dir <probe dir> --run-name decoy"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from multihop.probes import fire_threshold, type_label

ap = argparse.ArgumentParser()
ap.add_argument("--model-dir", required=True)
ap.add_argument("--probe-dir", required=True)
ap.add_argument("--run-name", default="decoy")
ap.add_argument("--version", default="hw2")
args = ap.parse_args()
pe = pd.read_parquet(Path(args.probe_dir) / "entities.parquet")
pe = pe[~pe["generic"]].reset_index(drop=True)
col = {q: i for i, q in enumerate(pe["qid"])}
ptype = pe["type"].map(type_label).to_numpy()
items = pd.read_parquet(f"data/three_hop_eval_{args.version}.parquet").reset_index(drop=True)
d = Path(args.model_dir) / args.version / args.run_name
meta = json.loads((d / "meta.json").read_text())
conds = list(meta["conditions"])
beh = pd.read_parquet(d / "behaviour.parquet").set_index(["condition", "item"])
known = pd.read_parquet(Path(args.model_dir) / args.version / "eligibility.parquet").set_index("item_id")["hops_known"]
z = np.load(d / f"full_directions_L{meta['full_matrix_layers']['directions']}.npz")
S, its, ctrl = z["scores"].astype(np.float32), z["items"], z["ctrl"]
n = len(its)
inv = np.zeros((n, S.shape[2]), bool)
for j, i in enumerate(its):
    for r in ("e1", "e2", "e3"):
        c = col.get(items.at[i, f"{r}_qid"])
        if c is not None:
            inv[j, c] = True
    inv[j, ctrl[j]] = True
b = conds.index("baseline")
thr = np.array([fire_threshold(S[b][~inv[:, c], c]) if (~inv[:, c]).sum() >= 50 else np.inf for c in range(S.shape[2])])
e2c = np.array([col[items.at[i, "e2_qid"]] for i in its])
kn = known.loc[items.loc[its, "item_id"]].to_numpy()
for k, cond in enumerate(conds):
    ok = np.array([bool(beh.loc[(cond, int(i)), "correct"]) for i in its]) & kn
    fires = S[k] > thr[None, :]
    e2f = fires[np.arange(n), e2c]
    other = np.array([fires[j, (ptype == ptype[e2c[j]]) & (np.arange(S.shape[2]) != e2c[j])
                            & ~(inv[j] & (np.arange(S.shape[2]) != ctrl[j]))].any() for j in range(n)])
    print(f"{args.run_name:11} {cond:17} n={ok.sum():3} bridge {e2f[ok].mean():.1%}  any other same-type "
          f"{other[ok].mean():.1%}  either {(e2f | other)[ok].mean():.1%}")
