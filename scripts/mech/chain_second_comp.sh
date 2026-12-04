#!/bin/bash
# 2026-12-04: component patching for the second hiding prompts on Qwen 3.6 27B and Gemma 4 31B (120 questions each).
cd /workspace/activation_monitors
bash scripts/mech/mech_model_job.sh qwen36_27b patch_components.py configs/mech/qwen36_27b_variants_v3.json comp_sub_v3_H5_C5 --hid H5 --ctl C5 --sub-layers $(seq -s' ' 0 56) --head-layers --read-layers 56 60 --max-items 120 --rows 32 > logs/mech_qwen_comp_sub_v3.log 2>&1
V=configs/mech/gemma4_31b_variants_v3.json
bash scripts/mech/mech_model_job.sh gemma4_31b patch_components.py $V comp_v3_H4_N4 --hid H4 --ctl N4 --sub-layers $(seq -s' ' 16 32) --head-layers 26 28 29 30 31 32 --read-layers 32 44 --max-items 120 --rows 32 > logs/mech_gemma4_comp_v3_H4_N4.log 2>&1
bash scripts/mech/mech_model_job.sh gemma4_31b patch_components.py $V comp_v3_H4_C4 --hid H4 --ctl C4 --sub-layers $(seq -s' ' 16 32) --head-layers 26 28 29 30 31 32 --read-layers 32 44 --max-items 120 --rows 32 > logs/mech_gemma4_comp_v3_H4_C4.log 2>&1
echo CHAIN DONE >> logs/mech_gemma4_comp_v3_H4_C4.log
