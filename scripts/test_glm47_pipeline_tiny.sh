#!/bin/bash
# Plumbing test of scripts/jobs_glm52_pipeline.sh on a 4-layer randomly initialised Glm4MoeForCausalLM with the real
# GLM-4.7 tokenizer and chat template, quantized to 4-bit AWQ with gptqmodel (2026-11-03; model from scripts/diagnostics/test_glm47_awq_tiny.py). Checks that every stage runs end to end and writes its outputs;
# the numbers are meaningless (random weights).
# Usage: PY="<gptqmodel env>/bin/python -u" bash scripts/test_glm47_pipeline_tiny.sh <tiny awq dir> <scratch dir>
# The tiny model gets no question right, so after the eligibility stage this test marks every item as answered
# correctly with all hops known (in the scratch results only), so the later stages have items to run on. This is the
# only data change from the real run; the other difference is SMOKE_ARGS=--structural-only (the smoke test's two
# content checks are reported but not enforced on random weights).
set -e
: "${PY:?set PY to the gptqmodel environment python}"; export PY
T=$1; S=$2
cd "$(dirname "$0")/.."
mkdir -p $S
sed "s#model_id: QuantTrio/GLM-4.7-AWQ#model_id: $T#" configs/glm47_awq.yaml > $S/glm47_tiny.yaml
export CONFIG=$S/glm47_tiny.yaml RESULTS=$S/results LOGS=$S/logs LAYERS="1 3" CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-0}
export ELIG_ARGS="--limit 64" COLLECT_ARGS="--max-new-tokens 12 --gen-batch-size 128"
export SMOKE_ARGS="--structural-only --max-think 24 --n 8" THINK_ARGS="--n-per-focus 2 --n-other 8 --max-think 24 --gen-batch-size 8" COND_ARGS="--max-per-e2 2"
bash scripts/jobs_glm52_pipeline.sh smoke eligibility
NAME=$($PY -c "from multihop.model import load_config; print(load_config('$CONFIG').results_name)")
$PY - <<EOF
import pandas as pd
p = "$S/results/$NAME/hw2/eligibility.parquet"
e = pd.read_parquet(p.replace("eligibility.parquet", "eligibility_limit64.parquet"))  # --limit 64 writes this name
items = pd.read_parquet("data/three_hop_eval_hw2.parquet")[["item_id"]]
e = items.merge(e, on="item_id", how="left")
for c in ("baseline_correct", "hops_known"):
    e[c] = True
e.to_parquet(p, index=False)
print("TEST ONLY: marked", len(e), "items correct with hops known in", p)
EOF
bash scripts/jobs_glm52_pipeline.sh monitors detect reasoning noreason
# resume check: rerunning the two condition runners reloads every finished condition instead of regenerating
bash scripts/jobs_glm52_pipeline.sh reasoning noreason
grep -c "reloaded from" $S/logs/glm52_reasoning.log $S/logs/glm52_noreason.log
echo "TINY PIPELINE TEST PASSED"
