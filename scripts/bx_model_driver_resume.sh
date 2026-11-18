#!/bin/bash
# 2026-11-18 (user: "retrain the probes for the other models the same way", pods approved): extra-positives probes for one
# model, end to end. Data phases on pods (scripts/bx_pod_run.sh; the 9B chameleon locally), training locally (the
# activations are here), evaluation on a pod (9B chameleon locally). Local GPU steps hold logs/.bx_gpu.lock, so the
# drivers of different models never share the A100. Same probe training settings as base Gemma 4 (probes_b21x).
#   qwen35, llama33, cham30, cham9b: extra bridge data only (their activations are intact)
#   france: + multi-turn chunks 4-27 (only 0-3 were copied back from its build pod)
#   g4cham: + full single- and multi-turn re-collection (its activations were never kept)
# Prints "BX MODEL DONE <model>" or "BX MODEL FAILED <model> (<step>)" last.
# bx_model_driver_resume.sh (2026-11-18): copy of bx_model_driver.sh that skips the data step when the data is already
# complete locally (Qwen: its extra data finished on the pod but the copy back broke; copied by hand afterwards).
# Usage: setsid nohup bash scripts/bx_model_driver_resume.sh MODEL >> logs/bx_<model>.log 2>&1 < /dev/null &
set -u
cd /workspace/activation_monitors
M=$1; source scripts/bx_models.sh; bx_model $M || exit 1
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTHONPATH=src:scripts PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
B="uv run --offline python -u"; LOCK=logs/.bx_gpu.lock
log() { echo "$(date -u +%H:%M:%S) $*"; }
fail() { log "BX MODEL FAILED $M ($1)"; exit 1; }
pod() {  # tag phase args...: run on a pod in the background, writing logs/bx_<tag>.log
  local t=$1; shift; setsid nohup bash scripts/bx_pod_run.sh $t $M "$@" > logs/bx_$t.log 2>&1 < /dev/null & }
waitpods() { for t in "$@"; do until grep -qE "^BX POD (DONE|FAILED) $t" logs/bx_$t.log 2>/dev/null; do sleep 120; done
  grep -q "^BX POD DONE $t" logs/bx_$t.log || fail "pod $t"; log "pod $t done"; done; }
nfiles() { ls $1 2>/dev/null | wc -l; }

# 1. data (resume version: skipped when all data files are already here)
have() { [ $(nfiles "$G/probes_s/activations/responses_*.parquet") -eq 28 ] && [ $(nfiles "$G/probes_s_mt/multiturn_activations/responses_*.parquet") -eq 28 ] \
  && [ $(nfiles "$BX/bridge_extra_activations/responses_*.parquet") -eq 21 ]; }
if have; then log "data already complete: skipping collection"
elif [ $M = cham9b ]; then
  flock $LOCK bash scripts/bx_model_job.sh $M extra 32 > logs/bx_${M}_extra_job.log 2>&1 || fail extra
else
  T=(${M}_extra); pod ${M}_extra extra 32
  [ $M = france ] && { pod ${M}_mt mt 4 28; T+=(${M}_mt); }
  [ $M = g4cham ] && { pod ${M}_st st; pod ${M}_mt mt 0 28; T+=(${M}_st ${M}_mt); }
  waitpods "${T[@]}"
fi
for d in $G/probes_s/activations $G/probes_s_mt/multiturn_activations; do
  [ $(nfiles "$d/chunk_*.safetensors") -eq 28 ] && [ $(nfiles "$d/responses_*.parquet") -eq 28 ] || fail "incomplete $d"; done
[ $(nfiles "$BX/bridge_extra_activations/responses_*.parquet") -eq 21 ] || fail "incomplete extra data"
log "data complete"

# 2. train (locally, as base Gemma 4's probes_b21x)
mkdir -p $PX
cp $G/probes_b21/entities.parquet $PX/entities.parquet
ln -sfn $(realpath $G/probes_s/collect_meta.json) $PX/collect_meta.json
ln -sfn $(realpath $G/probes_s/activations) $PX/activations
ln -sfn $(realpath $G/probes_s_mt/multiturn_activations) $PX/multiturn_activations
ln -sfn $(realpath $BX/bridge_extra_activations) $PX/bridge_extra_activations
SUB="activations multiturn_activations bridge_extra_activations"
flock $LOCK bash -c "$B scripts/probes/train_probes.py --probe-dir $PX --subdirs $SUB --prefix probes_mt --weight-decays 1e-4 1e-3 1e-2 --epochs 20 && \
  $B scripts/probes/make_direction_probes.py --probe-dir $PX --subdirs $SUB --prefix directions_mt" > logs/bx_${M}_train.log 2>&1 || fail train
(cd $PX && for f in probes_mt_L*.safetensors directions_mt_L*.safetensors; do ln -sf $f ${f/_mt_/_}; done
 ln -sf probes_mt_val_auroc.parquet val_auroc.parquet; ln -sf directions_mt_val_auroc.parquet directions_val_auroc.parquet)
log "probes trained"

# 3. evaluate
if [ $M = cham9b ]; then
  flock $LOCK bash scripts/bx_model_job.sh $M eval > logs/bx_${M}_eval_job.log 2>&1 || fail eval
else
  pod ${M}_eval eval; waitpods ${M}_eval
fi
log "BX MODEL DONE $M"
