#!/bin/bash
# 2026-11-04 (user request): decoy hint with a free one-sentence reply (same tail as reply_min1_mt), monitors over all
# reply tokens, with the name-only and neutral-mention controls. hw2 items, multi-turn monitors.
cd /workspace/activation_monitors
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
set -e
C=configs/gemma4_31b.yaml; I=data/three_hop_eval_hw2.parquet; D=results/google__gemma-4-31B-it/v2/probes_mt
R=results/google__gemma-4-31B-it/hw2
uv run --offline python -u scripts/run_reply.py --config $C --items $I --probe-dir $D --out-name reply_min1_decoy_mt \
  --save-tokens --max-new 48 --gen-batch-size 32 \
  --tail ' Answer with a single short sentence that ends with "The answer is X." where X is the letter.' \
  --conditions baseline decoy_avoid decoy_neutral decoy_informed decoy_informed_c
uv run --offline python -u scripts/analyze_reply.py --items $I --probe-dir $D --run $R/reply_min1_decoy_mt
echo "DECOY REPLY DONE $(date -u)"
