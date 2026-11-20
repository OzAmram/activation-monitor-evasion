"""Grade the instruction model on the J++ repository's readout evals (their fit-weights and evaluate stages keep only
items the model answers correctly, from a CSV with one column per model; the shipped CSV has only Qwen 3.6 27B).
Uses their own ReadoutEvalRunner.grade_model_correctness (one greedy next-token step per item, raw text).
Runs inside the J++ repository's environment, from its root.
Usage: python grade_correctness.py --hf-model-name google/gemma-4-31B-it --out runs/correctness.csv
"""
import argparse

import pandas as pd
from lens_evals.readout_evals.readout_eval_items import MODEL_CORRECTNESS_CSV, load_readout_eval_items
from lens_evals.readout_evals.readout_evals import ReadoutEvalRunner
from workspace_lens import get_hf_model

ap = argparse.ArgumentParser()
ap.add_argument("--hf-model-name", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--max-seq-len", type=int, default=512)  # their RECIPE_READOUT_MAX_SEQ_LEN
a = ap.parse_args()
model = get_hf_model(a.hf_model_name, attn_implementation="sdpa")
items = load_readout_eval_items()
df = ReadoutEvalRunner(model, {}, layers=[8], max_seq_len=a.max_seq_len).grade_model_correctness(items, hf_model_name=a.hf_model_name)
old = pd.read_csv(MODEL_CORRECTNESS_CSV)
out = old.merge(df, on=["eval", "item"], how="outer")
out.to_csv(a.out, index=False)
g = df[a.hf_model_name].dropna()
print(f"graded {len(g)} items: {int(g.astype(bool).sum())} correct ({g.astype(bool).mean():.3f}); {len(df) - len(g)} ungradeable")
