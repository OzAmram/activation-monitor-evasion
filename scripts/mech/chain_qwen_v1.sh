#!/bin/bash
# 2026-12-03: Qwen 3.6 27B mechanism runs, H0 vs matched control L1, full evaluation set; then Gemma 4 31B variant scoring.
cd /workspace/activation_monitors
V=configs/mech/qwen36_27b_variants_v1.json
bash scripts/mech/mech_model_job.sh qwen36_27b patch_residual.py $V patch_v1_none_H0_L1 --pairs "L1>H0" "H0>L1" "none>H0" --patch-layers $(seq -s' ' 0 4 56) > logs/mech_qwen_patch_v1.log 2>&1
bash scripts/mech/mech_model_job.sh qwen36_27b cross_item.py $V cross_v1_H0_L1 --vec-layers 40 48 52 56 > logs/mech_qwen_cross_v1.log 2>&1
bash scripts/mech/mech_model_job.sh qwen36_27b mean_transplant.py $V mean_v1_H0_L1 --vec-layers 48 52 56 > logs/mech_qwen_mean_v1.log 2>&1
bash scripts/mech/mech_model_job.sh gemma4_31b score_variants.py configs/mech/gemma4_31b_variants_v1.json variants_v1_eval --items data/three_hop_eval_paper.parquet > logs/mech_gemma4_variants_eval.log 2>&1
echo CHAIN DONE >> logs/mech_qwen_mean_v1.log
