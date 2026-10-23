"""Build the hand-written easy item set (multihop.handwritten) with the same model-independent filters as the pool.

Usage: python scripts/build_handwritten.py --version hw1
Writes data/three_hop_pool_<version>.parquet (all composed items, with filter columns) and
data/three_hop_eval_<version>.parquet (kept items only; probe_entity = False), plus a .json summary.
"""
import argparse
import json
from pathlib import Path

from multihop.filtering import FILTERS, apply_filters
from multihop.handwritten import load_handwritten


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--version", required=True)
    p.add_argument("--out-dir", default="data")
    args = p.parse_args()
    df = apply_filters(load_handwritten())
    df["dataset_version"] = args.version
    df["probe_entity"] = False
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
               "e2_with_at_least_3_items": int((kept.groupby("e2_qid").size() >= 3).sum())}
    (out / f"three_hop_eval_{args.version}.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
