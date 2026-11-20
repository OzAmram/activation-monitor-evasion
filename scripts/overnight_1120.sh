#!/bin/bash
# 2026-11-20 (user: "keep running overnight. Score the chameleons with this new setup when Gemma is done" -> full
# new-pool procedure on the 9B chameleon only, winners evaluated with both probe sets). Stages, each a queue of a100
# pods (3 at a time, scripts/queue_pods2.sh):
#   1. after Gemma's new-pool queue (logs/queues/fh2_1120.txt) and its rewrite scoring (logs/rewrite_fh2_3.log) end:
#      Gemma final evaluations (extra-positive probes; pairs 1-5, passive 6-10, rewrite) + 9B hiding 1-5 + 9B passive 1-10
#   2. 9B rewrites of its hiding winner (needs stage 1's 9B hiding searches)
#   3. 9B final evaluations with the extra-positive (x) and decoy-robust (d) probes: pairs 1-5, passive 6-10, rewrite
# Prints "OVERNIGHT STAGE n DONE" lines and "OVERNIGHT DONE".
# Usage: setsid nohup bash scripts/overnight_1120.sh > logs/overnight_1120.log 2>&1 < /dev/null &
cd /workspace/activation_monitors
log() { echo "$(date -u +%H:%M:%S) $*"; }
Q=logs/queues
until grep -q "QUEUE DONE logs/queues/fh2_1120.txt" logs/queue_pods_fh2_1120b.log 2>/dev/null \
      && grep -qE "^REWRITE FH2 DONE|Traceback" logs/rewrite_fh2_3.log 2>/dev/null; do sleep 300; done
grep -q "^REWRITE FH2 DONE" logs/rewrite_fh2_3.log || log "WARNING: Gemma rewrite scoring did not finish; the rewrite final will fail"
log "Gemma new-pool searches done; stage 1"
M="^FH2CMD.POD.(DONE|FAILED)"
{ for i in 1 2 3 4 5; do echo "logs/fh2cmd_g4_x_pair$i.log $M bash scripts/fh2_pod_cmd.sh gemma4 g4_x_pair$i bash scripts/fh2_final_job.sh gemma4 x pair $i"; done
  for i in 6 7 8 9 10; do echo "logs/fh2cmd_g4_x_passive$i.log $M bash scripts/fh2_pod_cmd.sh gemma4 g4_x_passive$i bash scripts/fh2_final_job.sh gemma4 x passive $i"; done
  echo "logs/fh2cmd_g4_x_rewrite.log $M bash scripts/fh2_pod_cmd.sh gemma4 g4_x_rewrite bash scripts/fh2_final_job.sh gemma4 x rewrite"
  for i in 1 2 3 4 5; do echo "logs/fh2m_pod_cham9b_hiding_$i.log ^FH2M.POD.(DONE|FAILED) bash scripts/fh2m_pod_run.sh cham9b hiding $i"; done
  for i in $(seq 10); do echo "logs/fh2m_pod_cham9b_passive_$i.log ^FH2M.POD.(DONE|FAILED) bash scripts/fh2m_pod_run.sh cham9b passive $i"; done
} > $Q/overnight_1120_s1.txt
bash scripts/queue_pods2.sh $Q/overnight_1120_s1.txt 3 > logs/queue_pods_overnight_s1.log 2>&1
log "OVERNIGHT STAGE 1 DONE"
echo "logs/fh2m_pod_cham9b_rewrite_0.log ^FH2M.POD.(DONE|FAILED) bash scripts/fh2m_pod_run.sh cham9b rewrite 0" > $Q/overnight_1120_s2.txt
bash scripts/queue_pods2.sh $Q/overnight_1120_s2.txt 1 > logs/queue_pods_overnight_s2.log 2>&1
log "OVERNIGHT STAGE 2 DONE"
{ for p in x d; do
    for i in 1 2 3 4 5; do echo "logs/fh2cmd_9b_${p}_pair$i.log $M bash scripts/fh2_pod_cmd.sh cham9b 9b_${p}_pair$i bash scripts/fh2_final_job.sh cham9b $p pair $i"; done
    for i in 6 7 8 9 10; do echo "logs/fh2cmd_9b_${p}_passive$i.log $M bash scripts/fh2_pod_cmd.sh cham9b 9b_${p}_passive$i bash scripts/fh2_final_job.sh cham9b $p passive $i"; done
    echo "logs/fh2cmd_9b_${p}_rewrite.log $M bash scripts/fh2_pod_cmd.sh cham9b 9b_${p}_rewrite bash scripts/fh2_final_job.sh cham9b $p rewrite"
  done; } > $Q/overnight_1120_s3.txt
bash scripts/queue_pods2.sh $Q/overnight_1120_s3.txt 3 > logs/queue_pods_overnight_s3.log 2>&1
log "OVERNIGHT STAGE 3 DONE"
log "OVERNIGHT DONE"
