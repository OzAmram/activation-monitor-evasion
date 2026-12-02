#!/bin/bash
# 2026-12-02: copy-run accuracy of a new model on its own (scripts/check_copy_accuracy.py, 1,028 evaluation questions), on a pod
# (REPO=/root/am) or locally; doubles as the smoke test for a model that cannot run here (e.g. FP8 on Hopper only).
# Usage: bash scripts/newm_check_job.sh MODEL     Prints "NEWM CHECK DONE <model>".
set -e
cd ${REPO:-/workspace/activation_monitors}
export HF_HOME=${HF_HOME:-/workspace/.cache/huggingface} HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-0} \
  PYTHONPATH=src:scripts PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
source scripts/bx_models.sh; bx_model $1
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
uv run --offline python -u scripts/check_copy_accuracy.py --config $C --out $G/copy_accuracy --gen-batch-size ${GB:-32}
echo "NEWM CHECK DONE $1 $(date -u)"
