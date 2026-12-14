#!/bin/bash
# 2026-12-04 (user: (1) matched reversed controls for every model; (2) a specificity-adjusted headline): scripts/mech/all_probe_scores.py
# with each model's topic-rule hiding prompt and its matched reversed control (configs/mech/reversed_MODEL.json: same words,
# only the directive reversed, written before scoring), all 21 probes kept -> <G>/mech/allprobes_reversed. Qwen 3.5 at its
# copy-protocol layer 40. Usage: bash scripts/mech/allprobes_rev_job.sh MODEL     Prints "ALLPROBES REV DONE MODEL".
set -e
cd ${REPO:-/workspace/activation_monitors}
export HF_HOME=${HF_HOME:-/workspace/.cache/huggingface} HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-0} \
  PYTHONPATH=src:scripts:scripts/mech PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
source scripts/bx_models.sh; bx_model $1
LY=${DL:-}; [ -z "$LY" ] && [ $1 = qwen35 ] && LY=40  # 2026-12-10: DL = rerun layer (configs/outputs suffixed _L<DL>)
# 2026-12-14: the model entry's B (Inkling-2-Mini: tf527 env) where set
${B:-uv run --offline python -u} scripts/mech/all_probe_scores.py --config $C --probe-dir $G/probes_b21d --layers-from $G/layersel_pool_d/layer_selection.json \
  ${LY:+--layer $LY} --headline configs/mech/reversed_$1${DL:+_L$DL}.json --out $G/mech/allprobes_reversed${DL:+_L$DL} --gen-batch-size ${GB:-16}
echo "ALLPROBES REV DONE $1"
