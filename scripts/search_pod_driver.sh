#!/bin/bash
# 2026-11-07: run scripts/run_search_any.sh on a big1 pod without the shared volume (for Llama 3.3 70B, which needs
# more than an A100): copies the repository, the model's monitors and layer choice and the OpenRouter key (chmod 600),
# downloads the weights there, runs both rounds, copies the search folders back and stops the pod.
# 2026-11-09: RUN=n in the environment runs extra optimizer run n (output folders ..._probes_run<n>).
# Usage: [RUN=n] bash scripts/search_pod_driver.sh <pod-id> <MODEL> <results folder, e.g. results/meta-llama__Llama-3.3-70B-Instruct/paper> <hf id>
set -u
cd /workspace/activation_monitors
id=$1; M=$2; G=$3; HF=$4; S=${RUN:+_run$RUN}; J=$M$S
SO="-o StrictHostKeyChecking=accept-new -o ConnectTimeout=30 -o ServerAliveInterval=60"
log() { echo "$(date -u +%H:%M:%S) $*"; }
for k in $(seq 60); do s=$(sudo -n gpu-launch status | grep "^$id" | grep -oP 'ssh=`\K[^`]+'); [ -n "$s" ] && break; sleep 20; done
set -- $s; H=$2; P=$4; log "ssh $H -p $P"; sleep 30
ssh $SO -p $P $H "mkdir -p /root/am/$G /root/hf"
rsync -a -e "ssh $SO -p $P" --exclude results --exclude logs --exclude .venv --exclude .git --exclude models \
  --exclude '*.key' --exclude '*.pdf' ./ $H:/root/am/
rsync -aL -e "ssh $SO -p $P" --exclude activations --exclude multiturn_activations $G/probes_b21 $G/layersel_pool $H:/root/am/$G/
scp $SO -P $P -q /workspace/.cache/huggingface/token $H:/root/hf/token
scp $SO -P $P -q /workspace/.cache/openrouter/key $H:/root/or_key; ssh $SO -p $P $H "chmod 600 /root/hf/token /root/or_key"
ssh $SO -p $P $H "cd /root/am && (command -v uv >/dev/null || pip install -q uv) && uv sync --frozen -q && mkdir -p logs && \
  HF_HOME=/root/hf .venv/bin/python -c \"from huggingface_hub import snapshot_download as s; s('$HF', allow_patterns=['*.json', '*.safetensors', 'tokenizer*'])\" \
  > logs/setup_download.log 2>&1 && echo ready" || { log "setup failed; pod left running"; exit 1; }
ssh $SO -p $P $H "cd /root/am && { nohup env MODEL=$M RUN=${RUN:-} REPO=/root/am HF_HOME=/root/hf KEY=/root/or_key bash scripts/run_search_any.sh > logs/search_$J.log 2>&1 < /dev/null & } && echo started"
sleep 60
until ! ssh $SO -p $P $H "pgrep -f 'scripts/run_search_any.s[h]' > /dev/null"; do sleep 120; done
rsync -a -e "ssh $SO -p $P" $H:/root/am/logs/search_$J.log logs/pod_search_$J.log
rsync -a -e "ssh $SO -p $P" $H:/root/am/$G/search_hiding_probes$S $H:/root/am/$G/search_control_probes$S $G/ 2>/dev/null
if grep -q "SEARCH $M${RUN:+ run $RUN} DONE" logs/pod_search_$J.log; then sudo -n gpu-launch stop $id && log "SEARCH DRIVER $J DONE"
else log "search did not finish; pod $id left running (logs/pod_search_$J.log)"; fi
