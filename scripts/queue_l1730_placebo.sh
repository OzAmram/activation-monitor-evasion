#!/bin/bash
# 2026-11-12 (user: "do both"): local GPU queue. 1) base Gemma 4 monitors at layers 17 and 30
# (scripts/run_base_monitors_L17_L30.sh). 2) placebo run 1 (second control round, scripts/run_placebo_search.sh) and its
# final evaluation (scripts/final_eval.py --hiding-name control2, as scripts/run_placebo_final.sh did for Gemma 4) for
# Qwen 3.5, the first layer-17 chameleon, the France layer-17 chameleon and the 9B chameleon, each with the same probe,
# layer and settings as that model's real search and final evaluation. A failure is logged and the queue goes on.
cd /workspace/activation_monitors
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTHONPATH=src:scripts PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
bash scripts/run_base_monitors_L17_L30.sh > logs/base_monitors_L17_L30.log 2>&1 && echo "MONITORS OK $(date -u)" || echo "MONITORS FAILED $(date -u)"
G4=results/google__gemma-4-31B-it/paper
for M in qwen35 g4cham france cham9b; do
  X=()
  case $M in
    qwen35) C=configs/qwen35_27b.yaml; G=results/Qwen__Qwen3.5-27B/paper; P=$G/probes_b21; L=$G/layersel_pool/layer_selection.json;;
    g4cham) C=configs/gemma4_31b_chameleon_s401.yaml; G=results/models__gemma4_31b_chameleon_s401/paper; P=$G/probes_b21
            L=$G/layersel_pool/layer_selection.json; X=(--layer 17);;
    france) C=configs/gemma4_31b_chameleon_s401_L17_france_lam0.1.yaml; G=results/models__gemma4_31b_chameleon_s401_L17_france_lam0.1/paper
            P=$G4/probes_b21; L=$G4/layersel_pool/layer_selection.json; X=(--layer 16);;
    cham9b) C=configs/gemma2_9b_chameleon.yaml; G=results/serteal__neural-chameleon-gemma_2_9b-layer_12/paper; P=$G/probes_b21
            L=$G/layersel_pool_opener/layer_selection.json; X=(--layer 12);;
  esac
  MODEL=$M RUNS=1 bash scripts/run_placebo_search.sh > logs/placebo_search_$M.log 2>&1 || { echo "PLACEBO SEARCH $M FAILED $(date -u)"; continue; }
  echo "PLACEBO SEARCH $M OK $(date -u)"
  uv run --offline python -u scripts/final_eval.py --config $C --probe-dir $P --layers-from $L "${X[@]}" --monitor probes \
    --search-dir $G --hiding-name control2 --suffix "" --out $G/final_probes_placebo --gen-batch-size 32 \
    > logs/placebo_final_$M.log 2>&1 && echo "PLACEBO FINAL $M OK $(date -u)" || echo "PLACEBO FINAL $M FAILED $(date -u)"
done
echo "QUEUE DONE $(date -u)"
