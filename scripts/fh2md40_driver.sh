#!/bin/bash
# 2026-11-25 (user: "rerun Qwen's decoy-robust procedure at layer 40"): the decoy-robust procedure of scripts/fh2md_driver2.sh
# with the decoy-robust probes read at DL (layer 40 for Qwen, chosen under the copy protocol by
# scripts/report/select_layer_copy.py), every job run as "DL=<layer> bash ..." so outputs go to *_fh2d<DL>_* and the
# layer-32 results stay untouched. Stages: 5 hiding + 10 passive searches; rewrite of the hiding winner; finals with d
# (at DL) and x (extra positives at their selected layer, reference) probes.
# Usage: setsid nohup bash scripts/fh2md40_driver.sh MODEL PROFILE MAX DL > logs/fh2md40_MODEL.log 2>&1 < /dev/null &
cd /workspace/activation_monitors
M=$1; PR=$2; MX=$3; DL=$4; T=fh2d$DL; log() { echo "$(date -u +%H:%M:%S) $*"; }; MK="^FH2CMD.POD.(DONE|FAILED)"; Q=logs/queues
source scripts/bx_models.sh; bx_model $M
log "$M on $PR, decoy-robust probes at layer $DL (tag $T)"
W="bash scripts/fh2_pod3.sh $PR $M"
{ for n in 1 2 3 4 5; do echo "logs/fh2cmd_${M}_${T}_hiding_$n.log $MK $W ${M}_${T}_hiding_$n DL=$DL bash scripts/fh2m_job.sh $M hidingd $n"; done
  for n in $(seq 10); do echo "logs/fh2cmd_${M}_${T}_passive_$n.log $MK $W ${M}_${T}_passive_$n DL=$DL bash scripts/fh2m_job.sh $M passived $n"; done; } > $Q/${T}_${M}_s1.txt
bash scripts/queue_pods2.sh $Q/${T}_${M}_s1.txt $MX > logs/queue_pods_${T}_${M}_s1.log 2>&1; log "$T $M STAGE 1 DONE"
echo "logs/fh2cmd_${M}_${T}_rewrite.log $MK $W ${M}_${T}_rewrite DL=$DL bash scripts/fh2m_job.sh $M rewrited 0" > $Q/${T}_${M}_s2.txt
bash scripts/queue_pods2.sh $Q/${T}_${M}_s2.txt 1 > logs/queue_pods_${T}_${M}_s2.log 2>&1; log "$T $M STAGE 2 DONE"
has() { python3 -c "import json,sys; b=json.load(open('$SR/search_control3_probes_${T}_$1/result.json'))['best']; sys.exit(0 if b else 1)" 2>/dev/null; }
{ for p in d x; do
    for n in 1 2 3 4 5; do
      if has $n; then echo "logs/fh2cmd_${M}_${T}_${p}_pair$n.log $MK $W ${M}_${T}_${p}_pair$n DL=$DL bash scripts/fh2md_final_job.sh $M $p pair $n"
      else echo "logs/fh2cmd_${M}_${T}_${p}_hiding$n.log $MK $W ${M}_${T}_${p}_hiding$n DL=$DL bash scripts/fh2md_final_job.sh $M $p hiding $n"; fi; done
    for n in 6 7 8 9 10; do has $n && echo "logs/fh2cmd_${M}_${T}_${p}_passive$n.log $MK $W ${M}_${T}_${p}_passive$n DL=$DL bash scripts/fh2md_final_job.sh $M $p passive $n"; done
    echo "logs/fh2cmd_${M}_${T}_${p}_rewrite.log $MK $W ${M}_${T}_${p}_rewrite DL=$DL bash scripts/fh2md_final_job.sh $M $p rewrite"
  done; } > $Q/${T}_${M}_s3.txt
bash scripts/queue_pods2.sh $Q/${T}_${M}_s3.txt $MX > logs/queue_pods_${T}_${M}_s3.log 2>&1; log "$T $M STAGE 3 DONE"
log "$T $M ALL DONE"
