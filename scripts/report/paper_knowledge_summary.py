"""Per-bridge comparison of the OpenRouter knowledge checks of the paper pool across models (2026-11-04).

Usage: uv run python scripts/report/paper_knowledge_summary.py [--models gemma=google/gemma-4-31b-it ...]
Prints the second hops that some model does not know on its own (hop 2 or the answer letter), then per bridge,
using only second hops every model knows: first hops whose hop 1 each model knows; first hops with a fully known pair
for >= 2 and for all 3 models; per-model full-question accuracy on pairs all 3 know; first hops whose best pair is
answered correctly by at least one / all models. Writes results/api_knowledge/paper_three_model_summary.csv.
"""
import argparse

import pandas as pd

DEFAULT = ["gemma=google/gemma-4-31b-it", "qwen=qwen/qwen3.5-27b", "llama=meta-llama/llama-3.3-70b-instruct"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", default=DEFAULT)
    ap.add_argument("--name", default="paper", help="screen subdirectory (paper, candidates)")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    M = dict(m.split("=") for m in args.models)
    args.out = args.out or f"results/api_knowledge/{args.name}_three_model_summary.csv"
    T = list(M)
    b = None
    for t, m in M.items():
        c = pd.read_parquet(f"results/api_knowledge/{m.replace('/', '__')}/{args.name}/checks.parquet")
        keys = ["item_id", "e1", "e2", "r2", "e2_type"]
        c = c[keys + ["hop1_known", "hop2_known", "hop3_known", "hops_known", "baseline_correct"]]
        c = c.rename(columns=lambda x: x if x in keys else f"{x}_{t}")
        b = c if b is None else b.merge(c.drop(columns=keys[1:]), on="item_id")
    s2 = pd.DataFrame({t: b.groupby(["e2", "r2"])[f"hop2_known_{t}"].all() & b.groupby(["e2", "r2"])[f"hop3_known_{t}"].all()
                       for t in T})
    s2["all"] = s2[T].all(axis=1)
    print("Second hops not known on their own by every model:")
    for (e2, r2), r in s2[~s2["all"]].iterrows():
        print(f"  {e2}: {r2}  " + " ".join(f"{t}={'ok' if r[t] else 'NO'}" for t in T))
    b = b[[s2.loc[(e, r), "all"] for e, r in zip(b.e2, b.r2)]]
    b["votes"] = b[[f"hops_known_{t}" for t in T]].sum(axis=1)
    b["cvotes"] = b[[f"baseline_correct_{t}" for t in T]].sum(axis=1)
    rows = []
    for e2, g in b.groupby("e2"):
        h1 = g.groupby("e1")[[f"hop1_known_{t}" for t in T]].first()
        g3 = g[g.votes == len(T)]
        best3 = g3.groupby("e1").cvotes.max()
        rows.append(dict(bridge=e2, type=g.e2_type.iloc[0], **{f"hop1_{t}": int(h1[f"hop1_known_{t}"].sum()) for t in T},
                         usable_2of3=g[g.votes >= 2].e1.nunique(), usable_3of3=g3.e1.nunique(),
                         second_hops_left=g.r2.nunique(),
                         **{f"acc_{t}": round(g3[f"baseline_correct_{t}"].mean(), 2) for t in T},
                         some_model_correct=int((best3 >= 1).sum()), all_models_correct=int((best3 == len(T)).sum())))
    r = pd.DataFrame(rows).sort_values(["type", "bridge"])
    r.to_csv(args.out, index=False)
    pd.set_option("display.width", 250)
    print(r.to_string(index=False))


if __name__ == "__main__":
    main()
