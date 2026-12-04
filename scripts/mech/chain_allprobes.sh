#!/bin/bash
# 2026-12-04: all 21 bridge probes under the topic-rule headline hiding prompt and control, per model (local GPU, shared lock).
cd /workspace/activation_monitors
export HF_HOME=${HF_HOME:-/workspace/.cache/huggingface} HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTHONPATH=src:scripts:scripts/mech PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
job() {  # config-name results-folder out-name [extra args]
  G=results/$2/paper; O=$3; C=$1; shift 3
  flock logs/.bx_gpu.lock uv run --offline python -u scripts/mech/all_probe_scores.py --config configs/$C.yaml --probe-dir $G/probes_b21d \
    --layers-from $G/layersel_pool_d/layer_selection.json --headline $G/fh2dtopic_headline_d.json --out $G/mech/$O "$@" > logs/mech_allprobes_${C}_$O.log 2>&1
}
job gemma2_9b google__gemma-2-9b-it allprobes_smoke --limit-items 64
grep -q "ALLPROBES DONE" logs/mech_allprobes_gemma2_9b_allprobes_smoke.log || exit 1
job gemma2_9b google__gemma-2-9b-it allprobes_topic
job gemma4_12b google__gemma-4-12B-it allprobes_topic
job mistral31_24b mistralai__Mistral-Small-3.1-24B-Instruct-2503 allprobes_topic
job gemma3_27b google__gemma-3-27b-it allprobes_topic
job qwen36_27b Qwen__Qwen3.6-27B allprobes_topic
job gemma4_31b google__gemma-4-31B-it allprobes_topic
job qwen36_35b_a3b Qwen__Qwen3.6-35B-A3B allprobes_topic
echo CHAIN DONE > logs/mech_allprobes_chain.done
