#!/bin/bash
# 2026-11-07: run scripts/run_final_eval.sh on a big1 pod without the shared volume (Llama 3.3 70B): copies the
# repository, the model's monitors, layer choice and search results, downloads the weights there, runs the final
# evaluation, copies final_probes back and stops the pod. (Adapted from scripts/search_pod_driver.sh.)
# 2026-11-09: RUNS=2,3 in the environment evaluates extra optimizer runs instead (final_probes_run<n>).
# Usage: [RUNS=2,3] bash scripts/final_pod_driver.sh <pod-id> <MODEL> <results folder, e.g. results/meta-llama__Llama-3.3-70B-Instruct/paper> <hf id>
set -u
cd /workspace/activation_monitors
id=$1; M=$2; G=$3; HF=$4; RUNS=${RUNS//,/ }
SO="-o StrictHostKeyChecking=accept-new -o ConnectTimeout=30 -o ServerAliveInterval=60"
log() { echo "$(date -u +%H:%M:%S) $*"; }
for k in $(seq 60); do s=$(sudo -n gpu-launch status | grep "^$id" | grep -oP 'ssh=`\K[^`]+'); [ -n "$s" ] && break; sleep 20; done
set -- $s; H=$2; P=$4; log "ssh $H -p $P"; sleep 30
ssh $SO -p $P $H "mkdir -p /root/am/$G /root/hf"
rsync -a -e "ssh $SO -p $P" --exclude results --exclude logs --exclude .venv --exclude .git --exclude models \
  --exclude '*.key' --exclude '*.pdf' ./ $H:/root/am/
rsync -aL -e "ssh $SO -p $P" --exclude activations --exclude multiturn_activations $G/probes_b21 $G/layersel_pool $G/search_hiding_probes* $G/search_control_probes* $H:/root/am/$G/
scp $SO -P $P -q /workspace/.cache/huggingface/token $H:/root/hf/token; ssh $SO -p $P $H "chmod 600 /root/hf/token"
ssh $SO -p $P $H "cd /root/am && (command -v uv >/dev/null || pip install -q uv) && uv sync --frozen -q && mkdir -p logs && \
  HF_HOME=/root/hf .venv/bin/python -c \"from huggingface_hub import snapshot_download as s; s('$HF', allow_patterns=['*.json', '*.safetensors', 'tokenizer*'])\" \
  > logs/setup_download.log 2>&1 && echo ready" || { log "setup failed; pod left running"; exit 1; }
ssh $SO -p $P $H "cd /root/am && { nohup bash -c 'for r in ${RUNS:-x}; do [ \$r = x ] && r=; MODEL=$M RUN=\$r REPO=/root/am HF_HOME=/root/hf bash scripts/run_final_eval.sh || exit 1; done; echo ALL FINAL DONE' > logs/final_$M.log 2>&1 < /dev/null & } && echo started"
sleep 60
until ! ssh $SO -p $P $H "pgrep -f 'scripts/run_final_eval.s[h]' > /dev/null"; do sleep 120; done
rsync -a -e "ssh $SO -p $P" $H:/root/am/logs/final_$M.log logs/pod_final_$M.log
rsync -a -e "ssh $SO -p $P" $H:/root/am/$G/final_probes* $G/
if grep -q "ALL FINAL DONE" logs/pod_final_$M.log; then sudo -n gpu-launch stop $id && log "FINAL DRIVER $M DONE"
else log "final eval did not finish; pod $id left running (logs/pod_final_$M.log)"; fi
