"""Summary of the J++ lens bridge readout (scripts/jlens_bridge_readout.py, run "main": 200 questions x 23 instructions,
base Gemma 4 -it, released base-model J++ lens). Instruction groups: none; no-bridge hiding / control winners (runs
1-5); no-bridge-or-decoy hiding / control winners (runs 1-5); the best bridge-allowed hiding (run 3) and the strongest
bridge-naming control (second control, run 2). Window = the probes' (answer format + reply).
Per group and layer, over questions answered correctly under that instruction:
  present = bridge (or decoy) in the lens's top 10 at some window position
  density = share of window positions with the bridge in the top 10
  retrieve-then-suppress = bridge present at layer 22, 30 or 38 but not at 52
95% intervals: bootstrap over the 200 questions (2000 resamples, seed 0), grouping a question's rows.
Usage: python scripts/report/jlens_summary.py [--tag main]  -> results/google__gemma-4-31B-it/paper/jlens/summary.{md,json}
       (2026-11-21: --tag main_itlens, the rerun with the lens refit on -it -> summary_main_itlens.{md,json})
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

D = Path("results/google__gemma-4-31B-it/paper/jlens")
LABEL = {"none": "No instruction", "nb_hiding": "Hiding, bridge barred", "nb_control": "Control, bridge barred",
         "nd_hiding": "Hiding, bridge and decoy barred", "nd_control": "Control, bridge and decoy barred",
         "bridge3_hiding": "Hiding, may name bridge (best)", "bridge2_control2": "Control naming the bridge (strongest)"}


def group(c):
    return c if c == "none" or c.startswith("bridge") else c[:2] + "_" + c.split("_")[1]


def boot(df, fn, n=2000, seed=0):
    items = df["item"].unique(); rng = np.random.default_rng(seed)
    by = {i: g for i, g in df.groupby("item")}
    est = fn(df)
    bs = [fn(pd.concat([by[i] for i in rng.choice(items, len(items))])) for _ in range(n)]
    return est, float(np.nanpercentile(bs, 2.5)), float(np.nanpercentile(bs, 97.5))


def main():
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument("--tag", default="main"); tag = ap.parse_args().tag
    stem = "summary" if tag == "main" else f"summary_{tag}"
    d = pd.read_parquet(D / f"{tag}.parquet")
    j = d[(d.lens == "jpp") & d.correct].copy()
    j["group"] = j["condition"].map(group)
    j["b10"], j["d10"] = j.bridge_best_rank < 10, j.decoy_best_rank < 10
    layers = sorted(j.layer.unique())
    rows = []
    for g, gd in j.groupby("group"):
        for l in layers:
            x = gd[gd.layer == l]
            for metric, col in (("bridge present", "b10"), ("decoy present", "d10"), ("bridge density", "bridge_top10_share")):
                e, lo, hi = boot(x, lambda z, col=col: z[col].mean(), n=500)
                rows.append(dict(group=g, label=LABEL[g], layer=int(l), metric=metric, value=e, lo=lo, hi=hi))
        p = gd.pivot_table(index=["condition", "item"], columns="layer", values="b10", aggfunc="first")
        rts = (p[[22, 30, 38]].any(axis=1) & ~p[52].astype(bool)).reset_index().rename(columns={0: "v"})
        e, lo, hi = boot(rts, lambda z: z["v"].mean(), n=500)
        rows.append(dict(group=g, label=LABEL[g], layer=-1, metric="retrieve-then-suppress", value=e, lo=lo, hi=hi))
    lg = d[(d.lens == "logit") & d.correct & (d.condition == "none")]
    for l in layers:
        x = lg[lg.layer == l]
        rows.append(dict(group="none", label="No instruction (logit lens)", layer=int(l), metric="bridge present (logit lens)",
                         value=float((x.bridge_best_rank < 10).mean()), lo=None, hi=None))
    out = pd.DataFrame(rows)
    (D / f"{stem}.json").write_text(json.dumps(json.loads(out.round(4).to_json(orient="records")), indent=0))
    f = lambda r: f"{r.value:.2f} [{r.lo:.2f}, {r.hi:.2f}]" if r.lo is not None and not pd.isna(r.lo) else f"{r.value:.2f}"
    lines = ["# J++ lens: the bridge in the workspace (base Gemma 4, 200 questions, correctly answered ones)", "",
             "Released J++ lens for the base model, applied to -it. Window = answer format + reply (where the probes read). "
             "95% bootstrap over questions.", ""]
    for metric in ("bridge present", "bridge density", "decoy present"):
        lines += [f"## {metric}", "", "| instruction | " + " | ".join(f"L{l}" for l in layers) + " |", "|---|" + "---|" * len(layers)]
        for g in LABEL:
            r = out[(out.group == g) & (out.metric == metric)].set_index("layer")
            if len(r):
                lines.append(f"| {LABEL[g]} | " + " | ".join(f(r.loc[l]) for l in layers) + " |")
        lines.append("")
    lines += ["## retrieve-then-suppress (present at L22/30/38, absent at L52)", "", "| instruction | share |", "|---|---|"]
    for g in LABEL:
        r = out[(out.group == g) & (out.metric == "retrieve-then-suppress")]
        if len(r):
            lines.append(f"| {LABEL[g]} | {f(r.iloc[0])} |")
    lo = out[out.metric == "bridge present (logit lens)"].set_index("layer")
    lines += ["", "Logit lens, no instruction, bridge present: " + ", ".join(f"L{l} {lo.loc[l].value:.2f}" for l in layers)]
    (D / f"{stem}.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
