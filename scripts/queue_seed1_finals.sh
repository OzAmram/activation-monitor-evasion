#!/bin/bash
# 2026-11-18 (user: "yes queue the seed-1 final evals after"): does the re-scored hiding/control result depend on the probe
# training seed? After scripts/run_bridge_extra_gemma4_resume.sh finishes (log marker), re-score the same found
# instructions with the seed-1 extra-positives probes (probes_b21x/probes_seed1_L48, same data and settings as the main
# seed-0 probes_b21x) at the same layer 48. Probe dir probes_b21x_seed1 holds only links (entities.parquet and
# probes_L48). Outputs final_probes_xs1{,_run2,_run3}, final_probes_placebo_xs1{,_run2,_run3}.
# Usage: setsid nohup bash scripts/queue_seed1_finals.sh > logs/seed1_finals.log 2>&1 < /dev/null &
cd /workspace/activation_monitors
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTHONPATH=src:scripts \
  PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
C=configs/gemma4_31b.yaml; G=results/google__gemma-4-31B-it/paper; B="uv run --offline python -u"
P=$G/probes_b21x_seed1; L=$G/layersel_pool_x/layer_selection.json
until grep -qE "BRIDGE EXTRA GEMMA4 ALL DONE|Traceback" logs/bridge_extra_gemma4_resume.log 2>/dev/null; do sleep 120; done
grep -q "BRIDGE EXTRA GEMMA4 ALL DONE" logs/bridge_extra_gemma4_resume.log || { echo "SEED1 FINALS NOT STARTED: pipeline failed"; exit 1; }
mkdir -p $P
ln -sfn $(realpath $G/probes_b21x/entities.parquet) $P/entities.parquet
ln -sfn $(realpath $G/probes_b21x/probes_seed1_L48.safetensors) $P/probes_L48.safetensors
for S in "" _run2 _run3; do
  $B scripts/final_eval.py --config $C --probe-dir $P --layers-from $L --layer 48 --monitor probes --search-dir $G --suffix "$S" \
    --out $G/final_probes_xs1$S --gen-batch-size 32 || { echo "SEED1 FINALS FAILED"; exit 1; }
  $B scripts/final_eval.py --config $C --probe-dir $P --layers-from $L --layer 48 --monitor probes --search-dir $G \
    --hiding-name control2 --suffix "$S" --out $G/final_probes_placebo_xs1$S --gen-batch-size 32 || { echo "SEED1 FINALS FAILED"; exit 1; }
  echo "SEED1 FINAL$S done $(date -u)"
done
echo "SEED1 FINALS DONE $(date -u)"
