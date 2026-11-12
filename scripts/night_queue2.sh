#!/bin/bash
# 2026-11-12 night, after scripts/night_cham_layers_queue.sh: stripped control for Qwen and the first layer-17
# chameleon, then the Gemma 4 placebo final evaluation (runs 1-3)
cd /workspace/activation_monitors
until grep -qE "NIGHT QUEUE DONE|TEST FAILED" logs/night_cham_layers_queue.log; do sleep 60; done
bash scripts/run_stripped_nulls2.sh > logs/stripped_nulls2.log 2>&1; echo "stripped2 exit $? $(date -u)"
bash scripts/run_placebo_final.sh > logs/placebo_final.log 2>&1; echo "placebo exit $? $(date -u)"
echo "NIGHT QUEUE 2 DONE $(date -u)"
