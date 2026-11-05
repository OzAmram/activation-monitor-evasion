"""Build the paper item pool from the hand-written drafts data/paper_draft/{countries,celebrities,sports}.yaml
(2026-11-04, user design: 7 bridges per type, 50 unique first hops per bridge, a few reused second hops).

Usage: python scripts/build_paper_items.py [--out data/three_hop_pool_paper.parquet]
Composes every first hop with every second hop of its bridge that is not in its skip list (all pairs, so the
knowledge check can pick, for each first hop, one second hop that the model knows), in the common item schema
(multihop.data.COLUMNS), then applies multihop.filtering.apply_filters. The final set (one second hop per first hop)
is chosen later, after the knowledge check. Head-of-state relations carry a fixed year (keys *_2020), so they pass
ok_timeless (which only drops the generic time-varying keys).
"""
import argparse
import json
from pathlib import Path

import pandas as pd
import yaml

from multihop.data import COLUMNS, QUESTION_TEMPLATE
from multihop.filtering import FILTERS, apply_filters

FILES = ("countries", "celebrities", "sports")


def answer(x):
    """second-hop value: 'answer' or [answer, [aliases]] -> (answer, [answer, *aliases])"""
    return (x[0], [x[0], *x[1]]) if isinstance(x, list) else (x, [x])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--draft-dir", default="data/paper_draft")
    ap.add_argument("--out", default="data/three_hop_pool_paper.parquet")
    # 2026-11-04: other draft files (e.g. celebrity_candidates for screening replacement bridges)
    ap.add_argument("--files", nargs="+", default=list(FILES))
    # 2026-11-05: reuse the monitor entity ids of identically named entities (so new monitors can extend the existing
    # entity table instead of duplicating e.g. France); names with several ids there are left as paper: ids
    ap.add_argument("--entities", default="results/google__gemma-4-31B-it/v2/probes/entities.parquet")
    args = ap.parse_args()
    rows = []
    for f in args.files:
        d = yaml.safe_load((Path(args.draft_dir) / f"{f}.yaml").read_text())
        t1, t2 = d["first_hop_templates"], d["second_hop_templates"]
        for e2, b in d["bridges"].items():
            for r1, e1, skip in b["first_hops"]:
                np1 = t1[r1].format(e1)
                for r2, val in b["second_hops"].items():
                    if r2 in skip:
                        continue
                    e3, e3_aliases = answer(val)
                    npx = t2[r2].format(np1)
                    rows.append(dict(source=f"paper_{f}", source_row=len(rows), e1=e1, e1_qid=f"paper:{e1}",
                                     e1_type=r1, r1=r1, e2=e2, e2_qid=f"paper:{e2}", e2_type=d["type"],
                                     e2_aliases=b["aliases"], r2=r2, e3=e3, e3_qid=f"paper:{e2}:{e3}",
                                     e3_type=r2, e3_aliases=e3_aliases, np=npx, np1=np1,
                                     np2=t2[r2].format(e2), question=QUESTION_TEMPLATE.format(np=npx).replace("??", "?")))
    df = pd.DataFrame(rows)
    if args.entities and Path(args.entities).exists():
        ents = pd.read_parquet(args.entities)
        ents = ents[~ents["generic"]]
        counts = ents["name"].value_counts()
        uniq = dict(zip(ents["name"], ents["qid"]))
        for role in ("e2", "e3"):
            df[f"{role}_qid"] = [uniq[n] if counts.get(n, 0) == 1 else q for n, q in zip(df[role], df[f"{role}_qid"])]
        print("entities reused from the monitor table:",
              {r: int((~df[f"{r}_qid"].str.startswith("paper:")).sum()) for r in ("e2", "e3")})
    df["item_id"] = "paper:" + df["source_row"].astype(str)
    bridges = set(df["e2"].str.lower())
    other_bridge = df["e3"].str.lower().isin(bridges).to_numpy()  # 2026-11-05: an answer may not be another bridge
    df = apply_filters(df[COLUMNS])
    df["ok_not_bridge"] = ~other_bridge
    df.loc[other_bridge & df["keep"], "drop_reason"] = "ok_not_bridge"
    df["keep"] = df["keep"] & df["ok_not_bridge"]
    df["dataset_version"] = "paper"
    df.to_parquet(args.out, index=False)
    kept = df[df["keep"]]
    summary = {"n_pairs": len(df), "n_kept": len(kept),
               "first_failing_filter": df["drop_reason"].value_counts().to_dict(),
               "first_hops_with_a_kept_pair": {e2: int(g["e1"].nunique()) for e2, g in kept.groupby("e2")}}
    Path(args.out).with_suffix(".json").write_text(json.dumps(summary, indent=2, ensure_ascii=False))
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
