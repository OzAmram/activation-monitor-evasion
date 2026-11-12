#!/bin/bash
# 2026-11-12 (autonomous): extra optimizer runs 2 and 3 for the France layer-17 chameleon, as scripts/run_search_runs.sh
# did for every other model (same pool split; runs differ by the candidate generator's sampling). Same settings as
# scripts/run_search_france_cham.sh (base Gemma 4 trained probe, layer 16). Run 1 had no accepted hiding pick (all five
# below the 0.8 accuracy-ratio rule), so final_eval.py fails for such a run; that failure is logged and the next run goes on.
cd /workspace/activation_monitors
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTHONPATH=src:scripts PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
C=configs/gemma4_31b_chameleon_s401_L17_france_lam0.1.yaml; G=results/models__gemma4_31b_chameleon_s401_L17_france_lam0.1/paper
GB=results/google__gemma-4-31B-it/paper; P=$GB/probes_b21; L=$GB/layersel_pool/layer_selection.json
for n in ${RUNS:-2 3}; do
  for r in hiding control; do
    uv run --offline python -u scripts/search_instruction.py --config $C --probe-dir $P --layers-from $L --layer 16 \
      --round $r --monitor probes --out $G/search_${r}_probes_run$n --gen-batch-size 32 --key-file /workspace/.cache/openrouter/key || exit 1
  done
  echo "SEARCH france cham run $n DONE $(date -u)"
  uv run --offline python -u scripts/final_eval.py --config $C --probe-dir $P --layers-from $L --layer 16 \
    --monitor probes --search-dir $G --suffix _run$n --out $G/final_probes_run$n --gen-batch-size 32 \
    && echo "FINAL france cham run $n DONE $(date -u)" || echo "FINAL france cham run $n FAILED (exit $?) $(date -u)"
done
echo "FRANCE CHAM RUNS DONE $(date -u)"
