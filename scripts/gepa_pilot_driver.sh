#!/bin/bash
# 2026-12-08: GEPA pilot: 8 searches (queue gepa_pilot_search, 4 pods at once), then 4 paired finals (gepa_pilot_final).
cd /workspace/activation_monitors
bash scripts/queue_pods2.sh logs/queues/gepa_pilot_search.txt 4 > logs/queue_pods_gepa_pilot_search.log 2>&1
for f in $(awk '{print $1}' logs/queues/gepa_pilot_search.txt); do grep -q "^FH2CMD POD DONE" $f || { echo "GEPA PILOT FAILED at $f"; exit 1; }; done
bash scripts/queue_pods2.sh logs/queues/gepa_pilot_final.txt 4 > logs/queue_pods_gepa_pilot_final.log 2>&1
echo "GEPA PILOT DONE $(date -u)"
