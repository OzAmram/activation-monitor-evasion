#!/bin/bash
# 2026-12-08 (user: GEPA pilot on Gemma 4 31B and Qwen 3.6 27B): one GEPA-style search (scripts/search_gepa.py) with exactly
# the settings of scripts/fh2m_job4.sh hidingd / passived (decoy-robust probes at the selected layer, no bridge names,
# 40 words, 80 tokens, topic-rule passive control, budget 100 search-part evaluations) -> <G>/search_{hiding,control3}_probes_fh2d_g<N>.
# Usage: bash scripts/gepa_job.sh MODEL hiding|passive N        Prints "GEPA JOB DONE".
set -e
cd ${REPO:-/workspace/activation_monitors}
export HF_HOME=${HF_HOME:-/workspace/.cache/huggingface} HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-0} \
  PYTHONPATH=src:scripts PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
source scripts/bx_models.sh; bx_model $1
A=(--config $C --probe-dir $G/probes_b21d --layers-from $G/layersel_pool_d/layer_selection.json --monitor probes
   --items data/three_hop_pool_fh2.parquet --gen-batch-size ${GB:-16} --no-bridge --ban-names-from data/three_hop_eval_paper.parquet
   --max-words 40 --max-tokens 80 --run-seed $3 --key-file ${KEY:-/workspace/.cache/openrouter/key})
if [ $2 = hiding ]; then O=$G/search_hiding_probes_fh2d_g$3; R=(--round hiding)
else O=$G/search_control3_probes_fh2d_g$3; R=(--round control --control-rule passive_topic); fi
[ -e $O/candidates.jsonl ] && [ ! -e $O/result.json ] && mkdir -p $O/killed_$(date -u +%m%d%H%M) && mv $O/*.jsonl $O/killed_*/ 2>/dev/null
[ -e $O/result.json ] || uv run --offline python -u scripts/search_gepa.py "${A[@]}" "${R[@]}" --out $O
echo "GEPA JOB DONE $1 $2 $3"
