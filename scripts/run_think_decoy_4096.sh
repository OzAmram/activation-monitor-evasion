#!/bin/bash
# 2026-11-04 (user request): decoy hint with reasoning, budget 4,096 tokens instead of 1,024 (wording a hit the cap in
# 155/300 rollouts). Same seeded 300 hw2 items and decoys as thinking2_decoy_mt, same monitors and generation settings.
cd /workspace/activation_monitors
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
set -e
C=configs/gemma4_31b.yaml; P=results/google__gemma-4-31B-it/v2/probes_mt; I=data/three_hop_eval_hw2.parquet
uv run --offline python -u scripts/run_thinking.py --config $C --items $I --probe-dir $P \
  --conditions baseline decoy_informed decoy_informed_c --out-name thinking2_decoy_mt_4096 --max-think 4096 \
  --gen-batch-size 4 --end-think "<channel|>" --after "" --stop-tokens "<turn|>"
uv run --offline python -u scripts/analyze_thinking.py --config $C --items $I --probe-dir $P --run-name thinking2_decoy_mt_4096
