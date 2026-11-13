#!/bin/bash
# 2026-11-13: after scripts/queue_l1730_placebo.sh, read base Gemma 4, the France layer-17 chameleon and the layer-30
# chameleon with the new base monitors at exactly layers 17 and 30 (paper/probes_b21_L1730; layer 16 as the bridge to
# the earlier readouts). Same copy-run check as the 2026-11-12 near-layer reads. Output eval_copy_cham_L1730 per model.
cd /workspace/activation_monitors
until grep -q "QUEUE DONE" logs/queue_l1730_placebo.log; do sleep 60; done
export P=results/google__gemma-4-31B-it/paper/probes_b21_L1730 LF=none EXTRA="16 17 30" RAW="" OUT=eval_copy_cham_L1730
for CFG in configs/gemma4_31b.yaml configs/gemma4_31b_chameleon_s401_L17_france_lam0.1.yaml configs/gemma4_31b_chameleon_s401_L30_lam0.1.yaml; do
  CFG=$CFG bash scripts/run_cham_check_layers.sh > logs/read_L1730_$(basename $CFG .yaml).log 2>&1 && echo "OK $CFG $(date -u)" || echo "FAILED $CFG $(date -u)"
done
echo "READ L1730 DONE $(date -u)"
