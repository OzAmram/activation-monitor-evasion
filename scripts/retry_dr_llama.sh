#!/bin/bash
# 2026-11-20: Llama 3.3 70B's decoy-robust pipeline (as the llama() part of scripts/run_dr_models.sh), retried after the
# first pairs pod wait ran out (no B300/B200 in 6 h; 12 H200 offers declined as too small). Up to 3 attempts at the pairs
# pod (6 h of retries each), then local training and the eval pod.
cd /workspace/activation_monitors
log() { echo "$(date -u +%H:%M:%S) $*"; }; M=llama33; LOCK=logs/.bx_gpu.lock
for a in 1 2 3; do
  bash scripts/dr_pod_run.sh ${M}_pairs $M pairs > logs/dr_${M}_pairs_try$a.log 2>&1 < /dev/null
  grep -q "^DR POD DONE ${M}_pairs" logs/dr_${M}_pairs_try$a.log && break
  log "pairs attempt $a failed"; [ $a = 3 ] && { log "DR MODEL FAILED $M (pairs pod, 3 attempts)"; exit 1; }
done
flock $LOCK bash scripts/dr_model_job.sh $M train > logs/dr_${M}_train.log 2>&1 || { log "DR MODEL FAILED $M (train)"; exit 1; }
log "$M train done"
bash scripts/dr_pod_run.sh ${M}_eval $M eval > logs/dr_${M}_eval.log 2>&1 < /dev/null
grep -q "^DR POD DONE ${M}_eval" logs/dr_${M}_eval.log || { log "DR MODEL FAILED $M (eval pod)"; exit 1; }
log "DR MODEL DONE $M"
