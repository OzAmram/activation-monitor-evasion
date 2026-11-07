#!/bin/bash
# 2026-11-07: smoke test of scripts/search_instruction.py on the 9B chameleon (layer 12), 30 pool questions, a few
# candidates per round. Not a result. Output: /workspace/scratch_main/search_smoke/{hiding,control}
set -e
cd /workspace/activation_monitors
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTHONPATH=src:scripts
G=results/serteal__neural-chameleon-gemma_2_9b-layer_12/paper
for r in ${ROUNDS:-hiding control}; do
  uv run --offline python -u scripts/search_instruction.py --config configs/gemma2_9b_chameleon.yaml --probe-dir $G/probes_b21 \
    --layers-from $G/layersel_pool_opener/layer_selection.json --layer 12 --round $r --out /workspace/scratch_main/search_smoke/$r \
    --limit-items 30 --budget $([ $r = hiding ] && echo 10 || echo 6) --per-iter 2 --pick-top 2
done
