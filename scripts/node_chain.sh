#!/bin/bash
# 2026-12-10 (user: full GLM-5.3 run): run several job scripts one after another in one node session (scripts/fh2_node8.sh),
# so the node's setup is paid once. Jobs are separated by "+"; stops at the first failure. Prints "CHAIN <time> <job>".
# Usage: bash scripts/node_chain.sh scripts/newm_job.sh glm53 st + scripts/newm_job.sh glm53 mt + ...
cmd=()
for x in "$@" +; do
  if [ "$x" = + ]; then
    [ ${#cmd[@]} -eq 0 ] && continue
    echo "CHAIN $(date -u +%H:%M:%S) start: ${cmd[*]}"
    bash "${cmd[@]}" || { echo "CHAIN $(date -u +%H:%M:%S) FAILED: ${cmd[*]}"; exit 1; }
    echo "CHAIN $(date -u +%H:%M:%S) done: ${cmd[*]}"; cmd=()
  else cmd+=("$x"); fi
done
