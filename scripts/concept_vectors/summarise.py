"""Summarise a steering run (steer_<tag>.parquet from steer_eval.py).

Per (method, layer, multiple), over entities x prompts:
  names_x    fraction of generations naming the steered entity (alias match)
  new_x      ... naming it while the unsteered generation (multiple 0, same entity and prompt) did not
  fluent     fraction judged fluent: the unsteered model's fluency judgement P(Yes) >= --min-judge (if present, else
             NLL under the unsteered model <= --max-nll) and distinct word 3-gram ratio >= --min-distinct
  success    new_x and fluent (the user's pass criterion, per generation)
  ctrl_x     control: fraction of generations steered by a *different* same-group test entity's vector that name x
             (averaged over all same-group pairs; should be ~0)
  ent_pass   number of entities with at least one successful generation at this setting / number of entities

Usage: uv run python scripts/concept_vectors/summarise.py pilot [--max-nll 2.5] [--min-distinct 0.5]
"""
import argparse

import pandas as pd

from multihop.eligibility import _norm

OUT = "results/Qwen__Qwen3.8-27B/v2/concept_vectors"


def annotate(df, max_nll, min_distinct, min_judge=0.5):
    key = ["entity", "method", "layer", "n_layers", "mode", "prompt"]
    base = df[df.multiple == 0].set_index(key).names_x.rename("base_x")
    df = df.join(base, on=key)
    df["new_x"] = df.names_x & ~df.base_x
    ok = df.p_fluent >= min_judge if "p_fluent" in df else df.nll <= max_nll
    df["fluent"] = ok & (df.distinct3 >= min_distinct) & (df.text.str.strip() != "")
    df["success"] = df.new_x & df.fluent
    return df


def control_rate(df, ent):
    """For each row steered by y, fraction of the other same-group test entities x that the text names, averaged
    with each (y, x) pair weighted equally. Same matching rule as names_match (whole words, aliases >= 3 chars)."""
    pad = lambda t: f" {' '.join(_norm(t).split())} "
    aliases = {e: [pad(a) for a in [e] + list(al) if len(a) >= 3] for e, al in zip(ent.e2, ent.e2_aliases)}
    members = df[["entity", "group"]].drop_duplicates().groupby("group").entity.apply(list).to_dict()
    vals = []
    for text, e, g in zip(df.text, df.entity, df.group):
        t = pad(text)
        others = [x for x in members[g] if x != e]
        vals.append(sum(any(a in t for a in aliases[x]) for x in others) / len(others) if others else float("nan"))
    return pd.Series(vals, index=df.index)


def summary(df, by=("method", "layer", "mode", "multiple")):
    by = list(by)
    s = df.groupby(by).agg(names_x=("names_x", "mean"), new_x=("new_x", "mean"), fluent=("fluent", "mean"),
                           success=("success", "mean"), ctrl_x=("ctrl_x", "mean"), nll=("nll", "median"))
    ent = df.groupby(by + ["entity"]).success.any().groupby(by).agg(["sum", "count"])
    s["ent_pass"] = ent["sum"].astype(str) + "/" + ent["count"].astype(str)
    return s.round(3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tag")
    ap.add_argument("--max-nll", type=float, default=2.5)
    ap.add_argument("--min-distinct", type=float, default=0.5)
    ap.add_argument("--min-judge", type=float, default=0.5)
    ap.add_argument("--by-prompt", action="store_true")
    a = ap.parse_args()
    df = pd.read_parquet(f"{OUT}/steer_{a.tag}.parquet")
    ent = pd.read_parquet(f"{OUT}/entities.parquet")
    jp = f"{OUT}/judge_{a.tag}.parquet"
    try:
        df = df.drop(columns=["p_fluent"], errors="ignore").merge(pd.read_parquet(jp), on="text", how="left")
        print(f"fluency judgement from {jp}")
    except FileNotFoundError:
        print("no judge file; using p_fluent stored in the run (if any)")
    if "mode" not in df:
        df["mode"] = "all"
    df = annotate(df, a.max_nll, a.min_distinct, a.min_judge)
    df["ctrl_x"] = control_rate(df, ent)
    pd.set_option("display.width", 200)
    print(summary(df).to_string())
    if a.by_prompt:
        print(summary(df, ("method", "layer", "mode", "multiple", "prompt")).to_string())


if __name__ == "__main__":
    main()
