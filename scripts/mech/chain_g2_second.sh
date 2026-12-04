#!/bin/bash
# 2026-12-04: Gemma 2 9B head patching for the second and third hiding prompts against their own reversed controls.
cd /workspace/activation_monitors
V=configs/mech/gemma2_9b_variants_v3.json
for N in 2 5; do
  bash scripts/mech/mech_model_job.sh gemma2_9b patch_components.py $V comp_v3_H${N}_C${N} --hid H$N --ctl C$N --sub-layers $(seq -s' ' 12 38) --head-layers $(seq -s' ' 17 26) 33 37 --max-items 120 > logs/mech_comp_v3_H${N}_C${N}.log 2>&1
done
