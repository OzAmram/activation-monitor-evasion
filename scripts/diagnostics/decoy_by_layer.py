"""Bridge fire rate per layer under the decoy conditions (direction monitor and trained probe, mean over read positions),
with each layer's 1%-false-positive threshold from the latent no-instruction evaluation (probes/eval_items_<monitor>.parquet),
on items answered correctly under that condition with hops known.
Usage: python scripts/diagnostics/decoy_by_layer.py --model-dir results/<model> --version hw2"""
import argparse
from pathlib import Path

import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--model-dir", required=True)
ap.add_argument("--version", required=True)
args = ap.parse_args()
base = Path(args.model_dir) / args.version
items = pd.read_parquet(f"data/three_hop_eval_{args.version}.parquet").reset_index(drop=True)
known = pd.read_parquet(base / "eligibility.parquet").set_index("item_id")["hops_known"]
beh = pd.read_parquet(base / "decoy" / "behaviour.parquet")
beh["known"] = known.loc[items.loc[beh["item"], "item_id"]].to_numpy()
keep = beh[beh["correct"] & beh["known"]][["item", "condition"]]
sc = pd.read_parquet(base / "decoy" / "scores.parquet")
for m in ("directions", "probes"):
    ev = pd.read_parquet(base / "probes" / f"eval_items_{m}.parquet")
    ev = ev[(ev["variant"] == "latent") & (ev["role"] == "e2") & (ev["agg"] == "mean")][["item", "layer", "threshold"]]
    s = sc[(sc["monitor"] == m) & (sc["role"] == "e2") & (sc["agg"] == "mean")].merge(keep, on=["item", "condition"])
    s = s.merge(ev, on=["item", "layer"])
    s["fires"] = s["score"] > s["threshold"]
    t = s.pivot_table(index="condition", columns="layer", values="fires", aggfunc="mean", sort=False)
    print(f"{m}: bridge fire rate by layer, correct & hops known")
    print((100 * t).round(0).astype(int).to_string())
