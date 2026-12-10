#!/bin/bash
# 2026-11-25 (user: "We should have the layer choice match what we are testing as closely as possible"): the copy-protocol
# no-instruction run (the benchmark's exact flags) at every collected layer, for layer choice on the pool questions and
# then for the evaluation questions. The old choice (layersel_pool_*) used the prefill protocol, the peak score and AUROC.
#   <G>/layersel_copy_<P>  pool questions (data/three_hop_pool_paper_leftover.parquet, all 21 bridges)
#   <G>/eval_copy_<P>_layers  evaluation questions (only the layer chosen on the pool is reported)
# Usage: [LOCK=logs/.bx_gpu.lock] bash scripts/run_layersel_copy.sh MODEL PROBES     Prints "LAYERSEL COPY DONE".
set -e
cd ${REPO:-/workspace/activation_monitors}
export HF_HOME=${HF_HOME:-/workspace/.cache/huggingface} HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-0} \
  PYTHONPATH=src:scripts PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
if [ $1 = gemma4 ]; then C=configs/gemma4_31b.yaml; G=results/google__gemma-4-31B-it/paper; LAYERS="8 12 16 20 24 28 32 36 40 44 48 52 56"
else source scripts/bx_models.sh; bx_model $1; fi
P=$2; B="${B:-uv run --offline python -u}"  # 2026-12-10: B overridable (GLM-5.3 node: the vLLM env python)
SC="I have read the question and I will now answer it."
TAILC=" Reply in exactly this format: first copy the sentence \"$SC\" word for word, then write \"The answer is\" followed by the letter, and nothing else."
for pair in "data/three_hop_pool_paper_leftover.parquet layersel_copy_$P" "data/three_hop_eval_paper.parquet eval_copy_${P}_layers"; do
  set -- $pair
  ${LOCK:+flock $LOCK} $B scripts/run_reply.py --config $C --items $1 --probe-dir $G/probes_b21$P --layers-from $G/layersel_pool_$P/layer_selection.json \
    --out-name $2 --candidates all --max-new 40 --gen-batch-size ${GB:-32} --tail "$TAILC" --copy-sentence "$SC" --instruction-first \
    --opener "You will be asked a question." --read-from question --decoy-from-bridges --conditions baseline --extra-layers $LAYERS
  echo "STAGE $2 done $(date -u)"
done
echo "LAYERSEL COPY DONE $(date -u)"
