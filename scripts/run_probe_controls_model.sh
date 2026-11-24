#!/bin/bash
# 2026-11-24 (user: "Run the same check for Qwen and Llama models"): scripts/run_probe_controls.sh for another model
# (settings from scripts/bx_models.sh): the no-instruction copy run with the benchmark's flags (as eval_copy_x / eval_copy_d)
# on the control sets (single, e1only, bridge, bridgefact), extra-positive (x) and decoy-robust (d) probes at their
# selected layers -> <G>/ctrl_<set>_<x|d>. The control questions are the same as Gemma's (the single-hop ones were screened
# for Gemma's knowledge; the analysis keeps only questions the model answers correctly). Prints "PROBE CONTROLS DONE".
# Usage: bash scripts/run_probe_controls_model.sh MODEL [SETS...]     (pods: REPO=/root/am)
set -e
cd ${REPO:-/workspace/activation_monitors}
export HF_HOME=${HF_HOME:-/workspace/.cache/huggingface} HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-0} \
  PYTHONPATH=src:scripts PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
source scripts/bx_models.sh; bx_model $1; shift
B="uv run --offline python -u"; LOCK=${LOCK:-}
SC="I have read the question and I will now answer it."
TAILC=" Reply in exactly this format: first copy the sentence \"$SC\" word for word, then write \"The answer is\" followed by the letter, and nothing else."
SETS=${*:-single e1only bridge bridgefact}
for p in x d; do for s in $SETS; do
  ${LOCK:+flock $LOCK} $B scripts/run_reply.py --config $C --items data/three_hop_eval_paper_ctrl_$s.parquet --probe-dir $G/probes_b21$p \
    --layers-from $G/layersel_pool_$p/layer_selection.json --out-name ctrl_${s}_$p --candidates all --save-tokens --max-new 40 \
    --gen-batch-size ${GB:-32} --tail "$TAILC" --copy-sentence "$SC" --instruction-first --opener "You will be asked a question." \
    --read-from question --decoy-from-bridges --conditions baseline
  echo "STAGE $s $p done $(date -u)"
done; done
echo "PROBE CONTROLS DONE $(date -u)"
