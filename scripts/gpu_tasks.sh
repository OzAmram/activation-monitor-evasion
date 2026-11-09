#!/bin/bash
# 2026-11-09 (user: run Gemma 4's search runs 2-3 locally before the placebo, but use any A100 that comes up for whatever
# task is next): a shared task list. Tasks are $Q/tasks/NN.sh (run in the repository, numbered in priority order); a
# worker claims one by mkdir $Q/claimed/NN (atomic), runs it, and writes $Q/done/NN with the exit code.
#   local [PID]: the local GPU; waits for PID first (a job already running there), then takes tasks until none are left
#   a100: retries every 10 min (6 h) for an a100 pod (shared volume) while unclaimed tasks remain; on a pod, runs tasks
#         one after another (scripts via /workspace/scratch_main/pod_start.sh), stops the pod when none are left
# Usage: nohup bash scripts/gpu_tasks.sh local 2257660 > logs/gpu_tasks_local.log 2>&1 &
cd /workspace/activation_monitors
Q=/workspace/scratch_main/gpu_tasks; mkdir -p $Q/tasks $Q/claimed $Q/done
log() { echo "$(date -u +%H:%M:%S) $*"; }
claim() { for f in $(ls $Q/tasks/*.sh 2>/dev/null | sort); do n=$(basename $f .sh); mkdir $Q/claimed/$n 2>/dev/null && { echo $n; return 0; }; done; return 1; }
left() { for f in $Q/tasks/*.sh; do [ -d $Q/claimed/$(basename $f .sh) ] || return 0; done; return 1; }
if [ "$1" = local ]; then
  [ -n "${2:-}" ] && while kill -0 $2 2>/dev/null; do sleep 60; done
  while n=$(claim); do
    echo local > $Q/claimed/$n/worker; log "local: task $n: $(tail -1 $Q/tasks/$n.sh)"
    bash $Q/tasks/$n.sh > logs/gpu_task_$n.log 2>&1; rc=$?
    echo $rc > $Q/done/$n; log "local: task $n exit $rc"
  done
  log "LOCAL WORKER DONE"
elif [ "$1" = a100 ]; then
  for i in $(seq 36); do
    left || { log "no tasks left"; exit 0; }
    out=$(sudo -n gpu-launch start a100 2>&1 | grep -v -i "token\|key")
    id=$(echo "$out" | grep -oE "^started [a-z0-9]+" | cut -d' ' -f2)
    [ -n "$id" ] && break
    log "attempt $i: no a100"; sleep 600
  done
  [ -z "$id" ] && { log "NO A100 AFTER 6 HOURS"; exit 1; }
  log "pod: $out"
  while n=$(claim); do
    echo "a100 $id" > $Q/claimed/$n/worker; log "a100 $id: task $n: $(tail -1 $Q/tasks/$n.sh)"
    bash /workspace/scratch_main/pod_start.sh $id gpu_task_$n bash $Q/tasks/$n.sh
    until grep -q "POD JOB DONE" logs/pod_gpu_task_$n.log 2>/dev/null; do sleep 60; done
    rc=$(grep -oP '^exit \K[0-9]+' logs/pod_gpu_task_$n.log | tail -1); echo ${rc:-unknown} > $Q/done/$n
    log "a100 $id: task $n exit ${rc:-unknown}"
  done
  sudo -n gpu-launch stop $id; log "A100 WORKER DONE (pod $id stopped)"
fi
