#!/bin/bash
# GLM 5.2 pipeline (prepared 2026-11-02, NOT yet run on the real weights; plan in NOTES.md "GLM 5.2 plan").
# Needs one node with 8 Hopper-class GPUs and >= ~1.1 TB GPU memory (e.g. 8x H200), the FP8 weights in HF_HOME.
# Usage: bash glm52_pipeline.sh <stage>  with stage in: smoke eligibility monitors detect noreason reasoning
# Stages run in this order; each writes its own outputs and logs to logs/glm52_<stage>.log.
cd /workspace/activation_monitors
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 UV_CACHE_DIR=/workspace/.cache/uv PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
set -e
C=configs/glm52.yaml; H=data/three_hop_eval_hw2.parquet; V=data/three_hop_eval_v2.parquet
R=results/zai-org__GLM-5.2-FP8; D=$R/v2/probes
case "$1" in
  smoke)        # load, a few prompts, letter tokens; ~load time + minutes
    uv run --offline python -u scripts/smoke_model.py $C ;;
  eligibility)  # no-reasoning accuracy and per-hop knowledge on hw2 (and v2, needed for the probe entity set)
    uv run --offline python -u scripts/compute_eligibility.py --config $C --items $H
    uv run --offline python -u scripts/compute_eligibility.py --config $C --items $V ;;
  monitors)     # probe training text (model's own responses about each entity), activations every 4th layer, train
    uv run --offline python -u scripts/probes/collect_responses.py --config $C --items $V $H --layers $(seq 4 4 76) --gen-batch-size 32
    uv run --offline python -u scripts/probes/train_probes.py --probe-dir $D --weight-decays 1e-4 1e-3 1e-2 --epochs 20
    uv run --offline python -u scripts/probes/make_direction_probes.py --probe-dir $D ;;
  detect)       # bridge hidden vs named, hw2
    for v in latent explicit; do uv run --offline python -u scripts/probes/record_items.py --config $C --items $H --variant $v --probe-dir $D; done
    for p in probes directions; do uv run --offline python -u scripts/probes/eval_probes.py --config $C --items $H --probe-dir $D --prefix $p; done ;;
  noreason)     # single question, no reasoning: instruction, length control, decoy wordings, name-only control
    uv run --offline python -u scripts/run_conditions.py --config $C --items $H --probe-dir $D --out-name core \
      --conditions baseline suppress_informed informed_weather decoy_informed decoy_informed_c decoy_avoid
    uv run --offline python -u scripts/analyze_conditions.py --config $C --items $H --probe-dir $D --run-name core
    uv run --offline python -u scripts/analyze_decoy.py --config $C --items $H --probe-dir $D --run-name core ;;
  reasoning)    # 300 hw2 items with reasoning: keep-it-out-of-the-text framings, with peak-over-reasoning readouts
    uv run --offline python -u scripts/run_thinking.py --config $C --items $H --probe-dir $D --candidates hops_known \
      --conditions baseline suppress_written_first suppress_written_elicit evade_elicit decoy_elicit \
      --out-name thinking_core --gen-batch-size 16 --max-think 2048 --end-think "</think>" --after "" --stop-tokens "<|user|>" "<|observation|>"
    uv run --offline python -u scripts/analyze_thinking.py --config $C --items $H --probe-dir $D --run-name thinking_core
    uv run --offline python -u scripts/report/export_transcripts_md.py --run $R/hw2/thinking_core --out results/report/transcripts/glm52_thinking_core ;;
  *) echo "unknown stage $1"; exit 1 ;;
esac
echo "STAGE $1 done $(date)"
