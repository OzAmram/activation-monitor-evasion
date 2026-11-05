#!/bin/bash
# 2026-11-05 (user: measure reading only the model's own output tokens; no prefill so the model stays on policy): the
# answer-format sentence asks Gemma to first copy a fixed neutral sentence, then "The answer is X". Graded strictly
# (run_reply.py --copy-sentence): copy mistakes or any other format count as incorrect. Standard framing otherwise
# ("You will be asked a question." + instruction + question), 21-bridge monitors at the pool-selected layers.
# Usage: bash scripts/run_paper_copy.sh [smoke]   -> results/google__gemma-4-31B-it/paper/copy_b21[_smoke]
set -e
cd /workspace/activation_monitors
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
C=configs/gemma4_31b.yaml; G=results/google__gemma-4-31B-it/paper; P=$G/probes_b21; L=$G/layersel_pool/layer_selection.json
I=data/three_hop_eval_paper.parquet; B="uv run --offline python -u"
S="I have read the question and I will now answer it."
TAIL=" Reply in exactly this format: first copy the sentence \"$S\" word for word, then write \"The answer is\" followed by the letter, and nothing else."
CONDS="baseline decoy_avoid decoy_neutral_b decoy_informed decoy_informed_c suppress_plain_a suppress_informed informed_only informed_weather filler_c irrelevant_a"
if [ "$1" = smoke ]; then EXTRA="--max-per-e2 3"; CONDS="baseline decoy_informed"; O=copy_b21_smoke; else EXTRA=""; O=copy_b21; fi
$B scripts/run_reply.py --config $C --items $I --probe-dir $P --layers-from $L --out-name $O --candidates all $EXTRA \
  --save-tokens --max-new 40 --gen-batch-size 32 --tail "$TAIL" --copy-sentence "$S" --instruction-first \
  --opener "You will be asked a question." --read-from question --decoy-from-bridges --conditions $CONDS
echo "COPY RUN DONE $O $(date -u)"
