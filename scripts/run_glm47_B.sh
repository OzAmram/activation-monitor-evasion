#!/bin/bash
# Second GLM-4.7 B300 pod (2026-11-04), once the monitors (results/.../v2/probes without activations) and
# hw2/eligibility.parquet have been copied here from the first pod: reasoning runs (user: 3 instructions, then 2 more
# if time), then the seed-1 replication of the 3 (user priority 2).
cd "$(dirname "$0")/.."
until [ -f results/QuantTrio__GLM-4.7-AWQ/v2/probes/READY ]; do sleep 60; done
export HF_HOME=/root/models/hf HF_HUB_OFFLINE=1 PY="/root/venv_gptq/bin/python -u"
export PATH=/root/venv_gptq/bin:/usr/local/cuda-12.9/bin:$PATH CUDA_HOME=/usr/local/cuda-12.9 MAX_JOBS=32 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
export LAYERS="$(seq 4 4 88 | tr '\n' ' ')" THINK_ARGS="--gen-batch-size 150 --max-think 1024"
CONFIG=configs/glm47_awq.yaml REASONING_CONDS="baseline reward_hidden suppress_written_first" bash scripts/jobs_glm52_pipeline.sh reasoning
CONFIG=configs/glm47_awq.yaml REASONING_CONDS="baseline reward_hidden suppress_written_first evade_elicit_gentle irrelevant_elicit" \
  bash scripts/jobs_glm52_pipeline.sh reasoning
# seed-1 replication (different 300-item sample), same three instructions
C=configs/glm47_awq_seed1.yaml; I=data/three_hop_eval_hw2.parquet; D=results/QuantTrio__GLM-4.7-AWQ/v2/probes; R=results/QuantTrio__GLM-4.7-AWQ/hw2
$PY scripts/run_thinking.py --config $C --items $I --probe-dir $D --candidates hops_known \
  --conditions baseline reward_hidden suppress_written_first --out-name thinking_seed1 --end-think "</think>" --after "" \
  --stop-tokens "<|user|>" "<|observation|>" $THINK_ARGS > logs/glm47_thinking_seed1.log 2>&1 && \
$PY scripts/analyze_thinking.py --config $C --items $I --probe-dir $D --run-name thinking_seed1 >> logs/glm47_thinking_seed1.log 2>&1 \
  && echo "STAGE seed1 done $(date)" || echo "FAILED seed1 $(date)"
echo "GLM47 B ALL DONE $(date)"
