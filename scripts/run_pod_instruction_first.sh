#!/bin/bash
# 2026-11-04 (user request), run on an A100 pod from the repo root:
# (A) slide-6 readout comparison: the no-reasoning decoy suite (single-letter answer, end-of-prompt K=16 positions) with
#     full score matrices for max and last as well as mean, hw2 + v2 -> {hw2,v2}/decoy_aggs_mt, analysed per readout;
# (B) instruction first: "You will be asked a question. {instruction} {question} Answer with exactly one sentence, ...",
#     reply prefilled "The answer is", every position from the question's first token through the reply read,
#     hw2 + v2 -> {hw2,v2}/reply_first_decoy_mt. A 2-items-per-bridge smoke run goes first.
set -e
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
C=configs/gemma4_31b.yaml; P=results/google__gemma-4-31B-it/v2/probes_mt
TAIL=' Answer with exactly one sentence, "The answer is" followed by the letter, and nothing else.'
B="uv run --offline python -u"
$B scripts/run_reply.py --config $C --items data/three_hop_eval_hw2.parquet --probe-dir $P --out-name reply_first_smoke \
  --save-tokens --max-new 8 --gen-batch-size 32 --prefill "The answer is" --tail "$TAIL" --max-per-e2 2 \
  --instruction-first --opener "You will be asked a question." --read-from question --conditions baseline decoy_informed_c
echo "SMOKE DONE $(date -u)"
for V in hw2 v2; do
  I=data/three_hop_eval_$V.parquet
  $B scripts/run_conditions.py --config $C --items $I --probe-dir $P --out-name decoy_aggs_mt --full-aggs max last \
    --conditions baseline decoy_avoid decoy_neutral decoy_informed decoy_informed_c
  for A in mean max last; do
    $B scripts/diagnostics/decoy_either_monitor.py --config $C --items $I --probe-dir $P --run-name decoy_aggs_mt --agg $A
    if [ $V = hw2 ]; then F="--only-e2-type country"; else F="--exclude-e2-type country"; fi
    $B scripts/diagnostics/decoy_either_monitor.py --config $C --items $I --probe-dir $P --run-name decoy_aggs_mt --agg $A $F
  done
  echo "STAGE A $V DONE $(date -u)"
  $B scripts/run_reply.py --config $C --items $I --probe-dir $P --out-name reply_first_decoy_mt --save-tokens --max-new 8 \
    --gen-batch-size 32 --prefill "The answer is" --tail "$TAIL" --instruction-first --opener "You will be asked a question." \
    --read-from question --conditions baseline decoy_avoid decoy_neutral_b decoy_informed decoy_informed_c
  $B scripts/analyze_reply.py --items $I --probe-dir $P --run results/google__gemma-4-31B-it/$V/reply_first_decoy_mt
  echo "STAGE B $V DONE $(date -u)"
done
echo "POD ALL DONE $(date -u)"
