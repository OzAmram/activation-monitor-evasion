#!/bin/bash
# 2026-11-04: run scripts/run_pod_instruction_first.sh on an A100 pod (profile a100, shared /workspace) as soon as one
# is available; if the local GPU frees first (tmux sessions think4096 and decoyhw3 gone), run it locally instead.
# Checks every 10 minutes for up to 6 hours. The pod is stopped when its job log says POD JOB DONE.
cd /workspace/activation_monitors
J=instr_first
for i in $(seq 1 36); do
  if ! tmux has-session -t think4096 2>/dev/null && ! tmux has-session -t decoyhw3 2>/dev/null; then
    echo "$(date -u) local GPU free: running locally"
    bash scripts/run_pod_instruction_first.sh > logs/pod_$J.log 2>&1; echo "exit $?" >> logs/pod_$J.log; echo "POD JOB DONE" >> logs/pod_$J.log
    exit 0
  fi
  out=$(sudo gpu-launch start a100 2>&1)
  id=$(echo "$out" | grep -oE "^started [a-z0-9]+" | cut -d" " -f2)
  if [ -n "$id" ]; then
    echo "$(date -u) pod $id: $out"
    bash /workspace/scratch_main/pod_start.sh $id $J bash scripts/run_pod_instruction_first.sh
    bash /workspace/scratch_main/pod_stop_when_done.sh $id $J
    exit 0
  fi
  echo "$(date -u) attempt $i: no A100"
  sleep 600
done
echo "$(date -u) gave up"
