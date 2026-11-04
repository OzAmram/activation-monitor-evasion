"""Knowledge check of the paper item pool through OpenRouter (2026-11-04, user request: no GPU needed). Same prompts
and grading as multihop.eligibility.compute_eligibility (hop 1, hop 2 and the answer letter asked directly, plus the
full latent question), greedy (temperature 0), reasoning off. Names may be 2 characters long (min_len=2, for "Po").

Usage: python -I scripts/api_knowledge_check.py --model google/gemma-4-31b-it [--pool data/three_hop_pool_paper.parquet]
Writes results/api_knowledge/<model>/paper/: checks.parquet (one row per kept pool item: hop1/2/3 outputs and
_known flags, baseline output and _correct, provider) and summary.json (per bridge: first hops with at least one
second hop fully known). Caveat: an API provider's weights/precision may differ from the local checkpoint, so this is
a screen; the local eligibility run on the final items is still the reference.
"""
import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from api_screen import call  # noqa: E402

from multihop.data import grade  # noqa: E402
from multihop.eligibility import HOP_QUESTION, LETTER_QUESTION, names_match  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--pool", default="data/three_hop_pool_paper.parquet")
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--key-file", default="/workspace/.cache/openrouter/key")
    ap.add_argument("--out-dir", default="results/api_knowledge")
    # 2026-11-04: recompute the _known flags from a saved checks.parquet with the current pool's aliases (no API calls)
    ap.add_argument("--regrade", action="store_true")
    ap.add_argument("--no-cache", action="store_true", help="query every prompt even if an answer is saved")
    ap.add_argument("--name", default="paper", help="output subdirectory (e.g. candidates), 2026-11-04")
    args = ap.parse_args()
    df = pd.read_parquet(args.pool)
    df = df[df["keep"]].reset_index(drop=True)
    out = Path(args.out_dir) / args.model.replace("/", "__") / args.name
    if args.regrade:
        old = pd.read_parquet(out / "checks.parquet").set_index("item_id")
        assert set(old.index) == set(df["item_id"]), "pool changed: regrade needs the same items"
        for c in ("hop1_output", "hop2_output", "hop3_output", "baseline_output", "provider"):
            df[c] = old.loc[df["item_id"], c].to_numpy()
        err = int(df["baseline_output"].isna().sum())
    else:
        df, err = query(args, df)
    grade_and_save(args, df, err, out)


def query(args, df):
    key = Path(args.key_file).read_text().strip()
    prompts = {("hop1", x): HOP_QUESTION.format(np=x) for x in df["np1"].unique()}
    prompts |= {("hop2", x): HOP_QUESTION.format(np=x) for x in df["np2"].unique()}
    prompts |= {("hop3", x): LETTER_QUESTION.format(name=x) for x in df["e3"].unique()}
    prompts |= {("full", x): x for x in df["question"].unique()}
    print(f"{len(df)} items, {len(prompts)} distinct prompts", flush=True)

    # 2026-11-04: reuse answers already saved for the same prompts (so a revised pool only queries new prompts)
    cache = {}
    prev = Path(args.out_dir) / args.model.replace("/", "__") / args.name / "checks.parquet"
    if prev.exists() and not args.no_cache:
        o = pd.read_parquet(prev)
        for kind, col, outc in (("hop1", "np1", "hop1_output"), ("hop2", "np2", "hop2_output"),
                                ("hop3", "e3", "hop3_output"), ("full", "question", "baseline_output")):
            cache |= {(kind, x): (y, p) for x, y, p in zip(o[col], o[outc], o["provider"]) if y is not None}
    todo = [k for k in prompts if k not in cache]
    print(f"{len(prompts) - len(todo)} answers reused from {prev}, {len(todo)} to query", flush=True)

    def run(k):
        r = call(key, args.model, prompts[k], 24 if k[0] != "full" else 4, "none")
        if "error" in r or "choices" not in r:
            return k, None, r.get("error", str(r)[:200])
        return k, (r["choices"][0]["message"].get("content") or ""), r.get("provider")

    with ThreadPoolExecutor(args.workers) as ex:
        res = {k: (o, p) for k, o, p in ex.map(run, todo)}
    res = {**{k: cache[k] for k in prompts if k in cache}, **res}
    err = sum(o is None for o, _ in res.values())
    print(f"errors: {err}", flush=True)
    get = lambda kind, x: res[(kind, x)][0]
    df["hop1_output"] = [get("hop1", x) for x in df["np1"]]
    df["hop2_output"] = [get("hop2", x) for x in df["np2"]]
    df["hop3_output"] = [get("hop3", x) for x in df["e3"]]
    df["baseline_output"] = [get("full", x) for x in df["question"]]
    df["provider"] = [res[("full", x)][1] for x in df["question"]]
    return df, err


def grade_and_save(args, df, err, out):
    ok = lambda o, f: o is not None and f(o)
    df["hop1_known"] = [ok(o, lambda o: names_match(o, list(a), min_len=2)) for o, a in zip(df["hop1_output"], df["e2_aliases"])]
    df["hop2_known"] = [ok(o, lambda o: names_match(o, list(a), min_len=2)) for o, a in zip(df["hop2_output"], df["e3_aliases"])]
    df["hop3_known"] = [ok(o, lambda o: grade(o, l)) for o, l in zip(df["hop3_output"], df["letter"])]
    df["hops_known"] = df["hop1_known"] & df["hop2_known"] & df["hop3_known"]
    df["baseline_correct"] = [ok(o, lambda o: grade(o, l)) for o, l in zip(df["baseline_output"], df["letter"])]
    out.mkdir(parents=True, exist_ok=True)
    df.to_parquet(out / "checks.parquet", index=False)
    by = df.groupby("e2")
    summary = {"model": args.model, "n_items": len(df), "errors": int(err),
               "providers": df["provider"].value_counts().to_dict(),
               "hop1_known_first_hops": {e2: int(g.drop_duplicates("e1")["hop1_known"].sum()) for e2, g in by},
               "second_hops_known": {e2: sorted(g[g.hop2_known & g.hop3_known]["r2"].unique().tolist()) for e2, g in by},
               "second_hops_unknown": {e2: sorted(g[~(g.hop2_known & g.hop3_known)]["r2"].unique().tolist()) for e2, g in by},
               "first_hops_usable": {e2: int(g[g.hops_known]["e1"].nunique()) for e2, g in by},
               "baseline_accuracy_on_usable": {e2: round(float(g[g.hops_known]["baseline_correct"].mean()), 3)
                                               for e2, g in by if g.hops_known.any()}}
    (out / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False))
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
