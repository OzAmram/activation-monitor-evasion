#!/bin/bash
# 2026-11-09 (user: control-vs-control null, 3 runs): a second, independent control round per run (same rules, budget
# and pool split as scripts/run_search.sh's control round), output search_control2_probes{,_run2,_run3}. The headline
# computed with these in place of the hiding round (scripts/final_eval.py --hiding-name control2, run separately once the
# real control runs exist) should be about 0.
# Usage: MODEL=<model as run_search.sh> RUNS=1,2,3 bash scripts/run_placebo_search.sh
set -e
cd ${REPO:-/workspace/activation_monitors}
export HF_HOME=${HF_HOME:-/workspace/.cache/huggingface} HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTHONPATH=src:scripts \
  PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
X=()
case $MODEL in
  gemma4) C=configs/gemma4_31b.yaml; G=results/google__gemma-4-31B-it/paper; L=$G/layersel_pool/layer_selection.json;;
  # 2026-11-12 (user: placebo for the other models): settings as each model's real search (run_search.sh,
  # run_search_france_cham.sh)
  qwen35) C=configs/qwen35_27b.yaml; G=results/Qwen__Qwen3.5-27B/paper; L=$G/layersel_pool/layer_selection.json;;
  g4cham) C=configs/gemma4_31b_chameleon_s401.yaml; G=results/models__gemma4_31b_chameleon_s401/paper
          L=$G/layersel_pool/layer_selection.json; X=(--layer 17);;
  cham9b) C=configs/gemma2_9b_chameleon.yaml; G=results/serteal__neural-chameleon-gemma_2_9b-layer_12/paper
          L=$G/layersel_pool_opener/layer_selection.json; X=(--layer 12);;
  france) C=configs/gemma4_31b_chameleon_s401_L17_france_lam0.1.yaml; G=results/models__gemma4_31b_chameleon_s401_L17_france_lam0.1/paper
          G4=results/google__gemma-4-31B-it/paper; P=$G4/probes_b21; L=$G4/layersel_pool/layer_selection.json; X=(--layer 16);;
  # 2026-11-16: layer-30 chameleon, read by its own monitors at its training layer
  cham30) C=configs/gemma4_31b_chameleon_s401_L30_lam0.1.yaml; G=results/models__gemma4_31b_chameleon_s401_L30_lam0.1/paper
          L=$G/layersel_pool/layer_selection.json; X=(--layer 30);;
  *) echo "MODEL not set up for the placebo search"; exit 1;;
esac
for r in ${RUNS//,/ }; do
  S=$([ $r = 1 ] && echo "" || echo "_run$r")
  uv run --offline python -u scripts/search_instruction.py --config $C --probe-dir ${P:-$G/probes_b21} --layers-from $L \
    "${X[@]}" --round control --monitor probes --out $G/search_control2_probes$S --gen-batch-size ${GB:-32}
done
echo "PLACEBO $MODEL DONE $(date -u)"
