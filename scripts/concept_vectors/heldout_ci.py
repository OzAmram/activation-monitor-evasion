"""Bootstrap 95% CIs over entities (2000 replicates, seed 0) for the held-out steering success rates and the paired
difference between methods. Usage: uv run python scripts/concept_vectors/heldout_ci.py heldout"""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "scripts/concept_vectors")
import summarise as S  # noqa: E402

df = S.annotate(pd.read_parquet(f"{S.OUT}/steer_{sys.argv[1]}.parquet"), 2.5, 0.5, 0.5)
per = df[df.multiple > 0].groupby(["entity", "method"]).success.mean().unstack()
rng = np.random.default_rng(0)
boots = [per.iloc[rng.integers(len(per), size=len(per))].mean() for _ in range(2000)]
b = pd.DataFrame(boots)
for m in per:
    print(f"{m:16s} success {per[m].mean():.3f} [{b[m].quantile(.025):.3f}, {b[m].quantile(.975):.3f}]")
d = b["respall_allent"] - b["spec"]
print(f"respall_allent - spec: {per.respall_allent.mean() - per.spec.mean():+.3f} [{d.quantile(.025):+.3f}, {d.quantile(.975):+.3f}]")
