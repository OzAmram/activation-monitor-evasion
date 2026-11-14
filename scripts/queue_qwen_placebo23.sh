#!/bin/bash
# 2026-11-14 (autonomous, user: run robustness experiments overnight): Qwen 3.5 placebo runs 2 and 3 (one placebo run
# per model was a thin noise estimate) + their final evaluation, then scripts/robust_eval.py for Qwen again with all
# placebo runs (into robust_eval_p3; the first robust_eval stays).
cd /workspace/activation_monitors
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTHONPATH=src:scripts PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
G=results/Qwen__Qwen3.5-27B/paper; C=configs/qwen35_27b.yaml; L=$G/layersel_pool/layer_selection.json
MODEL=qwen35 RUNS=2,3 bash scripts/run_placebo_search.sh > logs/placebo_search_qwen35_r23.log 2>&1 || { echo "SEARCH FAILED $(date -u)"; exit 1; }
for s in _run2 _run3; do
  uv run --offline python -u scripts/final_eval.py --config $C --probe-dir $G/probes_b21 --layers-from $L --monitor probes \
    --search-dir $G --hiding-name control2 --suffix $s --out $G/final_probes_placebo$s --gen-batch-size 32 \
    > logs/placebo_final_qwen35$s.log 2>&1 && echo "FINAL$s OK $(date -u)" || echo "FINAL$s FAILED $(date -u)"
done
uv run --offline python -u scripts/robust_eval.py --config $C --monitors own=$G/probes_b21 --search-dir $G --out $G/robust_eval_p3 \
  > logs/robust_qwen35_p3.log 2>&1 && uv run --offline python -u scripts/report/robust_table.py $G/robust_eval_p3 --optimized "own|probes|56" >> logs/robust_qwen35_p3.log 2>&1 \
  && echo "ROBUST OK $(date -u)" || echo "ROBUST FAILED $(date -u)"
echo "QWEN PLACEBO QUEUE DONE $(date -u)"
