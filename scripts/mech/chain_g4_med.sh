#!/bin/bash
# 2026-12-04: Gemma 4, do the top heads act through the late MLPs (smoke on 40 questions, then the 120-question subsample of the joint run)
cd /workspace/activation_monitors
J=results/google__gemma-4-31B-it/paper/mech/joint_v2_H0_L2; V=configs/mech/gemma4_31b_variants_v2.json
bash scripts/mech/mech_model_job.sh gemma4_31b head_mlp_mediation.py $V med_smoke --joint $J --mlps 27 28 29 30 31 32 --limit-items 40 > logs/mech_gemma4_med_smoke.log 2>&1
grep -q "MED DONE" logs/mech_gemma4_med_smoke.log || exit 1
bash scripts/mech/mech_model_job.sh gemma4_31b head_mlp_mediation.py $V med_v2_H0_L2 --joint $J --mlps 27 28 29 30 31 32 --max-items 120 --read-layers 32 44 > logs/mech_gemma4_med_v2.log 2>&1
