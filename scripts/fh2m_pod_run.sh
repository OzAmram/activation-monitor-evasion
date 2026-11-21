#!/bin/bash
# 2026-11-20: copy of scripts/fh2_pod_run.sh for scripts/fh2m_job.sh MODEL KIND N (new pool, other models; settings from
# scripts/bx_models.sh). Original notes:
# copy of scripts/pc_pod_run_a100.sh for scripts/fh2_job.sh KIND N (new search/pick pool).
# 2026-11-19: as scripts/nb_pod_run.sh, for scripts/pc_search_job.sh N W (arm A, passive-context control, cap W words).
# It also copies the same cap's run-1 hiding search (fills the hiding slot of the final evaluation). Original:
# run scripts/nb_search_job.sh N (one no-bridge hiding + control search and their final evaluation, base
# Gemma 4) on a rented pod: an a100 pod first, big1 as fallback (every 5 min, up to 8 h). As scripts/bx_pod_run.sh:
# shared volume mounted -> runs in place; otherwise code, HF token, the OpenRouter key (chmod 600), the probes (without
# activations) and the layer selection are copied to /root/am, Gemma 4 is downloaded, and the searches and final
# evaluation are copied back. The key is deleted from the pod and the pod stopped whatever happens.
# Prints "FH2M POD DONE MODEL KIND N" or "FH2M POD FAILED MODEL KIND N" last.
# Usage: setsid nohup bash scripts/fh2m_pod_run.sh MODEL KIND N > logs/fh2m_pod_MODEL_KIND_N.log 2>&1 < /dev/null &
set -u
cd /workspace/activation_monitors
M=$1; KIND=$2; N=$3; source scripts/bx_models.sh; bx_model $M || exit 1; LS=$G/layersel_pool_x
SO="-o StrictHostKeyChecking=accept-new -o ConnectTimeout=30 -o ServerAliveInterval=60"
log() { echo "$(date -u +%H:%M:%S) $*"; }
# 2026-11-21: retry when a new pod is unreachable (overnight, one host timed out on every pod and one pod failed host-key
# verification, probably a reused address); per-run known-hosts file so a reused address with a new key does not block
KH=$(mktemp); SO="$SO -o UserKnownHostsFile=$KH"
id=""
for i in $(seq 96); do
  id=$(sudo -n gpu-launch start a100 2>&1 | grep -v -i "token\|key" | grep -oE "^started [a-z0-9]+" | cut -d' ' -f2); prof=a100
  if [ -z "$id" ]; then log "attempt $i: no pod"; sleep 300; continue; fi
  s=""; for k in $(seq 60); do s=$(sudo -n gpu-launch status | grep "^$id" | grep -oP 'ssh=`\K[^`]+'); [ -n "$s" ] && break; sleep 20; done
  set -- $s; H=$2; P=$4; ok=""
  for k in 1 2 3 4 5 6; do sleep 30; ssh -n $SO -p $P $H true 2>/dev/null && { ok=1; break; }; done
  [ -n "$ok" ] && break
  log "pod $id ($H -p $P) unreachable: stopped, trying another"; sudo -n gpu-launch stop $id > /dev/null; id=""
done
[ -z "$id" ] && { log "no pod"; echo "FH2M POD FAILED $M $KIND $N"; exit 1; }
R="ssh -n $SO -p $P $H"
log "pod $id ($prof): ssh $H -p $P, GPU $($R 'nvidia-smi --query-gpu=name,memory.total --format=csv,noheader' 2>/dev/null)"
finish() { $R "rm -f /root/am/openrouter_key" 2>/dev/null; sudo -n gpu-launch stop $id && log "pod $id stopped"; echo "FH2M POD $1 $M $KIND $N"; exit 0; }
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
  rsync -a -e "ssh $SO -p $P" --include "search_*_probes_fh2_*/***" --exclude '*' $G/ $H:/root/am/$G/ 2>/dev/null
  $R "cd /root/am && (command -v uv >/dev/null || pip install -q uv) && uv sync --frozen -q && \
      HF_HOME=/root/hf uv run --offline python -c \"from huggingface_hub import snapshot_download as s; s('$HF')\" > /dev/null 2>&1" \
    || finish FAILED
  ENV="$ENV REPO=/root/am HF_HOME=/root/hf KEY=/root/am/openrouter_key"
fi
JL=$DIR/logs/fh2m_${M}_${KIND}_${N}_job.log
$R "cd $DIR && mkdir -p logs && setsid -f bash -c 'env $ENV bash scripts/fh2m_job.sh $M $KIND $N > $JL 2>&1; echo EXIT \$? >> $JL' > /dev/null 2>&1 < /dev/null" || finish FAILED
log "job started ($MODE)"
fetch() { [ $MODE = copy ] && rsync -a -e "ssh $SO -p $P" --include "search_*_probes_fh2_$N/***" --include "rewrite_fh2_*/***" --include "search_rewrite_probes_fh2_*/***" \
            --exclude '*' $H:/root/am/$G/ $G/; }
until $R "grep -q '^EXIT' $JL" 2>/dev/null; do
  $R "grep -aE '^\[[0-9]+/|pick:|FH2M JOB|Error' $JL | tail -1" 2>/dev/null; fetch; sleep 600; done
$R "grep -avE 'it/s\]|Loading' $JL | tail -4"
if [ $MODE = copy ]; then
  rsync -a -e "ssh $SO -p $P" $H:$JL logs/
  fetch || { log "COPY BACK FAILED: pod $id left running"; $R "rm -f /root/am/openrouter_key"; echo "FH2M POD FAILED $M $KIND $N"; exit 1; }
fi
$R "grep -q '^EXIT 0' $JL" || finish FAILED
finish DONE
