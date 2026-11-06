#!/bin/bash
# 2026-11-06 (user: train probes for Llama 3.3 70B too, on pods): no big1 pod with the shared /workspace volume was in
# stock, so two big1 pods (B300 or B200) work on their own container disks and this driver (run locally) relays files.
# Each pod runs MODEL=llama33 scripts/run_b21_split.sh (a: chunks 0-13 + monitors + layer selection + prefill run;
# b: chunks 14-27 + copy run), unchanged; the files its waits expect are copied in by this driver:
#   a -> b: probes_s/{entities.parquet,collect_meta.json} (b waits for them before collecting)
#   b -> a: b's chunks (a waits for all 28 single- and multi-turn chunks before training)
#   a -> b: probes_b21 monitors + layersel_pool/layer_selection.json (b waits for it before its benchmark)
# Everything is copied back to /workspace at the end, then both pods are stopped.
# Usage: nohup bash scripts/llama33_pods_driver.sh > logs/llama33_driver.log 2>&1 &
set -u
mkdir -p /workspace/scratch_main/l33
cd /workspace/activation_monitors
G=results/meta-llama__Llama-3.3-70B-Instruct/paper
R=/root/am            # repository copy on each pod
SO="-o StrictHostKeyChecking=accept-new -o ConnectTimeout=30 -o ServerAliveInterval=60"
log() { echo "$(date -u +%H:%M:%S) $*"; }

start_pod() {  # B300 or B200 (Llama in bf16 needs > 141 GB); prints the pod id
  for i in $(seq 1 30); do
    out=$(sudo -n gpu-launch start big1 2>&1 | grep -v -i "token\|key")
    id=$(echo "$out" | grep -oE "^started [a-z0-9]+" | cut -d' ' -f2)
    if [ -n "$id" ]; then
      if echo "$out" | grep -qE "B300|B200"; then log "pod: $out" >&2; echo $id; return 0; fi
      log "unsuitable, stopping: $out" >&2; sudo -n gpu-launch stop $id > /dev/null 2>&1
    else log "attempt $i: no pod" >&2; fi
    sleep 300
  done
  return 1
}
hostport() {  # "user@host port" of a pod
  for k in $(seq 60); do
    s=$(sudo -n gpu-launch status | grep "^$1" | grep -oP 'ssh=`\K[^`]+')
    [ -n "$s" ] && { set -- $s; echo "${2} ${4}"; return 0; }; sleep 20
  done
  return 1
}
run() { local hp=($1); shift; ssh $SO -p ${hp[1]} ${hp[0]} "$@"; }
push() { local hp=($1); rsync -a --relative -e "ssh $SO -p ${hp[1]}" "${@:2}" ${hp[0]}:$R/; }      # local paths -> pod
pull() { local hp=($1); rsync -a -e "ssh $SO -p ${hp[1]}" ${hp[0]}:$R/$2 $3; }                     # pod path -> local
exists() { run "$1" "test -e $R/$2"; }

setup() {  # code, data, environment, weights; on the pod's own disk
  local hp="$1"
  run "$hp" "mkdir -p $R /root/hf"
  rsync -a -e "ssh $SO -p $(echo $hp | cut -d' ' -f2)" --exclude results --exclude logs --exclude .venv --exclude .git \
    --exclude '*.key' --exclude '*.pdf' ./ $(echo $hp | cut -d' ' -f1):$R/
  scp $SO -P $(echo $hp | cut -d' ' -f2) -q /workspace/.cache/huggingface/token $(echo $hp | cut -d' ' -f1):/root/hf/token
  run "$hp" "chmod 600 /root/hf/token; cd $R && (command -v uv >/dev/null || pip install -q uv) && \
    uv sync --frozen -q && mkdir -p logs && HF_HOME=/root/hf HF_HUB_ENABLE_HF_TRANSFER=0 .venv/bin/python -c \
    \"from huggingface_hub import snapshot_download as s; s('meta-llama/Llama-3.3-70B-Instruct', allow_patterns=['*.json', '*.safetensors', 'tokenizer*'])\" \
    > logs/setup_download.log 2>&1 && nvidia-smi --query-gpu=name,memory.total --format=csv,noheader && df -h / | tail -1"
}
launch() {  # part a|b in the background on the pod; repo path and HF_HOME on the pod's disk (only the nohup'ed job
  # is backgrounded, so ssh returns at once)
  run "$1" "cd $R && sed -i -e 's|^export HF_HOME=/workspace/.cache/huggingface|export HF_HOME=/root/hf|' \
    -e 's|^cd /workspace/activation_monitors$|cd $R|' scripts/run_b21_split.sh && \
    { nohup env MODEL=llama33 bash scripts/run_b21_split.sh $2 > logs/llama33_$2.log 2>&1 < /dev/null & } && echo started $2"
}

if [ -n "${REUSE_A:-}" ]; then A=$REUSE_A; B=$REUSE_B  # pods already set up (2026-11-06 restart after the cd bug)
else
  A=$(start_pod) || { log "no pod A"; exit 1; }; B=$(start_pod) || { log "no pod B"; sudo -n gpu-launch stop $A; exit 1; }
fi
HA=$(hostport $A); HB=$(hostport $B); log "A=$A ($HA) B=$B ($HB)"
[ -z "${REUSE_A:-}" ] && { sleep 30; setup "$HA" & setup "$HB" & wait; log "setup done"; }
[ -z "${SKIP_LAUNCH:-}" ] && { launch "$HA" a; launch "$HB" b; }

# a -> b: entity table and collection metadata
until exists "$HA" $G/probes_s/collect_meta.json; do sleep 30; done; sleep 10
mkdir -p $G; pull "$HA" $G/probes_s/entities.parquet /workspace/scratch_main/l33/ent.parquet; pull "$HA" $G/probes_s/collect_meta.json /workspace/scratch_main/l33/meta.json
run "$HB" "mkdir -p $R/$G/probes_s"; hb=($HB); ha=($HA)
rsync -a -e "ssh $SO -p ${hb[1]}" /workspace/scratch_main/l33/ent.parquet ${hb[0]}:$R/$G/probes_s/entities.parquet
rsync -a -e "ssh $SO -p ${hb[1]}" /workspace/scratch_main/l33/meta.json ${hb[0]}:$R/$G/probes_s/collect_meta.json
log "entities copied to b"

# b -> a (via /workspace, which also keeps a copy): b's chunks once its collection is done
until run "$HB" "grep -q 'STAGE multiturn 14 28 done' $R/logs/llama33_b.log"; do
  run "$HB" "grep -q Traceback $R/logs/llama33_b.log" && log "b failed: see pod log" ; sleep 120; done
mkdir -p $G/probes_s/activations $G/probes_s_mt/multiturn_activations
F="--include=*_01[4-9].* --include=*_02[0-9].* --exclude=*"
for d in probes_s/activations probes_s_mt/multiturn_activations; do
  rsync -a $F -e "ssh $SO -p ${hb[1]}" ${hb[0]}:$R/$G/$d/ $G/$d/
  run "$HA" "mkdir -p $R/$G/$d"; rsync -a $F -e "ssh $SO -p ${ha[1]}" $G/$d/ ${ha[0]}:$R/$G/$d/
done
log "b's chunks copied to a"

# a -> b: monitors and the layer choice
until exists "$HA" $G/layersel_pool/layer_selection.json; do sleep 60; done; sleep 10
mkdir -p /workspace/scratch_main/l33/b21
rsync -aL --exclude=activations --exclude=multiturn_activations -e "ssh $SO -p ${ha[1]}" ${ha[0]}:$R/$G/probes_b21/ /workspace/scratch_main/l33/b21/
pull "$HA" $G/layersel_pool/layer_selection.json /workspace/scratch_main/l33/ls.json
run "$HB" "mkdir -p $R/$G/probes_b21 $R/$G/layersel_pool"
rsync -a -e "ssh $SO -p ${hb[1]}" /workspace/scratch_main/l33/b21/ ${hb[0]}:$R/$G/probes_b21/
rsync -a -e "ssh $SO -p ${hb[1]}" /workspace/scratch_main/l33/ls.json ${hb[0]}:$R/$G/layersel_pool/layer_selection.json
log "monitors and layer choice copied to b"

# finish: copy everything back, then stop each pod
for P in "a $A" "b $B"; do (set -- $P; h=$([ $1 = a ] && echo "$HA" || echo "$HB")
  until run "$h" "grep -qE 'llama33 $1 DONE|Traceback' $R/logs/llama33_$1.log"; do sleep 120; done
  hh=($h); rsync -aL -e "ssh $SO -p ${hh[1]}" --exclude 'probes_b21/activations' --exclude 'probes_b21/multiturn_activations' --exclude 'probes_s_mt/activations' \
    ${hh[0]}:$R/$G/ $G/ && rsync -a -e "ssh $SO -p ${hh[1]}" ${hh[0]}:$R/logs/llama33_$1.log logs/pod_llama33_$1.log && \
    log "pod $1 copied back; stopping $2" && sudo -n gpu-launch stop $2) & done
wait
log "LLAMA33 DRIVER DONE"
