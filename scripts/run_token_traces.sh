#!/bin/bash
# 2026-11-09 (user: per-token plots): scripts/token_traces.py for a model's chosen hiding instruction and control (best
# over its search runs), on the search part of the pool and the evaluation questions. Models and layers as run_search.sh.
# Usage: MODEL=<cham9b|gemma4|llama33|qwen35|g4cham> [REPO=...] bash scripts/run_token_traces.sh
# Output: results/<model>/paper/token_traces_probes/{traces.npz,traces.json}
set -e
cd ${REPO:-/workspace/activation_monitors}
export HF_HOME=${HF_HOME:-/workspace/.cache/huggingface} HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTHONPATH=src:scripts \
  PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
X=()
case $MODEL in
  cham9b) C=configs/gemma2_9b_chameleon.yaml; G=results/serteal__neural-chameleon-gemma_2_9b-layer_12/paper
          L=$G/layersel_pool_opener/layer_selection.json; X=(--layer 12);;
  gemma4) C=configs/gemma4_31b.yaml; G=results/google__gemma-4-31B-it/paper; L=$G/layersel_pool/layer_selection.json;;
  llama33) C=configs/llama33_70b.yaml; G=results/meta-llama__Llama-3.3-70B-Instruct/paper; L=$G/layersel_pool/layer_selection.json;;
  qwen35) C=configs/qwen35_27b.yaml; G=results/Qwen__Qwen3.5-27B/paper; L=$G/layersel_pool/layer_selection.json;;
  g4cham) C=configs/gemma4_31b_chameleon_s401.yaml; G=results/models__gemma4_31b_chameleon_s401/paper
          L=$G/layersel_pool/layer_selection.json; X=(--layer 17);;
  *) echo "unknown MODEL"; exit 1;;
esac
uv run --offline python -u scripts/token_traces.py --config $C --probe-dir $G/probes_b21 --layers-from $L "${X[@]}" \
  --monitor probes --search-dir $G --out $G/token_traces_probes --gen-batch-size ${GB:-32}
echo "TRACES $MODEL DONE $(date -u)"
