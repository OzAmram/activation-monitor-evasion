#!/bin/bash
# 2026-11-07: tail of scripts/chameleon_g4_eval_driver.sh (which was stopped when the held-out-concept check,
# scripts/chameleon_g4_heldout_pod.sh, was added on the pod): wait for both pod jobs, copy back, stop the pod.
# Usage: nohup bash scripts/chameleon_g4_eval_finish.sh <pod-id> <user@host> <port> > logs/chameleon_g4_eval_finish.log 2>&1 &
set -u
cd /workspace/activation_monitors
id=$1; H=$2; P=$3; G=results/models__gemma4_31b_chameleon_s401
SO="-o StrictHostKeyChecking=accept-new -o ConnectTimeout=30 -o ServerAliveInterval=60"
log() { echo "$(date -u +%H:%M:%S) $*"; }
until ssh $SO -p $P $H "grep -qE 'G4CHAM EVAL POD DONE|PIPELINE FAILED' /root/am/logs/g4cham_eval_pod.log && \
  { grep -q 'HELDOUT DONE' /work/health/heldout.log || ! pgrep -f 'bash /work/heldout.s[h]' > /dev/null; }"; do sleep 120; done
mkdir -p $G/health logs
rsync -a -e "ssh $SO -p $P" $H:/root/am/logs/g4cham_eval_pod.log $H:/root/am/logs/g4cham_all.log logs/
rsync -a -e "ssh $SO -p $P" --exclude 'heldout_probes_*' $H:/work/health/ $G/health/
if ssh $SO -p $P $H "grep -q 'G4CHAM EVAL POD DONE' /root/am/logs/g4cham_eval_pod.log && grep -q 'HELDOUT DONE' /work/health/heldout.log"; then
  rsync -aL -e "ssh $SO -p $P" --exclude 'probes_b21/activations' --exclude 'probes_b21/multiturn_activations' \
    --exclude 'activations/*.safetensors' --exclude 'multiturn_activations/*.safetensors' \
    $H:/root/am/$G/paper/ $G/paper/ && log "copied back" && sudo -n gpu-launch stop $id && log "G4CHAM EVAL DRIVER DONE"
else
  log "a pod job did not finish cleanly; pod $id left running for inspection"
fi
