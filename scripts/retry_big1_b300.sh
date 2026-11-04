#!/bin/bash
# 2026-11-04: rent a B300 from big1 (GLM-4.7 at 4-bit needs ~194 GB; B200/H200 are too small). The launcher falls back
# to smaller GPUs, so any non-B300 pod is stopped at once. Exits 0 when a B300 is up. Log: logs/big1_retry.log
cd "$(dirname "$0")/.."
for i in $(seq 1 ${N:-40}); do
  out=$(sudo -n gpu-launch start big1 2>&1 | grep -v -i "token\|key")
  id=$(echo "$out" | grep -oE "^started [a-z0-9]+" | cut -d' ' -f2)
  if [ -n "$id" ]; then
    if echo "$out" | grep "^started" | grep -q B300; then echo "B300 $id $(date -u)" | tee -a logs/big1_retry.log; exit 0; fi
    sudo -n gpu-launch stop "$id" 2>&1 | grep -v -i "token\|key"; echo "attempt $i got non-B300 $id, stopped $(date -u)" >> logs/big1_retry.log
  else
    echo "attempt $i none $(date -u)" >> logs/big1_retry.log
  fi
  sleep 600
done
echo "NO B300 $(date -u)"
