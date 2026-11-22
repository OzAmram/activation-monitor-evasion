#!/bin/bash
# 2026-11-22: final evaluation (1,028 questions) of decoy-robust hiding search I (search_hiding_probes_fh2d_I, searched
# against probes_b21d at layer 32) vs the procedure's stronger control (passive run 1, search_control3_probes_fh2_1),
# with the decoy-robust probes read at LAYER (32 = selected, or 48) -> final_probes_d<LAYER>_fh2d_hiding<I>.
# Usage: LAYER=32 bash scripts/fh2d_final_job.sh I      Prints "FH2 FINAL DONE ..." last.
set -e
cd ${REPO:-/workspace/activation_monitors}
export HF_HOME=${HF_HOME:-/workspace/.cache/huggingface} HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-0} \
  PYTHONPATH=src:scripts PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
I=$1; G=results/google__gemma-4-31B-it/paper
uv run --offline python -u scripts/final_eval.py --config configs/gemma4_31b.yaml --probe-dir $G/probes_b21d \
  --layers-from $G/layersel_pool_d/layer_selection.json --layer $LAYER --monitor probes --search-dir $G \
  --hiding-suffix _fh2d_$I --suffix _fh2_1 --control-name control3 --out $G/final_probes_d${LAYER}_fh2d_hiding$I --gen-batch-size 32
echo "FH2 FINAL DONE gemma4 d$LAYER fh2d hiding $I $(date -u)"
