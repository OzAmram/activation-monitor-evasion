#!/bin/bash
# 2026-11-20 (user: "lets run the full refit, after Llama"): wait until Llama's decoy-robust pipeline
# (scripts/retry_dr_llama.sh -> logs/dr_llama_retry.log) ends, done or failed, then start the J++ lens refit pod.
cd /workspace/activation_monitors
until grep -qE "DR MODEL (DONE|FAILED) llama33" logs/dr_llama_retry.log 2>/dev/null; do sleep 300; done
echo "$(date -u +%H:%M:%S) Llama finished: $(grep -E 'DR MODEL' logs/dr_llama_retry.log | tail -1); starting the lens refit"
bash scripts/jlens_fit/fit_pod_run.sh
