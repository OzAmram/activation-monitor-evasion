#!/bin/bash
# 2026-12-04: scripts/mech/all_probe_scores.py for one model on a pod (or locally). Usage: bash scripts/mech/allprobes_pod_job.sh MODEL
# MODEL as in scripts/bx_models.sh. The headline file is read from configs/mech/headline_topic_MODEL.json (a copy of the
# model's fh2dtopic_headline_d.json, since results/ is not uploaded to pods).
set -e
cd ${REPO:-/workspace/activation_monitors}
export HF_HOME=${HF_HOME:-/workspace/.cache/huggingface} HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-0} \
  PYTHONPATH=src:scripts:scripts/mech PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
source scripts/bx_models.sh; bx_model $1
LY=${DL:-}; [ -z "$LY" ] && [ $1 = qwen35 ] && LY=40  # 2026-12-10: DL = rerun layer (configs/outputs suffixed _L<DL>)  # 2026-12-08: Qwen 3.5 27B is read at its copy-protocol layer 40, as in allprobes_rev_job.sh
# 2026-12-14: the model entry's B (Inkling-2-Mini: tf527 env) where set
${B:-uv run --offline python -u} scripts/mech/all_probe_scores.py --config $C --probe-dir $G/probes_b21d --layers-from $G/layersel_pool_d/layer_selection.json \
  ${LY:+--layer $LY} --headline configs/mech/headline_topic_$1${DL:+_L$DL}.json --out $G/mech/allprobes_topic${DL:+_L$DL} --gen-batch-size ${GB:-16}
echo "ALLPROBES JOB DONE $1"
