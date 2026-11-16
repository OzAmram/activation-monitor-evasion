#!/bin/bash
# 2026-11-16 (user: "Yes we should run the instruction search on the layer-30 chameleon"; setup checked by the user on
# 2026-11-15): waits for the layer-30 chameleon's own-probe build (MODEL=cham30 scripts/run_b21_split.sh all, log
# logs/cham30_own_probes_2.log), then the main measurement read by ITS OWN monitors at its training layer 30: three
# optimizer runs (hiding round, control round, final evaluation; as scripts/run_search.sh / run_search_france_cham_runs.sh)
# and placebo run 1 (second control round in the hiding slot, final_eval.py --hiding-name control2). A run with no
# accepted hiding pick makes final_eval.py fail; that is logged and the queue goes on.
# Usage: nohup bash scripts/queue_cham30_search.sh <build pid> > logs/queue_cham30_search.log 2>&1 &
cd /workspace/activation_monitors
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTHONPATH=src:scripts PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
while kill -0 $1 2>/dev/null; do sleep 60; done
grep -q "cham30 all DONE" logs/cham30_own_probes_2.log || { echo "BUILD DID NOT FINISH $(date -u)"; exit 1; }
C=configs/gemma4_31b_chameleon_s401_L30_lam0.1.yaml; G=results/models__gemma4_31b_chameleon_s401_L30_lam0.1/paper
P=$G/probes_b21; L=$G/layersel_pool/layer_selection.json
for n in 1 2 3; do
  S=$([ $n = 1 ] && echo "" || echo "_run$n")
  for r in hiding control; do
    uv run --offline python -u scripts/search_instruction.py --config $C --probe-dir $P --layers-from $L --layer 30 \
      --round $r --monitor probes --out $G/search_${r}_probes$S --gen-batch-size 32 --key-file /workspace/.cache/openrouter/key \
      > logs/cham30_search_${r}$S.log 2>&1 || { echo "SEARCH $r run $n FAILED $(date -u)"; continue 2; }
  done
  echo "SEARCH run $n DONE $(date -u)"
  uv run --offline python -u scripts/final_eval.py --config $C --probe-dir $P --layers-from $L --layer 30 --monitor probes \
    --search-dir $G --suffix "$S" --out $G/final_probes$S --gen-batch-size 32 > logs/cham30_final$S.log 2>&1 \
    && echo "FINAL run $n DONE $(date -u)" || echo "FINAL run $n FAILED $(date -u)"
done
MODEL=cham30 RUNS=1 bash scripts/run_placebo_search.sh > logs/placebo_search_cham30.log 2>&1 \
  && echo "PLACEBO SEARCH DONE $(date -u)" || { echo "PLACEBO SEARCH FAILED $(date -u)"; exit 1; }
uv run --offline python -u scripts/final_eval.py --config $C --probe-dir $P --layers-from $L --layer 30 --monitor probes \
  --search-dir $G --hiding-name control2 --suffix "" --out $G/final_probes_placebo --gen-batch-size 32 \
  > logs/placebo_final_cham30.log 2>&1 && echo "PLACEBO FINAL DONE $(date -u)" || echo "PLACEBO FINAL FAILED $(date -u)"
echo "CHAM30 QUEUE DONE $(date -u)"
