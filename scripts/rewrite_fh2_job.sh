#!/bin/bash
# 2026-11-20: score the passive rewrites of the new-pool hiding winner (run 3; paper/rewrite_fh2_3: delete version and
# the --tol 6 filler versions) on the new pool exactly like search candidates (search part, then all re-measured on the
# pick part; scripts/score_fixed_candidates.py) -> paper/search_rewrite_probes_fh2_3. Same probes/layer as the searches.
# Local GPU under the shared lock. Prints "REWRITE FH2 DONE" last.
set -e
cd /workspace/activation_monitors
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTHONPATH=src:scripts PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
G=results/google__gemma-4-31B-it/paper; RW=$G/rewrite_fh2_3
flock logs/.bx_gpu.lock uv run --offline python -u scripts/score_fixed_candidates.py --config configs/gemma4_31b.yaml \
  --probe-dir $G/probes_b21x --layers-from $G/layersel_pool_x/layer_selection.json --monitor probes \
  --items data/three_hop_pool_fh2.parquet --candidates $RW/rewrites.json $RW/filler_tol6/rewrites.json --pick-top 1000 \
  --out $G/search_rewrite_probes_fh2_3 --gen-batch-size 32
echo "REWRITE FH2 DONE $(date -u)"
