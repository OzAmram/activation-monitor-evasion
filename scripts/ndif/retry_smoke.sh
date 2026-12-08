#!/bin/bash
# 2026-12-08 (user: run with NDIF overnight): NDIF refuses new deployments while its cluster is full (CANT_ACCOMMODATE).
# Retry the 8-question smoke test every 30 min for up to 10 h; on success run 200 questions for an accuracy estimate.
# Usage: setsid nohup bash scripts/ndif/retry_smoke.sh REPO OUTDIR > logs/ndif_retry_X.log 2>&1 &
cd /workspace/activation_monitors; REPO=$1; O=$2; export HF_HOME=/workspace/.cache/huggingface
log() { echo "$(date -u +%H:%M:%S) $*"; }
for i in $(seq 20); do
  timeout 7200 /workspace/venvs/ndif/bin/python -I scripts/ndif/ndif_smoke.py --repo $REPO --n 8 --layer 30 --out $O > $O/attempt.log 2>&1
  if [ -f $O/smoke.json ]; then log "smoke OK on attempt $i"; break; fi
  log "attempt $i: $(grep -oE 'RemoteError: .{0,160}|Error: .{0,160}' $O/attempt.log | tail -1)"; sleep 1800
done
[ -f $O/smoke.json ] || { log "NDIF SMOKE FAILED"; exit 1; }
timeout 14400 /workspace/venvs/ndif/bin/python -I scripts/ndif/ndif_smoke.py --repo $REPO --n 200 --layer 30 --batch 25 --out $O/n200 > $O/n200.log 2>&1 \
  && log "NDIF N200 DONE" || log "N200 FAILED: $(grep -oE 'Error: .{0,200}' $O/n200.log | tail -1)"
