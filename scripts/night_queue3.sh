#!/bin/bash
# 2026-11-12 night, after scripts/night_queue2.sh: search + final evaluation for the France layer-17 chameleon
cd /workspace/activation_monitors
until grep -q "NIGHT QUEUE 2 DONE" logs/night_queue2.log; do sleep 60; done
bash scripts/run_search_france_cham.sh > logs/search_france_cham.log 2>&1; echo "search+final exit $? $(date -u)"
echo "NIGHT QUEUE 3 DONE $(date -u)"
