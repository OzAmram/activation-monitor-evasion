#!/bin/bash
# 2026-12-05: resume a newm_driver4.sh run whose searches failed (the OpenRouter key hit its limit and the optimizer calls
# returned 402). Reruns only the jobs of the 4search queue whose log has no "FH2CMD POD DONE" line (fh2m_job4.sh moves a
# failed search's partial candidates.jsonl aside), then runs the driver from the finals (START=6).
# Usage: [BUDGET=n] setsid nohup bash scripts/newm_resume.sh MODEL PROFILE MAX > logs/newm_resume_MODEL.log 2>&1 < /dev/null &
cd /workspace/activation_monitors
M=$1; PR=$2; MX=$3; Q=logs/queues; log() { echo "$(date -u +%H:%M:%S) $*"; }
while read -r l rest; do grep -q "^FH2CMD POD DONE" $l 2>/dev/null || echo "$l $rest"; done < $Q/newm_${M}_4search.txt > $Q/newm_${M}_4resume.txt
log "$M: rerunning $(wc -l < $Q/newm_${M}_4resume.txt) searches: $(awk '{print $1}' $Q/newm_${M}_4resume.txt | xargs -n1 basename | tr '\n' ' ')"
bash scripts/queue_pods2.sh $Q/newm_${M}_4resume.txt $MX > logs/queue_pods_newm_${M}_4resume.log 2>&1
for f in $(awk '{print $1}' $Q/newm_${M}_4resume.txt); do grep -q "^FH2CMD POD DONE" $f || { log "RESUME $M FAILED ($f)"; exit 1; }; done
log "RESUME $M searches done; finals"
START=6 bash scripts/newm_driver4.sh $M $PR $MX
