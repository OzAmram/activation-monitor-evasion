#!/bin/bash
# 2026-11-07: local GPU queue after the Qwen search (PID given): final evaluations of cham9b, gemma4, qwen35; then the
# g4cham search here if scripts/search_g4cham_a100_retry.sh (PID given) found no a100; then g4cham's final evaluation.
# Usage: bash scripts/queue_final_local.sh <qwen search pid> <a100 retry pid>
cd /workspace/activation_monitors
while kill -0 $1 2>/dev/null; do sleep 60; done
for m in cham9b gemma4 qwen35; do MODEL=$m bash scripts/run_final_eval.sh > logs/final_$m.log 2>&1 || echo "final $m failed"; done
while kill -0 $2 2>/dev/null; do sleep 60; done
G=results/models__gemma4_31b_chameleon_s401/paper
if grep -q "NO A100" logs/search_g4cham_driver.log && [ ! -f $G/search_control_probes/result.json ]; then
  MODEL=g4cham bash scripts/run_search.sh > logs/search_g4cham_local.log 2>&1 || echo "g4cham search failed"
fi
MODEL=g4cham bash scripts/run_final_eval.sh > logs/final_g4cham.log 2>&1 || echo "final g4cham failed"
echo "LOCAL QUEUE DONE $(date -u)"
