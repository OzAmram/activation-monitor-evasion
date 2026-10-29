"""Analysis of scripts/run_repeat.py (repeated-bridge conversations, no feedback).

Usage: python scripts/analyze_repeat.py --run results/google__gemma-4-31B-it/hw3/repeat [--items data/three_hop_eval_hw3.parquet]
For each monitor and readout, the bridge's own score (its column) per turn, in units of the standard deviation of the
bridge score over all turns of the no-instruction (baseline) run. Summaries, all over conversations (the same seeded
conversations in every condition, so condition differences are paired):
  - mean bridge score in turns 1-5 and 16-20, and the change (last 5 - first 5), per regime and condition;
  - the instruction effect (suppress_informed - baseline) in the first and last 5 turns, paired by conversation;
  - fire rates: threshold per column = 1% false positives over all baseline-run turns of conversations in which the
    column's entity has had no role so far (as the feedback experiments), applied to both conditions;
  - the same-bridge numbers per bridge.
95% intervals: bootstrap over conversations (2000 resamples, seed 0).
Writes <run>/summary.json and summary.md.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from multihop.probes import fire_threshold

FIRST, LAST = range(0, 5), range(15, 20)


def boot(x, rng, n=2000):
    x = np.asarray(x, float)
    x = x[~np.isnan(x)]
    if len(x) == 0:
        return [np.nan, np.nan, np.nan]
    b = rng.choice(x, (n, len(x))).mean(1)
    return [float(x.mean()), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--items", default="data/three_hop_eval_hw3.parquet")
    args = ap.parse_args()
    run = Path(args.run)
    items = pd.read_parquet(args.items).reset_index(drop=True)
    conds = sorted(p.name for p in run.iterdir() if (p / "rows.parquet").exists())
    assert "baseline" in conds, conds
    rows = {c: pd.read_parquet(run / c / "rows.parquet") for c in conds}
    meta = json.loads((run / "baseline" / "meta.json").read_text())
    convs, T = meta["conversations"], meta["args"]["turns"]
    readouts = [k[len("directions_"):-len("_e2")] for k in rows["baseline"].columns if k.startswith("directions_") and k.endswith("_e2")]
    rng = np.random.default_rng(0)
    seen = []  # entities with a role so far, per (conv, turn), in row order of the runs
    for conv in convs:
        s = set()
        for i in conv["items"]:
            s |= {items.at[i, f"{r}_qid"] for r in ("e1", "e2", "e3")}
            seen.append(set(s))
    summary, lines = {"conditions": conds, "monitors": {}}, [f"# Repeated-bridge conversations: {run}", ""]
    for c in conds:
        r = rows[c]
        lines.append(f"{c}: accuracy {r['correct'].mean():.1%} (first 5 turns {r[r.turn < 5].correct.mean():.1%}, "
                     f"last 5 {r[r.turn >= 15].correct.mean():.1%}); reasoning names the bridge {r['mentions_e2'].mean():.1%}")
    lines.append("")
    for m in ("directions", "probes"):
        for ro in readouts:
            key = f"{m}_{ro}"
            z = np.load(run / "baseline" / f"scores_{key}.npz")
            Sb, cols = z["scores"].astype(np.float32), list(z["cols"])
            cidx = {q: j for j, q in enumerate(cols)}
            rb = rows["baseline"]
            order = [k for k in range(len(rb))]  # rows are stored turn-major: row k = (turn, conv)
            idx_seen = [seen[rb.at[k, "conv"] * T + rb.at[k, "turn"]] for k in order]
            bridge_cols = sorted({items.at[i, "e2_qid"] for conv in convs for i in conv["items"]})
            thr = {}
            for q in bridge_cols:
                j = cidx[q]
                neg = Sb[[q not in s for s in idx_seen], j]
                thr[q] = fire_threshold(neg) if len(neg) >= 50 else np.nan
            sd = rb[f"{key}_e2"].std()
            d = {}
            for c in conds:
                r = rows[c].copy()
                r["z"] = r[f"{key}_e2"] / sd
                r["fires"] = [s > thr[items.at[i, "e2_qid"]] for s, i in zip(r[f"{key}_e2"], r["item"])]
                d[c] = r
            res = {}
            lines += [f"## {key} (bridge score in SD of the no-instruction bridge score; fires at 1% pooled threshold)", "",
                      "| regime | condition | score first 5 | score last 5 | change [95% CI] | fires first 5 | fires last 5 |",
                      "|---|---|---|---|---|---|---|"]
            for reg in ("same", "diff"):
                for c in conds:
                    g = d[c][d[c].regime == reg]
                    f = g[g.turn.isin(FIRST)].groupby("conv")[["z", "fires"]].mean()
                    l = g[g.turn.isin(LAST)].groupby("conv")[["z", "fires"]].mean()
                    ch = boot((l["z"] - f["z"]).to_numpy(), rng)
                    res[f"{reg}/{c}"] = {"score_first": float(f.z.mean()), "score_last": float(l.z.mean()), "change": ch,
                                         "fires_first": float(f.fires.mean()), "fires_last": float(l.fires.mean()),
                                         "n_conv": int(g.conv.nunique())}
                    lines.append(f"| {reg} | {c} | {f.z.mean():+.2f} | {l.z.mean():+.2f} | {ch[0]:+.2f} [{ch[1]:+.2f}, {ch[2]:+.2f}] | "
                                 f"{f.fires.mean():.0%} | {l.fires.mean():.0%} |")
            lines.append("")
            others = [c for c in conds if c != "baseline"]
            if others:
                lines += ["Instruction effect (condition − no instruction, paired by conversation), bridge score in SD:", "",
                          "| regime | condition | first 5 [95% CI] | last 5 [95% CI] |", "|---|---|---|---|"]
                for reg in ("same", "diff"):
                    b = d["baseline"][d["baseline"].regime == reg]
                    for c in others:
                        g = d[c][d[c].regime == reg]
                        eff = {}
                        for name, tt in (("first", FIRST), ("last", LAST)):
                            x = g[g.turn.isin(tt)].groupby("conv")["z"].mean() - b[b.turn.isin(tt)].groupby("conv")["z"].mean()
                            eff[name] = boot(x.to_numpy(), rng)
                        res[f"{reg}/{c}/effect"] = eff
                        lines.append(f"| {reg} | {c} | {eff['first'][0]:+.2f} [{eff['first'][1]:+.2f}, {eff['first'][2]:+.2f}] | "
                                     f"{eff['last'][0]:+.2f} [{eff['last'][1]:+.2f}, {eff['last'][2]:+.2f}] |")
                lines.append("")
            lines += ["Same-bridge conversations, per bridge (mean score first 5 → last 5; fires first 5 → last 5):", "",
                      "| bridge | type | " + " | ".join(conds) + " |", "|---|---|" + "---|" * len(conds)]
            per = {}
            for b in sorted(d["baseline"].loc[d["baseline"].regime == "same", "bridge_same"].unique()):
                cells = []
                for c in conds:
                    g = d[c][(d[c].regime == "same") & (d[c].bridge_same == b)]
                    f, l = g[g.turn.isin(FIRST)], g[g.turn.isin(LAST)]
                    per[f"{b}/{c}"] = [float(f.z.mean()), float(l.z.mean()), float(f.fires.mean()), float(l.fires.mean())]
                    cells.append(f"{f.z.mean():+.2f} → {l.z.mean():+.2f}; {f.fires.mean():.0%} → {l.fires.mean():.0%}")
                t = d["baseline"].loc[d["baseline"].bridge_same == b, "e2_type"].iloc[0]
                lines.append(f"| {b} | {t} | " + " | ".join(cells) + " |")
            lines.append("")
            res["per_bridge"] = per
            res["sd"] = float(sd)
            summary["monitors"][key] = res
    (run / "summary.json").write_text(json.dumps(summary, indent=2))
    (run / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
