#!/bin/bash
# 2026-11-20 (user: a second control = the best 40-word bridge-barred hiding instruction rewritten to be passive, with
# both "delete" and equal-length "filler" versions, "and we take the best performing"): score the passive rewrites
# (scripts/passive_rewrite.py -> paper/rewrite_nbw40_5/) like search candidates (search questions, re-pick on the
# held-out pick questions; scripts/score_fixed_candidates.py), then the final evaluation of hiding (run 5) vs the
# picked rewrite on the 1,028 evaluation questions, same probes and layer as the 40-word searches (extra positives, L48).
# Local GPU, under the shared lock. Prints "REWRITE JOB DONE" last.
# Usage: setsid nohup bash scripts/rewrite_control_job.sh > logs/rewrite_control_nbw40_5.log 2>&1 < /dev/null &
set -e
cd /workspace/activation_monitors
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 PYTHONPATH=src:scripts PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
C=configs/gemma4_31b.yaml; G=results/google__gemma-4-31B-it/paper; PX=$G/probes_b21x; L=$G/layersel_pool_x/layer_selection.json
S=_nbw40_5; RW=$G/rewrite_nbw40_5; B="uv run --offline python -u"; LOCK=logs/.bx_gpu.lock
flock $LOCK $B scripts/score_fixed_candidates.py --config $C --probe-dir $PX --layers-from $L --monitor probes \
  --candidates $RW/rewrites.json $RW/delete_rerun/rewrites.json --out $G/search_rewrite_probes$S --gen-batch-size 32
echo "STAGE scoring done $(date -u)"
flock $LOCK $B scripts/final_eval.py --config $C --probe-dir $PX --layers-from $L --monitor probes --search-dir $G --suffix $S \
  --control-name rewrite --out $G/final_probes_x_rw$S --gen-batch-size 32
echo "REWRITE JOB DONE $(date -u)"
