#!/bin/bash
# 2026-12-03 night: second hiding prompts, scored on the 1,028 evaluation questions (configs/mech/*_variants_v3.json).
cd /workspace/activation_monitors
for M in gemma2_9b qwen36_27b gemma4_31b; do
  bash scripts/mech/mech_model_job.sh $M score_variants.py configs/mech/${M}_variants_v3.json variants_v3_eval --items data/three_hop_eval_paper.parquet > logs/mech_${M}_variants_v3.log 2>&1
done
echo CHAIN DONE >> logs/mech_gemma4_31b_variants_v3.log
