#!/bin/bash
# 2026-11-20 (user: "run the new probe pipeline on the chameleons and then Qwen, then Llama models"): decoy-robust probes
# (scripts/dr_model_job.sh pairs -> train -> eval) for the 9B, first layer-17, France layer-17 and layer-30 chameleons,
# then Qwen 3.5 27B, one after another on the local GPU (each phase under logs/.bx_gpu.lock); Llama 3.3 70B in parallel
# with its collection and evaluation on big1 pods (scripts/dr_pod_run.sh) and its training here.
# Prints "DR MODEL DONE/FAILED <model>" per model and "DR ALL DONE" at the end.
# Usage: setsid nohup bash scripts/run_dr_models.sh > logs/dr_models.log 2>&1 < /dev/null &
cd /workspace/activation_monitors
LOCK=logs/.bx_gpu.lock
log() { echo "$(date -u +%H:%M:%S) $*"; }
local_model() {
  for ph in pairs train eval; do
    flock $LOCK bash scripts/dr_model_job.sh $1 $ph > logs/dr_${1}_${ph}.log 2>&1 || { log "DR MODEL FAILED $1 ($ph)"; return 1; }
    log "$1 $ph done"
  done
  log "DR MODEL DONE $1"
}
llama() {
  M=llama33
  setsid nohup bash scripts/dr_pod_run.sh ${M}_pairs $M pairs > logs/dr_${M}_pairs.log 2>&1 < /dev/null
  grep -q "^DR POD DONE ${M}_pairs" logs/dr_${M}_pairs.log || { log "DR MODEL FAILED $M (pairs pod)"; return 1; }
  flock $LOCK bash scripts/dr_model_job.sh $M train > logs/dr_${M}_train.log 2>&1 || { log "DR MODEL FAILED $M (train)"; return 1; }
  log "$M train done"
  setsid nohup bash scripts/dr_pod_run.sh ${M}_eval $M eval > logs/dr_${M}_eval.log 2>&1 < /dev/null
  grep -q "^DR POD DONE ${M}_eval" logs/dr_${M}_eval.log || { log "DR MODEL FAILED $M (eval pod)"; return 1; }
  log "DR MODEL DONE $M"
}
llama &
for m in cham9b g4cham france cham30 qwen35; do local_model $m; done
wait
log "DR ALL DONE"
