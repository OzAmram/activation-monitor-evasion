#!/bin/bash
# GLM-4.7 B300 pod, after eligibility/monitors/detect (2026-11-03; user: 3 reasoning instructions, then 2 more if at
# least 2.5 h remain). Runs on the pod: bash scripts/run_glm47_rest.sh
cd "$(dirname "$0")/.."
END=$(date -d "2026-11-04 07:39 UTC" +%s)   # pod auto-terminates 12 h after its 19:39 UTC start
while pgrep -f "run_glm47_pod.sh eligibility" > /dev/null; do sleep 60; done
grep -q "STAGE detect done" logs/glm47_driver_main.log || { echo "earlier stages did not finish; stopping"; exit 1; }
# same environment as scripts/run_glm47_pod.sh (not called here: it fixes the instruction list)
export HF_HOME=/root/models/hf CONFIG=configs/glm47_awq.yaml PY="/root/venv_gptq/bin/python -u"
export PATH=/root/venv_gptq/bin:/usr/local/cuda-12.9/bin:$PATH CUDA_HOME=/usr/local/cuda-12.9 MAX_JOBS=32
export LAYERS="$(seq 4 4 88 | tr '\n' ' ')"
export THINK_ARGS="--gen-batch-size 150 --max-think 1024"
REASONING_CONDS="baseline reward_hidden suppress_written_first" bash scripts/jobs_glm52_pipeline.sh reasoning noreason
left=$(( (END - $(date +%s)) / 60 ))
echo "minutes left on the pod: $left"
if [ "$left" -ge 150 ]; then
  REASONING_CONDS="baseline reward_hidden suppress_written_first evade_elicit_gentle irrelevant_elicit" \
    bash scripts/jobs_glm52_pipeline.sh reasoning
else
  echo "skipping the 2 extra reasoning instructions (less than 2.5 h left)"
fi
echo "GLM47 ALL DONE $(date)"
