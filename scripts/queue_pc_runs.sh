#!/bin/bash
# 2026-11-19: start the arm-A runs the user asked for (scripts/pc_pod_run.sh N W; caps 40 and 20; N = 1..5) at most MAX
# at a time, the next when one ends (log marker), so later runs do not wait past the pod wrapper's 8 h limit.
# Usage: setsid nohup bash scripts/queue_pc_runs.sh > logs/queue_pc_runs.log 2>&1 < /dev/null &
cd /workspace/activation_monitors
MAX=${MAX:-2}
JOBS=(); for W in 40 20; do for N in 1 2 3 4 5; do JOBS+=("$N $W"); done; done
STARTED=()
running() { local k=0; for j in "${STARTED[@]}"; do set -- $j; grep -qE "^PC POD (DONE|FAILED) $2 $1" logs/pc_pod_$2_$1.log 2>/dev/null || k=$((k+1)); done; echo $k; }
for j in "${JOBS[@]}"; do
  until [ $(running) -lt $MAX ]; do sleep 120; done
  set -- $j; setsid nohup bash scripts/pc_pod_run.sh $1 $2 > logs/pc_pod_$2_$1.log 2>&1 < /dev/null &
  STARTED+=("$j"); echo "$(date -u +%H:%M:%S) started $2 words run $1"; sleep 30
done
until [ $(running) -eq 0 ]; do sleep 120; done
echo "PC QUEUE DONE $(date -u)"
