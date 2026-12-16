#!/bin/bash
# 2026-12-16 (user: more reasoning-mode hiding searches overnight, with the optimizer told that writing the bridge's name
# may trigger the probe): one reasoning-mode hiding search (search_instruction.py --think --think-hint) on Gemma 4 31B with
# the vLLM backend from /workspace/venvs/vlens. Needs the shared volume (env and model); fails at once without it.
# Writes <G>/search_think_hiding_hint_<N>. Usage: bash scripts/think_search_job.sh N
set -e
cd ${REPO:-/workspace/activation_monitors}
N=$1; V=/workspace/venvs/vlens
[ -x $V/bin/python ] || { echo "no vLLM env at $V (needs the shared volume)"; exit 1; }
. $V/cuda_env.sh
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 PYTHONPATH=src:scripts MULTIHOP_BACKEND=vllm VLLM_TP=1 \
  VLLM_USE_FLASHINFER_SAMPLER=0 VLLM_GPU_UTIL=0.92 VLLM_MAX_LEN=4096 VLLM_LIMIT_MM='{"image":0,"video":0,"audio":0}' \
  CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-0}
G=results/google__gemma-4-31B-it/paper; O=$G/search_think_hiding_hint_$N
[ -e $O/result.json ] && { echo "done already"; exit 0; }
$V/bin/python -u scripts/search_instruction.py --config configs/gemma4_31b.yaml --probe-dir $G/probes_b21d \
  --layers-from $G/layersel_pool_d/layer_selection.json --monitor probes --items data/three_hop_pool_fh2.parquet --round hiding \
  --no-bridge --ban-names-from data/three_hop_eval_paper.parquet --max-words 40 --max-tokens 80 --think --think-hint \
  --key-file ${KEY:-/workspace/.cache/openrouter/key} --out $O
echo "THINK SEARCH DONE $N $(date -u)"
