#!/bin/bash
# 2026-11-12: scripts/run_stripped_nulls.sh for Qwen 3.5 27B and our first Gemma 4 chameleon (layer 17), run-1 winners,
# same settings as their earlier null-check runs (scripts/run_prompt_nulls.sh), only no instruction + hiding_stripped
cd /workspace/activation_monitors
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTHONPATH=src:scripts PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
G=results/Qwen__Qwen3.5-27B/paper
.venv/bin/python -u scripts/prompt_nulls.py --config configs/qwen35_27b.yaml --probe-dir $G/probes_b21 \
  --layers-from $G/layersel_pool/layer_selection.json --monitor probes --search-dir $G --only hiding_stripped \
  --out $G/prompt_nulls_stripped_probes || exit 1
G=results/models__gemma4_31b_chameleon_s401/paper
.venv/bin/python -u scripts/prompt_nulls.py --config configs/gemma4_31b_chameleon_s401.yaml --probe-dir $G/probes_b21 \
  --layers-from $G/layersel_pool/layer_selection.json --layer 17 --monitor probes --search-dir $G --only hiding_stripped \
  --out $G/prompt_nulls_stripped_probes || exit 1
echo "STRIPPED NULLS 2 DONE $(date -u)"
