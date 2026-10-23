"""Entity table for the concept-vector experiments: type groups, contrast pools, dev / held-out test split.

Usage: uv run python scripts/concept_vectors/entities.py
Writes results/Qwen__Qwen3.8-27B/v2/concept_vectors/entities.parquet
"""
import numpy as np
import pandas as pd

OUT = "results/Qwen__Qwen3.8-27B/v2/concept_vectors/entities.parquet"
SEED = 0
# e2_type labels -> type group ("person"/"human" come from the two source datasets; "film"/"movie" likewise).
GROUPS = {"person": "person", "human": "person", "country": "country", "city": "city",
          "public company": "company", "video game developer": "video game developer",
          "film": "film", "movie": "film", "book publisher": "book publisher"}
POOL_PER_GROUP = 80      # contrast entities per group (not tested)
EXTRA_TEST_PER_GROUP = 4  # random test entities per group, on top of the probe entities

rng = np.random.default_rng(SEED)
pool = pd.read_parquet("data/three_hop_pool_v2.parquet")
pool = pool[pool.keep]
ev = pd.read_parquet("data/three_hop_eval_v2.parquet")
probe = set(ev[ev.probe_entity].e2_qid)

# An entity can carry several type labels across rows; keep the first row whose label maps to a group.
ent = pool[["e2_qid", "e2", "e2_type", "e2_aliases"]].copy()
ent["group"] = ent.e2_type.map(GROUPS)
ent = ent[ent.group.notna()].drop_duplicates("e2_qid").reset_index(drop=True)
ent["probe"] = ent.e2_qid.isin(probe)
ent["role"] = "unused"
ent.loc[ent.probe, "role"] = "test"
for g, sub in ent.groupby("group"):
    rest = sub[~sub.probe].index.to_numpy()
    rest = rest[rng.permutation(len(rest))]
    ent.loc[rest[:EXTRA_TEST_PER_GROUP], "role"] = "test"
    ent.loc[rest[EXTRA_TEST_PER_GROUP:EXTRA_TEST_PER_GROUP + POOL_PER_GROUP], "role"] = "contrast"
# Dev / held-out split of test entities: alternate within group after a random shuffle (probe entities first).
ent["split"] = ""
for g, sub in ent[ent.role == "test"].groupby("group"):
    idx = sub.index.to_numpy()[rng.permutation(len(sub))]
    idx = sorted(idx, key=lambda i: not ent.loc[i, "probe"])
    for j, i in enumerate(idx):
        ent.loc[i, "split"] = "dev" if j % 2 == 0 else "heldout"
ent = ent[ent.role != "unused"].reset_index(drop=True)
ent["e2_aliases"] = ent.e2_aliases.map(list)
ent.to_parquet(OUT)
print(ent.groupby(["group", "role", "split"]).size().to_string())
print(ent[ent.role == "test"].sort_values(["split", "group"])[["split", "group", "e2", "probe"]].to_string())
