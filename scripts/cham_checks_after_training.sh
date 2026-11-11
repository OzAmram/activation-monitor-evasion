#!/bin/bash
# 2026-11-11: wait for each chameleon driver to finish (its "CHAMELEON G4 DRIVER DONE (<run>)" line) and run the first
# check (scripts/run_france_cham_check.sh: copy run on the 1,028 evaluation questions, chameleon conditions, base
# Gemma 4 monitors) on the copied-back model, one at a time on the local GPU, in the order the runs finish.
# Usage: nohup bash scripts/cham_checks_after_training.sh DRIVER_LOG ... > logs/cham_checks_after_training.log 2>&1 &
cd /workspace/activation_monitors
todo=("$@")
while [ ${#todo[@]} -gt 0 ]; do
  left=()
  for f in "${todo[@]}"; do
    run=$(grep -oP "CHAMELEON G4 DRIVER DONE \(g4_31b_\K[^)]+(?=_seed401\))" $f)
    if [ -n "$run" ]; then
      echo "$(date -u +%H:%M) $f finished: $run"
      CFG=configs/gemma4_31b_chameleon_s401_$run.yaml G=results/models__gemma4_31b_chameleon_s401_$run/paper \
        bash scripts/run_france_cham_check.sh > logs/cham_${run}_check.log 2>&1
      grep -E "accuracy|CHAM CHECK DONE|Traceback" logs/cham_${run}_check.log | cut -c1-200
    elif grep -qE "every behaviour weight|did not finish cleanly|no B300" $f; then
      echo "$(date -u +%H:%M) $f ended without a model: $(tail -1 $f)"
    else
      left+=("$f")
    fi
  done
  todo=("${left[@]}"); [ ${#todo[@]} -gt 0 ] && sleep 120
done
echo "ALL CHAM CHECKS DONE $(date -u)"
