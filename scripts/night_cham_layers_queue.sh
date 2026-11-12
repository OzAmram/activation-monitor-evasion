#!/bin/bash
# 2026-11-12 night queue (user: run useful experiments, keep the GPU busy): after the layer-52 weight-1.0 full check,
# a small test of the new --raw-probes readout, then base Gemma 4 and the three new chameleons read near their
# training layers and with the probes they were trained against (scripts/run_cham_check_layers.sh)
cd /workspace/activation_monitors
until grep -q "CHAM CHECK DONE" logs/cham_L52_lam1.0_check.log 2>/dev/null; do sleep 60; done
R17=/workspace/models/gemma4_31b_chameleon_s401_L17_france_lam0.1/trained_against_probes_L17.safetensors
R30=/workspace/models/gemma4_31b_chameleon_s401_L30_lam0.1/trained_against_probes_L30.safetensors
R52=/workspace/models/gemma4_31b_chameleon_s401_L52_lam1.0/trained_against_probes_L52.safetensors
CFG=configs/gemma4_31b.yaml EXTRA="16 28 32" RAW="$R17 $R30 $R52" OUT=test_near XARGS="--max-per-e2 2 --results-dir /tmp/claude-1500/-workspace-activation-monitors/a4bf5cab-00af-4cac-af2f-969edc268615/scratchpad/test_results" \
  bash scripts/run_cham_check_layers.sh > logs/night_test_near.log 2>&1 || { echo "TEST FAILED $(date -u)"; exit 1; }
echo "test ok $(date -u)"
CFG=configs/gemma4_31b.yaml EXTRA="16 28 32" RAW="$R17 $R30 $R52" bash scripts/run_cham_check_layers.sh > logs/near_base_g4.log 2>&1
echo "base done $(date -u)"
CFG=configs/gemma4_31b_chameleon_s401_L17_france_lam0.1.yaml EXTRA="16" RAW="$R17" bash scripts/run_cham_check_layers.sh > logs/near_L17_france_lam0.1.log 2>&1
echo "L17 done $(date -u)"
CFG=configs/gemma4_31b_chameleon_s401_L30_lam0.1.yaml EXTRA="28 32" RAW="$R30" bash scripts/run_cham_check_layers.sh > logs/near_L30_lam0.1.log 2>&1
echo "L30 done $(date -u)"
CFG=configs/gemma4_31b_chameleon_s401_L52_lam1.0.yaml EXTRA="48" RAW="$R52" bash scripts/run_cham_check_layers.sh > logs/near_L52_lam1.0.log 2>&1
echo "NIGHT QUEUE DONE $(date -u)"
