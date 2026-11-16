#!/bin/bash
# 2026-11-16 (user: "Go with option 2, A100 pod for France"): runs scripts/run_search_france_own.sh on a rented pod.
# A100 tried every 5 min for 1 h, then big1 (B200 etc.; agreed fallback). If the pod mounts the shared volume the job runs
# from it (pod-local environment, 12 threads); otherwise code, checkpoint, the France monitors and the OpenRouter key are
# copied to /root/am, the results (own/) copied back and the key deleted. The pod is stopped whether the job finishes or dies.
# Usage: nohup bash scripts/france_own_search_pod.sh > logs/france_own_search_pod_driver.log 2>&1 &
set -u
cd /workspace/activation_monitors
NAME=gemma4_31b_chameleon_s401_L17_france_lam0.1; CH=/workspace/models/$NAME; G=results/models__$NAME/paper
SO="-o StrictHostKeyChecking=accept-new -o ConnectTimeout=30 -o ServerAliveInterval=60"
LOG=logs/france_own_search_pod.log
log() { echo "$(date -u +%H:%M:%S) $*"; }
id=""
for i in $(seq 13); do
  profs="a100"; [ $i -eq 13 ] && profs="a100 big1"
  for prof in $profs; do
    id=$(sudo -n gpu-launch start $prof 2>&1 | grep -v -i "token\|key" | grep -oE "^started [a-z0-9]+" | cut -d' ' -f2)
    [ -n "$id" ] && break 2
  done
  log "attempt $i: no pod"; [ $i -lt 13 ] && sleep 300
done
if [ -z "$id" ]; then  # keep trying big1 for 2 more hours
  for i in $(seq 24); do
    id=$(sudo -n gpu-launch start big1 2>&1 | grep -v -i "token\|key" | grep -oE "^started [a-z0-9]+" | cut -d' ' -f2)
    [ -n "$id" ] && { prof=big1; break; }; log "big1 attempt $i: no pod"; sleep 300
  done
fi
[ -z "$id" ] && { log "no pod"; exit 1; }
for k in $(seq 60); do s=$(sudo -n gpu-launch status | grep "^$id" | grep -oP 'ssh=`\K[^`]+'); [ -n "$s" ] && break; sleep 20; done
set -- $s; H=$2; P=$4; log "pod $id ($prof): ssh $H -p $P"; sleep 30
R="ssh $SO -p $P $H"
finish() { $R "rm -f /root/am/openrouter_key" 2>/dev/null; sudo -n gpu-launch stop $id && log "pod $id stopped"; exit ${1:-0}; }
ENV="OMP_NUM_THREADS=12 MKL_NUM_THREADS=12"
if $R "test -d /workspace/activation_monitors/scripts"; then
  MODE=volume; RL=/workspace/activation_monitors/$LOG; log "shared volume mounted"
  $R "cd /workspace/activation_monitors && (command -v uv >/dev/null || pip install -q uv) && UV_PROJECT_ENVIRONMENT=/root/venv uv sync --frozen -q" || finish 1
  ENV="$ENV UV_PROJECT_ENVIRONMENT=/root/venv"; DIR=/workspace/activation_monitors
else
  MODE=copy; RL=/root/am/logs/france_own_search.log; log "no shared volume: copying"
  $R "mkdir -p /root/am/models/$NAME /root/am/$G /root/am/logs /root/hf" || finish 1
  rsync -a -e "ssh $SO -p $P" --exclude results --exclude logs --exclude .venv --exclude .git --exclude models \
    --exclude '*.key' --exclude '*.pdf' ./ $H:/root/am/ || finish 1
  scp $SO -P $P -q /workspace/.cache/huggingface/token $H:/root/hf/token
  scp $SO -P $P -q /workspace/.cache/openrouter/key $H:/root/am/openrouter_key; $R "chmod 600 /root/hf/token /root/am/openrouter_key"
  $R "cd /root/am && (command -v uv >/dev/null || pip install -q uv) && uv sync --frozen -q" &
  rsync -a -e "ssh $SO -p $P" --exclude '*.png' --exclude '*.pdf' --exclude 'validation*' --exclude '*logs.json' \
    --exclude loss_data.json $CH/checkpoint/ $H:/root/am/models/$NAME/ || finish 1
  rsync -aL -e "ssh $SO -p $P" $G/probes_b21 $G/layersel_pool $H:/root/am/$G/ || finish 1
  wait
  ENV="$ENV REPO=/root/am HF_HOME=/root/hf KEY=/root/am/openrouter_key"; DIR=/root/am
fi
$R "nvidia-smi --query-gpu=name,memory.total --format=csv,noheader; cd $DIR && { nohup env $ENV bash scripts/run_search_france_own.sh > $RL 2>&1 < /dev/null & } && echo started" || finish 1
log "search started ($MODE)"
sleep 120
until $R "grep -q 'FRANCE OWN SEARCH DONE' $RL" || ! $R "pgrep -f 'run_search_france_own.s[h]' > /dev/null"; do
  [ $MODE = copy ] && rsync -a -e "ssh $SO -p $P" $H:$RL $LOG; sleep 300; done
if [ $MODE = copy ]; then
  rsync -a -e "ssh $SO -p $P" $H:$RL $LOG
  rsync -a -e "ssh $SO -p $P" $H:/root/am/$G/own/ $G/own/ || { log "COPY BACK FAILED: pod left running"; $R "rm -f /root/am/openrouter_key"; exit 1; }
fi
grep -q "FRANCE OWN SEARCH DONE" $LOG && log "FRANCE OWN SEARCH DONE" || log "FRANCE OWN SEARCH STOPPED WITHOUT DONE"
finish 0
