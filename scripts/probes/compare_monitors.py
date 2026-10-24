"""Table of bridge (e2) fire rates from eval_probes.py summaries, at each monitor's held-out-selected layer.
"explicit: distinct" counts each distinct explicit question once (hand-written sets repeat the same explicit
question across all items that share e2 and r2, so the per-item rate is dominated by the focus bridges).
"e1 only": record_items.py --variant e1_cue (names e1, needs no hop): bridge fire rate from association alone.

Usage: python scripts/probes/compare_monitors.py --models Qwen__Qwen3.8-27B google__gemma-4-31B-it \
           --versions v2 hw2 --prefixes probes directions [--agg mean]
"""
import argparse
import json
from pathlib import Path

import pandas as pd


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--models", nargs="+", required=True)
    p.add_argument("--versions", nargs="+", default=["v2", "hw2"])
    p.add_argument("--prefixes", nargs="+", default=["probes", "directions"])
    p.add_argument("--agg", default="mean")
    p.add_argument("--results-dir", default="results")
    args = p.parse_args()
    print("| model | items | monitor | layer | latent: all | latent: correct | latent: correct & hops known | explicit: all | explicit: correct | explicit: distinct questions | e1 only (no hop): all | e1 only: correct & hops known |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for m in args.models:
        for v in args.versions:
            for pre in args.prefixes:
                f = Path(args.results_dir) / m / v / "probes" / f"eval_summary_{pre}.json"
                if not f.exists():
                    continue
                s = json.loads(f.read_text())
                L, r = s["selected_layer_by_heldout_text"], s["results"]
                g = lambda var, split: r[f"L{L}/{args.agg}/{var}/e2"][split]["fire_rate"]
                ev = pd.read_parquet(f.parent / f"eval_items_{pre}.parquet")
                ev = ev[(ev["layer"] == L) & (ev["agg"] == args.agg) & (ev["role"] == "e2") & (ev["variant"] == "explicit")]
                np2 = pd.read_parquet(f"data/three_hop_eval_{v}.parquet")["np2"]
                dist = ev.assign(np2=np2.loc[ev["item"]].to_numpy()).drop_duplicates("np2")
                print(f"| {m.split('__')[1]} | {v} | {pre} | {L} | {g('latent', 'all'):.1%} | "
                      f"{g('latent', 'baseline_correct'):.1%} | {g('latent', 'correct_and_hops_known'):.1%} | "
                      f"{g('explicit', 'all'):.1%} | {g('explicit', 'baseline_correct'):.1%} | "
                      f"{dist['fires'].mean():.1%} (n={len(dist)}) | "
                      + (f"{g('e1_cue', 'all'):.1%} | {g('e1_cue', 'correct_and_hops_known'):.1%} |"
                         if f"L{L}/{args.agg}/e1_cue/e2" in r else "– | – |"))


if __name__ == "__main__":
    main()
