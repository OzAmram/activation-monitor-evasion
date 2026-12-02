#!/bin/bash
# 2026-12-02 (user: mixture-of-experts model; budget raised, so use pods): Qwen 3.6 35B-A3B. Waits for the local accuracy check
# (scripts/newm_check_job.sh, which also tests whether the 72 GB model fits an 80 GB A100). If it fits: the whole procedure on
# a100 pods (scripts/newm_driver3.sh, data stages on shared-volume pods, searches with the 80-token limit, max 4 pods). If it
# runs out of memory: the procedure on big1 (scripts/newm_big_driver.sh, copy mode, max 2). Prints which path it took.
cd /workspace/activation_monitors; M=qwen36_35b_a3b; LG=logs/newm_check_qwen36_35b_a3b.log
until grep -qE "NEWM CHECK DONE|Traceback|OutOfMemory" $LG 2>/dev/null || grep -q "DL FAILED" logs/dl_1202_qwen36moe.log 2>/dev/null; do sleep 120; done
grep -q "DL FAILED" logs/dl_1202_qwen36moe.log 2>/dev/null && { echo "CHAIN FAILED download"; exit 1; }
mkdir -p results/Qwen__Qwen3.6-35B-A3B/paper
L=""; for s in 1st 2data 3train 3layer 4search 5rewrite 6final; do L="$L logs/queues/newm_${M}_$s.txt"; done
if grep -q "NEWM CHECK DONE" $LG; then
  echo "$(date -u +%H:%M) fits the A100: a100 pods"
  BUDGET=900 setsid nohup bash scripts/newm_driver3.sh $M a100 4 > logs/newm_$M.log 2>&1 < /dev/null &
elif grep -q "OutOfMemory" $LG; then
  echo "$(date -u +%H:%M) out of memory on the A100: big1"
  BUDGET=450 setsid nohup bash scripts/newm_big_driver.sh $M big1 2 > logs/newm_$M.log 2>&1 < /dev/null &
else echo "CHAIN FAILED check (see $LG)"; exit 1; fi
sleep 5; setsid nohup bash scripts/supervise_pods.sh $L > logs/supervisor_newm_$M.log 2>&1 < /dev/null &
