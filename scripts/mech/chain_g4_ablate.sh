#!/bin/bash
# 2026-12-04: Gemma 4 mean-ablation of the top heads (smoke on 60 questions, then the 400-question subsample)
cd /workspace/activation_monitors
J=results/google__gemma-4-31B-it/paper/mech/joint_v2_H0_L2; V=configs/mech/gemma4_31b_variants_v2.json
bash scripts/mech/mech_model_job.sh gemma4_31b head_ablate.py $V ablate_smoke --joint $J --limit-items 60 --min-pool 3 > logs/mech_gemma4_ablate_smoke.log 2>&1
grep -q "ABLATE DONE" logs/mech_gemma4_ablate_smoke.log || exit 1
bash scripts/mech/mech_model_job.sh gemma4_31b head_ablate.py $V ablate_v2_H0_L2 --joint $J --items data/three_hop_eval_paper_sub400_seed0.parquet --read-layers 32 44 > logs/mech_gemma4_ablate_v2.log 2>&1
