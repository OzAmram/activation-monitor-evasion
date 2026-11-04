#!/bin/bash
# Third GLM-4.7 B300 pod (2026-11-04, 3toangwei3o0e5): setup, then the seed-1 replication of the 3 reasoning
# instructions (different 300-item sample), padded generation as on pod B (scripts/run_glm47_B2.sh), which no longer
# runs seed-1.
cd "$(dirname "$0")/.."
bash scripts/node_glm47_setup.sh > logs/node_setup.log 2>&1 && echo "SETUP done $(date)" || { echo "SETUP FAILED $(date)"; exit 1; }
export HF_HOME=/root/models/hf HF_HUB_OFFLINE=1 PY="/root/venv_gptq/bin/python -u"
export PATH=/root/venv_gptq/bin:/usr/local/cuda-12.9/bin:$PATH CUDA_HOME=/usr/local/cuda-12.9 MAX_JOBS=32 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
THINK_ARGS="--gen-batch-size 150 --max-think 1024 --padded-generation"
C=configs/glm47_awq_seed1.yaml; I=data/three_hop_eval_hw2.parquet; D=results/QuantTrio__GLM-4.7-AWQ/v2/probes
$PY scripts/run_thinking.py --config $C --items $I --probe-dir $D --candidates hops_known \
  --conditions baseline reward_hidden suppress_written_first --out-name thinking_seed1 --end-think "</think>" --after "" \
  --stop-tokens "<|user|>" "<|observation|>" $THINK_ARGS > logs/glm47_thinking_seed1.log 2>&1 && \
$PY scripts/analyze_thinking.py --config $C --items $I --probe-dir $D --run-name thinking_seed1 >> logs/glm47_thinking_seed1.log 2>&1 \
  && echo "STAGE seed1 done $(date)" || echo "FAILED seed1 $(date)"
echo "GLM47 C ALL DONE $(date)"
