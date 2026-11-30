#!/bin/bash
# 2026-11-30 (autonomous; user: more models from Kowalski et al. arXiv:2608.21664 that fit one A100): a new model end to
# end on pods of PROFILE, at most MAX at a time per stage (scripts/queue_pods2.sh), decoy-robust probes only:
#   1. single-turn text (scripts/newm_job.sh st)                      pod with the shared volume (scripts/fh2_pod4.sh REQVOL=1)
#   2. multi-turn, extra bridge and paired-concept text (mt, extra, pairs) in parallel, same kind of pod
#   3. probe training (train), then copy-protocol layer choice (layer), same kind of pod
#   4. the decoy-robust new-question procedure as for Qwen / Llama (scripts/fh2md_driver2.sh): 5 hiding + 10 passive searches
#      (fh2m_job.sh hidingd|passived), rewrite of the hiding winner (rewrited), finals with the decoy-robust probes only
#      (fh2md_final_job.sh d pair|hiding|passive|rewrite); these run in copy mode too (scripts/fh2_pod3.sh)
# Stops at the first failed stage (the supervisor relaunches jobs that failed before starting).
# Usage: setsid nohup bash scripts/newm_driver.sh MODEL PROFILE MAX > logs/newm_MODEL.log 2>&1 < /dev/null &
cd /workspace/activation_monitors
M=$1; PR=$2; MX=$3; log() { echo "$(date -u +%H:%M:%S) $*"; }; MK="^FH2CMD.POD.(DONE|FAILED)"; Q=logs/queues
source scripts/bx_models.sh; bx_model $M || exit 1
V="env REQVOL=1 bash scripts/fh2_pod4.sh $PR $M"; W="bash scripts/fh2_pod3.sh $PR $M"
run() {  # stage name, then queue lines on stdin; fails the driver if a job did not end DONE
  local s=$1; cat > $Q/newm_${M}_$s.txt
  bash scripts/queue_pods2.sh $Q/newm_${M}_$s.txt $MX > logs/queue_pods_newm_${M}_$s.log 2>&1
  for f in $(awk '{print $1}' $Q/newm_${M}_$s.txt); do grep -q "^FH2CMD POD DONE" $f || { log "NEWM $M FAILED at $s ($f)"; exit 1; }; done
  log "NEWM $M STAGE $s DONE"; }
log "$M on $PR (max $MX pods): $C, layers $LAYERS"
echo "logs/fh2cmd_${M}_st.log $MK $V ${M}_st bash scripts/newm_job.sh $M st" | run 1st
for p in mt extra pairs; do echo "logs/fh2cmd_${M}_$p.log $MK $V ${M}_$p bash scripts/newm_job.sh $M $p"; done | run 2data
echo "logs/fh2cmd_${M}_train.log $MK $V ${M}_train bash scripts/newm_job.sh $M trainlayer" | run 3train
{ for n in 1 2 3 4 5; do echo "logs/fh2cmd_${M}_hidingd_$n.log $MK $W ${M}_hidingd_$n bash scripts/fh2m_job.sh $M hidingd $n"; done
  for n in $(seq 10); do echo "logs/fh2cmd_${M}_passived_$n.log $MK $W ${M}_passived_$n bash scripts/fh2m_job.sh $M passived $n"; done; } | run 4search
echo "logs/fh2cmd_${M}_rewrited.log $MK $W ${M}_rewrited bash scripts/fh2m_job.sh $M rewrited 0" | run 5rewrite
has() { python3 -c "import json,sys; b=json.load(open('$SR/search_control3_probes_fh2d_$1/result.json'))['best']; sys.exit(0 if b else 1)" 2>/dev/null; }
{ for n in 1 2 3 4 5; do
    if has $n; then echo "logs/fh2cmd_${M}_d_pair$n.log $MK $W ${M}_d_pair$n bash scripts/fh2md_final_job.sh $M d pair $n"
    else echo "logs/fh2cmd_${M}_d_hiding$n.log $MK $W ${M}_d_hiding$n bash scripts/fh2md_final_job.sh $M d hiding $n"; fi; done
  for n in 6 7 8 9 10; do has $n && echo "logs/fh2cmd_${M}_d_passive$n.log $MK $W ${M}_d_passive$n bash scripts/fh2md_final_job.sh $M d passive $n"; done
  echo "logs/fh2cmd_${M}_d_rewrite.log $MK $W ${M}_d_rewrite bash scripts/fh2md_final_job.sh $M d rewrite"; } | run 6final
log "NEWM $M ALL DONE"
