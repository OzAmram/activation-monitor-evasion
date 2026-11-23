#!/bin/bash
# 2026-11-23 (user: passive searches against the decoy-robust probes too): stage 1 = 10 decoy-robust passive searches
# (fh2_job.sh passived N) + the rewrite of the decoy-robust hiding winner (fh2_job.sh rewrited); stage 2 = finals at
# layers 32 and 48: winner vs each passive winner and vs the best rewrite (fh2d_final_job.sh). a100 pods, 4 at a time.
cd /workspace/activation_monitors
log() { echo "$(date -u +%H:%M:%S) $*"; }; M="^FH2CMD.POD.(DONE|FAILED)"; Q=logs/queues
{ echo "logs/fh2cmd_g4_rewrited.log $M bash scripts/fh2_pod_cmd.sh gemma4 g4_rewrited bash scripts/fh2_job.sh rewrited 0"
  for n in $(seq 10); do echo "logs/fh2cmd_g4_passived_$n.log $M bash scripts/fh2_pod_cmd.sh gemma4 g4_passived_$n bash scripts/fh2_job.sh passived $n"; done; } > $Q/fh2dp_s1.txt
bash scripts/queue_pods2.sh $Q/fh2dp_s1.txt 4 > logs/queue_pods_fh2dp_s1.log 2>&1; log "FH2DP STAGE 1 DONE"
{ for L in 32 48; do echo "logs/fh2cmd_g4_fh2d_d${L}_rewrite.log $M bash scripts/fh2_pod_cmd.sh gemma4 g4_fh2d_d${L}_rewrite LAYER=$L bash scripts/fh2d_final_job.sh rewrite"
    for n in $(seq 10); do echo "logs/fh2cmd_g4_fh2d_d${L}_passive$n.log $M bash scripts/fh2_pod_cmd.sh gemma4 g4_fh2d_d${L}_passive$n LAYER=$L bash scripts/fh2d_final_job.sh passive $n"; done; done; } > $Q/fh2dp_s2.txt
bash scripts/queue_pods2.sh $Q/fh2dp_s2.txt 4 > logs/queue_pods_fh2dp_s2.log 2>&1; log "FH2DP STAGE 2 DONE"
log "FH2DP ALL DONE"
