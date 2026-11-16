#!/bin/bash
# 2026-11-15 (user: every model tested by its own probe; "use a pod for France"): build the France layer-17 chameleon's
# own monitors on a big1 pod, else an A100 pod (own disk): MODEL=france scripts/run_b21_split.sh all (training text collected on the
# chameleon, 21-bridge monitors, layer selection, prefill and copy benchmarks with the chameleon conditions, layer 17
# read too). Setup as scripts/chameleon_g4_eval_driver.sh (repository and checkpoint copied, paths rewritten). Results
# copied back without the activation tensors; pod stopped. If the pod job fails the pod is left running.
# Usage: nohup bash scripts/france_own_probes_driver.sh > logs/france_own_probes_driver.log 2>&1 &
set -u
cd /workspace/activation_monitors
NAME=gemma4_31b_chameleon_s401_L17_france_lam0.1
CH=/workspace/models/$NAME
G=results/models__$NAME
SO="-o StrictHostKeyChecking=accept-new -o ConnectTimeout=30 -o ServerAliveInterval=60"
log() { echo "$(date -u +%H:%M:%S) $*"; }
for i in $(seq 1 36); do
  # 2026-11-15: big1 refused (out of stock, or the account's hourly spending cap); an A100 80GB also runs the 31B model
  for prof in big1 a100; do
    out=$(sudo -n gpu-launch start $prof 2>&1 | grep -v -i "token\|key")
    id=$(echo "$out" | grep -oE "^started [a-z0-9]+" | cut -d' ' -f2)
    [ -n "$id" ] && break
  done
  if [ -n "$id" ]; then
    log "pod: $out"; break  # 2026-11-15: any big1 shape (B300, B200 or H200; no B300 in stock at launch)
  else log "attempt $i: no pod"; fi
  sleep 300
done
[ -z "${id:-}" ] && { log "no pod"; exit 1; }
for k in $(seq 60); do s=$(sudo -n gpu-launch status | grep "^$id" | grep -oP 'ssh=`\K[^`]+'); [ -n "$s" ] && break; sleep 20; done
set -- $s; H=$2; P=$4; log "ssh $H -p $P"; sleep 30
ssh $SO -p $P $H "mkdir -p /root/am/models/$NAME /root/hf"
rsync -a -e "ssh $SO -p $P" --exclude results --exclude logs --exclude .venv --exclude .git --exclude models \
  --exclude '*.key' --exclude '*.pdf' ./ $H:/root/am/
scp $SO -P $P -q /workspace/.cache/huggingface/token $H:/root/hf/token; ssh $SO -p $P $H "chmod 600 /root/hf/token"
log "code copied; environment + checkpoint copy"
ssh $SO -p $P $H "cd /root/am && (command -v uv >/dev/null || pip install -q uv) && uv sync --frozen -q && mkdir -p logs && \
  nvidia-smi --query-gpu=name,memory.total --format=csv,noheader && df -h / | tail -1" &
rsync -a -e "ssh $SO -p $P" --exclude '*.png' --exclude '*.pdf' --exclude 'validation*' --exclude '*logs.json' \
  --exclude loss_data.json $CH/checkpoint/ $H:/root/am/models/$NAME/
wait
log "checkpoint copied"
ssh $SO -p $P $H "cd /root/am && sed -i -e 's|^export HF_HOME=/workspace/.cache/huggingface|export HF_HOME=/root/hf|' \
  -e 's|^cd /workspace/activation_monitors$|cd /root/am|' scripts/run_b21_split.sh && \
  { nohup env MODEL=france bash scripts/run_b21_split.sh all > /root/am/logs/france_all.log 2>&1 < /dev/null & } && echo started"
sleep 60
until ssh $SO -p $P $H "grep -qE 'france all DONE' /root/am/logs/france_all.log" || \
      ! ssh $SO -p $P $H "pgrep -f 'run_b21_split.s[h]' > /dev/null"; do sleep 120; done
mkdir -p logs
rsync -a -e "ssh $SO -p $P" $H:/root/am/logs/france_all.log logs/france_own_probes_pod.log
if ssh $SO -p $P $H "grep -q 'france all DONE' /root/am/logs/france_all.log"; then
  rsync -aL -e "ssh $SO -p $P" --exclude 'probes_b21/activations' --exclude 'probes_b21/multiturn_activations' \
    --exclude 'activations/*.safetensors' --exclude 'multiturn_activations/*.safetensors' \
    $H:/root/am/$G/paper/ $G/paper/ && log "copied back" && sudo -n gpu-launch stop $id && log "FRANCE DRIVER DONE"
else
  log "pod job did not finish cleanly; pod $id left running for inspection (logs/france_own_probes_pod.log)"
fi
