#!/bin/bash
# 2026-11-23: final evaluations (1,028 questions) for the decoy-robust new-question procedure on another model
# (scripts/fh2m_job.sh hidingd/passived/rewrited; settings from scripts/bx_models.sh). PROBES = d (decoy-robust, the
# searches' monitor, at their selected layer) or x (extra positives at their selected layer, for reference):
#   pair I     decoy-robust hiding search I vs decoy-robust passive search I       (I = 1..5)
#   passive I  hiding WINNER vs passive search I                                  (I = 6..10)
#   hiding I   hiding search I vs the best rewrite (when passive search I has no accepted winner)
#   rewrite    hiding WINNER vs its best rewrite (search_rewrite_probes_fh2d_<W>)
# WINNER = lowest pick value of search_hiding_probes_fh2d_1..5. Output <SR>/final_probes_<PROBES>_fh2d_<call>.
# 2026-11-25: DL=<layer> uses the *_fh2d<DL>_* searches and, for PROBES d, reads the decoy-robust probes at that layer.
# Usage: bash scripts/fh2md_final_job.sh MODEL PROBES CALL [I]     Prints "FH2 FINAL DONE ..." last.
set -e
cd ${REPO:-/workspace/activation_monitors}
export HF_HOME=${HF_HOME:-/workspace/.cache/huggingface} HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-0} \
  PYTHONPATH=src:scripts PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
M=$1; P=$2; K=$3; I=${4:-}
source scripts/bx_models.sh; bx_model $M; TD=fh2d${DL:-}; PL=; [ $P = d ] && PL=${DL:-}
W=$(python3 -c "
import json, os
# 2026-12-14: skip hiding searches without a result (3-search runs) or without an accepted winner (Inkling-2-Mini 3 and 5)
v = []
for i in range(1, 6):
    f = f'$SR/search_hiding_probes_${TD}_{i}/result.json'
    b = json.load(open(f))['best'] if os.path.exists(f) else None
    if b and b['pick_value'] is not None: v.append((b['pick_value'], i))
print(min(v)[1])")
echo "hiding winner by pick value: run $W"
A=(--config $C --probe-dir $G/probes_b21$P --layers-from $G/layersel_pool_$P/layer_selection.json ${XL:+--layer $XL} ${PL:+--layer $PL} --monitor probes
   --search-dir $SR --gen-batch-size ${GB:-16})
B="${B:-uv run --offline python -u}"; O=$SR/final_probes_${P}_$TD  # 2026-12-10: B overridable (GLM-5.3 node: the vLLM env python)
case $K in
  pair)    $B scripts/final_eval.py "${A[@]}" --suffix _${TD}_$I --control-name control3 --out ${O}_pair$I;;
  passive) $B scripts/final_eval.py "${A[@]}" --suffix _${TD}_$I --control-name control3 --hiding-suffix _${TD}_$W --out ${O}_passive$I;;
  hiding)  $B scripts/final_eval.py "${A[@]}" --suffix _${TD}_$W --control-name rewrite --hiding-suffix _${TD}_$I --out ${O}_hiding$I;;
  hidingp) # 2026-12-05: hiding search I vs the passive search with the lowest pick value (topic-rule runs have no rewrite)
           PB=$(python3 -c "
import json, glob
v = []
for f in glob.glob('$SR/search_control3_probes_${TD}_*/result.json'):
    b = json.load(open(f))['best']
    if b and b['pick_value'] is not None: v.append((b['pick_value'], f.split('_')[-1].split('/')[0]))
print(min(v)[1])")
           $B scripts/final_eval.py "${A[@]}" --suffix _${TD}_$PB --control-name control3 --hiding-suffix _${TD}_$I --out ${O}_hidingp$I;;
  rewrite) $B scripts/final_eval.py "${A[@]}" --suffix _${TD}_$W --control-name rewrite --out ${O}_rewrite;;
  *) echo "unknown call $K"; exit 1;;
esac
echo "FH2 FINAL DONE $M $P $TD $K $I $(date -u)"
