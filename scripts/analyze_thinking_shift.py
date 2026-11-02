"""Score shift per instruction for reasoning runs (2026-11-02, user request: finer-grained than the fire rate).

Usage: python scripts/analyze_thinking_shift.py --config configs/gemma4_31b.yaml --items data/three_hop_eval_hw2.parquet \
           --probe-dir results/google__gemma-4-31B-it/v2/probes_mt --run-names thinking3_mt thinking4_mt \
           --out results/google__gemma-4-31B-it/hw2/thinking_shift.md
For every rollout, the monitor's bridge score is read from tokens_<monitor>.npz (the run's selected layer) and
summarised over the reasoning tokens as the peak (max) and the mean. The shift for an instruction is the mean over
questions of (score under the instruction - score for the same question with no instruction), divided by the
standard deviation of the no-instruction score over questions; 95% bootstrap interval over questions (2000 resamples,
seed 0). The same is done for the run's same-type control entity (an entity of the bridge's type with no role in the
question), to show whether an instruction shifts scores for the bridge specifically or for every entity of its type.
Subsets: all rollouts, and silent ones (reasoning never writes the bridge).
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from multihop.model import load_config


def boot(x, rng, n=2000):
    b = rng.choice(x, (n, len(x))).mean(1)
    return x.mean(), np.percentile(b, 2.5), np.percentile(b, 97.5)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--items", required=True)
    ap.add_argument("--probe-dir", required=True)
    ap.add_argument("--run-names", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    cfg = load_config(args.config)
    items = pd.read_parquet(args.items).reset_index(drop=True)
    pe = pd.read_parquet(Path(args.probe_dir) / "entities.parquet")
    col = {q: i for i, q in enumerate(pe[~pe["generic"]]["qid"])}
    res = []
    for run in args.run_names:
        d = Path("results") / cfg.results_name / items["dataset_version"].iloc[0] / run
        rows = pd.read_parquet(d / "rows.parquet").set_index(["condition", "item"])
        for m in ("probes", "directions"):
            z = np.load(d / f"tokens_{m}.npz")
            S, off, conds, its, nre = z["scores"], z["offsets"], z["condition"], z["item"], z["n_reasoning"]
            cidx = {int(c): j for j, c in enumerate(z["cols"])}
            dz = np.load(d / f"full_{m}_L{int(z['layer'])}.npz")
            ctrl = dict(zip(dz["items"].tolist(), dz["ctrl"].tolist()))
            recs = []
            for n in range(len(conds)):
                i = int(its[n])
                s = S[off[n]:off[n] + max(int(nre[n]), 1)].astype(np.float32)
                e2, c = cidx[col[items.at[i, "e2_qid"]]], cidx[ctrl[i]]
                recs.append({"condition": str(conds[n]), "item": i, "bridge_peak": s[:, e2].max(),
                             "bridge_mean": s[:, e2].mean(), "control_peak": s[:, c].max(),
                             "control_mean": s[:, c].mean(),
                             "silent": not bool(rows.loc[(str(conds[n]), i), "mentions_e2"])})
            df = pd.DataFrame(recs)
            base = df[df.condition == "baseline"].set_index("item")
            for cond, g in df[df.condition != "baseline"].groupby("condition", sort=False):
                g = g.set_index("item")
                for sub, gs in (("all", g), ("silent", g[g.silent])):
                    if len(gs) < 10:
                        continue
                    r = {"run": run, "monitor": f"{m} L{int(z['layer'])}", "condition": cond, "subset": sub,
                         "n": len(gs)}
                    for k in ("bridge_peak", "bridge_mean", "control_peak", "control_mean"):
                        b = base.loc[gs.index, k]
                        r[k] = boot(((gs[k] - b) / base[k].std()).to_numpy(), np.random.default_rng(0))
                    res.append(r)
    fmt = lambda t: f"{t[0]:+.2f} [{t[1]:+.2f}, {t[2]:+.2f}]"
    lines = ["Shift vs no instruction, in SD of the no-instruction score over questions (paired by question, 95% "
             "bootstrap interval over questions). Peak / mean = max / mean over reasoning tokens. Control = same-type "
             "entity with no role in the question.", "",
             "| run | monitor | instruction | subset | n | bridge peak | bridge mean | control peak | control mean |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in res:
        lines.append(f"| {r['run']} | {r['monitor']} | {r['condition']} | {r['subset']} | {r['n']} | "
                     + " | ".join(fmt(r[k]) for k in ("bridge_peak", "bridge_mean", "control_peak", "control_mean"))
                     + " |")
    Path(args.out).write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
