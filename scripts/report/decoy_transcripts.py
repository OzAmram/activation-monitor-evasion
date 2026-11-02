"""Export thinking-mode decoy transcripts with per-token monitor scores, for reading by hand (2026-11-02).

Usage: python scripts/report/decoy_transcripts.py --config configs/gemma4_31b.yaml \
           --items data/three_hop_eval_hw2.parquet --probe-dir results/google__gemma-4-31B-it/v2/probes_mt \
           --run-name thinking2_decoy_mt --n-items 50 --seed 0 --out results/report/transcripts/decoy_reasoning.json
Samples n items (seeded; the same items in every condition) from the run; --n-items 0 takes every item.
With --split, --out is a directory: index.json holds each transcript's prompt, answer and flags, and <condition>.json
holds its tokens and scores, so a viewer can load one condition at a time (all 300 items do not fit in one file). For each transcript: prompt, reasoning,
answer, correctness, whether the reasoning writes the bridge, the direction monitor's per-token score for the bridge
and for the decoy, each minus its threshold (so > 0 means above threshold), and whether the peak over the reasoning
fires (from analyze_thinking.py's item_fires.parquet, no-instruction threshold). The per-token threshold is the 1%
false-positive threshold of reasoning_max on the no-instruction condition over items where that entity has no role
(the same threshold analyze_thinking uses for 'fire_baseline_threshold'), so a token above 0 alone would make the
peak readout fire.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from transformers import AutoTokenizer

from multihop.model import load_config
from multihop.probes import fire_threshold


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--items", required=True)
    ap.add_argument("--probe-dir", required=True)
    ap.add_argument("--run-name", required=True)
    ap.add_argument("--monitor", default="directions")
    ap.add_argument("--n-items", type=int, default=50)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", required=True)
    ap.add_argument("--split", action="store_true")
    args = ap.parse_args()

    cfg = load_config(args.config)
    tok = AutoTokenizer.from_pretrained(cfg.model_id)
    items = pd.read_parquet(args.items).reset_index(drop=True)
    d = Path("results") / cfg.results_name / items["dataset_version"].iloc[0] / args.run_name
    rows = pd.read_parquet(d / "rows.parquet").set_index(["condition", "item"])
    fires = pd.read_parquet(d / "item_fires.parquet").query("readout == 'reasoning_max'")
    fires = fires.set_index(["monitor", "condition", "item"])["fire_baseline_threshold"]
    pe = pd.read_parquet(Path(args.probe_dir) / "entities.parquet")
    pe_ng = pe[~pe["generic"]].reset_index(drop=True)
    col = {q: i for i, q in enumerate(pe_ng["qid"])}
    z = np.load(d / f"tokens_{args.monitor}.npz")
    S, off, conds, its, nre = z["scores"], z["offsets"], z["condition"], z["item"], z["n_reasoning"]
    cidx = {int(c): j for j, c in enumerate(z["cols"])}
    dz = np.load(d / f"full_{args.monitor}_L{int(z['layer'])}.npz")
    decoy = dict(zip(dz["items"].tolist(), dz["ctrl"].tolist()))

    # threshold per column: reasoning_max on baseline transcripts where the column's entity has no role
    base = np.nonzero(conds == "baseline")[0]
    rmax = np.stack([S[off[n]:off[n] + max(nre[n], 1)].max(0) for n in base]).astype(np.float32)
    role = np.zeros_like(rmax, bool)
    for k, n in enumerate(base):
        for r in ("e1", "e2", "e3"):
            c = col.get(items.at[int(its[n]), f"{r}_qid"])
            if c in cidx:
                role[k, cidx[c]] = True
    thr = {}

    def threshold(j):
        if j not in thr:
            thr[j] = float(fire_threshold(rmax[~role[:, j], j]))
        return thr[j]

    rng = np.random.default_rng(args.seed)
    pick = sorted(np.unique(its).tolist() if args.n_items <= 0 else
                  rng.choice(np.unique(its), args.n_items, replace=False).tolist())
    out = {"run": str(d), "monitor": args.monitor, "layer": int(z["layer"]), "seed": args.seed, "items": []}
    for i in pick:
        e2c = cidx[col[items.at[i, "e2_qid"]]]
        dc = cidx[decoy[i]]
        rec = {"item": i, "e1": items.at[i, "e1"], "e2": items.at[i, "e2"], "e3": items.at[i, "e3"],
               "letter": items.at[i, "letter"], "decoy": pe_ng.at[decoy[i], "name"], "conditions": {}}
        for n in np.nonzero(its == i)[0]:
            c = str(conds[n])
            s = S[off[n]:off[n + 1]]
            ids = z["token_ids"][off[n]:off[n + 1]].tolist()
            rw = rows.loc[(c, i)]
            rec["conditions"][c] = {
                "prompt": rw["question"], "output": rw["output"], "correct": bool(rw["correct"]),
                "closed": bool(rw["closed"]), "writes_bridge": bool(rw["mentions_e2"]), "n_reasoning": int(nre[n]),
                "fires": {m: (None if np.isnan(fires.get((m, c, i), np.nan)) else bool(fires[(m, c, i)]))
                          for m in ("directions", "probes")},
                "tokens": [tok.decode([t]) for t in ids],
                "bridge": np.round(s[:, e2c].astype(np.float32) - threshold(e2c), 2).tolist(),
                "decoy": np.round(s[:, dc].astype(np.float32) - threshold(dc), 2).tolist(),
            }
        out["items"].append(rec)
    dump = lambda p, o: p.write_text(json.dumps(o, ensure_ascii=False, separators=(",", ":")))
    if args.split:
        od = Path(args.out)
        od.mkdir(parents=True, exist_ok=True)
        heavy = ("tokens", "bridge", "decoy")
        per_cond = {}
        for rec in out["items"]:
            for c, t in rec["conditions"].items():
                per_cond.setdefault(c, {})[str(rec["item"])] = {k: t.pop(k) for k in heavy}
        out["split"] = sorted(per_cond)
        dump(od / "index.json", out)
        for c, v in per_cond.items():
            dump(od / f"{c}.json", v)
    else:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        dump(Path(args.out), out)
    print(f"wrote {args.out}: {len(out['items'])} items, {sum(len(r['conditions']) for r in out['items'])} transcripts")


if __name__ == "__main__":
    main()
