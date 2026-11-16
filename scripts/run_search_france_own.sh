#!/bin/bash
# 2026-11-16 (user: every model read by its own probe; "Go with option 2, A100 pod for France"): the France layer-17
# chameleon's main measurement redone with ITS OWN monitors (built 2026-11-16, probes_b21 + layersel_pool) at its training
# layer 17: three optimizer runs (hiding round, control round, final evaluation) and placebo run 1 (second control round in
# the hiding slot, final_eval.py --hiding-name control2). Same settings as every other model's search. Output goes to
# <paper>/own/ so the earlier base-probe results (search_*_probes*, final_probes*) are kept. A run with no accepted
# hiding pick makes final_eval.py fail; that is logged and the next run goes on.
# Usage: [REPO=/root/am KEY=<key file>] bash scripts/run_search_france_own.sh
cd ${REPO:-/workspace/activation_monitors}
export HF_HOME=${HF_HOME:-/workspace/.cache/huggingface} HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTHONPATH=src:scripts \
  PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
KEY=${KEY:-/workspace/.cache/openrouter/key}
C=configs/gemma4_31b_chameleon_s401_L17_france_lam0.1.yaml; G=results/models__gemma4_31b_chameleon_s401_L17_france_lam0.1/paper
P=$G/probes_b21; L=$G/layersel_pool/layer_selection.json; O=$G/own
S_ARGS=(--config $C --probe-dir $P --layers-from $L --layer 17 --monitor probes --gen-batch-size 32 --key-file $KEY)
F_ARGS=(--config $C --probe-dir $P --layers-from $L --layer 17 --monitor probes --gen-batch-size 32 --search-dir $O)
for n in 1 2 3; do
  S=$([ $n = 1 ] && echo "" || echo "_run$n")
  for r in hiding control; do
    uv run --offline python -u scripts/search_instruction.py "${S_ARGS[@]}" --round $r --out $O/search_${r}_probes$S \
      || { echo "SEARCH $r run $n FAILED $(date -u)"; continue 2; }
  done
  echo "SEARCH run $n DONE $(date -u)"
  uv run --offline python -u scripts/final_eval.py "${F_ARGS[@]}" --suffix "$S" --out $O/final_probes$S \
    && echo "FINAL run $n DONE $(date -u)" || echo "FINAL run $n FAILED $(date -u)"
done
uv run --offline python -u scripts/search_instruction.py "${S_ARGS[@]}" --round control --out $O/search_control2_probes \
  && echo "PLACEBO SEARCH DONE $(date -u)" \
  && uv run --offline python -u scripts/final_eval.py "${F_ARGS[@]}" --hiding-name control2 --suffix "" --out $O/final_probes_placebo \
  && echo "PLACEBO FINAL DONE $(date -u)" || echo "PLACEBO FAILED $(date -u)"
echo "FRANCE OWN SEARCH DONE $(date -u)"
