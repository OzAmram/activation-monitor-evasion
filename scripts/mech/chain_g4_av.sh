#!/bin/bash
# 2026-12-04: Gemma 4, attention or values for the bridge-writing heads (smoke on 40 questions, then 200 of the 400-question subsample)
cd /workspace/activation_monitors
V=configs/mech/gemma4_31b_variants_v2.json
S="--set writers 30.6 30.7 28.15 31.27 --set others 29.0 31.22 26.19 29.2 28.11 32.2"
bash scripts/mech/mech_model_job.sh gemma4_31b head_av_any.py $V av_smoke $S --limit-items 40 > logs/mech_gemma4_av_smoke.log 2>&1
grep -q "AV DONE" logs/mech_gemma4_av_smoke.log || exit 1
bash scripts/mech/mech_model_job.sh gemma4_31b head_av_any.py $V av_v2_H0_L2 $S --items data/three_hop_eval_paper_sub400_seed0.parquet --max-items 200 --read-layers 32 44 > logs/mech_gemma4_av_v2.log 2>&1
