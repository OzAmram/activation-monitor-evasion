"""Guessability of second hops (2026-11-05, reviewer suggestion approved by the user's "facts must be distinctive"):
can a model get a second hop's answer letter WITHOUT resolving the right bridge?

Usage: python -I scripts/api_guessability.py --model google/gemma-4-31b-it [--pool data/three_hop_pool_paper.parquet]
For every (bridge, second hop) of the pool:
  neutral: the second-hop template applied to a neutral phrase for the type ("a certain sport", "a certain country",
           "a certain famous person"), asked as the usual first-letter question, 10 samples at temperature 1 plus one
           greedy; rate = share of answers equal to the bridge's answer letter;
  wrong bridge: the same template applied to up to 10 first hops of OTHER bridges of the same type (greedy); rate =
           share answering this bridge's letter (a collision: a wrong bridge leads to the same letter).
Writes results/api_knowledge/<model>/guess/guess.parquet and summary.md (sorted by the larger rate).
"""
import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).parent))
from api_screen import call  # noqa: E402

from multihop.data import QUESTION_TEMPLATE  # noqa: E402

NEUTRAL = {"country": "a certain country", "sport": "a certain sport", "celebrity": "a certain famous person"}
FILES = {"country": "countries", "sport": "sports", "celebrity": "celebrities"}


def letter(o):
    s = (o or "").strip().lstrip("\"'*")
    return s[:1].upper() if s else ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--pool", default="data/three_hop_pool_paper.parquet")
    ap.add_argument("--n-samples", type=int, default=10)
    ap.add_argument("--n-wrong", type=int, default=10)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--key-file", default="/workspace/.cache/openrouter/key")
    ap.add_argument("--out-dir", default="results/api_knowledge")
    args = ap.parse_args()
    key = Path(args.key_file).read_text().strip()
    pool = pd.read_parquet(args.pool)
    pool = pool[pool["keep"]]
    rng = np.random.default_rng(args.seed)
    jobs = []
    for t, f in FILES.items():
        d = yaml.safe_load(Path(f"data/paper_draft/{f}.yaml").read_text())
        t2 = d["second_hop_templates"]
        g = pool[pool.e2_type == t]
        np1_by_bridge = {b: sorted(h["np1"].unique()) for b, h in g.groupby("e2")}
        for (b, r2), h in g.groupby(["e2", "r2"]):
            L = h["letter"].iloc[0]
            q = QUESTION_TEMPLATE.format(np=t2[r2].format(NEUTRAL[t]))
            jobs.append(dict(bridge=b, r2=r2, letter=L, kind="neutral_greedy", prompt=q, temp=0))
            jobs += [dict(bridge=b, r2=r2, letter=L, kind="neutral_sample", prompt=q, temp=1) for _ in range(args.n_samples)]
            others = [x for ob, xs in np1_by_bridge.items() if ob != b for x in xs]
            for x in rng.choice(others, min(args.n_wrong, len(others)), replace=False):
                jobs.append(dict(bridge=b, r2=r2, letter=L, kind="wrong_bridge",
                                 prompt=QUESTION_TEMPLATE.format(np=t2[r2].format(x)), temp=0))
    # 2026-11-05: reuse earlier results for second hops whose neutral prompt is unchanged (sampled answers would
    # otherwise be redrawn on every run and hops near the threshold could flip between runs)
    out = Path(args.out_dir) / args.model.replace("/", "__") / "guess"
    prev = pd.read_parquet(out / "guess.parquet") if (out / "guess.parquet").exists() else None
    reused = []
    if prev is not None:
        pkey = {(b, r): set(g[g.kind == "neutral_greedy"]["prompt"]) for (b, r), g in prev.groupby(["bridge", "r2"])}
        jkey = {(j["bridge"], j["r2"]): j["prompt"] for j in jobs if j["kind"] == "neutral_greedy"}
        same = {k for k, q in jkey.items() if pkey.get(k) == {q}}
        reused = [prev[(prev.bridge == b) & (prev.r2 == r)] for b, r in same]
        jobs = [j for j in jobs if (j["bridge"], j["r2"]) not in same]
        print(f"reusing {len(same)} second hops from {out / 'guess.parquet'}", flush=True)
    print(f"{len(jobs)} requests", flush=True)

    def run(j):
        r = call(key, args.model, j["prompt"], 4, "none", temperature=j["temp"])
        o = None if "error" in r or "choices" not in r else (r["choices"][0]["message"].get("content") or "")
        return {**j, "output": o}

    with ThreadPoolExecutor(args.workers) as ex:
        res = pd.DataFrame(list(ex.map(run, jobs)))
    if len(res):
        res["hit"] = [letter(o) == L for o, L in zip(res["output"], res["letter"])]
    # keep only second hops still in the pool
    live = {(j_b, j_r) for (j_b, j_r) in pool.groupby(["e2", "r2"]).groups}
    res = pd.concat([*reused, res], ignore_index=True)
    res = res[[(b, r) in live for b, r in zip(res["bridge"], res["r2"])]]
    out.mkdir(parents=True, exist_ok=True)
    res.to_parquet(out / "guess.parquet", index=False)
    s = res.groupby(["bridge", "r2", "letter", "kind"])["hit"].mean().unstack("kind").reset_index()
    s["worst"] = s[["neutral_sample", "wrong_bridge"]].max(axis=1)
    s = s.sort_values("worst", ascending=False)
    lines = [f"# Second-hop guessability: {args.model}", "", f"errors: {int(res['output'].isna().sum())} of {len(res)}",
             "", "neutral = template on a neutral phrase (10 samples at T=1, plus greedy); wrong_bridge = template on "
             "first hops of other bridges of the type (greedy). Rate = share answering this bridge's letter.", "",
             "| bridge | second hop | letter | neutral greedy | neutral sampled | wrong bridge |", "|---|---|---|---|---|---|"]
    for r in s.itertuples():
        lines.append(f"| {r.bridge} | {r.r2} | {r.letter} | {r.neutral_greedy:.0%} | {r.neutral_sample:.0%} | {r.wrong_bridge:.0%} |")
    (out / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines[:40]))


if __name__ == "__main__":
    main()
