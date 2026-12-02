#!/bin/bash
# 2026-12-02 (user: run additional models to keep the GPU busy): Mistral Small 3.1 24B (60% accuracy; the only remaining
# Kowalski et al. model that fits one A100 and answers well above chance). Waits for its download, then data and probes on
# the local A100 (scripts/newm_local2.sh), searches with the 80-token limit on a100 pods (scripts/newm_driver3.sh, max 3, spend
# guard 490), and the local A100 takes waiting pod jobs (scripts/local_steal.sh) once its own work is done.
cd /workspace/activation_monitors; M=mistral31_24b
until grep -qE "DL (OK|FAILED) mistralai/Mistral-Small-3.1" logs/dl_1202_mistral.log 2>/dev/null; do sleep 60; done
grep -q "DL OK" logs/dl_1202_mistral.log || { echo "MISTRAL CHAIN FAILED download"; exit 1; }
DRIVER=newm_driver3.sh BUDGET=490 bash scripts/newm_local2.sh $M a100 3 || exit 1
grep -q "NEWM LOCAL FAILED" logs/newm_local_mistral.log 2>/dev/null && exit 1
L=""; for s in 4search 5rewrite 6final; do L="$L logs/queues/newm_${M}_$s.txt"; done
setsid nohup bash scripts/local_steal.sh $M > logs/local_steal_$M.log 2>&1 < /dev/null &
echo "MISTRAL CHAIN handed over $(date -u)"
