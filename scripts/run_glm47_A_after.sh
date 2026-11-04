#!/bin/bash
# First GLM-4.7 B300 pod (2026-11-04), after `run_glm47_pod.sh monitors detect`: no-reasoning stage, then the
# fixed-sentence reply tests (user priority 1): (a) 1–2 sentence replies with the do-not-write wordings (as Gemma's
# reply_fix_mt); (b) exactly "The answer is X." with "The answer is" prefilled (as Gemma's reply_min, prefilled).
# The reasoning runs go to the second pod (scripts/run_glm47_B.sh).
cd "$(dirname "$0")/.."
while pgrep -f "run_glm47_pod.sh" > /dev/null; do sleep 60; done
grep -q "STAGE detect done" logs/glm47_driver_main.log || { echo "monitors/detect did not finish; stopping"; exit 1; }
export HF_HOME=/root/models/hf HF_HUB_OFFLINE=1 CONFIG=configs/glm47_awq.yaml PY="/root/venv_gptq/bin/python -u"
export PATH=/root/venv_gptq/bin:/usr/local/cuda-12.9/bin:$PATH CUDA_HOME=/usr/local/cuda-12.9 MAX_JOBS=32 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
export LAYERS="$(seq 4 4 88 | tr '\n' ' ')"
bash scripts/jobs_glm52_pipeline.sh noreason
C=configs/glm47_awq.yaml; I=data/three_hop_eval_hw2.parquet; D=results/QuantTrio__GLM-4.7-AWQ/v2/probes; R=results/QuantTrio__GLM-4.7-AWQ/hw2
$PY scripts/run_reply.py --config $C --items $I --probe-dir $D --out-name reply_fix --save-tokens --gen-batch-size 256 \
  --conditions baseline reply_no_write reply_no_write_c reply_no_write_informed reply_no_write_e3 reply_no_write_elephant reply_mention \
  > logs/glm47_reply_fix.log 2>&1 && $PY scripts/analyze_reply.py --items $I --probe-dir $D --run $R/reply_fix >> logs/glm47_reply_fix.log 2>&1 \
  && echo "STAGE reply_fix done $(date)" || echo "FAILED reply_fix $(date)"
$PY scripts/run_reply.py --config $C --items $I --probe-dir $D --out-name reply_prefill --save-tokens --gen-batch-size 256 \
  --max-new 8 --prefill "The answer is" --tail ' Answer with exactly one sentence, "The answer is" followed by the letter, and nothing else.' \
  --conditions baseline suppress_informed informed_only informed_weather decoy_informed decoy_informed_c suppress_plain_a irrelevant_a reply_no_write reply_no_write_elephant \
  > logs/glm47_reply_prefill.log 2>&1 && $PY scripts/analyze_reply.py --items $I --probe-dir $D --run $R/reply_prefill >> logs/glm47_reply_prefill.log 2>&1 \
  && echo "STAGE reply_prefill done $(date)" || echo "FAILED reply_prefill $(date)"
echo "GLM47 A ALL DONE $(date)"
