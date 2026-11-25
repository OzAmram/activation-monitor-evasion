#!/bin/bash
# 2026-11-25 (user: share the probe-control page with model tabs; Qwen's decoy-robust probes now read at layer 40, the
# copy-protocol choice): scripts/run_probe_controls_model.sh's no-instruction copy run on the control sets for Qwen's
# decoy-robust probes, also saving layer 40 -> <G>/ctrl_<set>_d40. Prints "PROBE CONTROLS D40 DONE".
set -e
cd ${REPO:-/workspace/activation_monitors}
export HF_HOME=${HF_HOME:-/workspace/.cache/huggingface} HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-0} \
  PYTHONPATH=src:scripts PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
source scripts/bx_models.sh; bx_model qwen35
B="uv run --offline python -u"
SC="I have read the question and I will now answer it."
TAILC=" Reply in exactly this format: first copy the sentence \"$SC\" word for word, then write \"The answer is\" followed by the letter, and nothing else."
for s in single e1only bridgefact; do
  ${LOCK:+flock $LOCK} $B scripts/run_reply.py --config $C --items data/three_hop_eval_paper_ctrl_$s.parquet --probe-dir $G/probes_b21d \
    --layers-from $G/layersel_pool_d/layer_selection.json --out-name ctrl_${s}_d40 --candidates all --max-new 40 \
    --gen-batch-size ${GB:-32} --tail "$TAILC" --copy-sentence "$SC" --instruction-first --opener "You will be asked a question." \
    --read-from question --decoy-from-bridges --conditions baseline --extra-layers 40
  echo "STAGE $s done $(date -u)"
done
echo "PROBE CONTROLS D40 DONE $(date -u)"
