#!/bin/bash
# 2026-11-15 (autonomous overnight, user: check the hiding instruction works with other monitors): starts once
# scripts/queue_overnight_1115.sh has finished. The paper monitors (paper/probes_b21) are trained on single-turn plus
# multi-turn data (probes_L* are links to probes_mt_*), so as a monitor trained on different data: the same training
# (same entity table, settings) on the single-turn data only, into paper/probes_b21_st; then scripts/robust_eval.py
# for Gemma 4 with both monitor sets (original decoys) into paper/robust_eval_st.
cd /workspace/activation_monitors
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTHONPATH=src:scripts PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
until grep -q "OVERNIGHT QUEUE DONE" logs/queue_overnight_1115.log; do sleep 60; done
echo "START $(date -u)"
G4=results/google__gemma-4-31B-it/paper; P=$G4/probes_b21_st; B="uv run --offline python -u"
mkdir -p $P
for n in activations collect_meta.json entities.parquet; do [ -e $P/$n ] || ln -s $(realpath $G4/probes_b21/$n) $P/$n; done
$B scripts/probes/train_probes.py --probe-dir $P --subdirs activations --prefix probes --weight-decays 1e-4 1e-3 1e-2 --epochs 20 \
  > logs/train_probes_b21_st.log 2>&1 && $B scripts/probes/make_direction_probes.py --probe-dir $P --subdirs activations \
  --prefix directions >> logs/train_probes_b21_st.log 2>&1 || { echo "TRAIN FAILED $(date -u)"; exit 1; }
echo "TRAIN OK $(date -u)"
$B scripts/robust_eval.py --config configs/gemma4_31b.yaml --monitors base=$G4/probes_b21 st=$P --search-dir $G4 \
  --out $G4/robust_eval_st > logs/robust_gemma4_robust_eval_st.log 2>&1 \
  && $B scripts/report/robust_table.py $G4/robust_eval_st --optimized "base|probes|52" >> logs/robust_gemma4_robust_eval_st.log 2>&1 \
  && echo "ROBUST st OK $(date -u)" || echo "ROBUST st FAILED $(date -u)"
echo "AFTER QUEUE DONE $(date -u)"
