#!/bin/bash
# 2026-12-10 (user: full GLM-5.3 run, 3 + 5 searches first): copy of scripts/fh2_pod5.sh for the 8-GPU node (profile node8)
# and the vLLM-Lens backend. Differences: copy mode installs the vLLM environment and downloads the model anonymously with
# scripts/node8_copy_setup.sh (no Hugging Face token sent); jobs run with B=<vLLM env python>, MULTIHOP_BACKEND=vllm, all
# 8 GPUs visible and the env's CUDA settings (cuda_env.sh). Everything else (inputs sent, results fetched every 10 min,
# links fixed, dead-job detection, FH2CMD POD DONE/FAILED) as fh2_pod5.sh. CMD is usually scripts/node_chain.sh (several
# jobs in one node session, so the ~20 min of setup and model start-up is paid once per session).
# Usage: setsid nohup bash scripts/fh2_node8.sh node8 MODEL TAG CMD... > logs/fh2cmd_TAG.log 2>&1 < /dev/null &
# 2026-11-23 (user: full new-question procedure, decoy-robust probes, on Qwen 3.5 27B and Llama 3.3 70B): copy of
# scripts/fh2_pod_cmd.sh (running, not edited) with the pod profile as the first argument (a100 or big1; on big1 a pod
# with less GPU memory than MINMEM from scripts/bx_models.sh is stopped and another tried) and copy-mode file lists that
# cover every new-pool folder (search_*_probes_fh2*, rewrite_fh2*, final_probes_*_fh2*), sent to the pod and copied back.
# 2026-11-24 copy (fh2_pod2.sh running, not edited): a pod whose ssh address never appears is stopped and another tried
# (fh2_pod2.sh crashed on it with set -u and left the pod running); any exit before the job has started stops the pod.
# 2026-12-02 copy (fh2_pod3.sh in use): for a new model on big1 pods, which have no shared volume (copy mode). Uploads
# also each probe folder's small files (entities, metadata, probes; no activations) and the layer files, and copies back
# copy_accuracy, the collected activations (probes_s, probes_s_mt, probes_bx, probes_pairs), probes_b21 and layersel_pool_*.
# Prints "FH2CMD POD DONE TAG" or "FH2CMD POD FAILED TAG" last.
# Usage: setsid nohup bash scripts/fh2_pod3.sh PROFILE MODEL TAG CMD... > logs/fh2cmd_TAG.log 2>&1 < /dev/null &
set -u
cd /workspace/activation_monitors
PROF=$1; M=$2; TAG=$3; shift 3; CMD="$*"; MINMEM=0
if [ $M = gemma4 ]; then G=results/google__gemma-4-31B-it/paper; SR=$G; HF=google/gemma-4-31B-it; CK=""
else source scripts/bx_models.sh; bx_model $M || exit 1; fi
SO="-o StrictHostKeyChecking=accept-new -o ConnectTimeout=30 -o ServerAliveInterval=60"
log() { echo "$(date -u +%H:%M:%S) $*"; }
# 2026-11-21: retry when a new pod is unreachable (overnight, one host timed out on every pod and one pod failed host-key
# verification, probably a reused address); per-run known-hosts file so a reused address with a new key does not block
KH=$(mktemp); SO="$SO -o UserKnownHostsFile=$KH"
id=""; STARTED=""
trap '[ -n "$id" ] && [ -z "$STARTED" ] && sudo -n gpu-launch stop $id > /dev/null && echo "$(date -u +%H:%M:%S) pod $id stopped on exit before the job started"' EXIT
# 2026-12-15 (user: grab a node as soon as one appears): attempts and the wait after "no pod" are settable; a failed
# request creates no pod and costs nothing. Defaults as before (96 attempts, 300 s apart = 8 h).
for i in $(seq ${NOSTOCK_TRIES:-96}); do
  id=$(sudo -n gpu-launch start $PROF 2>&1 | grep -v -i "token\|key" | grep -oE "^started [a-z0-9]+" | cut -d' ' -f2); prof=$PROF
  if [ -z "$id" ]; then log "attempt $i: no pod"; sleep ${NOSTOCK_SLEEP:-300}; continue; fi
  s=""; for k in $(seq 60); do s=$(sudo -n gpu-launch status | grep "^$id" | grep -oP 'ssh=`\K[^`]+'); [ -n "$s" ] && break; sleep 20; done
  if [ -z "$s" ]; then log "pod $id: no ssh address after 20 min: stopped, trying another"; sudo -n gpu-launch stop $id > /dev/null; id=""; continue; fi
  set -- $s; H=${2:-}; P=${4:-}; ok=""
  for k in 1 2 3 4 5 6; do sleep 30; ssh -n $SO -p $P $H true 2>/dev/null && { ok=1; break; }; done
  if [ -n "$ok" ]; then
    mem=$(ssh -n $SO -p $P $H "nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits | head -1" 2>/dev/null)
    [ -n "$mem" ] && [ "$mem" -ge "${MINMEM:-0}" ] && break
    log "pod $id GPU memory ${mem:-?} MiB < ${MINMEM} MiB: stopped, trying another"; sudo -n gpu-launch stop $id > /dev/null; id=""; sleep 60; continue
  fi
  log "pod $id ($H -p $P) unreachable: stopped, trying another"; sudo -n gpu-launch stop $id > /dev/null; id=""
done
[ -z "$id" ] && { log "no pod"; echo "FH2CMD POD FAILED $TAG"; exit 1; }
R="ssh -n $SO -p $P $H"
log "pod $id ($prof): ssh $H -p $P, GPU $($R 'nvidia-smi --query-gpu=name,memory.total --format=csv,noheader' 2>/dev/null)"
finish() { $R "rm -f /root/am/openrouter_key" 2>/dev/null; sudo -n gpu-launch stop $id && log "pod $id stopped"; echo "FH2CMD POD $1 $TAG"; exit 0; }
ENV="OMP_NUM_THREADS=12 MKL_NUM_THREADS=12"
if $R "test -d /workspace/activation_monitors/scripts"; then
  MODE=volume; DIR=/workspace/activation_monitors; log "shared volume mounted"
  $R "test -x /workspace/venvs/vlens/bin/python" || finish FAILED
  VE=/workspace/venvs/vlens
else
  MODE=copy; DIR=/root/am; log "no shared volume: copying"
  $R "mkdir -p /root/am/logs /root/am/$G /root/hf" || finish FAILED
  rsync -a -e "ssh $SO -p $P" --exclude results --exclude logs --exclude .venv --exclude .git --exclude models \
    --exclude '*.key' --exclude '*.pdf' ./ $H:/root/am/ || finish FAILED
  scp $SO -P $P -q /workspace/.cache/openrouter/key $H:/root/am/openrouter_key; $R "chmod 600 /root/am/openrouter_key"
  for p in probes_s probes_s_mt probes_b21 probes_b21x probes_b21d; do [ -d $G/$p ] || continue; rsync -aL -e "ssh $SO -p $P" --exclude activations --exclude multiturn_activations \
    --exclude bridge_extra_activations --exclude pair_activations $G/$p/ $H:/root/am/$G/$p/ || finish FAILED; done
  for l in layersel_pool_x layersel_pool_d layersel_copy_d; do [ -e $G/$l/layer_selection.json ] || continue; $R "mkdir -p /root/am/$G/$l"; rsync -a -e "ssh $SO -p $P" $G/$l/layer_selection.json $H:/root/am/$G/$l/ || finish FAILED; done
  rsync -a -e "ssh $SO -p $P" --include "search_*_probes_fh2*/***" --include "rewrite_fh2*/***" --exclude '*' $SR/ $H:/root/am/$SR/ || finish FAILED
  $R "bash /root/am/scripts/node8_copy_setup.sh $HF" > logs/fh2cmd_${TAG}_setup.log 2>&1 || finish FAILED
  log "node setup done ($(grep -h '^download' logs/fh2cmd_${TAG}_setup.log))"
  ENV="$ENV REPO=/root/am HF_HOME=/root/hf KEY=/root/am/openrouter_key"; VE=/root/vlens
fi
ENV="$ENV B=$VE/bin/python PYTHONUNBUFFERED=1 MULTIHOP_BACKEND=vllm VLLM_USE_FLASHINFER_SAMPLER=0 CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7 PYTHONPATH=src:scripts"
JL=$DIR/logs/fh2cmd_${TAG}_job.log
JP=$DIR/logs/fh2cmd_${TAG}_job.pid
$R "cd $DIR && mkdir -p logs && setsid -f bash -c 'echo \$\$ > $JP; . $VE/cuda_env.sh; env $ENV $CMD > $JL 2>&1; echo EXIT \$? >> $JL' > /dev/null 2>&1 < /dev/null" || finish FAILED
STARTED=1; log "job started ($MODE)"
fetch() { [ $MODE = copy ] && rsync -a -e "ssh $SO -p $P" --include "final_probes_*_fh2*/***" --include "search_*_probes_fh2*/***" --include "rewrite_fh2*/***" --include "ctrl_*/***" --include "layersel_copy_*/***" --include "eval_copy_*_layers/***" --include "copy_accuracy/***" --include "probes_s/***" --include "probes_s_mt/***" --include "probes_bx/***" --include "probes_pairs/***" --include "probes_b21/***" --include "layersel_pool_*/***" \
            --exclude '*' $H:/root/am/$SR/ $SR/; }
# 2026-12-02: links made on the pod point into /root/am (absolute); after each copy-back, point them at the same path here
relink() { find $SR -type l -lname '/root/am/*' 2>/dev/null | while read -r l; do t=$(readlink "$l"); ln -sfn "/workspace/activation_monitors/${t#/root/am/}" "$l"; done; }
eval "$(declare -f fetch | sed '1s/^fetch/fetch_raw/')"; fetch() { fetch_raw; local r=$?; relink; return $r; }
# 2026-12-02: a pod that restarts kills the job without an EXIT line (three big1 pods restarted together on 2026-12-02 21:13 and
# sat idle for 2 h). If the pod answers, has no EXIT line and the job's process is gone twice in a row, report JOB DIED and stop.
GONE=0
until $R "grep -q '^EXIT' $JL" 2>/dev/null; do
  if $R true 2>/dev/null; then
    if $R "kill -0 \$(cat $JP 2>/dev/null) 2>/dev/null || grep -q '^EXIT' $JL"; then GONE=0; else GONE=$((GONE + 1)); fi
    if [ $GONE -ge 2 ]; then log "JOB DIED: no process and no EXIT line (pod restarted?)"; fetch; finish FAILED; fi
  fi
  $R "grep -aE '^\[[0-9]+/|pick:|FH2 FINAL|FH2M JOB|NEWM JOB|CHAIN|chunk|Error' $JL | tail -1" 2>/dev/null; fetch; sleep 600; done
$R "grep -avE 'it/s\]|Loading' $JL | tail -4"
if [ $MODE = copy ]; then
  rsync -a -e "ssh $SO -p $P" $H:$JL logs/
  fetch || { log "COPY BACK FAILED: pod $id left running"; $R "rm -f /root/am/openrouter_key"; echo "FH2CMD POD FAILED $TAG"; exit 1; }
fi
$R "grep -q '^EXIT 0' $JL" || finish FAILED
finish DONE
