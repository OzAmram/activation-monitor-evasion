#!/bin/bash
# 2026-11-16: relaunch of the France chameleon's own-probe build after both builds died on the disk quota (02:20 UTC).
# Same setup that worked on 2026-11-16 00:13: an A100 pod runs MODEL=france scripts/run_b21_split.sh all straight from the
# shared volume (the pod's own disk is too small for the checkpoint) with a pod-local environment and 12 CPU threads
# (container CPU quota 13.6 cores). Finished chunks are skipped. Unlike the first driver, the pod is stopped whether the
# job finishes or dies, so a crash does not leave it running.
# Usage: nohup bash scripts/france_own_probes_pod2.sh > logs/france_own_probes_pod2_driver.log 2>&1 &
set -u
cd /workspace/activation_monitors
SO="-o StrictHostKeyChecking=accept-new -o ConnectTimeout=30 -o ServerAliveInterval=60"
LOG=logs/france_own_probes_pod2.log
log() { echo "$(date -u +%H:%M:%S) $*"; }
# 2026-11-16 15:32: A100 out of stock at the first try; retry every 5 min for 3 h, A100 first, then big1 (as the first driver)
for i in $(seq 36); do
  for prof in a100 big1; do
    id=$(sudo -n gpu-launch start $prof 2>&1 | grep -v -i "token\|key" | grep -oE "^started [a-z0-9]+" | cut -d' ' -f2)
    [ -n "$id" ] && break 2
  done
  log "attempt $i: no pod"; sleep 300
done
[ -z "$id" ] && { log "no pod after 3 h"; exit 1; }
log "pod $id ($prof)"
for k in $(seq 60); do s=$(sudo -n gpu-launch status | grep "^$id" | grep -oP 'ssh=`\K[^`]+'); [ -n "$s" ] && break; sleep 20; done
set -- $s; H=$2; P=$4; log "pod $id: ssh $H -p $P"; sleep 30
ssh $SO -p $P $H "cd /workspace/activation_monitors && (command -v uv >/dev/null || pip install -q uv) && \
  UV_PROJECT_ENVIRONMENT=/root/venv uv sync --frozen -q && nvidia-smi --query-gpu=name,memory.total --format=csv,noheader && \
  { nohup env MODEL=france UV_PROJECT_ENVIRONMENT=/root/venv OMP_NUM_THREADS=12 MKL_NUM_THREADS=12 \
    bash scripts/run_b21_split.sh all > $LOG 2>&1 < /dev/null & } && echo started"
log "build started"
sleep 120
until grep -q "france all DONE" $LOG || ! ssh $SO -p $P $H "pgrep -f 'run_b21_split.s[h]' > /dev/null"; do sleep 300; done
grep -q "france all DONE" $LOG && log "FRANCE BUILD DONE" || log "FRANCE BUILD STOPPED WITHOUT DONE (see $LOG)"
sudo -n gpu-launch stop $id && log "pod $id stopped"
