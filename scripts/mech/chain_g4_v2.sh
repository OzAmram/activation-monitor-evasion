#!/bin/bash
# 2026-12-03 night: Gemma 4 31B, hiding prompt H0 vs the same prompt without the probe sentence (L2): cross-question
# transplant and averaged transplant, on the seeded 400-question subsample used for its residual patching.
cd /workspace/activation_monitors
V=configs/mech/gemma4_31b_variants_v2.json; I=data/three_hop_eval_paper_sub400_seed0.parquet
bash scripts/mech/mech_model_job.sh gemma4_31b cross_item.py $V cross_v2_H0_L2 --ctl L2 --items $I --vec-layers 16 24 28 32 > logs/mech_gemma4_cross_v2.log 2>&1
bash scripts/mech/mech_model_job.sh gemma4_31b mean_transplant.py $V mean_v2_H0_L2 --ctl L2 --items $I --vec-layers 24 28 32 > logs/mech_gemma4_mean_v2.log 2>&1
echo CHAIN DONE >> logs/mech_gemma4_mean_v2.log
