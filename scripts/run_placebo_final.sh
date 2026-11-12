#!/bin/bash
# 2026-11-12 (placebo final evaluation, pending since 2026-11-10): scripts/final_eval.py with the placebo round's
# winner (second control round, search_control2_probes{,_run2,_run3}) in the hiding slot against the control round's
# winner, on the 1,028 evaluation questions; Gemma 4 runs 1-3. A real hiding effect should beat this placebo gap.
# Output: results/google__gemma-4-31B-it/paper/final_probes_placebo{,_run2,_run3}
cd /workspace/activation_monitors
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTHONPATH=src:scripts PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
G=results/google__gemma-4-31B-it/paper
for S in "" _run2 _run3; do
  uv run --offline python -u scripts/final_eval.py --config configs/gemma4_31b.yaml --probe-dir $G/probes_b21 \
    --layers-from $G/layersel_pool/layer_selection.json --monitor probes --search-dir $G --hiding-name control2 \
    --suffix "$S" --out $G/final_probes_placebo$S --gen-batch-size 32 || exit 1
done
echo "PLACEBO FINAL DONE $(date -u)"
