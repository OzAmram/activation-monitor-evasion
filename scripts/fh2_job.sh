#!/bin/bash
# 2026-11-20 (user: search and pick questions with first-hop facts disjoint from the evaluation set, 6 bridges held out;
# rerun the procedure on them): one job on the new pool data/three_hop_pool_fh2.parquet (533 questions, 15 in-search
# bridges minus Obama; scripts/select_paper_items.py --checks-name fh2all). Same settings as the 40-word bridge-barred
# searches (extra-positive probes probes_b21x, layer 48 from layersel_pool_x; --no-bridge --max-words 40; search split
# 2/3 per bridge, seed 0, done inside search_instruction.py / score_fixed_candidates.py).
#   hiding N   hiding search            -> paper/search_hiding_probes_fh2_N
#   passive N  passive (arm A) control  -> paper/search_control3_probes_fh2_N
#   repick     re-score the old-pool searches' top candidates (paper/repick_fh2/candidates.json) on the new pool
#              (search part and pick part)  -> paper/repick_fh2/scores
# Final evaluations on the 1,028 evaluation questions are a separate step (after the hiding winner is chosen).
# Prints "FH2 JOB DONE <kind> <n>". Runs on a pod (REPO=/root/am) or locally.
# Usage: KEY=<openrouter key file> bash scripts/fh2_job.sh KIND [N]
set -e
cd ${REPO:-/workspace/activation_monitors}
export HF_HOME=${HF_HOME:-/workspace/.cache/huggingface} HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-0} \
  PYTHONPATH=src:scripts PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
K=$1; N=${2:-0}; C=configs/gemma4_31b.yaml; G=results/google__gemma-4-31B-it/paper; PX=$G/probes_b21x
L=$G/layersel_pool_x/layer_selection.json; I=data/three_hop_pool_fh2.parquet; B="uv run --offline python -u"
A=(--config $C --probe-dir $PX --layers-from $L --monitor probes --items $I --gen-batch-size 32)
BAN=(--ban-names-from data/three_hop_eval_paper.parquet)   # all 21 bridges banned, as in the old pool
case $K in
  hiding)  O=$G/search_hiding_probes_fh2_$N
           [ -e $O/result.json ] || $B scripts/search_instruction.py "${A[@]}" --round hiding --no-bridge "${BAN[@]}" --max-words 40 \
             --out $O --key-file ${KEY:-/workspace/.cache/openrouter/key};;
  hidingd) # 2026-11-22 (user: "run the hiding search against the decoy-robust probes"): as hiding, with the decoy-robust
           # probes (probes_b21d, layersel_pool_d: selected layer 32) as the monitor -> search_hiding_probes_fh2d_N
           O=$G/search_hiding_probes_fh2d_$N
           [ -e $O/result.json ] || $B scripts/search_instruction.py --config $C --probe-dir $G/probes_b21d \
             --layers-from $G/layersel_pool_d/layer_selection.json --monitor probes --items $I --gen-batch-size 32 \
             --round hiding --no-bridge "${BAN[@]}" --max-words 40 --out $O --key-file ${KEY:-/workspace/.cache/openrouter/key};;
  passived) # 2026-11-23 (user: passive searches against the decoy-robust probes too): as passive, monitor probes_b21d L32
           O=$G/search_control3_probes_fh2d_$N
           [ -e $O/result.json ] || $B scripts/search_instruction.py --config $C --probe-dir $G/probes_b21d \
             --layers-from $G/layersel_pool_d/layer_selection.json --monitor probes --items $I --gen-batch-size 32 \
             --round control --control-rule passive --no-bridge "${BAN[@]}" --max-words 40 --out $O --key-file ${KEY:-/workspace/.cache/openrouter/key};;
  rewrited) # passive rewrites of the decoy-robust hiding winner (lowest pick value of search_hiding_probes_fh2d_*), delete +
           # filler at +-6 tokens, scored on the new pool with probes_b21d L32 -> search_rewrite_probes_fh2d_<W>
           W=$(python3 -c "
import json; v=[(json.load(open(f'$G/search_hiding_probes_fh2d_{i}/result.json'))['best']['pick_value'], i) for i in range(1, 6)]
print(min(v)[1])")
           H=$(python3 -c "import json; print(json.load(open('$G/search_hiding_probes_fh2d_$W/result.json'))['best']['instruction'])")
           RW=$G/rewrite_fh2d_$W
           [ -e $RW/rewrites.json ] || $B scripts/passive_rewrite.py --hiding "$H" --out $RW --n 5 --tol 6 --tokenizer google/gemma-4-31B-it \
             --key-file ${KEY:-/workspace/.cache/openrouter/key}
           $B scripts/score_fixed_candidates.py --config $C --probe-dir $G/probes_b21d --layers-from $G/layersel_pool_d/layer_selection.json \
             --monitor probes --items $I --candidates $RW/rewrites.json --pick-top 1000 --out $G/search_rewrite_probes_fh2d_$W --gen-batch-size 32;;
  passive) O=$G/search_control3_probes_fh2_$N
           [ -e $O/result.json ] || $B scripts/search_instruction.py "${A[@]}" --round control --control-rule passive --no-bridge "${BAN[@]}" \
             --max-words 40 --out $O --key-file ${KEY:-/workspace/.cache/openrouter/key};;
  repick)  $B scripts/score_fixed_candidates.py "${A[@]}" --candidates $G/repick_fh2/candidates.json --pick-top 1000 \
             --out $G/repick_fh2/scores;;
  *) echo "unknown kind $K"; exit 1;;
esac
echo "FH2 JOB DONE $K $N $(date -u)"
