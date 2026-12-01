#!/bin/bash
# 2026-12-01 (user: 80-token limit; approximate procedure from existing searches): final evaluation (1,028 questions,
# decoy-robust probes at the procedure's layer) of the token-capped hiding winner vs the token-capped stronger control chosen
# by scripts/report/capped_selection.py (search_{hidingcap,controlcap}_probes_<tag>) -> <SR>/final_probes_d_<tag>cap80.
# 2026-12-01: NAME=cap2 evaluates the selection with the capped reruns (search_{hidingcap2,controlcap2}_probes_<tag>)
# -> <SR>/final_probes_d_<tag>cap2.
# Usage: [NAME=cap2] bash scripts/cap_final_job.sh MODEL TAG [LAYER]     Prints "CAP FINAL DONE <model>".
set -e
cd ${REPO:-/workspace/activation_monitors}
export HF_HOME=${HF_HOME:-/workspace/.cache/huggingface} HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-0} \
  PYTHONPATH=src:scripts PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
if [ $1 = gemma4 ]; then C=configs/gemma4_31b.yaml; G=results/google__gemma-4-31B-it/paper; SR=$G
else source scripts/bx_models.sh; bx_model $1; fi
T=$2; LY=${3:-}
uv run --offline python -u scripts/final_eval.py --config $C --probe-dir $G/probes_b21d --layers-from $G/layersel_pool_d/layer_selection.json \
  ${LY:+--layer $LY} --monitor probes --search-dir $SR --hiding-name hiding${NAME:-cap} --control-name control${NAME:-cap} --suffix _$T \
  --out $SR/final_probes_d_${T}$([ -n "${NAME:-}" ] && echo $NAME || echo cap80) --gen-batch-size ${GB:-32}
echo "CAP FINAL DONE $1 $(date -u)"
