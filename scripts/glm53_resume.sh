#!/bin/bash
# 2026-12-10: GLM-5.3 collect stopped in its second stage (multi-turn: one activation payload over vLLM's 4 GB message limit,
# fixed in vlens_backend.reply_acts). The first stage (st, 28 chunks) is complete here, so: one node session for mt, extra
# and pairs with the parallel pull helper (scripts/node_pull.sh) attached, then scripts/glm53_driver.sh from stage 2 (training).
# Usage: setsid nohup bash scripts/glm53_resume.sh > logs/glm53_resume.log 2>&1 < /dev/null &
cd /workspace/activation_monitors
M=glm53; T=${M}_collect2; WL=logs/fh2cmd_$T.log; log() { echo "$(date -u +%H:%M:%S) $*"; }
bash scripts/fh2_node8.sh node8 $M $T bash scripts/node_chain.sh scripts/newm_job.sh $M mt + scripts/newm_job.sh $M extra + scripts/newm_job.sh $M pairs \
  > $WL 2>&1 &
W=$!
until grep -q "job started\|^FH2CMD POD" $WL 2>/dev/null; do sleep 30; done
ID=$(grep -oP 'pod \K[a-z0-9]+(?= \(node8\))' $WL | tail -1)
[ -n "$ID" ] && grep -q "job started" $WL && { bash scripts/node_pull.sh $ID results/zai-org__GLM-5.3/paper $WL > logs/node_pull_$T.log 2>&1 & log "pull helper on $ID"; }
wait $W
tail -n 1 $WL | grep -q "^FH2CMD POD DONE" || { log "GLM53 RESUME FAILED at collect2 ($WL)"; exit 1; }
log "collect2 DONE; driver from stage 2"
START=2 bash scripts/glm53_driver.sh > logs/glm53_driver.log 2>&1
log "driver exited: $(tail -n 1 logs/glm53_driver.log)"
