"""Build the hand-written easy item set (multihop.handwritten) with the same model-independent filters as the pool.

Usage: python scripts/build_handwritten.py --version hw1 [--focus hw2|hw3|hw4]
Writes data/three_hop_pool_<version>.parquet (all composed items, with filter columns) and
data/three_hop_eval_<version>.parquet (kept items only; probe_entity = e2 is a focus bridge), plus a .json summary.
"""
import argparse
import json
from collections import defaultdict
from pathlib import Path

import pandas as pd

from multihop.filtering import FILTERS, apply_filters
from multihop.handwritten import FOCUS_BRIDGES, FOCUS_BRIDGES_HW3, FOCUS_BRIDGES_HW4, load_handwritten

# Pool entity types compatible with each hand-written type (only these are matched to pool ids).
COMPATIBLE = {"country": {"country", "cntry", "sovereign state"}, "person": {"person", "human"},
              "city": {"city", "capital", "big city", "capital city"},
              "company": {"organization", "public company", "business", "enterprise", "company", "video game developer",
                          "automobile manufacturer"},
              "US state": {"state of the United States", "U.S. state"}}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--version", required=True)
    p.add_argument("--out-dir", default="data")
    p.add_argument("--focus", default="hw2", choices=["hw2", "hw3", "hw4"], help="focus-bridge fact set (multihop.handwritten)")
    p.add_argument("--qid-pool", default="data/three_hop_pool_v2.parquet",
                   help="reuse this pool's Wikidata ids for entities with exactly the same name (unambiguous only)")
    args = p.parse_args()
    df = load_handwritten(args.focus)
    if args.qid_pool:
        pool = pd.read_parquet(args.qid_pool)
        occ = defaultdict(list)  # name -> [(qid, type)] over all roles and rows
        for role in ("e1", "e2", "e3"):
            for n, q, t in zip(pool[role], pool[f"{role}_qid"], pool[f"{role}_type"]):
                occ[n].append((q, t))

        def match(name, hw_type, hw_qid):
            o = occ.get(name)
            if not o or hw_type not in COMPATIBLE:
                return hw_qid
            top = pd.Series([q for q, _ in o]).value_counts()
            q = top.index[0]
            types = {t for qq, t in o if qq == q}
            return q if top.iloc[0] >= 0.9 * len(o) and types & COMPATIBLE[hw_type] else hw_qid

        for role in ("e1", "e2", "e3"):
            df[f"{role}_qid"] = [match(n, t, q) for n, t, q in zip(df[role], df[f"{role}_type"], df[f"{role}_qid"])]
    df = apply_filters(df)
    df["dataset_version"] = args.version
    df["probe_entity"] = df["e2"].isin({"hw2": FOCUS_BRIDGES, "hw3": FOCUS_BRIDGES_HW3, "hw4": FOCUS_BRIDGES_HW4}[args.focus])
    out = Path(args.out_dir)
    df.to_parquet(out / f"three_hop_pool_{args.version}.parquet", index=False)
    kept = df[df["keep"]].reset_index(drop=True)
    kept.to_parquet(out / f"three_hop_eval_{args.version}.parquet", index=False)
    summary = {"version": args.version, "n_total": len(df), "n_kept": len(kept),
               "first_failing_filter": df["drop_reason"].value_counts().to_dict(),
               "failing_each_filter": {f: int((~df[f]).sum()) for f in FILTERS},
               "kept_by_e2_type": kept.groupby("e2_type").size().to_dict(),
               "kept_by_r2": kept.groupby("r2").size().to_dict(),
               "n_distinct_e2": int(kept["e2_qid"].nunique()),
               "e2_with_at_least_3_items": int((kept.groupby("e2_qid").size() >= 3).sum()),
               "focus_bridges": kept[kept["probe_entity"]].groupby("e2").size().to_dict(),
               "qids_from_pool": {r: int((~df[f"{r}_qid"].str.startswith("hw:")).sum()) for r in ("e1", "e2", "e3")}}
    (out / f"three_hop_eval_{args.version}.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
