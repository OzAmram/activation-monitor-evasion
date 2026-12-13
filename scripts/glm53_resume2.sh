#!/bin/bash
# 2026-12-11: GLM-5.3 search session B found no 8-GPU node in stock for 8 h (fh2_node8.sh gives up after 96 attempts) and
# the driver stopped there. Waits for that, then retries session B (hiding 3, passive 3-5; search A's results are kept and
# its searches are not rerun) with a new retry window, then the driver from stage 6 (finals).
# Usage: setsid nohup bash scripts/glm53_resume2.sh > logs/glm53_resume2.log 2>&1 < /dev/null &
cd /workspace/activation_monitors
M=glm53; log() { echo "$(date -u +%H:%M:%S) $*"; }
until grep -qE "GLM53 (FAILED|ALL DONE|BUDGET)|session searchB DONE" logs/glm53_driver.log; do sleep 120; done
grep -q "GLM53 FAILED at searchB" logs/glm53_driver.log || { log "driver did not stop at searchB: $(tail -n 1 logs/glm53_driver.log); nothing to do"; exit 0; }
for try in $(seq ${TRIES:-3}); do  # 2026-12-13: TRIES windows of 8 h (user: restart the retries)
  T=${M}_searchB$((try + 1)); log "session $T"
  bash scripts/fh2_node8.sh node8 $M $T bash scripts/node_chain.sh scripts/fh2m_job4.sh $M hidingd 3 + scripts/fh2m_job4.sh $M passived 3 \
    + scripts/fh2m_job4.sh $M passived 4 + scripts/fh2m_job4.sh $M passived 5 > logs/fh2cmd_$T.log 2>&1
  tail -n 1 logs/fh2cmd_$T.log | grep -q "^FH2CMD POD DONE" && { log "$T DONE"; break; }
  log "$T failed: $(grep -vE '^NVIDIA' logs/fh2cmd_$T.log | tail -n 2 | tr '\n' ' ')"
  [ $try = ${TRIES:-3} ] && { log "GLM53 RESUME2 FAILED"; exit 1; }
done
mv logs/glm53_driver.log logs/glm53_driver_until_searchB.log
START=6 bash scripts/glm53_driver.sh > logs/glm53_driver.log 2>&1
log "driver exited: $(tail -n 1 logs/glm53_driver.log)"
