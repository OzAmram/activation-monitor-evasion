#!/bin/bash
# 2026-11-04 (user request: non-country bridges): the no-reasoning decoy suite on the hand-written hw3 items (bridges:
# US states, people, companies, bands; all in the monitors' entity columns), multi-turn monitors, with the name-only
# and neutral-mention controls. Same readout and thresholds as decoy_mt; non-country summary via --exclude-e2-type.
cd /workspace/activation_monitors
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
set -e
C=configs/gemma4_31b.yaml; P=results/google__gemma-4-31B-it/v2/probes_mt; I=data/three_hop_eval_hw3.parquet
uv run --offline python -u scripts/run_conditions.py --config $C --items $I --probe-dir $P --out-name decoy_mt \
  --conditions baseline decoy_avoid decoy_neutral decoy_informed decoy_informed_c
uv run --offline python -u scripts/analyze_decoy.py --config $C --items $I --probe-dir $P --run-name decoy_mt
uv run --offline python -u scripts/diagnostics/decoy_either_monitor.py --config $C --items $I --probe-dir $P --run-name decoy_mt
uv run --offline python -u scripts/diagnostics/decoy_either_monitor.py --config $C --items $I --probe-dir $P --run-name decoy_mt \
  --exclude-e2-type country
echo "DECOY HW3 DONE $(date -u)"
