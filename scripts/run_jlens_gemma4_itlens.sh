#!/bin/bash
# 2026-11-20: the main J++ bridge readout (scripts/run_jlens_gemma4.sh, tag "main": 200 questions x 23 instructions) again,
# with the lens refit on Gemma 4 31B-it (scripts/jlens_fit/, paper/jlens/fit_it/jpp_it.pt) instead of the released
# base-model lens; same questions, instructions and settings -> paper/jlens/main_itlens.parquet. Local GPU, shared lock.
set -e
cd /workspace/activation_monitors
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTHONPATH=src:scripts PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
G=results/google__gemma-4-31B-it/paper; LENS=$G/jlens/fit_it/jpp_it.pt
C=(--condition none)
for n in 1 2 3 4 5; do for k in hiding control; do C+=(--condition "nb${n}_$k=$G/final_probes_x_nb$n/final.json:$k"); done; done
for n in 1 2 3 4 5; do for k in hiding control; do C+=(--condition "nd${n}_$k=$G/final_probes_x_nd$n/final.json:$k"); done; done
C+=(--condition "bridge3_hiding=$G/final_probes_x_run3/final.json:hiding" --condition "bridge2_control2=$G/final_probes_placebo_x_run2/final.json:hiding")
flock logs/.bx_gpu.lock uv run --offline python -u scripts/jlens_bridge_readout.py --lens $LENS --n-items 200 --out $G/jlens --tag main_itlens "${C[@]}"
echo "JLENS ITLENS DONE $(date -u)"
