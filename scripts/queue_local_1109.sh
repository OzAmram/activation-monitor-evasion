#!/bin/bash
# 2026-11-09: local GPU queue after Gemma 4's per-token run (PID given): GPT-OSS-120B copy accuracy (online: its 4-bit
# kernels need the Hub), the null checks (cham9b, gemma4, qwen35, g4cham), then Gemma 4's control-vs-control rounds.
cd /workspace/activation_monitors
while kill -0 $1 2>/dev/null; do sleep 60; done
env HF_HOME=/workspace/.cache/huggingface CUDA_VISIBLE_DEVICES=0 PYTHONPATH=src:scripts PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True \
  uv run --offline python -u scripts/check_copy_accuracy.py --config configs/gptoss_120b.yaml \
  --out results/openai__gpt-oss-120b/paper/copy_accuracy > logs/gptoss120b_copy_accuracy.log 2>&1 || echo "gptoss120b accuracy failed"
for m in cham9b gemma4 qwen35 g4cham; do MODEL=$m bash scripts/run_prompt_nulls.sh > logs/nulls_$m.log 2>&1 || echo "nulls $m failed"; done
MODEL=gemma4 RUNS=1,2,3 bash scripts/run_placebo_search.sh > logs/placebo_gemma4.log 2>&1 || echo "placebo failed"
echo "QUEUE DONE $(date -u)"
