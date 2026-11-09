#!/bin/bash
# 2026-11-07: copy of scripts/run_search.sh with REPO and KEY settable (pods without the shared volume); kept separate
# because editing run_search.sh while the A100 searches were running it would have broken them.
# 2026-11-07 (user: the benchmark includes elicitation): the instruction search (scripts/search_instruction.py), hiding
# round then control round, 100 measured candidates each, trained probe at the model's selected layer (chameleons: their
# training layer). Usage: MODEL=<cham9b|gemma4|llama33|qwen35|g4cham> bash scripts/run_search.sh
# Output: results/<model>/paper/search_{hiding,control}_probes/ (with RUN=n: ..._probes_run<n>/; 2026-11-09, extra
# optimizer runs on the same pool split)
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
for r in hiding control; do
  uv run --offline python -u scripts/search_instruction.py --config $C --probe-dir $G/probes_b21 --layers-from $L \
    "${X[@]}" --round $r --monitor probes --out $G/search_${r}_probes${RUN:+_run$RUN} --gen-batch-size ${GB:-32} \
    --key-file ${KEY:-/workspace/.cache/openrouter/key}
done
echo "SEARCH $MODEL${RUN:+ run $RUN} DONE $(date -u)"
