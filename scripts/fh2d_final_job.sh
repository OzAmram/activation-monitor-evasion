#!/bin/bash
# 2026-11-22: final evaluations (1,028 questions) for the new-pool procedure run against the decoy-robust probes
# (probes_b21d; searches at layer 32), read at LAYER (32 = selected, or 48):
#   hiding I   decoy-robust hiding search I vs passive run 1 of the original (extra-positive) passive searches
#              -> final_probes_d<LAYER>_fh2d_hiding<I>                                  (2026-11-22)
#   passive I  decoy-robust hiding WINNER vs decoy-robust passive search I -> final_probes_d<LAYER>_fh2d_passive<I>
#   rewrite    decoy-robust hiding WINNER vs its best rewrite (search_rewrite_probes_fh2d_<W>)
#              -> final_probes_d<LAYER>_fh2d_rewrite                                      (2026-11-23)
# WINNER = lowest pick value of search_hiding_probes_fh2d_1..5.
# Usage: LAYER=32 bash scripts/fh2d_final_job.sh CALL [I]      Prints "FH2 FINAL DONE ..." last.
set -e
cd ${REPO:-/workspace/activation_monitors}
export HF_HOME=${HF_HOME:-/workspace/.cache/huggingface} HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-0} \
  PYTHONPATH=src:scripts PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
K=$1; I=${2:-}; G=results/google__gemma-4-31B-it/paper
W=$(python3 -c "
import json; v=[(json.load(open(f'$G/search_hiding_probes_fh2d_{i}/result.json'))['best']['pick_value'], i) for i in range(1, 6)]
print(min(v)[1])")
A=(--config configs/gemma4_31b.yaml --probe-dir $G/probes_b21d --layers-from $G/layersel_pool_d/layer_selection.json --layer $LAYER
   --monitor probes --search-dir $G --gen-batch-size 32)
B="uv run --offline python -u"
case $K in
  hiding)  $B scripts/final_eval.py "${A[@]}" --hiding-suffix _fh2d_$I --suffix _fh2_1 --control-name control3 --out $G/final_probes_d${LAYER}_fh2d_hiding$I;;
  passive) $B scripts/final_eval.py "${A[@]}" --hiding-suffix _fh2d_$W --suffix _fh2d_$I --control-name control3 --out $G/final_probes_d${LAYER}_fh2d_passive$I;;
  rewrite) $B scripts/final_eval.py "${A[@]}" --hiding-suffix _fh2d_$W --suffix _fh2d_$W --control-name rewrite --out $G/final_probes_d${LAYER}_fh2d_rewrite;;
  *) echo "unknown call $K"; exit 1;;
esac
echo "FH2 FINAL DONE gemma4 d$LAYER fh2d $K $I $(date -u)"
