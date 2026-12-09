#!/bin/bash
# 2026-12-08 (user: retry node8 for GLM-5.3 on the vLLM-Lens path): get an 8-GPU node (profile node8) that has the shared
# volume mounted (the model weights and the vLLM environment live on it), run one command there, stop the node.
# Waits first for every file in WAIT_FOR (space-separated) to exist, e.g. the GLM download marker and the equivalence-check
# approval, so no node is paid for before they are ready. A node without the volume is stopped at once and another tried.
# Retries every 10 min for up to MAX_HOURS (default 24). Prints "NODE8 DONE <tag>" or "NODE8 FAILED <tag>".
# Usage: WAIT_FOR="f1 f2" setsid nohup bash scripts/node8_vlens_run.sh TAG command... > logs/node8_TAG.log 2>&1 &
cd /workspace/activation_monitors
TAG=$1; shift; CMD="$*"; log() { echo "$(date -u +%H:%M:%S) $*"; }
SO="-o StrictHostKeyChecking=accept-new -o ConnectTimeout=30 -o ServerAliveInterval=60 -o UserKnownHostsFile=$(mktemp)"
for f in ${WAIT_FOR:-}; do until [ -e "$f" ]; do sleep 120; done; log "ready: $f"; done
id=""; trap '[ -n "$id" ] && sudo -n gpu-launch stop $id > /dev/null && echo "$(date -u +%H:%M:%S) node $id stopped (exit)"' EXIT
end=$(( $(date +%s) + ${MAX_HOURS:-24} * 3600 ))
while [ $(date +%s) -lt $end ]; do
  id=$(sudo -n gpu-launch start node8 2>&1 | grep -v -i "token\|key" | grep -oE "^started [a-z0-9]+" | cut -d' ' -f2)
  if [ -z "$id" ]; then log "no 8-GPU node in stock"; sleep 600; continue; fi
  s=""; for k in $(seq 60); do s=$(sudo -n gpu-launch status | grep "^$id" | grep -oP 'ssh=`\K[^`]+'); [ -n "$s" ] && break; sleep 20; done
  set -- $s; H=${2:-}; P=${4:-}; R="ssh -n $SO -p $P $H"; ok=""
  for k in $(seq 10); do sleep 30; $R true 2>/dev/null && { ok=1; break; }; done
  if [ -z "$ok" ]; then log "node $id unreachable: stopped"; sudo -n gpu-launch stop $id > /dev/null; id=""; continue; fi
  if ! $R "test -x /workspace/venvs/vlens/bin/python && test -d /workspace/activation_monitors/scripts"; then
    # 2026-12-09: wait longer after a node without the volume (each one costs ~$0.80; the 8-GPU stock offered overnight
    # had no volume, and retrying every minute would cost ~$15/h)
    log "node $id has no shared volume: stopped"; sudo -n gpu-launch stop $id > /dev/null; id=""; sleep ${NOVOL_SLEEP:-900}; continue; fi
  log "node $id: $($R 'nvidia-smi --query-gpu=name,memory.total --format=csv,noheader | head -1; nvidia-smi -L | wc -l' | tr '\n' ' ')"
  $R "cd /workspace/activation_monitors && $CMD" > logs/node8_${TAG}_job.log 2>&1; rc=$?
  sudo -n gpu-launch stop $id > /dev/null && log "node $id stopped"; id=""
  [ $rc -eq 0 ] && { echo "NODE8 DONE $TAG"; exit 0; }
  log "job exited $rc (logs/node8_${TAG}_job.log)"; echo "NODE8 FAILED $TAG"; exit 1
done
echo "NODE8 FAILED $TAG (no node within ${MAX_HOURS:-24} h)"; exit 1
