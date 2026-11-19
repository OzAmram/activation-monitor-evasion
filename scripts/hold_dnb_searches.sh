#!/bin/bash
# 2026-11-19: the OpenRouter key reached its $500 limit, so searches cannot run. scripts/run_decoy_robust_gemma4.sh
# launches scripts/dnb_pod_run.sh 1..5 after its copy benchmark; this stops each such launcher by PID as soon as it
# appears (before it rents a pod), so the driver can go on to its local re-scoring. The searches can be started by
# hand later (setsid nohup bash scripts/dnb_pod_run.sh N ...). Ends when the driver logs its last line.
cd /workspace/activation_monitors
until grep -q "DECOY ROBUST LOCAL DONE" logs/decoy_robust_gemma4.log; do
  for pid in $(ps -eo pid,args | awk '$2=="bash" && $3=="scripts/dnb_pod_run.sh" {print $1}'); do
    kill $pid && echo "$(date -u +%H:%M:%S) stopped dnb_pod_run (pid $pid) before it rented a pod"
  done
  sudo -n gpu-launch status | grep -q "RUNNING" && echo "$(date -u +%H:%M:%S) WARNING: a pod is running" 
  sleep 20
done
echo "HOLD DONE $(date -u)"
