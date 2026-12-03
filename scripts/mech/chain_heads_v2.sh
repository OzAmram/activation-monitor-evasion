#!/bin/bash
# 2026-12-03: queries/keys split at layer 26; layer-38 route (roles, queries/keys); Qwen 3.6 27B sublayer patching.
cd /workspace/activation_monitors
G=results/google__gemma-2-9b-it/paper/mech; V=configs/mech/gemma2_9b_variants_v1.json; J=scripts/mech/mech_model_job.sh
bash $J gemma2_9b head_qk.py $V qk_v1_H0_L1 --detail $G/detail_v1_H0_L1 > logs/mech_qk_v1.log 2>&1
bash $J gemma2_9b head_qk.py $V qk38_v1_H0_L1 --detail $G/detail_v1_H0_L1 --layer 38 --late-from 33 > logs/mech_qk38_v1.log 2>&1
bash $J gemma2_9b head_roles.py $V roles38_v1_H0_L1 --detail $G/detail_v1_H0_L1 --layer 38 --late-from 33 > logs/mech_roles38_v1.log 2>&1
bash $J qwen36_27b patch_components.py configs/mech/qwen36_27b_variants_v1.json comp_sub_v1_H0_L1 --sub-layers $(seq -s' ' 0 56) --head-layers --read-layers 56 60 --max-items 120 --rows 32 > logs/mech_qwen_comp_sub_v1.log 2>&1
echo CHAIN DONE > logs/mech_chain_heads_v2.done
