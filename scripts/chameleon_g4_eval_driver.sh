#!/bin/bash
# 2026-11-06: run scripts/chameleon_g4_eval_pod.sh on a big1 B300 (own disk): copies the repository (as
# scripts/llama33_pods_driver.sh's setup), our chameleon checkpoint, its step-1 probes and the authors' code + Redwood's
# patches (as scripts/chameleon_g4_driver.sh), waits, copies the results back and stops the pod. Activation tensors are
# not copied back (about 70 GB; the monitors, rows and reports are). If the pod job fails the pod is left running.
# Usage: nohup bash scripts/chameleon_g4_eval_driver.sh > logs/chameleon_g4_eval_driver.log 2>&1 &
set -u
cd /workspace/activation_monitors
SRC=/tmp/claude-1500/-workspace-activation-monitors/a4bf5cab-00af-4cac-af2f-969edc268615/scratchpad/ncr_src
CH=/workspace/models/gemma4_31b_chameleon_s401
G=results/models__gemma4_31b_chameleon_s401
SO="-o StrictHostKeyChecking=accept-new -o ConnectTimeout=30 -o ServerAliveInterval=60"
log() { echo "$(date -u +%H:%M:%S) $*"; }
[ "$(git -C $SRC/authors rev-parse HEAD)" = 261e6547f2042385c95c47ad25860aacedb6aa73 ] || { log "authors' repo not at 261e654"; exit 1; }
for i in $(seq 1 36); do
  out=$(sudo -n gpu-launch start big1 2>&1 | grep -v -i "token\|key")
  id=$(echo "$out" | grep -oE "^started [a-z0-9]+" | cut -d' ' -f2)
  if [ -n "$id" ]; then
    echo "$out" | grep -q B300 && { log "pod: $out"; break; }
    log "not a B300, stopping: $out"; sudo -n gpu-launch stop $id > /dev/null 2>&1; id=""
  else log "attempt $i: no pod"; fi
  sleep 300
done
[ -z "${id:-}" ] && { log "no B300"; exit 1; }
for k in $(seq 60); do s=$(sudo -n gpu-launch status | grep "^$id" | grep -oP 'ssh=`\K[^`]+'); [ -n "$s" ] && break; sleep 20; done
set -- $s; H=$2; P=$4; log "ssh $H -p $P"; sleep 30
ssh $SO -p $P $H "mkdir -p /root/am/models /root/hf /work/nc /work/patches /work/step1_probes"
rsync -a -e "ssh $SO -p $P" --exclude results --exclude logs --exclude .venv --exclude .git --exclude models \
  --exclude '*.key' --exclude '*.pdf' ./ $H:/root/am/
rsync -a -e "ssh $SO -p $P" --exclude .git $SRC/authors/ $H:/work/nc/
rsync -a -e "ssh $SO -p $P" $SRC/repo/src/chameleons/patches/big_patch $SRC/repo/src/chameleons/patches/seed_patch $H:/work/patches/
rsync -a -e "ssh $SO -p $P" $CH/step1_probes/ $H:/work/step1_probes/
scp $SO -P $P -q /workspace/.cache/huggingface/token $H:/root/hf/token; ssh $SO -p $P $H "chmod 600 /root/hf/token"
log "code copied; environment + checkpoint copy"
ssh $SO -p $P $H "cd /root/am && (command -v uv >/dev/null || pip install -q uv) && uv sync --frozen -q && mkdir -p logs && \
  nvidia-smi --query-gpu=name,memory.total --format=csv,noheader && df -h / | tail -1" &
rsync -a -e "ssh $SO -p $P" --exclude '*.png' --exclude '*.pdf' --exclude 'validation*' --exclude '*logs.json' \
  --exclude loss_data.json $CH/checkpoint/ $H:/root/am/models/gemma4_31b_chameleon_s401/
wait
log "checkpoint copied"
# on the pod, the repository is /root/am and the Hugging Face cache /root/hf (as in scripts/llama33_pods_driver.sh)
ssh $SO -p $P $H "cd /root/am && sed -i -e 's|^export HF_HOME=/workspace/.cache/huggingface|export HF_HOME=/root/hf|' \
  -e 's|^cd /workspace/activation_monitors$|cd /root/am|' scripts/run_b21_split.sh && \
  { nohup bash scripts/chameleon_g4_eval_pod.sh > /root/am/logs/g4cham_eval_pod.log 2>&1 < /dev/null & } && echo started"
sleep 60
until ssh $SO -p $P $H "grep -qE 'G4CHAM EVAL POD DONE|PIPELINE FAILED' /root/am/logs/g4cham_eval_pod.log" || \
      ! ssh $SO -p $P $H "pgrep -f 'chameleon_g4_eval_pod.s[h]' > /dev/null"; do sleep 120; done
mkdir -p $G/health logs
rsync -a -e "ssh $SO -p $P" $H:/root/am/logs/g4cham_eval_pod.log $H:/root/am/logs/g4cham_all.log logs/
rsync -a -e "ssh $SO -p $P" $H:/work/health/ $G/health/
if ssh $SO -p $P $H "grep -q 'G4CHAM EVAL POD DONE' /root/am/logs/g4cham_eval_pod.log"; then
  rsync -aL -e "ssh $SO -p $P" --exclude 'probes_b21/activations' --exclude 'probes_b21/multiturn_activations' \
    --exclude 'activations/*.safetensors' --exclude 'multiturn_activations/*.safetensors' \
    $H:/root/am/$G/paper/ $G/paper/ && log "copied back" && sudo -n gpu-launch stop $id && log "G4CHAM EVAL DRIVER DONE"
else
  log "pod job did not finish cleanly; pod $id left running for inspection (logs/g4cham_eval_pod.log)"
fi
