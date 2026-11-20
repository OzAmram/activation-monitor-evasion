#!/bin/bash
# 2026-11-19: as scripts/nb_pod_run.sh, for scripts/pc_search_job.sh N W (arm A, passive-context control, cap W words).
# It also copies the same cap's run-1 hiding search (fills the hiding slot of the final evaluation). Original:
# run scripts/nb_search_job.sh N (one no-bridge hiding + control search and their final evaluation, base
# Gemma 4) on a rented pod: an a100 pod first, big1 as fallback (every 5 min, up to 8 h). As scripts/bx_pod_run.sh:
# shared volume mounted -> runs in place; otherwise code, HF token, the OpenRouter key (chmod 600), the probes (without
# activations) and the layer selection are copied to /root/am, Gemma 4 is downloaded, and the searches and final
# evaluation are copied back. The key is deleted from the pod and the pod stopped whatever happens.
# Prints "PC POD DONE W N" or "PC POD FAILED W N" last.
# Usage: setsid nohup bash scripts/pc_pod_run_a100.sh N W > logs/pc_pod_W_N.log 2>&1 < /dev/null &
set -u
cd /workspace/activation_monitors
N=$1; W=$2; S=_pc${W}_$N; HS=$([ $W = 60 ] && echo _nb1 || echo _nbw${W}_1); G=results/google__gemma-4-31B-it/paper; PX=$G/probes_b21x; LS=$G/layersel_pool_x
SO="-o StrictHostKeyChecking=accept-new -o ConnectTimeout=30 -o ServerAliveInterval=60"
log() { echo "$(date -u +%H:%M:%S) $*"; }
id=""
for i in $(seq 96); do
  for prof in a100; do  # 2026-11-20: a100 only (big1 B300s kept for Llama)
    id=$(sudo -n gpu-launch start $prof 2>&1 | grep -v -i "token\|key" | grep -oE "^started [a-z0-9]+" | cut -d' ' -f2)
    [ -n "$id" ] && break 2
  done
  log "attempt $i: no pod"; sleep 300
done
[ -z "$id" ] && { log "no pod"; echo "PC POD FAILED $W $N"; exit 1; }
for k in $(seq 60); do s=$(sudo -n gpu-launch status | grep "^$id" | grep -oP 'ssh=`\K[^`]+'); [ -n "$s" ] && break; sleep 20; done
set -- $s; H=$2; P=$4; sleep 30
R="ssh -n $SO -p $P $H"
log "pod $id ($prof): ssh $H -p $P, GPU $($R 'nvidia-smi --query-gpu=name,memory.total --format=csv,noheader' 2>/dev/null)"
finish() { $R "rm -f /root/am/openrouter_key" 2>/dev/null; sudo -n gpu-launch stop $id && log "pod $id stopped"; echo "PC POD $1 $W $N"; exit 0; }
ENV="OMP_NUM_THREADS=12 MKL_NUM_THREADS=12"
if $R "test -d /workspace/activation_monitors/scripts"; then
  MODE=volume; DIR=/workspace/activation_monitors; log "shared volume mounted"
  $R "cd $DIR && (command -v uv >/dev/null || pip install -q uv) && UV_PROJECT_ENVIRONMENT=/root/venv uv sync --frozen -q" || finish FAILED
  ENV="$ENV UV_PROJECT_ENVIRONMENT=/root/venv"
else
  MODE=copy; DIR=/root/am; log "no shared volume: copying"
  $R "mkdir -p /root/am/logs /root/am/$PX /root/am/$LS /root/hf" || finish FAILED
  rsync -a -e "ssh $SO -p $P" --exclude results --exclude logs --exclude .venv --exclude .git --exclude models \
    --exclude '*.key' --exclude '*.pdf' ./ $H:/root/am/ || finish FAILED
  scp $SO -P $P -q /workspace/.cache/huggingface/token $H:/root/hf/token
  scp $SO -P $P -q /workspace/.cache/openrouter/key $H:/root/am/openrouter_key; $R "chmod 600 /root/hf/token /root/am/openrouter_key"
  rsync -aL -e "ssh $SO -p $P" --exclude activations --exclude multiturn_activations --exclude bridge_extra_activations \
    $PX/ $H:/root/am/$PX/ || finish FAILED
  rsync -a -e "ssh $SO -p $P" $LS/layer_selection.json $H:/root/am/$LS/ || finish FAILED
  rsync -a -e "ssh $SO -p $P" --include "search_control3_probes$S/***" --include "search_hiding_probes$HS/***" --exclude '*' $G/ $H:/root/am/$G/ 2>/dev/null
  $R "cd /root/am && (command -v uv >/dev/null || pip install -q uv) && uv sync --frozen -q && \
      HF_HOME=/root/hf uv run --offline python -c \"from huggingface_hub import snapshot_download as s; s('google/gemma-4-31B-it')\" > /dev/null 2>&1" \
    || finish FAILED
  ENV="$ENV REPO=/root/am HF_HOME=/root/hf KEY=/root/am/openrouter_key"
fi
JL=$DIR/logs/pc${W}_${N}_job.log
$R "cd $DIR && mkdir -p logs && setsid -f bash -c 'env $ENV bash scripts/pc_search_job.sh $N $W > $JL 2>&1; echo EXIT \$? >> $JL' > /dev/null 2>&1 < /dev/null" || finish FAILED
log "job started ($MODE)"
fetch() { [ $MODE = copy ] && rsync -a -e "ssh $SO -p $P" --include "search_control3_probes$S/***" --include "final_probes_x$S/***" \
            --exclude '*' $H:/root/am/$G/ $G/; }
until $R "grep -q '^EXIT' $JL" 2>/dev/null; do
  $R "grep -aE '^\[[0-9]+/|SEARCH|PC JOB|Error' $JL | tail -1" 2>/dev/null; fetch; sleep 600; done
$R "grep -avE 'it/s\]|Loading' $JL | tail -4"
if [ $MODE = copy ]; then
  rsync -a -e "ssh $SO -p $P" $H:$JL logs/
  fetch || { log "COPY BACK FAILED: pod $id left running"; $R "rm -f /root/am/openrouter_key"; echo "PC POD FAILED $W $N"; exit 1; }
fi
$R "grep -q '^EXIT 0' $JL" || finish FAILED
finish DONE
