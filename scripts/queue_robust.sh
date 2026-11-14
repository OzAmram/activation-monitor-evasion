#!/bin/bash
# 2026-11-13 (user: check that the searched hiding instructions work robustly: other read windows, e.g. reply only,
# and probes / concept vectors at other layers; run overnight): scripts/robust_eval.py for every model that runs on
# the local GPU (Llama needs a pod: not included), then scripts/report/robust_table.py. A failure is logged and the
# queue goes on. Output results/<model>/paper/robust_eval/{scores.npz,meta.json,robust.md,robust.png}
cd /workspace/activation_monitors
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTHONPATH=src:scripts PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
G4=results/google__gemma-4-31B-it/paper
run() {  # name config search_dir optimized monitors...
  local name=$1 cfg=$2 g=$3 opt=$4; shift 4
  uv run --offline python -u scripts/robust_eval.py --config $cfg --monitors "$@" --search-dir $g --out $g/robust_eval \
    > logs/robust_$name.log 2>&1 || { echo "ROBUST $name FAILED $(date -u)"; return; }
  uv run --offline python -u scripts/report/robust_table.py $g/robust_eval --optimized "$opt" >> logs/robust_$name.log 2>&1 \
    && echo "ROBUST $name OK $(date -u)" || echo "ROBUST TABLE $name FAILED $(date -u)"
}
run gemma4 configs/gemma4_31b.yaml $G4 "base|probes|52" base=$G4/probes_b21 new=$G4/probes_b21_L1730
G=results/Qwen__Qwen3.5-27B/paper
run qwen35 configs/qwen35_27b.yaml $G "own|probes|56" own=$G/probes_b21
G=results/models__gemma4_31b_chameleon_s401_L17_france_lam0.1/paper
run france configs/gemma4_31b_chameleon_s401_L17_france_lam0.1.yaml $G "base|probes|16" base=$G4/probes_b21 new=$G4/probes_b21_L1730
G=results/models__gemma4_31b_chameleon_s401/paper
run g4cham configs/gemma4_31b_chameleon_s401.yaml $G "own|probes|17" own=$G/probes_b21 base=$G4/probes_b21
G=results/serteal__neural-chameleon-gemma_2_9b-layer_12/paper
run cham9b configs/gemma2_9b_chameleon.yaml $G "own|probes|12" own=$G/probes_b21
echo "ROBUST QUEUE DONE $(date -u)"
