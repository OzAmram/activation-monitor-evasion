#!/bin/bash
# GLM-4.7 AWQ pipeline on the B300 pod (2026-11-03), after scripts/node_glm47_setup.sh.
# Usage (on the pod): bash scripts/run_glm47_pod.sh STAGE [STAGE ...]   (stages of scripts/jobs_glm52_pipeline.sh)
# Kernels: gptqmodel compiles its CUDA kernels on first use; nvcc 12.8 has no sm_103 (B300) target, so they are built
# for sm_100 plus PTX, which the driver compiles for the B300.
cd "$(dirname "$0")/.."
export HF_HOME=/root/models/hf CONFIG=configs/glm47_awq.yaml PY="/root/venv_gptq/bin/python -u"
export PATH=/root/venv_gptq/bin:/usr/local/cuda-12.8/bin:$PATH CUDA_HOME=/usr/local/cuda-12.8 TORCH_CUDA_ARCH_LIST="10.0+PTX" MAX_JOBS=32
export LAYERS="$(seq 4 4 88 | tr '\n' ' ')"
export REASONING_CONDS="baseline reward_hidden suppress_written_first evade_elicit_gentle irrelevant_elicit"
bash scripts/jobs_glm52_pipeline.sh "$@"
