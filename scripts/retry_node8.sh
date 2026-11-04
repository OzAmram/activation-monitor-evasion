#!/bin/bash
# 2026-11-04: try to rent the 8-GPU node (GLM 5.2 FP8) every 10 min; exits 0 when one is up. Log: logs/node8_retry.log
cd "$(dirname "$0")/.."
for i in $(seq 1 ${N:-72}); do
  out=$(sudo -n gpu-launch start node8 2>&1 | grep -v -i "token\|key")
  if ! echo "$out" | grep -q "nothing created"; then echo "NODE $i $(date -u)"; echo "$out" | grep -v "HTTP 400"; exit 0; fi
  echo "loop5 attempt $i none $(date -u)" >> logs/node8_retry.log; sleep 600
done
echo "NO NODE $(date -u)"
