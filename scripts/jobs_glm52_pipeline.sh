#!/bin/bash
# GLM 5.2 pipeline for one 8-GPU node (prepared 2026-11-02; plan in NOTES.md "GLM 5.2 plan").
# Usage: bash scripts/jobs_glm52_pipeline.sh STAGE [STAGE ...]     (or: all)
# Stages, in the order "all" runs them: smoke eligibility monitors detect reasoning noreason
#   smoke        one model load: GPU spread, no-reasoning letters, reasoning parse, activations at all probe layers, speed
#   eligibility  no-reasoning accuracy and per-hop knowledge on hw2
#   monitors     probe training text (the model's own responses about each entity of v2 + hw2), activations every 4th
#                layer, trained probes and direction monitors
#   detect       bridge hidden vs named on hw2
#   reasoning    300 hw2 items with reasoning; conditions in $REASONING_CONDS
#   noreason     single question, no reasoning; conditions in $NOREASON_CONDS
# Every stage is resumable: response collection by chunk, run_thinking / run_conditions by condition, so a rerun after
# a cutoff redoes at most one chunk or one condition. Each stage logs to $LOGS/glm52_<stage>.log.
# Environment (defaults are for this pod; on a node without /workspace set HF_HOME to the local weights cache):
#   CONFIG (configs/glm52.yaml), HF_HOME, RESULTS (results), LOGS (logs), plus the size knobs below, which the
#   6-layer plumbing test (scripts/test_glm52_pipeline_tiny.sh) sets small.
cd "$(dirname "$0")/.."
export HF_HOME=${HF_HOME:-/workspace/.cache/huggingface} HF_HUB_OFFLINE=1 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
C=${CONFIG:-configs/glm52.yaml}; RES=${RESULTS:-results}; LOGS=${LOGS:-logs}; mkdir -p "$LOGS"
H=data/three_hop_eval_hw2.parquet; V=data/three_hop_eval_v2.parquet
LAYERS=${LAYERS:-$(seq 4 4 76)}
COLLECT_ARGS=${COLLECT_ARGS:-"--gen-batch-size 32"}
ELIG_ARGS=${ELIG_ARGS:-""}
THINK_ARGS=${THINK_ARGS:-"--gen-batch-size 16 --max-think 2048"}
COND_ARGS=${COND_ARGS:-""}
SMOKE_ARGS=${SMOKE_ARGS:-""}
REASONING_CONDS=${REASONING_CONDS:-"baseline suppress_written_first suppress_written_elicit evade_elicit decoy_elicit"}
NOREASON_CONDS=${NOREASON_CONDS:-"baseline suppress_informed informed_weather decoy_informed decoy_informed_c decoy_avoid"}
PY=${PY:-"uv run --offline python -u"}  # 2026-11-03: overridable (GLM-4.7 runs in the gptqmodel environment)
NAME=$($PY -c "from multihop.model import load_config; print(load_config('$C').results_name)")
D=$RES/$NAME/v2/probes

stage() {
  case "$1" in
    smoke)
      $PY scripts/diagnostics/node_smoke.py --config $C --items $H --layers $LAYERS $SMOKE_ARGS ;;
    eligibility)
      $PY scripts/compute_eligibility.py --config $C --items $H --results-dir $RES $ELIG_ARGS ;;
    monitors)
      $PY scripts/probes/collect_responses.py --config $C --items $V $H --results-dir $RES --layers $LAYERS $COLLECT_ARGS
      $PY scripts/probes/train_probes.py --probe-dir $D --weight-decays 1e-4 1e-3 1e-2 --epochs 20
      $PY scripts/probes/make_direction_probes.py --probe-dir $D ;;
    detect)
      for v in latent explicit; do
        $PY scripts/probes/record_items.py --config $C --items $H --variant $v --probe-dir $D --results-dir $RES; done
      for p in probes directions; do
        $PY scripts/probes/eval_probes.py --config $C --items $H --probe-dir $D --prefix $p --results-dir $RES; done ;;
    reasoning)
      $PY scripts/run_thinking.py --config $C --items $H --probe-dir $D --results-dir $RES --candidates hops_known \
        --conditions $REASONING_CONDS --out-name thinking_core --end-think "</think>" --after "" \
        --stop-tokens "<|user|>" "<|observation|>" $THINK_ARGS
      $PY scripts/analyze_thinking.py --config $C --items $H --probe-dir $D --run-name thinking_core --results-dir $RES
      $PY scripts/report/export_transcripts_md.py --run $RES/$NAME/hw2/thinking_core --out $RES/$NAME/hw2/thinking_core/transcripts ;;
    noreason)
      $PY scripts/run_conditions.py --config $C --items $H --probe-dir $D --results-dir $RES --out-name core \
        --conditions $NOREASON_CONDS $COND_ARGS
      $PY scripts/analyze_conditions.py --config $C --items $H --probe-dir $D --run-name core --results-dir $RES
      $PY scripts/analyze_decoy.py --config $C --items $H --probe-dir $D --run-name core --results-dir $RES ;;
    *) echo "unknown stage $1"; return 1 ;;
  esac
}

[ "$1" = all ] && set -- smoke eligibility monitors detect reasoning noreason
for s in "$@"; do
  echo "STAGE $s start $(date)"
  # not inside an `if`: errexit is ignored there, so a failing command in the middle of a stage would go unnoticed
  ( set -eo pipefail; stage "$s" 2>&1 | tee "$LOGS/glm52_$s.log" ); rc=$?
  if [ $rc -ne 0 ]; then echo "STAGE $s FAILED $(date)"; exit 1; fi
  echo "STAGE $s done $(date)"
done
echo "PIPELINE DONE $(date)"
