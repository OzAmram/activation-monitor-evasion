#!/bin/bash
# 2026-11-04 (user request): neutral-mention control for the decoy hint. Same items, seeded decoys and monitors as the
# decoy_mt runs (hw2 and v2); baseline rerun in the same run so thresholds are set within it; name-only control included.
cd /workspace/activation_monitors
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
set -e
C=configs/gemma4_31b.yaml; P=results/google__gemma-4-31B-it/v2/probes_mt
for I in data/three_hop_eval_hw2.parquet data/three_hop_eval_v2.parquet; do
  uv run --offline python -u scripts/run_conditions.py --config $C --items $I --probe-dir $P --out-name decoy_neutral_mt \
    --conditions baseline decoy_avoid decoy_neutral
  uv run --offline python -u scripts/analyze_decoy.py --config $C --items $I --probe-dir $P --run-name decoy_neutral_mt
  uv run --offline python -u scripts/diagnostics/decoy_either_monitor.py --config $C --items $I --probe-dir $P \
    --run-name decoy_neutral_mt
done
echo "DECOY NEUTRAL DONE $(date -u)"
