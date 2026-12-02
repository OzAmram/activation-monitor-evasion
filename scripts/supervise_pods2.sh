#!/bin/bash
# 2026-11-21 (user: "put watchers to check on these jobs so they don't sit dead again like last time"). Every 5 minutes,
# for every job line ("<log> <marker regex> <command...>") of the queue lists given (re-read each round, so lists a
# driver writes later are picked up), once the job has been started (its log exists):
#   - log ends FAILED and the job never started on the pod (no "job started" line: no pod, unreachable, setup error)
#       -> relaunch the same command (old log kept as <log>.tryN), at most 3 relaunches per job   [RETRY / GAVE UP]
#   - log ends FAILED after "job started" (a real job error) -> no automatic retry                [NEEDS ATTENTION]
#   - no DONE/FAILED line and no live process running the command                                [DIED]
#   - no DONE/FAILED line and the log unchanged for 45 minutes                                    [STALLED] (once per job)
# Events go to logs/supervisor.log. Stops when every list's jobs have a final DONE line (or after 48 h).
# 2026-12-02 copy: also relaunches a job whose wrapper reported JOB DIED (pod restarted under it; scripts/fh2_pod5.sh).
# Usage: setsid nohup bash scripts/supervise_pods2.sh LIST... > logs/supervisor.log 2>&1 < /dev/null &
cd /workspace/activation_monitors
log() { echo "$(date -u +%H:%M:%S) $*"; }
declare -A TRIES STALL
log "supervising: $*"
for round in $(seq 576); do
  pending=0
  for L in "$@"; do
    [ -e "$L" ] || { pending=1; continue; }
    while read -r jl marker cmd; do
      [ -z "$jl" ] && continue
      [ -e "$jl" ] || { pending=1; continue; }
      last=$(grep -aE "$marker" "$jl" | tail -1)
      case "$last" in
        *DONE*) continue;;
        *FAILED*)
          if grep -aq "job started" "$jl" && ! grep -aq "JOB DIED" "$jl"; then  # 2026-12-02: a job killed by a pod restart is retried
            [ -z "${TRIES[$jl]}" ] && { log "NEEDS ATTENTION: $jl failed after the job started: $(grep -av 'it/s' "$jl" | tail -2 | tr '\n' ' ' | cut -c1-200)"; TRIES[$jl]=x; }
            continue
          fi
          n=${TRIES[$jl]:-0}; [ "$n" = x ] && continue
          if [ "$n" -ge 3 ]; then log "GAVE UP: $jl (3 relaunches)"; TRIES[$jl]=x; continue; fi
          n=$((n + 1)); TRIES[$jl]=$n; mv "$jl" "$jl.try$n"
          setsid nohup bash -c "$cmd" > "$jl" 2>&1 < /dev/null &
          log "RETRY $n: $jl ($(tail -3 "$jl.try$n" | grep -v FAILED | tail -1 | cut -c1-120))"; pending=1;;
        *)
          pending=1
          key=$(echo "$cmd" | cut -c1-200)
          if ! ps -eo args | grep -F -- "$key" | grep -vq "grep -F"; then
            [ -z "${STALL[$jl]}" ] && { log "DIED: $jl has no DONE/FAILED line and no process"; STALL[$jl]=died; }
          elif [ $(( $(date +%s) - $(stat -c %Y "$jl") )) -gt 2700 ] && [ -z "${STALL[$jl]}" ]; then
            log "STALLED: $jl unchanged for $(( ($(date +%s) - $(stat -c %Y "$jl")) / 60 )) min: $(tail -1 "$jl" | cut -c1-150)"; STALL[$jl]=1
          fi;;
      esac
    done < "$L"
  done
  [ $pending = 0 ] && { log "SUPERVISOR DONE: all jobs finished"; exit 0; }
  sleep 300
done
log "SUPERVISOR STOPPED after 48 h"
