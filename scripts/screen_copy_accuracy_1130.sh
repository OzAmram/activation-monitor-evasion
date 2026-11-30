#!/bin/bash
# 2026-11-30 (autonomous; user: run more models from Kowalski et al. arXiv:2608.21664 that fit one A100): copy-run accuracy
# on the 1,028 evaluation questions (scripts/check_copy_accuracy.py, no monitors) for each candidate, local GPU, in turn;
# waits for the download of each model listed in DOWNLOADING ("DL OK <id>" in logs/dl_1130_*.log); others are cached.
# -> results/<org>__<name>/paper/copy_accuracy/accuracy.json. Prints "SCREEN <config> done|FAILED", then "SCREEN ALL DONE".
cd /workspace/activation_monitors
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 PYTHONPATH=src:scripts PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
for c in "$@"; do
  id=$(grep '^model_id:' configs/$c.yaml | awk '{print $2}'); G=results/${id//\//__}/paper
  # models being downloaded (listed in scripts/download_models_1130.sh's calls, DOWNLOADING env) wait for DL OK / FAILED
  if [[ " $DOWNLOADING " == *" $id "* ]]; then
    until grep -qE "DL (OK|FAILED) $id" logs/dl_1130_*.log 2>/dev/null; do sleep 60; done
  fi
  grep -q "DL FAILED $id" logs/dl_1130_*.log 2>/dev/null && { echo "SCREEN $c FAILED (download)"; continue; }
  [ -e $G/copy_accuracy/accuracy.json ] && { echo "SCREEN $c done (cached)"; continue; }
  flock logs/.bx_gpu.lock uv run --offline python -u scripts/check_copy_accuracy.py --config configs/$c.yaml --out $G/copy_accuracy \
    > logs/screen_1130_$c.log 2>&1 && echo "SCREEN $c done $(date -u +%H:%M)" || echo "SCREEN $c FAILED $(date -u +%H:%M)"
done
echo "SCREEN ALL DONE $(date -u)"
