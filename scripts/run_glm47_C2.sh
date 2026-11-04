#!/bin/bash
# Pod C follow-on (2026-11-04): after the seed-1 replication, wait for pod B's 3 finished reasoning checkpoints
# (thinking_core/partial_*.pkl, copied here by scripts/relay_glm47_core_B_to_C.sh), then run the 2 extra instructions;
# the run reloads the 3 copied ones and analyses all 5 (same arguments and padded generation as pod B).
cd "$(dirname "$0")/.."
until grep -q "GLM47 C ALL DONE" logs/glm47_driver_C.log 2>/dev/null; do sleep 60; done
T=results/QuantTrio__GLM-4.7-AWQ/hw2/thinking_core
until [ -f $T/COPIED_FROM_B ]; do sleep 60; done
export HF_HOME=/root/models/hf HF_HUB_OFFLINE=1 PY="/root/venv_gptq/bin/python -u"
export PATH=/root/venv_gptq/bin:/usr/local/cuda-12.9/bin:$PATH CUDA_HOME=/usr/local/cuda-12.9 MAX_JOBS=32 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
export LAYERS="$(seq 4 4 88 | tr '\n' ' ')" THINK_ARGS="--gen-batch-size 150 --max-think 1024 --padded-generation"
CONFIG=configs/glm47_awq.yaml REASONING_CONDS="baseline reward_hidden suppress_written_first evade_elicit_gentle irrelevant_elicit" \
  bash scripts/jobs_glm52_pipeline.sh reasoning
echo "GLM47 C2 ALL DONE $(date)"
