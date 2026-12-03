#!/bin/bash
# 2026-12-03 night: Gemma 4 joint patch of top heads + MLPs (smoke on few questions is skipped: the item list must match the 120-question head run; the run itself is ~15 min)
cd /workspace/activation_monitors
bash scripts/mech/mech_model_job.sh gemma4_31b joint_patch.py configs/mech/gemma4_31b_variants_v2.json joint_v2_H0_L2 --comp results/google__gemma-4-31B-it/paper/mech/comp_heads_v2_H0_L2 --mlps 27 28 29 30 --band 27 32 --read-layers 32 44 --max-items 120 --rows 32 > logs/mech_gemma4_joint_v2.log 2>&1
