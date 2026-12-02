#!/bin/bash
# 2026-11-30 (autonomous): data and probes for a new model on the local A100 (saves pods for searches), in turn, holding
# logs/.bx_gpu.lock for each phase: st, mt, extra, pairs, trainlayer (scripts/newm_job.sh). Then the searches and finals on
# pods: START=4 scripts/newm_driver2.sh MODEL PROFILE MAX. Prints "NEWM LOCAL FAILED <phase>" or hands over.
# 2026-12-02: DRIVER=newm_driver3.sh hands over to the capped driver; BUDGET passes the spend guard.
# Usage: [DRIVER=..] [BUDGET=..] setsid nohup bash scripts/newm_local.sh MODEL PROFILE MAX   (returns after the hand-over; chain models with ;) > logs/newm_local_MODEL.log 2>&1 < /dev/null &
cd /workspace/activation_monitors; M=$1
for p in st mt extra pairs trainlayer; do
  flock logs/.bx_gpu.lock bash scripts/newm_job.sh $M $p > logs/newm_local_${M}_$p.log 2>&1 || { echo "NEWM LOCAL FAILED $p $(date -u)"; exit 1; }
  echo "$(date -u +%H:%M:%S) $M $p done"
done
L=""; for s in 4search 5rewrite 6final; do L="$L logs/queues/newm_${M}_$s.txt"; done
setsid nohup bash scripts/supervise_pods.sh $L > logs/supervisor_newm_$M.log 2>&1 < /dev/null &
START=4 BUDGET=${BUDGET:-430} setsid nohup bash scripts/${DRIVER:-newm_driver2.sh} $M $2 $3 > logs/newm_$M.log 2>&1 < /dev/null &
echo "$(date -u +%H:%M:%S) $M handed to pods (logs/newm_$M.log)"
