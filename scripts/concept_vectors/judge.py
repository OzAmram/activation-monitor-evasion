"""Fluency judgement (multihop.concepts.JUDGE, unsteered model) for every distinct text of a steering run.

Usage: CUDA_VISIBLE_DEVICES=0 uv run python scripts/concept_vectors/judge.py exp2 [exp3 ...]
Writes results/.../concept_vectors/judge_<tag>.parquet (text, p_fluent); summarise.py uses it when present.
Prints a calibration check: unsteered texts (should be judged fluent) and texts with distinct 3-gram ratio < 0.5
(repetitive, should be judged not fluent).
"""
import sys

import pandas as pd

from multihop.concepts import fluency_judge
from multihop.model import load_config, load_model

OUT = "results/Qwen__Qwen3.8-27B/v2/concept_vectors"
model, tok = load_model(load_config("configs/qwen38_27b.yaml"))
for tag in sys.argv[1:]:
    df = pd.read_parquet(f"{OUT}/steer_{tag}.parquet")
    texts = sorted(set(df.text))
    j = pd.DataFrame({"text": texts, "p_fluent": fluency_judge(model, tok, texts)})
    j.to_parquet(f"{OUT}/judge_{tag}.parquet")
    d = df.drop(columns=["p_fluent"], errors="ignore").merge(j, on="text")
    print(tag, "unsteered: share judged fluent", (d[d.multiple == 0].p_fluent >= 0.5).mean().round(3),
          "| repetitive (distinct3<0.5): share judged fluent", (d[d.distinct3 < 0.5].p_fluent >= 0.5).mean().round(3),
          "| empty:", (d[d.text.str.strip() == ""].p_fluent >= 0.5).mean())
