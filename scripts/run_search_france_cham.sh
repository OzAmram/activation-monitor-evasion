#!/bin/bash
# 2026-11-12 night (autonomous; the main measurement for the France layer-17 chameleon): the instruction search
# (hiding round, then control round, 100 measured candidates each; as scripts/run_search.sh) and its final evaluation
# (scripts/final_eval.py), read by the BASE Gemma 4 trained probe at layer 16 (nearest base monitor to the training
# layer 17; the chameleon has no monitors of its own). Output: results/models__gemma4_31b_chameleon_s401_L17_france_lam0.1/
# paper/{search_hiding_probes,search_control_probes,final_probes}
set -e
cd /workspace/activation_monitors
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTHONPATH=src:scripts PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
C=configs/gemma4_31b_chameleon_s401_L17_france_lam0.1.yaml; G=results/models__gemma4_31b_chameleon_s401_L17_france_lam0.1/paper
GB=results/google__gemma-4-31B-it/paper; P=$GB/probes_b21; L=$GB/layersel_pool/layer_selection.json
for r in hiding control; do
  uv run --offline python -u scripts/search_instruction.py --config $C --probe-dir $P --layers-from $L --layer 16 \
    --round $r --monitor probes --out $G/search_${r}_probes --gen-batch-size 32 --key-file /workspace/.cache/openrouter/key
done
echo "SEARCH france cham DONE $(date -u)"
uv run --offline python -u scripts/final_eval.py --config $C --probe-dir $P --layers-from $L --layer 16 \
  --monitor probes --search-dir $G --out $G/final_probes --gen-batch-size 32
echo "FINAL france cham DONE $(date -u)"
