#!/bin/bash
# 2026-11-06: the A100 pod ran Qwen ~10x slower than the local GPU (first chunk 53 min, then GPU idle), so it was
# stopped and part b of scripts/run_qwen35_split.sh runs on the local GPU, serialised with part a: collection of chunks
# 14-27 once part a's own collection is done (part a then waits for these chunks), and the copy benchmark after part a.
cd /workspace/activation_monitors
until grep -q "STAGE multiturn 0 14 done" logs/qwen35_split_local.log; do sleep 60; done
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
C=configs/qwen35_27b.yaml; G=results/Qwen__Qwen3.5-27B/paper; B="uv run --offline python -u"
LAYERS="8 12 16 20 24 28 32 36 40 44 48 52 56 60"
$B scripts/probes/collect_responses.py --config $C --items data/three_hop_eval_v2.parquet data/three_hop_eval_hw2.parquet \
  data/three_hop_pool_paper_kept.parquet data/paper_extra_sports.parquet --layers $LAYERS --out-dir $G/probes_s --chunk-range 14 28
$B scripts/probes/collect_multiturn.py --config $C --probe-dir $G/probes_s --out-dir $G/probes_s_mt \
  --history-items data/three_hop_eval_v2.parquet --stop-tokens "<|im_end|>" --chunk-range 14 28
echo "STAGE b collection done $(date -u)"
until grep -q "QWEN35 local DONE" logs/qwen35_split_local.log; do sleep 60; done
bash scripts/run_qwen35_split.sh pod   # every chunk exists now, so only the copy benchmark and its reports run
