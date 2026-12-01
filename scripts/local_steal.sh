#!/bin/bash
# 2026-12-01 (autonomous; local A100 idle while a model's pod jobs wait for a free a100 slot): every 5 minutes, if no
# local job is running, take one job of MODEL that is still waiting for a pod (its wrapper log's last line is
# "attempt N: no pod" and it has no "job started"), stop that wrapper (no pod is held yet, so nothing to stop), and run
# the same command locally into the same log, ending with the wrapper's own DONE/FAILED marker so the queue and driver
# see it finish as usual. Stops when DRIVER_LOG shows "ALL DONE" or "FAILED".
# Usage: setsid nohup bash scripts/local_steal.sh MODEL > logs/local_steal_MODEL.log 2>&1 < /dev/null &
cd /workspace/activation_monitors; M=$1; DL=logs/newm_$M.log
log() { echo "$(date -u +%H:%M:%S) $*"; }
while ! grep -qE "ALL DONE|FAILED at|BUDGET STOP" $DL; do
  for f in $(ls logs/fh2cmd_${M}_*.log 2>/dev/null | grep -vE "_job|quotafail|podwait"); do
    grep -q "job started" $f && continue; grep -qE "^FH2CMD POD (DONE|FAILED)" $f && continue
    tail -n 1 $f | grep -q "no pod" || continue
    T=$(basename $f .log); T=${T#fh2cmd_}
    P=$(ps -eo pid,args | grep -E "^ *[0-9]+ bash scripts/fh2_pod3.sh a100 $M $T " | awk '{print $1}')
    [ -z "$P" ] && continue
    CMD=$(ps -o args= -p $P | sed "s|^bash scripts/fh2_pod3.sh a100 $M $T ||")
    kill $P; sleep 3
    log "taking $T locally: $CMD"
    echo "$(date -u +%H:%M:%S) running locally instead of on a pod (scripts/local_steal.sh)" >> $f
    flock logs/.bx_gpu.lock bash -c "$CMD" > logs/fh2cmd_${T}_job.log 2>&1 && echo "FH2CMD POD DONE $T" >> $f || echo "FH2CMD POD FAILED $T" >> $f
    log "$T finished: $(tail -n 1 $f)"
    break
  done
  sleep 300
done
log "driver finished; stopping"
