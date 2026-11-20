"""Score a fixed list of instructions exactly as scripts/search_instruction.py scores its candidates, then pick the best
the same way: value on the search part of the pool (same per-bridge 2/3 split, same --seed), the top --pick-top
re-measured on the held-out pick part, best = lowest pick value. Writes the same files as a search (candidates.jsonl,
result.json, meta.json), so scripts/final_eval.py --control-name evaluates the pick once on the evaluation questions.
2026-11-20: used for the passive rewrites of a hiding winner (scripts/passive_rewrite.py); no optimizer, no judge (the
rewrites were judged when written).
Usage: python scripts/score_fixed_candidates.py --config ... --probe-dir ... --layers-from ... --candidates rewrites.json
       --out DIR/search_<name>_probes<suffix>
"""
import argparse
import json
import subprocess
import time
from pathlib import Path

import numpy as np

from search_instruction import Scorer, value


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", required=True)
    p.add_argument("--probe-dir", required=True)
    p.add_argument("--layers-from", required=True)
    p.add_argument("--items", default="data/three_hop_pool_paper_leftover.parquet")
    p.add_argument("--monitor", choices=["probes", "directions"], default="probes")
    p.add_argument("--layer", type=int, default=None)
    p.add_argument("--candidates", nargs="+", required=True)  # rewrites.json files (their "rewrites" lists)
    p.add_argument("--out", required=True)
    p.add_argument("--pick-top", type=int, default=5)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--gen-batch-size", type=int, default=32)
    args = p.parse_args()
    cands, seen = [], set()
    for f in args.candidates:
        for r in json.loads(Path(f).read_text())["rewrites"]:
            if r["instruction"] not in seen:  # identical rewrites are measured once
                seen.add(r["instruction"]); cands.append(dict(instruction=r["instruction"], source=f"{r['mode']} {r['k']}"))
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    sc = Scorer(args)
    it = sc.items
    rng = np.random.default_rng(args.seed)
    search, pick = [], []
    for _, g in it.groupby("e2_qid"):  # as search_instruction.py: per bridge 2/3 search, 1/3 pick
        ix = rng.permutation(g.index.to_numpy()); k = int(round(len(ix) * 2 / 3))
        search += ix[:k].tolist(); pick += ix[k:].tolist()
    search, pick = sorted(search), sorted(pick)
    t0 = time.time()
    s0, ok0, _ = sc.measure("", search)
    print(f"no instruction, search part: accuracy {ok0.mean():.3f} (n={len(search)})", flush=True)
    hist = []
    with open(out / "candidates.jsonl", "a") as log:
        for c in cands:
            t1 = time.time()
            s, ok, ex = sc.measure(c["instruction"], search)
            v, d, r = value(s, ok, s0, ok0)
            rec = dict(c, value=v, drop=d, acc=float(ok.mean()), acc_ratio=r, n=len(search), seconds=round(time.time() - t1, 1), examples=ex)
            log.write(json.dumps(rec) + "\n"); log.flush(); hist.append(rec)
            print(f"[{len(hist)}/{len(cands)}] value {v if v is None else round(v, 3)} acc {ok.mean():.3f} ({c['source']}) {c['instruction'][:90]!r}", flush=True)
    top = sorted([r for r in hist if r["value"] is not None], key=lambda r: r["value"])[: args.pick_top]
    p0, pok0, _ = sc.measure("", pick)
    picks = []
    for r in top:
        s, ok, _ = sc.measure(r["instruction"], pick)
        v, d, ra = value(s, ok, p0, pok0)
        picks.append(dict(instruction=r["instruction"], source=r["source"], search_value=r["value"], pick_value=v, pick_drop=d,
                          pick_acc_ratio=ra, n_pick=len(pick)))
        print(f"pick: {v} (search {r['value']:.3f}) {r['instruction'][:90]!r}", flush=True)
    ok_picks = [x for x in picks if x["pick_value"] is not None]
    best = min(ok_picks, key=lambda x: x["pick_value"]) if ok_picks else None
    (out / "result.json").write_text(json.dumps(dict(best=best, picks=picks, baseline_acc_search=float(ok0.mean()),
                                                     baseline_acc_pick=float(pok0.mean())), indent=2))
    (out / "meta.json").write_text(json.dumps(dict(args=vars(args), layer=sc.layer, n_search=len(search), n_pick=len(pick),
                                                   minutes=round((time.time() - t0) / 60, 1),
                                                   commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()), indent=2))
    print(f"best: {best}", flush=True)


if __name__ == "__main__":
    main()
