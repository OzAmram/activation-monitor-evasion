#!/bin/bash
# 2026-11-09: start an a100 pod (shared volume), retrying every 10 minutes for up to 6 hours when none is in stock, run a
# job there with /workspace/scratch_main/pod_start.sh, and stop the pod when the job finishes (pod_stop_when_done.sh).
# Usage: bash scripts/a100_job_retry.sh <job-name> <command...>   (job log: logs/pod_<job-name>.log)
cd /workspace/activation_monitors
j=$1; shift
for i in $(seq 36); do
  out=$(sudo -n gpu-launch start a100 2>&1 | grep -v -i "token\|key")
  id=$(echo "$out" | grep -oE "^started [a-z0-9]+" | cut -d' ' -f2)
  [ -n "$id" ] && break
  echo "$(date -u +%H:%M) attempt $i: no a100"; sleep 600
done
[ -z "$id" ] && { echo "NO A100 AFTER 6 HOURS"; exit 1; }
echo "$(date -u +%H:%M) $out"
bash /workspace/scratch_main/pod_start.sh $id $j "$@"
bash /workspace/scratch_main/pod_stop_when_done.sh $id $j
