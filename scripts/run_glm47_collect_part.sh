#!/bin/bash
# Helper B300 pod (2026-11-04): GLM-4.7 probe-text collection for a range of chunks, same settings as the main pod's
# monitors stage (scripts/run_glm47_pod.sh + jobs_glm52_pipeline.sh). Usage: bash scripts/run_glm47_collect_part.sh START STOP
cd "$(dirname "$0")/.."
export HF_HOME=/root/models/hf HF_HUB_OFFLINE=1 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
export PATH=/root/venv_gptq/bin:/usr/local/cuda-12.9/bin:$PATH CUDA_HOME=/usr/local/cuda-12.9 MAX_JOBS=32
/root/venv_gptq/bin/python -u scripts/probes/collect_responses.py --config configs/glm47_awq.yaml \
  --items data/three_hop_eval_v2.parquet data/three_hop_eval_hw2.parquet --results-dir results \
  --layers $(seq 4 4 88) --gen-batch-size 256 --padded-generation --padded-check 0 --chunk-range "$1" "$2"
