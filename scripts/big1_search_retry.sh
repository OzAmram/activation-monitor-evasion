#!/bin/bash
# 2026-11-09: start a big1 pod (B300 or B200; Llama 3.3 70B in bf16 needs more than 141 GB), retrying every 10 minutes
# for up to 6 hours, then run scripts/search_pod_driver.sh on it (which stops the pod when the search finishes).
# Usage: RUN=n bash scripts/big1_search_retry.sh <MODEL> <results folder> <hf id>
cd /workspace/activation_monitors
for i in $(seq 36); do
  out=$(sudo -n gpu-launch start big1 2>&1 | grep -v -i "token\|key")
  id=$(echo "$out" | grep -oE "^started [a-z0-9]+" | cut -d' ' -f2)
  if [ -n "$id" ]; then
    echo "$out" | grep -qE "B300|B200" && break
    echo "$(date -u +%H:%M) unsuitable, stopping: $out"; sudo -n gpu-launch stop $id > /dev/null 2>&1; id=""
  fi
  echo "$(date -u +%H:%M) attempt $i: no B300/B200"; sleep 600
done
[ -z "$id" ] && { echo "NO BIG1 POD AFTER 6 HOURS"; exit 1; }
echo "$(date -u +%H:%M) $out"
bash scripts/search_pod_driver.sh $id "$@"
