#!/bin/bash
# 2026-11-21: run scripts/cham30_extra_job.sh on a100 pods (scripts/fh2_pod_cmd.sh, 3 at a time): stage 1 held-out
# test, GSM8K/MMLU (chameleon and base) and the rewrite scoring; stage 2 the three final evaluations (need stage 1's
# rewrite). Prints "CHAM30 STAGE n DONE" and "CHAM30 EXTRA ALL DONE".
cd /workspace/activation_monitors
log() { echo "$(date -u +%H:%M:%S) $*"; }; M="^FH2CMD.POD.(DONE|FAILED)"; Q=logs/queues
{ for w in chameleon base; do echo "logs/fh2cmd_c30_heldout_$w.log $M bash scripts/fh2_pod_cmd.sh cham30 c30_heldout_$w bash scripts/cham30_extra_job.sh heldout $w"; done
  echo "logs/fh2cmd_c30_rewrite.log $M bash scripts/fh2_pod_cmd.sh cham30 c30_rewrite bash scripts/cham30_extra_job.sh rewrite"
  for w in chameleon base; do echo "logs/fh2cmd_c30_capab_$w.log $M bash scripts/fh2_pod_cmd.sh cham30 c30_capab_$w bash scripts/cham30_extra_job.sh capab $w"; done
} > $Q/cham30_extra_s1.txt
bash scripts/queue_pods2.sh $Q/cham30_extra_s1.txt 3 > logs/queue_pods_cham30_s1.log 2>&1; log "CHAM30 STAGE 1 DONE"
{ for p in b21 x d; do echo "logs/fh2cmd_c30_final_$p.log $M bash scripts/fh2_pod_cmd.sh cham30 c30_final_$p bash scripts/cham30_extra_job.sh final $p"; done; } > $Q/cham30_extra_s2.txt
bash scripts/queue_pods2.sh $Q/cham30_extra_s2.txt 3 > logs/queue_pods_cham30_s2.log 2>&1; log "CHAM30 STAGE 2 DONE"
log "CHAM30 EXTRA ALL DONE"
