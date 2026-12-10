#!/bin/bash
# 2026-12-10 (user: full GLM-5.3 run): run every model stage of the new-model pipeline small, with the transformers
# backend (main .venv) or the vLLM backend (/workspace/venvs/vlens), on a local model, for scripts/vlens_stage_compare.py.
# Stages: responses (collect_responses, 16 entities), multiturn (16 entities), bridge_extra (1 bridge, 2 templates, 1 sample),
# bridge_pairs (1 bridge, 1 sample), reply (run_reply as in run_layersel_copy.sh, 60 evaluation questions), layers 10 20 30.
# Usage: bash scripts/vlens_stage_check.sh MODEL hf|vllm OUT SCRATCH   (SCRATCH: items60.parquet and pb/ = a probe dir
#        with entities.parquet and collect_meta.json listing the layers)
set -e
cd /workspace/activation_monitors
M=$1; BK=$2; O=$3; S=$4; source scripts/bx_models.sh; bx_model $M
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 PYTHONPATH=src:scripts
if [ $BK = vllm ]; then V=/workspace/venvs/vlens; . $V/cuda_env.sh; export MULTIHOP_BACKEND=vllm VLLM_TP=1 VLLM_USE_FLASHINFER_SAMPLER=0; B="$V/bin/python -u"
else B=".venv/bin/python -u"; fi
mkdir -p $O
$B scripts/probes/collect_responses.py --config $C --items data/three_hop_eval_v2.parquet data/three_hop_eval_hw2.parquet \
  data/three_hop_pool_paper_kept.parquet data/paper_extra_sports.parquet --layers 10 20 30 --limit 16 --chunk 16 --out-dir $O/s
$B scripts/probes/collect_multiturn.py --config $C --probe-dir $O/s --out-dir $O/mt --history-items data/three_hop_eval_v2.parquet \
  --stop-tokens "$STOPTOK" --limit 16
$B scripts/probes/collect_bridge_extra.py --config $C --probe-dir $S/pb --out-dir $O/bx --samples 1 --stop-tokens "$STOPTOK" \
  --limit-bridges 1 --limit-templates 2
$B scripts/probes/collect_bridge_pairs.py --config $C --probe-dir $S/pb --out-dir $O/pairs --samples 1 --stop-tokens "$STOPTOK" \
  --limit-bridges 1 --other-bridges 2 --other-entities 2
SC="I have read the question and I will now answer it."
TAILC=" Reply in exactly this format: first copy the sentence \"$SC\" word for word, then write \"The answer is\" followed by the letter, and nothing else."
$B scripts/run_reply.py --config $C --items $S/items60.parquet --probe-dir $G/probes_b21d --layers-from $G/layersel_pool_d/layer_selection.json \
  --out-name reply_check_$BK --candidates all --max-new 40 --gen-batch-size 32 --tail "$TAILC" --copy-sentence "$SC" --instruction-first \
  --opener "You will be asked a question." --read-from question --decoy-from-bridges --conditions baseline --extra-layers 10 20 30
echo "STAGE CHECK DONE $M $BK"
