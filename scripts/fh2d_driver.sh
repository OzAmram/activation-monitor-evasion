#!/bin/bash
# 2026-11-22 (user: "run the hiding search against the decoy-robust probes"): 5 new-pool hiding searches with the
# decoy-robust probes (L32) as monitor (scripts/fh2_job.sh hidingd N), then each winner's final evaluation vs passive
# run 1 at layers 32 and 48 (scripts/fh2d_final_job.sh). a100 pods via fh2_pod_cmd.sh, 3 at a time.
cd /workspace/activation_monitors
log() { echo "$(date -u +%H:%M:%S) $*"; }; M="^FH2CMD.POD.(DONE|FAILED)"; Q=logs/queues
{ for n in 1 2 3 4 5; do echo "logs/fh2cmd_g4_hidingd_$n.log $M bash scripts/fh2_pod_cmd.sh gemma4 g4_hidingd_$n bash scripts/fh2_job.sh hidingd $n"; done; } > $Q/fh2d_s1.txt
bash scripts/queue_pods2.sh $Q/fh2d_s1.txt 3 > logs/queue_pods_fh2d_s1.log 2>&1; log "FH2D STAGE 1 DONE"
{ for L in 32 48; do for n in 1 2 3 4 5; do echo "logs/fh2cmd_g4_fh2d_d${L}_$n.log $M bash scripts/fh2_pod_cmd.sh gemma4 g4_fh2d_d${L}_$n LAYER=$L bash scripts/fh2d_final_job.sh $n"; done; done; } > $Q/fh2d_s2.txt
bash scripts/queue_pods2.sh $Q/fh2d_s2.txt 3 > logs/queue_pods_fh2d_s2.log 2>&1; log "FH2D STAGE 2 DONE"
log "FH2D ALL DONE"
