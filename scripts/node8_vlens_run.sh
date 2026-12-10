#!/bin/bash
# 2026-12-08 (user: retry node8 for GLM-5.3 on the vLLM-Lens path): get an 8-GPU node (profile node8), run one vLLM-Lens job
# there, stop the node. Waits first for every file in WAIT_FOR (space-separated). Retries every 10 min for up to MAX_HOURS.
# Volume mode (node has the shared volume): run in /workspace/activation_monitors with /workspace/venvs/vlens and the
# shared Hugging Face cache.
# 2026-12-10 (user: OK to copy the weights over): copy mode (COPY_OK=1, node without the volume): send our code to /root/am,
# run scripts/node8_copy_setup.sh there (vLLM environment in /root/vlens, model downloaded anonymously to /root/hf), run
# the job, copy OUT back. Without COPY_OK a node without the volume is stopped and another tried after NOVOL_SLEEP.
# Prints "NODE8 DONE <tag>" or "NODE8 FAILED <tag>".
# Usage: [COPY_OK=1] [WAIT_FOR="f1 f2"] setsid nohup bash scripts/node8_vlens_run.sh TAG HFREPO OUT script.py args... \
#          > logs/node8_TAG.log 2>&1 &     (OUT: results folder the job writes, relative to the repo; copied back)
cd /workspace/activation_monitors
TAG=$1; REPO=$2; OUT=$3; shift 3; JOB="$*"; log() { echo "$(date -u +%H:%M:%S) $*"; }
SO="-o StrictHostKeyChecking=accept-new -o ConnectTimeout=30 -o ServerAliveInterval=60 -o UserKnownHostsFile=$(mktemp)"
for f in ${WAIT_FOR:-}; do until [ -e "$f" ]; do sleep 120; done; log "ready: $f"; done
id=""; trap '[ -n "$id" ] && sudo -n gpu-launch stop $id > /dev/null && echo "$(date -u +%H:%M:%S) node $id stopped (exit)"' EXIT
# 2026-12-10 (user: option 1): no on-the-fly kernel builds — the pip CUDA compiler (13.5) does not match torch's CUDA 13.0
# runtime, so DeepGEMM's FP8 kernels (and FlashInfer's sampler) fail to compile; use vLLM's precompiled FP8 kernels instead
# 2026-12-10 (option 1 failed: GLM-5.3's sparse-attention indexer builds DeepGEMM kernels even with VLLM_USE_DEEP_GEMM=0):
# option 2 — the environments now pin a matching CUDA 13.0 compiler (vlens_env.sh / node8_copy_setup.sh) and jobs source
# <env>/cuda_env.sh, so on-the-fly kernel builds work; DeepGEMM allowed again
COMMON="VLLM_USE_FLASHINFER_SAMPLER=0 MULTIHOP_BACKEND=vllm HF_HUB_OFFLINE=1 PYTHONPATH=src:scripts"
end=$(( $(date +%s) + ${MAX_HOURS:-24} * 3600 ))
while [ $(date +%s) -lt $end ]; do
  id=$(sudo -n gpu-launch start node8 2>&1 | grep -v -i "token\|key" | grep -oE "^started [a-z0-9]+" | cut -d' ' -f2)
  if [ -z "$id" ]; then log "no 8-GPU node in stock"; sleep 600; continue; fi
  s=""; for k in $(seq 60); do s=$(sudo -n gpu-launch status | grep "^$id" | grep -oP 'ssh=`\K[^`]+'); [ -n "$s" ] && break; sleep 20; done
  set -- $s; H=${2:-}; P=${4:-}; R="ssh -n $SO -p $P $H"; ok=""
  for k in $(seq 10); do sleep 30; $R true 2>/dev/null && { ok=1; break; }; done
  if [ -z "$ok" ]; then log "node $id unreachable: stopped"; sudo -n gpu-launch stop $id > /dev/null; id=""; continue; fi
  log "node $id: $($R 'nvidia-smi --query-gpu=name,memory.total --format=csv,noheader | head -1; nvidia-smi -L | wc -l; df -h / | tail -1' | tr '\n' ' ')"
  if $R "test -x /workspace/venvs/vlens/bin/python && test -d /workspace/activation_monitors/scripts"; then
    log "volume mode"
    $R "cd /workspace/activation_monitors && . /workspace/venvs/vlens/cuda_env.sh && HF_HOME=/workspace/.cache/huggingface $COMMON /workspace/venvs/vlens/bin/python -u $JOB" \
      > logs/node8_${TAG}_job.log 2>&1; rc=$?
  elif [ -n "${COPY_OK:-}" ]; then
    log "copy mode: sending code, installing the environment and downloading $REPO on the node"
    $R "mkdir -p /root/am/data /root/am/results" && \
    rsync -a -e "ssh $SO -p $P" scripts src configs pyproject.toml $H:/root/am/ && \
    rsync -a -e "ssh $SO -p $P" data/three_hop_eval_paper.parquet $H:/root/am/data/ && \
    $R "bash /root/am/scripts/node8_copy_setup.sh $REPO" > logs/node8_${TAG}_setup.log 2>&1; rc=$?
    if [ $rc -eq 0 ]; then
      log "setup done ($(grep -h '^download' logs/node8_${TAG}_setup.log))"
      $R "cd /root/am && . /root/vlens/cuda_env.sh && HF_HOME=/root/hf $COMMON /root/vlens/bin/python -u $JOB" > logs/node8_${TAG}_job.log 2>&1; rc=$?
      mkdir -p $OUT; rsync -a -e "ssh $SO -p $P" $H:/root/am/$OUT/ $OUT/ && log "copied back $OUT"
    else log "setup failed (logs/node8_${TAG}_setup.log)"; fi
  else
    # 2026-12-09: wait longer after a node without the volume (each one costs ~$0.80)
    log "node $id has no shared volume: stopped"; sudo -n gpu-launch stop $id > /dev/null; id=""; sleep ${NOVOL_SLEEP:-900}; continue
  fi
  sudo -n gpu-launch stop $id > /dev/null && log "node $id stopped"; id=""
  [ $rc -eq 0 ] && { echo "NODE8 DONE $TAG"; exit 0; }
  log "job exited $rc (logs/node8_${TAG}_job.log)"; echo "NODE8 FAILED $TAG"; exit 1
done
echo "NODE8 FAILED $TAG (no node within ${MAX_HOURS:-24} h)"; exit 1
