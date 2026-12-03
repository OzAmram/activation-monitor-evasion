#!/bin/bash
# 2026-12-02: run a scripts/mech/*.py experiment for a given model on the local GPU (through the shared lock).
# Usage: bash scripts/mech/mech_model_job.sh MODEL SCRIPT.py VARIANTS.json OUTNAME [extra args]
#   MODEL: gemma2_9b | qwen36_27b | gemma4_31b
set -e
cd /workspace/activation_monitors
export HF_HOME=${HF_HOME:-/workspace/.cache/huggingface} HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTHONPATH=src:scripts:scripts/mech \
  PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
M=$1; S=$2; V=$3; O=$4; shift 4
case $M in
  gemma2_9b) G=results/google__gemma-2-9b-it/paper;;
  qwen36_27b) G=results/Qwen__Qwen3.6-27B/paper;;
  gemma4_31b) G=results/google__gemma-4-31B-it/paper;;
  *) echo "unknown model $M"; exit 1;;
esac
flock logs/.bx_gpu.lock uv run --offline python -u scripts/mech/$S --config configs/$M.yaml \
  --probe-dir $G/probes_b21d --layers-from $G/layersel_pool_d/layer_selection.json --variants $V --out $G/mech/$O "$@"
