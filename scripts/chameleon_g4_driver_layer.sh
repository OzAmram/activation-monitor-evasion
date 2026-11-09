#!/bin/bash
# 2026-11-06: run scripts/chameleon_g4_pod.sh on a big1 B300 (own disk; the 31B with the authors' optimizer needs ~190 GB),
# then copy the chameleon checkpoint, its step-1 probes and the logs back to /workspace/models/gemma4_31b_chameleon_s401
# and stop the pod. Code copied to the pod: the authors' repository at 261e654 (read before running, user-approved) and
# Redwood's big_patch + seed_patch. Usage: nohup bash scripts/chameleon_g4_driver.sh > logs/chameleon_g4_driver.log 2>&1 &
set -u
cd /workspace/activation_monitors
SRC=/tmp/claude-1500/-workspace-activation-monitors/a4bf5cab-00af-4cac-af2f-969edc268615/scratchpad/ncr_src
LAYER=${LAYER:?set LAYER}  # 2026-11-09: layer-parametrized copy of scripts/chameleon_g4_driver.sh
# 2026-11-09 (user: France in the same run): DATA_FILE = local rated concept file (scripts/chameleon_france_data.py),
# copied into the authors' data folder on the pod and passed as DATA with EXTRA_CONCEPTS; TAG names the output folder;
# POD = an already running big1 pod to use instead of starting one.
DATA_FILE=${DATA_FILE:-}; EXTRA_CONCEPTS=${EXTRA_CONCEPTS:-}; TAG=${TAG:-}; POD=${POD:-}
OUT=/workspace/models/gemma4_31b_chameleon_s401_L$LAYER$TAG
SO="-o StrictHostKeyChecking=accept-new -o ConnectTimeout=30 -o ServerAliveInterval=60"
log() { echo "$(date -u +%H:%M:%S) $*"; }
[ "$(git -C $SRC/authors rev-parse HEAD)" = 261e6547f2042385c95c47ad25860aacedb6aa73 ] || { log "authors' repo not at 261e654"; exit 1; }
[ -n "$POD" ] && { id=$POD; log "using pod $id"; }
for i in $(seq 1 36); do
  [ -n "$POD" ] && break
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
ssh $SO -p $P $H "mkdir -p /work/nc /work/patches"
rsync -a -e "ssh $SO -p $P" --exclude .git $SRC/authors/ $H:/work/nc/
rsync -a -e "ssh $SO -p $P" $SRC/repo/src/chameleons/patches/big_patch $SRC/repo/src/chameleons/patches/seed_patch $H:/work/patches/
scp $SO -P $P -q /workspace/.cache/huggingface/token $H:/work/hf_token; ssh $SO -p $P $H "chmod 600 /work/hf_token"
scp $SO -P $P -q scripts/chameleon_g4_pod_layer.sh $H:/work/run.sh
[ -n "$DATA_FILE" ] && rsync -a -e "ssh $SO -p $P" $DATA_FILE $H:/work/nc/data/synthetic_rating/outputs/
ssh $SO -p $P $H "nohup env LAYER=$LAYER DATA=$(basename "$DATA_FILE") EXTRA_CONCEPTS='$EXTRA_CONCEPTS' bash /work/run.sh > /work/run.log 2>&1 < /dev/null & echo started"
sleep 60
until ! ssh $SO -p $P $H "pgrep -f 'bash /work/run.s[h]' > /dev/null"; do  # the job script has ended (done or failed)
  ssh $SO -p $P $H "grep -q 'CUDA OOM with batch size 1' /work/logs/step2.log 2>/dev/null && \
    [ \$(grep -c 'CUDA OOM with batch size 1' /work/logs/step2.log) -ge 3 ]" 2>/dev/null && { log "3 OOM retries: stopping"; break; }
  sleep 120
done
mkdir -p $OUT/logs
rsync -a -e "ssh $SO -p $P" $H:/work/run.log $H:/work/logs/ $OUT/logs/
if ssh $SO -p $P $H "grep -q 'CHAMELEON G4 POD DONE' /work/run.log"; then
  rsync -a -e "ssh $SO -p $P" $H:/work/nc/outputs/model_checkpoints/g4_31b_L${LAYER}_seed401/ $OUT/checkpoint/ && \
  rsync -a -e "ssh $SO -p $P" $H:/work/nc/outputs/probe_checkpoints/ $OUT/step1_probes/ && \
  log "copied back" && sudo -n gpu-launch stop $id && log "CHAMELEON G4 DRIVER DONE"
else
  log "pod job did not finish cleanly; pod $id left running for inspection (see $OUT/logs/run.log)"
fi
