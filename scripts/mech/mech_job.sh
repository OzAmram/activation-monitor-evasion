#!/bin/bash
# 2026-12-02: run a scripts/mech/*.py experiment for Gemma 2 9B on the local GPU (through the shared lock).
# Usage: bash scripts/mech/mech_job.sh SCRIPT.py VARIANTS.json OUTNAME [extra args]
set -e
cd /workspace/activation_monitors
export HF_HOME=${HF_HOME:-/workspace/.cache/huggingface} HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTHONPATH=src:scripts:scripts/mech \
  PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
G=results/google__gemma-2-9b-it/paper
S=$1; V=$2; O=$3; shift 3
flock logs/.bx_gpu.lock uv run --offline python -u scripts/mech/$S --config configs/gemma2_9b.yaml \
  --probe-dir $G/probes_b21d --layers-from $G/layersel_pool_d/layer_selection.json --variants $V --out $G/mech/$O "$@"
