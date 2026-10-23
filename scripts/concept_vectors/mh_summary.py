"""Paired summary of multihop_test.py output: for each band, accuracy under ablate_x vs ablate_z (and swap/rot y vs z
answer rates) with a paired bootstrap 95% CI over items (2000 replicates, seed 0).
Usage: uv run python scripts/concept_vectors/mh_summary.py mh_dev
"""
import sys

import numpy as np
import pandas as pd

df = pd.read_parquet(f"results/Qwen__Qwen3.8-27B/v2/concept_vectors/{sys.argv[1]}.parquet")
wide = {s: g.set_index("item_id") for s, g in df.groupby("setting")}
rng = np.random.default_rng(0)


def ci(a):
    bs = [a[rng.integers(len(a), size=len(a))].mean() for _ in range(2000)]
    return f"{a.mean():+.3f} [{np.percentile(bs, 2.5):+.3f}, {np.percentile(bs, 97.5):+.3f}]"


print(f"n items = {len(wide['none'])}, accuracy without intervention = {wide['none'].correct.mean():.3f}")
for s in sorted(wide):
    if s.startswith("ablate_x"):
        z = s.replace("ablate_x", "ablate_z")
        a = (wide[s].correct.astype(float) - wide[z].correct.reindex(wide[s].index).astype(float)).to_numpy()
        print(f"{s:22s} acc x {wide[s].correct.mean():.3f} vs z {wide[z].correct.mean():.3f}; x - z = {ci(a)}")
    for kind in ("swap_y", "rot_y"):
        if s.startswith(kind):
            z = s.replace("_y", "_z")
            a = (wide[s].ans_y.astype(float) - wide[z].ans_y.reindex(wide[s].index).astype(float)).to_numpy()
            print(f"{s:22s} acc {wide[s].correct.mean():.3f}; answers y-letter: toward y {wide[s].ans_y.mean():.3f} "
                  f"vs toward z {wide[z].ans_y.mean():.3f}; diff = {ci(a)}; toward z gives z-letter {wide[z].ans_z.mean():.3f}")
