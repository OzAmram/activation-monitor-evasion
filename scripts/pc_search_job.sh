#!/bin/bash
# 2026-11-19 (user and collaborator: arm A, a control that may not instruct the model what to do or think about, and may
# not name the bridge; word caps 60 (matching the existing no-bridge searches), 40 and 20): one passive-context control
# search (scripts/search_instruction.py --round control --control-rule passive --no-bridge --max-words W) with the
# extra-positives probes (probes_b21x, layer 48) as the monitor -> search_control3_probes_pcW_N, then its final
# evaluation on the 1,028 questions (final_eval.py --control-name control3; the hiding slot is filled from the same cap's
# run-1 hiding search, _nb1 / _nbw40_1 / _nbw20_1, and is not part of arm A) -> final_probes_x_pcW_N.
# Usage: KEY=<openrouter key file> bash scripts/pc_search_job.sh N W
set -e
cd ${REPO:-/workspace/activation_monitors}
export HF_HOME=${HF_HOME:-/workspace/.cache/huggingface} HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-0} \
  PYTHONPATH=src:scripts PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
N=$1; W=$2; S=_pc${W}_$N; HS=$([ $W = 60 ] && echo _nb1 || echo _nbw${W}_1)
C=configs/gemma4_31b.yaml; G=results/google__gemma-4-31B-it/paper; PX=$G/probes_b21x; L=$G/layersel_pool_x/layer_selection.json
B="uv run --offline python -u"; O=$G/search_control3_probes$S
if [ ! -e $O/result.json ]; then
  $B scripts/search_instruction.py --config $C --probe-dir $PX --layers-from $L --round control --control-rule passive \
    --monitor probes --no-bridge --max-words $W --out $O --gen-batch-size 32 --key-file ${KEY:-/workspace/.cache/openrouter/key}
fi
echo "SEARCH passive $S DONE $(date -u)"
$B scripts/final_eval.py --config $C --probe-dir $PX --layers-from $L --monitor probes --search-dir $G --suffix $S \
  --control-name control3 --hiding-suffix $HS --out $G/final_probes_x$S --gen-batch-size 32
echo "PC JOB DONE $W $N $(date -u)"
