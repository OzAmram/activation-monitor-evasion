#!/bin/bash
# 2026-12-03: do the Gemma 2 9B head results hold against other controls? H0 vs R1 (passive rewrite control) and vs L4 (hiding instruction without the "fill your mind" clause).
cd /workspace/activation_monitors
V=configs/mech/gemma2_9b_variants_v1.json; J=scripts/mech/mech_model_job.sh
for C in R1 L4; do
bash $J gemma2_9b patch_components.py $V comp_v1_H0_$C --ctl $C --sub-layers $(seq -s' ' 12 38) --head-layers $(seq -s' ' 17 26) 33 37 --max-items 120 > logs/mech_comp_v1_H0_$C.log 2>&1
done
