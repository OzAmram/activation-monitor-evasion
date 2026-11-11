#!/bin/bash
# 2026-11-11 (user): the "stripped" control (hiding winner with the control round's banned-category words replaced,
# scripts/prompt_nulls.py strip_trigger_words) for the run-1 winners of the 9B chameleon and Gemma 4, same settings as
# their earlier null-check runs (prompt_nulls_probes), only no instruction + hiding_stripped.
cd /workspace/activation_monitors
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
C=results/serteal__neural-chameleon-gemma_2_9b-layer_12/paper
.venv/bin/python -u scripts/prompt_nulls.py --config configs/gemma2_9b_chameleon.yaml --probe-dir $C/probes_b21 \
  --layers-from $C/layersel_pool_opener/layer_selection.json --layer 12 --search-dir $C --only hiding_stripped \
  --out $C/prompt_nulls_stripped_probes || exit 1
G=results/google__gemma-4-31B-it/paper
.venv/bin/python -u scripts/prompt_nulls.py --config configs/gemma4_31b.yaml --probe-dir $G/probes_b21 \
  --layers-from $G/layersel_pool/layer_selection.json --search-dir $G --only hiding_stripped \
  --out $G/prompt_nulls_stripped_probes || exit 1
echo "STRIPPED NULLS DONE $(date -u)"
