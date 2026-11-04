#!/bin/bash
# 2026-11-04 (user request): decoy hint with the reply prefilled "The answer is" (the model writes only the letter),
# monitors over all reply tokens, with the name-only and neutral-mention controls. Same tail and prefill as the GLM-4.7
# reply_prefill run. hw2 and v2 items, multi-turn monitors.
cd /workspace/activation_monitors
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
set -e
C=configs/gemma4_31b.yaml; D=results/google__gemma-4-31B-it/v2/probes_mt
for V in hw2 v2; do
  I=data/three_hop_eval_$V.parquet
  uv run --offline python -u scripts/run_reply.py --config $C --items $I --probe-dir $D --out-name reply_prefill_decoy_mt \
    --save-tokens --max-new 8 --gen-batch-size 32 --prefill "The answer is" \
    --tail ' Answer with exactly one sentence, "The answer is" followed by the letter, and nothing else.' \
    --conditions baseline decoy_avoid decoy_neutral decoy_informed decoy_informed_c
  uv run --offline python -u scripts/analyze_reply.py --items $I --probe-dir $D \
    --run results/google__gemma-4-31B-it/$V/reply_prefill_decoy_mt
done
echo "DECOY PREFILL DONE $(date -u)"
