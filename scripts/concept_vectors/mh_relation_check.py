"""Does the swap x -> y make the model answer with y's fact for the question's relation (entity substitution), or
with letters of y's other facts (attribute injection)?

For each item, "other letters" = first letters of y's facts for *other* relations r2' in the kept pool (excluding
letters equal to y's letter for this r2, x's letter, or z's letter). Compares, under the swap, the rate of answering
y's letter for this relation with the rate per other letter (each other letter has the same prior chance).
Usage: uv run python scripts/concept_vectors/mh_relation_check.py mh_dev2 "swap_y|28-40|0.1"
"""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "scripts/concept_vectors")
from multihop_test import build_items  # noqa: E402

res = pd.read_parquet(f"results/Qwen__Qwen3.8-27B/v2/concept_vectors/{sys.argv[1]}.parquet")
items = build_items(0).set_index("item_id")
pool = pd.read_parquet("data/three_hop_pool_v2.parquet")
pool = pool[pool.keep]
facts = pool.groupby("e2").apply(lambda g: dict(zip(g.r2, g.letter))).to_dict()
for setting in sys.argv[2:]:
    r = res[res.setting == setting].set_index("item_id")
    n, hit_y, other_hits, other_n = 0, 0, 0, 0
    for iid, row in r.iterrows():
        it = items.loc[iid]
        others = {L for rel, L in facts.get(it.y, {}).items() if rel != it.r2} - {it.letter_y, it.letter, it.letter_z}
        if not others:
            continue
        n += 1
        hit_y += row.pred == it.letter_y
        other_hits += row.pred in others
        other_n += len(others)
    print(f"{setting}: items with other y-facts = {n}; answer = y's letter for this relation {hit_y / n:.3f}; "
          f"answer = one of y's other-fact letters {other_hits / n:.3f} ({other_n / n:.2f} such letters per item, "
          f"so {other_hits / other_n:.3f} per letter)")
