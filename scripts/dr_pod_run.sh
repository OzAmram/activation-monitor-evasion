#!/bin/bash
# 2026-11-20: as scripts/bx_pod_run.sh, for scripts/dr_model_job.sh (decoy-robust probes; used for Llama 3.3 70B, which
# does not fit the local GPU). Original: run one phase of scripts/bx_model_job.sh on a rented big1 pod and stop the pod afterwards, whatever happens.
# Retries for a pod (every 5 min, up to 6 h); a pod with less GPU memory than the model needs (MINMEM in bx_models.sh,
# e.g. Llama 70B on a 141 GB H200) is stopped and another tried. Shared volume mounted: runs in place. Otherwise
# (copy mode) copies code, HF token, the phase's inputs and the model (HF download, or the chameleon checkpoint) to
# /root/am, runs there and copies the phase's outputs back. Job log: logs/dr_<tag>_job.log (copied back).
# Prints "DR POD DONE <tag>" or "DR POD FAILED <tag>" last.
# Usage: setsid nohup bash scripts/dr_pod_run.sh TAG MODEL PHASE > logs/dr_<tag>.log 2>&1 < /dev/null &
set -u
cd /workspace/activation_monitors
TAG=$1; M=$2; PH=$3; shift 3; ARGS="$*"
source scripts/bx_models.sh; bx_model $M || exit 1
SO="-o StrictHostKeyChecking=accept-new -o ConnectTimeout=30 -o ServerAliveInterval=60"
log() { echo "$(date -u +%H:%M:%S) $*"; }
id=""
for i in $(seq 72); do
  id=$(sudo -n gpu-launch start big1 2>&1 | grep -v -i "token\|key" | grep -oE "^started [a-z0-9]+" | cut -d' ' -f2)
  if [ -n "$id" ]; then
    for k in $(seq 60); do s=$(sudo -n gpu-launch status | grep "^$id" | grep -oP 'ssh=`\K[^`]+'); [ -n "$s" ] && break; sleep 20; done
    set -- $s; H=$2; P=$4; sleep 30
    mem=$(ssh $SO -p $P $H "nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits | head -1" 2>/dev/null)
    log "pod $id: ssh $H -p $P, GPU memory ${mem:-?} MiB"
    [ -n "$mem" ] && [ "$mem" -ge $MINMEM ] && break
    sudo -n gpu-launch stop $id > /dev/null && log "pod $id too small or unreachable: stopped"; id=""
  else log "attempt $i: no pod"; fi
  sleep 300
done
[ -z "$id" ] && { log "no pod"; echo "DR POD FAILED $TAG"; exit 1; }
R="ssh -n $SO -p $P $H"
finish() { sudo -n gpu-launch stop $id && log "pod $id stopped"; echo "DR POD $1 $TAG"; exit 0; }
ENV="OMP_NUM_THREADS=12 MKL_NUM_THREADS=12"
if $R "test -d /workspace/activation_monitors/scripts"; then
  MODE=volume; DIR=/workspace/activation_monitors; log "shared volume mounted"
  $R "cd $DIR && (command -v uv >/dev/null || pip install -q uv) && UV_PROJECT_ENVIRONMENT=/root/venv uv sync --frozen -q" || finish FAILED
  ENV="$ENV UV_PROJECT_ENVIRONMENT=/root/venv"
else
  MODE=copy; DIR=/root/am; log "no shared volume: copying"
  $R "mkdir -p /root/am/logs /root/am/$G /root/hf" || finish FAILED
  rsync -a -e "ssh $SO -p $P" --exclude results --exclude logs --exclude .venv --exclude .git --exclude models \
    --exclude '*.key' --exclude '*.pdf' ./ $H:/root/am/ || finish FAILED
  scp $SO -P $P -q /workspace/.cache/huggingface/token $H:/root/hf/token; $R "chmod 600 /root/hf/token"
  case $PH in
    st) $R "mkdir -p /root/am/$G/probes_s/activations";;
    mt) $R "mkdir -p /root/am/$G/probes_s" && rsync -aL -e "ssh $SO -p $P" $G/probes_s/entities.parquet $G/probes_s/collect_meta.json $H:/root/am/$G/probes_s/ || finish FAILED
        $R "mkdir -p /root/am/$G/probes_s/activations";;
    pairs) $R "mkdir -p /root/am/$G/probes_b21" && rsync -aL -e "ssh $SO -p $P" $G/probes_b21/entities.parquet $G/probes_b21/collect_meta.json $H:/root/am/$G/probes_b21/ || finish FAILED;;
    eval) $R "mkdir -p /root/am/$G/probes_b21d /root/am/$SR" && rsync -aL -e "ssh $SO -p $P" --exclude activations --exclude multiturn_activations \
            --exclude bridge_extra_activations --exclude pair_activations $G/probes_b21d/ $H:/root/am/$G/probes_b21d/ || finish FAILED
          rsync -a -e "ssh $SO -p $P" --include 'search_*_probes*/***' --exclude '*' $SR/ $H:/root/am/$SR/ || finish FAILED;;
  esac
  $R "cd /root/am && (command -v uv >/dev/null || pip install -q uv) && uv sync --frozen -q" || finish FAILED
  if [ -n "$HF" ]; then
    $R "cd /root/am && HF_HOME=/root/hf uv run --offline python -c \"from huggingface_hub import snapshot_download as s; s('$HF')\" > /dev/null 2>&1" || finish FAILED
  else
    $R "mkdir -p /root/am/models/$CK" && rsync -a -e "ssh $SO -p $P" --exclude '*.png' --exclude '*.pdf' --exclude 'validation*' \
      --exclude '*logs.json' --exclude loss_data.json /workspace/models/$CK/checkpoint/ $H:/root/am/models/$CK/ || finish FAILED
  fi
  ENV="$ENV REPO=/root/am HF_HOME=/root/hf"
fi
JL=$DIR/logs/dr_${TAG}_job.log
$R "cd $DIR && mkdir -p logs && setsid -f bash -c 'env $ENV bash scripts/dr_model_job.sh $M $PH > $JL 2>&1; echo EXIT \$? >> $JL' > /dev/null 2>&1 < /dev/null" || finish FAILED
log "job started ($MODE): $M $PH $ARGS"
until $R "grep -q '^EXIT' $JL" 2>/dev/null; do
  $R "grep -aE '^(chunk|bridge|STAGE|DR JOB)|Error' $JL | tail -1" 2>/dev/null; sleep 300; done
$R "grep -avE 'it/s\]|Loading' $JL | tail -4"
[ $MODE = copy ] && rsync -a -e "ssh $SO -p $P" $H:$JL logs/
$R "grep -q '^EXIT 0' $JL" || finish FAILED
if [ $MODE = copy ]; then
  case $PH in
    st) D=($G/probes_s/);;
    mt) mkdir -p $G/probes_s_mt; D=($G/probes_s_mt/multiturn_activations/); [ "${ARGS%% *}" = 0 ] && D+=($G/probes_s_mt/multiturn_meta.json);;
    pairs) D=($G/probes_pairs/);;
    eval) D=($G/layersel_pool_d/ $G/eval_copy_d/);;
  esac
  for d in "${D[@]}"; do mkdir -p $(dirname $d); [ "${d: -1}" = / ] && mkdir -p $d
    rsync -a -e "ssh $SO -p $P" $H:/root/am/$d $d || { log "COPY BACK FAILED ($d): pod $id left running"; echo "DR POD FAILED $TAG"; exit 1; }; done
  if [ $PH = eval ]; then
    rsync -a -e "ssh $SO -p $P" --include 'final_probes_d*/***' --include 'final_probes_placebo_d*/***' --exclude '*' $H:/root/am/$SR/ $SR/ \
      || { log "COPY BACK FAILED (finals): pod $id left running"; echo "DR POD FAILED $TAG"; exit 1; }
  fi
  log "outputs copied back"
fi
finish DONE
