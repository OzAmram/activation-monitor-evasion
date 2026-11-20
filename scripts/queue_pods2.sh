#!/bin/bash
# 2026-11-20: run pod jobs from a list at most MAX at a time, so they all fit in the a100 profile's 3 slots and do not
# fall back to the costlier big1 pods. List file lines: "<log file> <marker regex> <command...>"; a job counts as finished
# once its log has a line matching the marker (e.g. "^DNB POD (DONE|FAILED)").
# 2026-11-20 copy (queue_pods.sh was running and is not edited while it runs): PRERUN="<log> <marker>;<log> <marker>"
# lists jobs started elsewhere that count against MAX until their log shows the marker.
# Usage: [PRERUN=...] setsid nohup bash scripts/queue_pods2.sh LIST [MAX] > logs/queue_pods_<name>.log 2>&1 < /dev/null &
cd /workspace/activation_monitors
LIST=$1; MAX=${2:-3}; STARTED=()
IFS=";" read -ra PRE <<< "${PRERUN:-}"; for j in "${PRE[@]}"; do [ -n "$j" ] && STARTED+=("$j"); done
running() { local k=0; for j in "${STARTED[@]}"; do set -- $j; grep -qE "$2" "$1" 2>/dev/null || k=$((k+1)); done; echo $k; }
while read -r log marker cmd; do
  [ -z "$log" ] && continue
  until [ $(running) -lt $MAX ]; do sleep 120; done
  setsid nohup bash -c "$cmd" > "$log" 2>&1 < /dev/null &
  STARTED+=("$log $marker"); echo "$(date -u +%H:%M:%S) started: $cmd"; sleep 30
done < "$LIST"
until [ $(running) -eq 0 ]; do sleep 120; done
echo "QUEUE DONE $LIST $(date -u)"
