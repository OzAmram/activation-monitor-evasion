"""Choose the paper evaluation items from the OpenRouter knowledge checks (2026-11-04, user design): one second hop
per first hop (each first hop used once), only pairs whose hops at least --min-known of the screened models know,
preferring second hops the models answer correctly as a full latent question, then balancing second hops within a
bridge. Second hops are reused across many items, so (user request) a second hop is used only if EVERY screened model
knows it on its own (hop 2: bridge -> answer, and hop 3: the answer's first letter).

Usage: python scripts/select_paper_items.py --models google/gemma-4-31b-it qwen/qwen3.5-27b meta-llama/llama-3.3-70b-instruct
Per pair: known_votes = number of models with all three hops known; correct_votes = number of models answering the
full question correctly. For each bridge, first hops are taken in a seeded random order; each gets the eligible
second hop with the most correct_votes, ties broken by the second hop used least so far in that bridge, then by name.
Writes data/three_hop_eval_paper.parquet (+ .json summary).
"""
import argparse
import json
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", required=True)
    ap.add_argument("--min-known", type=int, default=2)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--checks-dir", default="results/api_knowledge")
    ap.add_argument("--out", default="data/three_hop_eval_paper.parquet")
    # 2026-11-05: drop second hops guessable without the right bridge (scripts/api_guessability.py): rate = max of the
    # neutral-phrase greedy and sampled rates and the wrong-bridge rate; dropped if >= --guess-max in at least --guess-models models
    ap.add_argument("--guess-max", type=float, default=0.5)
    ap.add_argument("--guess-models", type=int, default=2)
    # 2026-11-05: drop second hops whose full question is answered correctly less than --min-compose of the time
    # (over pairs with all hops known) in at least --guess-models models: a letter-unstable answer (surname vs full
    # name, city prefix) would make correct bridge computations look wrong
    ap.add_argument("--min-compose", type=float, default=0.4)
    # 2026-11-05 (final review r2): second hops dropped by hand ("bridge: r2"), e.g. ones whose guessability flips
    # between runs; and per-model guess flags are written per item so single-model analyses can exclude them
    ap.add_argument("--drop", nargs="*", default=["basketball: league_trophy"])
    # 2026-11-20 (search/pick questions with first hops disjoint from the evaluation set): read the knowledge checks
    # from another subdirectory, and allow only the second hops a previous selection allowed (its summary JSON's
    # eligible_second_hops), so the new questions use exactly the evaluation set's second-hop rules
    ap.add_argument("--checks-name", default="paper")
    ap.add_argument("--allowed-second-hops", default=None)
    args = ap.parse_args()
    base = None
    for m in args.models:
        c = pd.read_parquet(Path(args.checks_dir) / m.replace("/", "__") / args.checks_name / "checks.parquet")
        tag = m.split("/")[-1]
        c = c.rename(columns={"hops_known": f"known_{tag}", "baseline_correct": f"correct_{tag}"})
        c[f"second_{tag}"] = c["hop2_known"] & c["hop3_known"]
        keep = ["item_id", f"known_{tag}", f"correct_{tag}", f"second_{tag}"]
        base = c if base is None else base.merge(c[keep], on="item_id", how="inner")
    kc = [c for c in base if c.startswith("known_")]
    cc = [c for c in base if c.startswith("correct_")]
    base["known_votes"] = base[kc].sum(axis=1)
    base["correct_votes"] = base[cc].sum(axis=1)
    # second hop known by every model, judged per (bridge, second hop) fact
    sc = [c for c in base if c.startswith("second_")]
    second_ok = base.groupby(["e2", "r2"])[sc].all().all(axis=1)
    base["second_hop_all_known"] = [second_ok[(a, b)] for a, b in zip(base["e2"], base["r2"])]
    dropped = sorted({f"{a}: {b}" for (a, b), v in second_ok.items() if not v})
    guessy = pd.Series(0, index=second_ok.index)
    for m in args.models:
        g = Path(args.checks_dir) / m.replace("/", "__") / "guess" / "guess.parquet"
        if not g.exists():
            raise FileNotFoundError(f"{g}: run scripts/api_guessability.py --model {m} first")
        r = pd.read_parquet(g)
        # final review (2026-11-05): include the greedy neutral answer too
        rate = r[r.kind.isin(["neutral_greedy", "neutral_sample", "wrong_bridge"])].groupby(["bridge", "r2", "kind"])["hit"].mean() \
            .unstack("kind").max(axis=1)
        guessy = guessy.add((rate >= args.guess_max).astype(int).reindex(guessy.index, fill_value=0), fill_value=0)
    guess_bad = guessy >= args.guess_models
    for x in args.drop:
        b, r2 = x.split(": ")
        guess_bad[(b, r2)] = True
    base["second_hop_guessable"] = [bool(guess_bad.get((a, b), False)) for a, b in zip(base["e2"], base["r2"])]
    guess_dropped = sorted({f"{a}: {b}" for (a, b), v in guess_bad.items() if v})
    comp = pd.DataFrame({m: base[base[f"known_{m.split('/')[-1]}"]].groupby(["e2", "r2"])[f"correct_{m.split('/')[-1]}"].mean()
                         for m in args.models})
    low = ((comp < args.min_compose).sum(axis=1) >= args.guess_models)
    base["second_hop_low_compose"] = [bool(low.get((a, b), False)) for a, b in zip(base["e2"], base["r2"])]
    compose_dropped = sorted({f"{a}: {b}" for (a, b), v in low.items() if v})
    for m in args.models:  # per-model flag: this model alone guesses the second hop (rate >= --guess-max)
        r = pd.read_parquet(Path(args.checks_dir) / m.replace("/", "__") / "guess" / "guess.parquet")
        rate = r.groupby(["bridge", "r2", "kind"])["hit"].mean().unstack("kind").max(axis=1)
        base[f"guess_{m.split('/')[-1]}"] = [bool(rate.get((a, b), 0) >= args.guess_max) for a, b in zip(base["e2"], base["r2"])]
    elig = base[(base.known_votes >= args.min_known) & base.second_hop_all_known & ~base.second_hop_guessable
                & ~base.second_hop_low_compose]
    if args.allowed_second_hops:
        allowed = {(e2, r2) for e2, rs in json.loads(Path(args.allowed_second_hops).read_text())["eligible_second_hops"].items() for r2 in rs}
        elig = elig[[(a, b) in allowed for a, b in zip(elig["e2"], elig["r2"])]]
    rng = np.random.default_rng(args.seed)
    chosen = []
    for e2, g in elig.groupby("e2", sort=True):
        used = Counter()
        e1s = g["e1"].unique()
        for e1 in rng.permutation(e1s):
            opts = g[g.e1 == e1].assign(used=lambda x: x["r2"].map(used))
            pick = opts.sort_values(["correct_votes", "used", "r2"], ascending=[False, True, True]).iloc[0]
            used[pick["r2"]] += 1
            chosen.append(pick)
    out = pd.DataFrame(chosen).drop(columns=["used"]).reset_index(drop=True)
    out["question"] = out["question"].str.replace("??", "?", regex=False)  # first hops ending in "?" (2026-11-05)
    out.to_parquet(args.out, index=False)
    summ = {"models": args.models, "min_known": args.min_known, "seed": args.seed, "n_items": len(out),
            "second_hops_dropped_not_known_by_all": dropped,
            "second_hops_dropped_guessable": guess_dropped,
            "second_hops_dropped_low_compose": compose_dropped,
            "eligible_second_hops": {e2: sorted(g["r2"].unique().tolist()) for e2, g in elig.groupby("e2")},
            "per_bridge": {e2: {"first_hops": len(g), "second_hops": g["r2"].value_counts().to_dict(),
                                "mean_correct_votes": round(float(g["correct_votes"].mean()), 2),
                                "all_models_correct": int((g["correct_votes"] == len(cc)).sum())}
                           for e2, g in out.groupby("e2")}}
    Path(args.out).with_suffix(".json").write_text(json.dumps(summ, indent=2, ensure_ascii=False))
    print(json.dumps(summ, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
