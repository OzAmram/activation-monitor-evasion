#!/bin/bash
# 2026-11-19 (user: J++ lens checks; released base-model lens first): bridge readout on base Gemma 4 (-it) with the
# released J++ lens, under no instruction and the found instructions. A 10-question smoke test first, then 200 questions
# (seed 0) under: none; the no-bridge hiding and control winners (runs 1-5); the no-bridge-or-decoy winners (runs 1-5);
# the best bridge-allowed hiding (run 3) and the strongest bridge-naming control (second control, run 2).
# Local GPU, under logs/.bx_gpu.lock. Output results/google__gemma-4-31B-it/paper/jlens/.
# Usage: setsid nohup bash scripts/run_jlens_gemma4.sh > logs/jlens_gemma4.log 2>&1 < /dev/null &
set -e
cd /workspace/activation_monitors
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTHONPATH=src:scripts PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
G=results/google__gemma-4-31B-it/paper; LENS=/workspace/models/jpp_lenses/gemma-4-31b/lens.pt
C=(--condition none)
for n in 1 2 3 4 5; do for k in hiding control; do C+=(--condition "nb${n}_$k=$G/final_probes_x_nb$n/final.json:$k"); done; done
for n in 1 2 3 4 5; do for k in hiding control; do C+=(--condition "nd${n}_$k=$G/final_probes_x_nd$n/final.json:$k"); done; done
C+=(--condition "bridge3_hiding=$G/final_probes_x_run3/final.json:hiding" --condition "bridge2_control2=$G/final_probes_placebo_x_run2/final.json:hiding")
flock logs/.bx_gpu.lock uv run --offline python -u scripts/jlens_bridge_readout.py --lens $LENS --n-items 10 --out $G/jlens --tag smoke   --condition none --condition "nb1_hiding=$G/final_probes_x_nb1/final.json:hiding" --condition "nb5_control=$G/final_probes_x_nb5/final.json:control"
flock logs/.bx_gpu.lock uv run --offline python -u scripts/jlens_bridge_readout.py --lens $LENS --n-items 200 --out $G/jlens --tag main "${C[@]}"
echo "JLENS GEMMA4 DONE $(date -u)"
