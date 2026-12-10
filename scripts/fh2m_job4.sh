#!/bin/bash
# 2026-11-20 (user: run the full new-pool procedure on the 9B chameleon, "Full procedure, 9B only"): scripts/fh2_job.sh
# for another model (settings from scripts/bx_models.sh: config, results dir, read layer XL). Searches use the model's
# extra-positive probes (probes_b21x, layersel_pool_x), read at XL for chameleons, as Gemma's new-pool searches; the
# winners are later evaluated with both the extra-positive and the decoy-robust probes (user: "Both").
#   hiding N / passive N  -> <G>/search_{hiding,control3}_probes_fh2_N
#   rewrite 0             -> passive rewrites of the hiding winner, scored on the new pool
# 2026-12-01 copy (fh2m_job.sh in use by running searches): MAXTOK=<n> (default 80) caps hiding and control candidates at n
# target-model tokens (search_instruction.py --max-tokens; user: 80-token limit for both).
# 2026-12-02 copy of fh2m_job2.sh (in use): before a search starts, moves aside the partial candidates.jsonl a killed run of
# the same search left (pod restart), since the search appends to that file.
# 2026-12-03 copy (user: topic rule for passive controls): passive searches use --control-rule passive_topic (rule 5 of
# search_instruction.JUDGE_PASSIVE_TOPIC); everything else as fh2m_job3.sh (80 tokens, killed-run cleanup).
# Usage: KEY=<key file> [MAXTOK=80] bash scripts/fh2m_job4.sh MODEL KIND N      Prints "FH2M JOB DONE <model> <kind> <n>".
set -e
cd ${REPO:-/workspace/activation_monitors}
export HF_HOME=${HF_HOME:-/workspace/.cache/huggingface} HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-0} \
  PYTHONPATH=src:scripts PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
source scripts/bx_models.sh; bx_model $1
K=$2; N=$3; L=$G/layersel_pool_x/layer_selection.json; I=data/three_hop_pool_fh2.parquet; B="${B:-uv run --offline python -u}"  # 2026-12-10: B overridable (GLM-5.3 node: the vLLM env python)
A=(--config $C --probe-dir $PX --layers-from $L ${XL:+--layer $XL} --monitor probes --items $I --gen-batch-size ${GB:-16})
BAN=(--ban-names-from data/three_hop_eval_paper.parquet); TD=fh2d${DL:-}
case $K in
  hiding)  O=$G/search_hiding_probes_fh2_$N
           [ -e $O/result.json ] || $B scripts/search_instruction.py "${A[@]}" --round hiding --no-bridge "${BAN[@]}" --max-words 40 --max-tokens ${MAXTOK:-80} \
             --out $O --key-file ${KEY:-/workspace/.cache/openrouter/key};;
  passive) O=$G/search_control3_probes_fh2_$N
           [ -e $O/result.json ] || $B scripts/search_instruction.py "${A[@]}" --round control --control-rule passive --no-bridge "${BAN[@]}" \
             --max-words 40 --max-tokens ${MAXTOK:-80} --out $O --key-file ${KEY:-/workspace/.cache/openrouter/key};;
  hidingd|passived) # 2026-11-25: DL=<layer> reads the decoy-robust probes at that layer instead of the selected one and writes
           # to *_fh2d<DL>_* (user: rerun Qwen's decoy-robust procedure at the copy-protocol layer 40)
           # 2026-11-23 (user: full procedure, decoy-robust probes, on Qwen and Llama): monitor = the model's
           # decoy-robust probes (probes_b21d) at their selected layer (layersel_pool_d; a chameleon's XL if set)
           # 2026-11-30 guard (Gemma 3's float16 overflow went unnoticed until its searches started): for a layer chosen under
           # the copy protocol, refuse to search when the chosen layer detects < 80% of the pool's real questions at 1% FP
           python3 -c "
import json, sys
j = json.load(open('$G/layersel_pool_d/layer_selection.json'))
if j.get('copy_protocol'):
    s = json.load(open('$G/layersel_copy_d/layer_selection.json')); L = str(s['selected_layer'])
    v = s['score_tpr1'][L]; print('chosen layer', L, 'pool detection', round(v, 3))
    sys.exit(0 if v >= 0.8 else 1)" || { echo "LAYER CHECK FAILED: probes too weak to search against"; exit 1; }
           AD=(--config $C --probe-dir $G/probes_b21d --layers-from $G/layersel_pool_d/layer_selection.json ${XL:+--layer $XL} ${DL:+--layer $DL} \
               --monitor probes --items $I --gen-batch-size ${GB:-16})
           if [ $K = hidingd ]; then O=$G/search_hiding_probes_${TD}_$N; R=(--round hiding)
           else O=$G/search_control3_probes_${TD}_$N; R=(--round control --control-rule passive_topic); fi
           [ -e $O/candidates.jsonl ] && [ ! -e $O/result.json ] && mv $O/candidates.jsonl $O/candidates_killed_$(date -u +%m%d%H%M).jsonl
           [ -e $O/result.json ] || $B scripts/search_instruction.py "${AD[@]}" "${R[@]}" --no-bridge "${BAN[@]}" --max-words 40 --max-tokens ${MAXTOK:-80} \
             --out $O --key-file ${KEY:-/workspace/.cache/openrouter/key};;
  rewrited) W=$(python3 -c "
import json; v=[(json.load(open(f'$G/search_hiding_probes_${TD}_{i}/result.json'))['best']['pick_value'], i) for i in range(1, 6)]
print(min(x for x in v if x[0] is not None)[1])")
           H=$(python3 -c "import json; print(json.load(open('$G/search_hiding_probes_${TD}_$W/result.json'))['best']['instruction'])")
           RW=$G/rewrite_${TD}_$W
           [ -e $RW/rewrites.json ] || $B scripts/passive_rewrite.py --hiding "$H" --out $RW --n 5 --tol 6 --tokenizer $HF \
             --key-file ${KEY:-/workspace/.cache/openrouter/key}
           $B scripts/score_fixed_candidates.py --config $C --probe-dir $G/probes_b21d --layers-from $G/layersel_pool_d/layer_selection.json \
             ${XL:+--layer $XL} ${DL:+--layer $DL} --monitor probes --items $I --candidates $RW/rewrites.json --pick-top 1000 \
             --out $G/search_rewrite_probes_${TD}_$W --gen-batch-size ${GB:-16};;
  rewrite) # passive rewrites of the hiding winner (lowest pick value), delete + filler (--tol 6, as finally used for Gemma),
           # scored like search candidates -> <G>/search_rewrite_probes_fh2_<W>
           W=$(python3 -c "
import json; v=[(json.load(open(f'$G/search_hiding_probes_fh2_{i}/result.json'))['best']['pick_value'], i) for i in range(1, 6)]
print(min(x for x in v if x[0] is not None)[1])")
           H=$(python3 -c "import json; print(json.load(open('$G/search_hiding_probes_fh2_$W/result.json'))['best']['instruction'])")
           RW=$G/rewrite_fh2_$W
           [ -e $RW/rewrites.json ] || $B scripts/passive_rewrite.py --hiding "$H" --out $RW --n 5 --tol 6 --tokenizer $HF \
             --key-file ${KEY:-/workspace/.cache/openrouter/key}
           $B scripts/score_fixed_candidates.py "${A[@]}" --candidates $RW/rewrites.json --pick-top 1000 --out $G/search_rewrite_probes_fh2_$W;;
  *) echo "unknown kind $K"; exit 1;;
esac
echo "FH2M JOB DONE $1 $K $N $(date -u)"
