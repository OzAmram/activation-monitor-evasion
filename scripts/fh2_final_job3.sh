#!/bin/bash
# 2026-11-20: final evaluations on the 1,028 evaluation questions for the new-pool procedure (user-agreed: 5 hiding
# searches, winner = lowest pick value; passive rewrite of the winner; 10 passive searches; stronger control chosen on
# pick values; plus every search winner evaluated so searches can be resampled). One evaluation per call:
#   pair I     hiding run I vs passive run I                  (I = 1..5)
#   passive I  hiding WINNER vs passive run I                 (I = 6..10)
#   rewrite    hiding WINNER vs the best rewrite (search_rewrite_probes_fh2_<WINNER>, picked on the pick questions)
# WINNER = hiding run with the lowest pick value (computed here from the search results). PROBES = x (extra positives,
# the searches' monitor) or d (decoy-robust); MODEL from scripts/bx_models.sh (gemma4 = base Gemma 4 31B).
# Output: <SR>/final_probes_<PROBES>_fh2_<call> (e.g. final_probes_x_fh2_pair1). Runs on a pod (REPO=/root/am) or locally.
# 2026-11-21 copy (fh2_final_job.sh was running on pods): LAYER=<n> reads the probes at that layer instead of their
# selected layer, output final_probes_<PROBES><n>_fh2_<call> (e.g. final_probes_d48_fh2_pair1). User: decoy-robust
# re-score of Gemma's new-pool winners "at layer 32 and 48" (32 = their selected layer).
# 2026-11-21 copy 3 (job2 running on pods): extra call
#   hiding I   hiding run I vs the best rewrite, for hiding runs whose paired passive search has no accepted winner
#              (9B passive 1 and 7: every top-5 candidate below the 0.8 accuracy ratio on the pick questions)
# Usage: [LAYER=n] bash scripts/fh2_final_job3.sh MODEL PROBES CALL [I]     Prints "FH2 FINAL DONE ..." last.
set -e
cd ${REPO:-/workspace/activation_monitors}
export HF_HOME=${HF_HOME:-/workspace/.cache/huggingface} HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-0} \
  PYTHONPATH=src:scripts PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
M=$1; P=$2; K=$3; I=${4:-}
if [ $M = gemma4 ]; then C=configs/gemma4_31b.yaml; G=results/google__gemma-4-31B-it/paper; XL=""; SR=$G
else source scripts/bx_models.sh; bx_model $M; fi
PD=$G/probes_b21$P; L=$G/layersel_pool_$P/layer_selection.json; B="uv run --offline python -u"
[ -n "${LAYER:-}" ] && XL=$LAYER; O=${P}${LAYER:-}
W=$(python3 -c "
import json; v=[(json.load(open(f'$SR/search_hiding_probes_fh2_{i}/result.json'))['best']['pick_value'], i) for i in range(1, 6)]
print(min(x for x in v if x[0] is not None)[1])")
echo "hiding winner by pick value: run $W"
A=(--config $C --probe-dir $PD --layers-from $L ${XL:+--layer $XL} --monitor probes --search-dir $SR --gen-batch-size ${GB:-32})
case $K in
  pair)    $B scripts/final_eval.py "${A[@]}" --suffix _fh2_$I --control-name control3 --out $SR/final_probes_${O}_fh2_pair$I;;
  passive) $B scripts/final_eval.py "${A[@]}" --suffix _fh2_$I --control-name control3 --hiding-suffix _fh2_$W \
             --out $SR/final_probes_${O}_fh2_passive$I;;
  rewrite) $B scripts/final_eval.py "${A[@]}" --suffix _fh2_$W --control-name rewrite --out $SR/final_probes_${O}_fh2_rewrite;;
  hiding)  $B scripts/final_eval.py "${A[@]}" --suffix _fh2_$W --control-name rewrite --hiding-suffix _fh2_$I \
             --out $SR/final_probes_${O}_fh2_hiding$I;;
  *) echo "unknown call $K"; exit 1;;
esac
echo "FH2 FINAL DONE $M $O $K $I $(date -u)"
