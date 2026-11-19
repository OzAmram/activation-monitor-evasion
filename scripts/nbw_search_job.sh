#!/bin/bash
# 2026-11-19 (user: "run the 20 and 40 word budgets. With a no-bridge restriction"): as scripts/nb_search_job.sh with
# --max-words W; outputs search_{hiding,control}_probes_nbwW_N, final_probes_x_nbwW_N. Original description:
# (user: searches may not name the bridge, "it's no longer multihop reasoning in some ways"; both rounds,
# base Gemma 4, 5 runs each): one no-bridge run = a hiding and a control search (scripts/search_instruction.py
# --no-bridge) with the extra-positives probes (probes_b21x, layer 48 from layersel_pool_x) as the monitor, then the
# final evaluation of both picks on the 1,028 evaluation questions. Finished searches (result.json) are skipped.
# Outputs: paper/search_{hiding,control}_probes_nbw<W>_<N>, paper/final_probes_x_nbw<W>_<N>. Run on a pod (REPO=/root/am) or locally.
# Usage: KEY=<openrouter key file> bash scripts/nbw_search_job.sh N W
set -e
cd ${REPO:-/workspace/activation_monitors}
export HF_HOME=${HF_HOME:-/workspace/.cache/huggingface} HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-0} \
  PYTHONPATH=src:scripts PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
N=$1; W=$2; S=_nbw${W}_$N; C=configs/gemma4_31b.yaml; G=results/google__gemma-4-31B-it/paper; PX=$G/probes_b21x; L=$G/layersel_pool_x/layer_selection.json
B="uv run --offline python -u"
for r in hiding control; do
  O=$G/search_${r}_probes$S
  [ -e $O/result.json ] && { echo "search $r $S already done"; continue; }
  $B scripts/search_instruction.py --config $C --probe-dir $PX --layers-from $L --round $r --monitor probes --no-bridge --max-words $W \
    --out $O --gen-batch-size 32 --key-file ${KEY:-/workspace/.cache/openrouter/key}
  echo "SEARCH $r $S DONE $(date -u)"
done
$B scripts/final_eval.py --config $C --probe-dir $PX --layers-from $L --monitor probes --search-dir $G --suffix $S \
  --out $G/final_probes_x$S --gen-batch-size 32
echo "NBW JOB DONE $W $N $(date -u)"
