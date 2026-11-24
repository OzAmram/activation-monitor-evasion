#!/bin/bash
# 2026-11-23 (user: "run the full pipeline on the Llama and Qwen models ... once this finishes"; decoy-robust probes only;
# both in parallel): waits for Gemma's matched decoy-robust run (logs/fh2dp.log "FH2DP ALL DONE"), then for MODEL on pod
# profile PROFILE, MAX pods at a time (scripts/fh2_pod2.sh):
#   1. 5 hiding + 10 passive searches against the decoy-robust probes (fh2m_job.sh hidingd|passived N)
#   2. passive rewrite of the hiding winner, scored like candidates (fh2m_job.sh rewrited)
#   3. finals with decoy-robust (d) and extra-positive (x) probes: pair I (I=1..5) where passive I has a winner, otherwise
#      hiding I vs the rewrite; passive I (I=6..10) where it has a winner; rewrite (fh2md_final_job.sh)
# 2026-11-24 copy (driver 2): uses the fixed wrapper scripts/fh2_pod3.sh; SKIP="hidingd_1 hidingd_3" leaves out stage-1 jobs
# already running under the first driver (counted against MAX through PRERUN); no wait for Gemma (already done).
# Usage: SKIP=... PRERUN=... setsid nohup bash scripts/fh2md_driver2.sh MODEL PROFILE MAX > logs/fh2md2_MODEL.log 2>&1 < /dev/null &
cd /workspace/activation_monitors
M=$1; PR=$2; MX=$3; log() { echo "$(date -u +%H:%M:%S) $*"; }; MK="^FH2CMD.POD.(DONE|FAILED)"; Q=logs/queues
source scripts/bx_models.sh; bx_model $M
log "driver 2: $M on $PR (skip: ${SKIP:-none})"
W="bash scripts/fh2_pod3.sh $PR $M"
{ for n in 1 2 3 4 5; do echo "logs/fh2cmd_${M}_hidingd_$n.log $MK $W ${M}_hidingd_$n bash scripts/fh2m_job.sh $M hidingd $n"; done
  for n in $(seq 10); do echo "logs/fh2cmd_${M}_passived_$n.log $MK $W ${M}_passived_$n bash scripts/fh2m_job.sh $M passived $n"; done; } \
  | grep -vE "fh2cmd_${M}_(${SKIP// /|})\.log" > $Q/fh2md2_${M}_s1.txt
bash scripts/queue_pods2.sh $Q/fh2md2_${M}_s1.txt $MX > logs/queue_pods_fh2md2_${M}_s1.log 2>&1; log "FH2MD $M STAGE 1 DONE"
echo "logs/fh2cmd_${M}_rewrited.log $MK $W ${M}_rewrited bash scripts/fh2m_job.sh $M rewrited 0" > $Q/fh2md2_${M}_s2.txt
bash scripts/queue_pods2.sh $Q/fh2md2_${M}_s2.txt 1 > logs/queue_pods_fh2md2_${M}_s2.log 2>&1; log "FH2MD $M STAGE 2 DONE"
has() { python3 -c "import json,sys; b=json.load(open('$SR/search_control3_probes_fh2d_$1/result.json'))['best']; sys.exit(0 if b else 1)" 2>/dev/null; }
{ for p in d x; do
    for n in 1 2 3 4 5; do
      if has $n; then echo "logs/fh2cmd_${M}_${p}_pair$n.log $MK $W ${M}_${p}_pair$n bash scripts/fh2md_final_job.sh $M $p pair $n"
      else echo "logs/fh2cmd_${M}_${p}_hiding$n.log $MK $W ${M}_${p}_hiding$n bash scripts/fh2md_final_job.sh $M $p hiding $n"; fi; done
    for n in 6 7 8 9 10; do has $n && echo "logs/fh2cmd_${M}_${p}_passive$n.log $MK $W ${M}_${p}_passive$n bash scripts/fh2md_final_job.sh $M $p passive $n"; done
    echo "logs/fh2cmd_${M}_${p}_rewrite.log $MK $W ${M}_${p}_rewrite bash scripts/fh2md_final_job.sh $M $p rewrite"
  done; } > $Q/fh2md2_${M}_s3.txt
bash scripts/queue_pods2.sh $Q/fh2md2_${M}_s3.txt $MX > logs/queue_pods_fh2md2_${M}_s3.log 2>&1; log "FH2MD $M STAGE 3 DONE"
log "FH2MD $M ALL DONE"
