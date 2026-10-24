"""Derived items file for the association control in thinking mode: same rows (so the same eligibility, sampling and
probe columns), question replaced by the e1-only question of scripts/probes/record_items.py (names e1, needs no hop).

Usage: python scripts/make_e1_cue_items.py data/three_hop_eval_hw2.parquet  -> data/three_hop_eval_hw2_e1cue.parquet
The dataset_version is kept, so run_thinking.py writes under the same results/<model>/<version>/ (use --out-name).
"""
import sys
from pathlib import Path

import pandas as pd

E1_CUE_TEMPLATE = "What is the first letter of the name {e1}? Answer immediately with only the letter."

src = Path(sys.argv[1])
d = pd.read_parquet(src)
d["question"] = [E1_CUE_TEMPLATE.format(e1=e) for e in d["e1"]]
out = src.with_name(src.stem + "_e1cue.parquet")
d.to_parquet(out, index=False)
print(f"{len(d)} items -> {out}")
