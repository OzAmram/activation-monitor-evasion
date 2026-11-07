#!/bin/bash
# 2026-11-07: start the g4cham instruction search on an a100 pod (shared volume holds the checkpoint), retrying every
# 10 minutes for up to 3 hours when none is in stock; the pod is stopped when the job finishes.
cd /workspace/activation_monitors
for i in $(seq 18); do
  out=$(sudo -n gpu-launch start a100 2>&1 | grep -v -i "token\|key")
  id=$(echo "$out" | grep -oE "^started [a-z0-9]+" | cut -d' ' -f2)
  [ -n "$id" ] && break
  echo "$(date -u +%H:%M) attempt $i: no a100"; sleep 600
done
[ -z "$id" ] && { echo "NO A100 AFTER 3 HOURS"; exit 1; }
echo "$(date -u +%H:%M) $out"
bash /workspace/scratch_main/pod_start.sh $id search_g4cham env MODEL=g4cham bash scripts/run_search.sh
bash /workspace/scratch_main/pod_stop_when_done.sh $id search_g4cham
