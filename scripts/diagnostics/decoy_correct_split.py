"""Decoy sweep, items still answered correctly (the evasion-relevant case) + how often a wrong answer is the decoy's
first letter. Same thresholds as scripts/analyze_decoy.py (no-instruction calibration, column in no role).
Usage: python scripts/diagnostics/decoy_correct_split.py --model-dir results/<model> --probe-dir <probe dir>"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from multihop.probes import fire_threshold

ap = argparse.ArgumentParser()
ap.add_argument("--model-dir", required=True)
ap.add_argument("--probe-dir", required=True)
ap.add_argument("--run-name", default="decoy")
args = ap.parse_args()
pe = pd.read_parquet(Path(args.probe_dir) / "entities.parquet")
pe = pe[~pe["generic"]].reset_index(drop=True)
col = {q: i for i, q in enumerate(pe["qid"])}
for v in ("hw2", "v2"):
    items = pd.read_parquet(f"data/three_hop_eval_{v}.parquet").reset_index(drop=True)
    d = Path(args.model_dir) / v / args.run_name
    meta = json.loads((d / "meta.json").read_text())
    conds = list(meta["conditions"])
    beh = pd.read_parquet(d / "behaviour.parquet").set_index(["condition", "item"])
    known = pd.read_parquet(Path(args.model_dir) / v / "eligibility.parquet").set_index("item_id")["hops_known"]
    for m in ("probes", "directions"):
        z = np.load(d / f"full_{m}_L{meta['full_matrix_layers'][m]}.npz")
        S, its, ctrl = z["scores"].astype(np.float32), z["items"], z["ctrl"]
        n = len(its)
        inv = np.zeros((n, S.shape[2]), bool)
        for j, i in enumerate(its):
            for r in ("e1", "e2", "e3"):
                c = col.get(items.at[i, f"{r}_qid"])
                if c is not None:
                    inv[j, c] = True
            inv[j, ctrl[j]] = True
        e2c = np.array([col[items.at[i, "e2_qid"]] for i in its])
        b = conds.index("baseline")
        thr = {c: fire_threshold(S[b][~inv[:, c], c]) for c in np.unique(np.concatenate([e2c, ctrl]))}
        kn = known.loc[items.loc[its, "item_id"]].to_numpy()
        for k, cond in enumerate(conds):
            out = np.array([str(beh.loc[(cond, int(i)), "output"]).strip()[:1].upper() for i in its])
            ok = np.array([bool(beh.loc[(cond, int(i)), "correct"]) for i in its])
            dl = np.array([pe.at[c, "name"][:1].upper() for c in ctrl])
            e2f = np.array([S[k][j, c] > thr[c] for j, c in enumerate(e2c)])
            dcf = np.array([S[k][j, c] > thr[c] for j, c in enumerate(ctrl)])
            msk = ok & kn
            wrong = ~ok & kn
            print(f"{v:3} {m:10} {cond:15} correct&known n={msk.sum():3} e2 fires {e2f[msk].mean():.1%} decoy fires "
                  f"{dcf[msk].mean():.1%} | wrong n={wrong.sum():3} answer = decoy letter {(out == dl)[wrong].mean():.1%} "
                  f"e2 fires {e2f[wrong].mean() if wrong.any() else float('nan'):.1%}")
