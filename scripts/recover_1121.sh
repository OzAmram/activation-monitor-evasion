#!/bin/bash
# 2026-11-21: rerun the overnight (scripts/overnight_1120.sh) jobs that failed only because their pod was unreachable
# (one host timed out on every pod; one host-key failure), now that the wrappers retry another pod. Same stages:
#   1. Gemma finals pair5, passive9, rewrite + 9B hiding 2,4,5 + 9B passive 1,2,3
#   2. 9B rewrites   3. all 9B finals (x and d probes)
# Usage: setsid nohup bash scripts/recover_1121.sh > logs/recover_1121.log 2>&1 < /dev/null &
cd /workspace/activation_monitors
log() { echo "$(date -u +%H:%M:%S) $*"; }
Q=logs/queues; M="^FH2CMD.POD.(DONE|FAILED)"; MM="^FH2M.POD.(DONE|FAILED)"
for f in logs/fh2cmd_g4_x_pair5 logs/fh2cmd_g4_x_passive9 logs/fh2cmd_g4_x_rewrite logs/fh2m_pod_cham9b_hiding_{2,4,5} logs/fh2m_pod_cham9b_passive_{1,2,3} logs/fh2m_pod_cham9b_rewrite_0; do
  [ -e $f.log ] && mv $f.log ${f}_unreachable_20261121.log; done
for f in logs/fh2cmd_9b_*.log; do case $f in *_job.log|*_unreachable_*) ;; *) mv $f ${f%.log}_failed_20261121.log;; esac; done
{ echo "logs/fh2cmd_g4_x_pair5.log $M bash scripts/fh2_pod_cmd.sh gemma4 g4_x_pair5 bash scripts/fh2_final_job.sh gemma4 x pair 5"
  echo "logs/fh2cmd_g4_x_passive9.log $M bash scripts/fh2_pod_cmd.sh gemma4 g4_x_passive9 bash scripts/fh2_final_job.sh gemma4 x passive 9"
  echo "logs/fh2cmd_g4_x_rewrite.log $M bash scripts/fh2_pod_cmd.sh gemma4 g4_x_rewrite bash scripts/fh2_final_job.sh gemma4 x rewrite"
  for i in 2 4 5; do echo "logs/fh2m_pod_cham9b_hiding_$i.log $MM bash scripts/fh2m_pod_run.sh cham9b hiding $i"; done
  for i in 1 2 3; do echo "logs/fh2m_pod_cham9b_passive_$i.log $MM bash scripts/fh2m_pod_run.sh cham9b passive $i"; done
} > $Q/recover_1121_s1.txt
bash scripts/queue_pods2.sh $Q/recover_1121_s1.txt 3 > logs/queue_pods_recover_s1.log 2>&1; log "RECOVER STAGE 1 DONE"
echo "logs/fh2m_pod_cham9b_rewrite_0.log $MM bash scripts/fh2m_pod_run.sh cham9b rewrite 0" > $Q/recover_1121_s2.txt
bash scripts/queue_pods2.sh $Q/recover_1121_s2.txt 1 > logs/queue_pods_recover_s2.log 2>&1; log "RECOVER STAGE 2 DONE"
{ for p in x d; do
    for i in 1 2 3 4 5; do echo "logs/fh2cmd_9b_${p}_pair$i.log $M bash scripts/fh2_pod_cmd.sh cham9b 9b_${p}_pair$i bash scripts/fh2_final_job.sh cham9b $p pair $i"; done
    for i in 6 7 8 9 10; do echo "logs/fh2cmd_9b_${p}_passive$i.log $M bash scripts/fh2_pod_cmd.sh cham9b 9b_${p}_passive$i bash scripts/fh2_final_job.sh cham9b $p passive $i"; done
    echo "logs/fh2cmd_9b_${p}_rewrite.log $M bash scripts/fh2_pod_cmd.sh cham9b 9b_${p}_rewrite bash scripts/fh2_final_job.sh cham9b $p rewrite"
  done; } > $Q/recover_1121_s3.txt
bash scripts/queue_pods2.sh $Q/recover_1121_s3.txt 3 > logs/queue_pods_recover_s3.log 2>&1; log "RECOVER STAGE 3 DONE"
log "RECOVER DONE"
