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
# 2026-11-30 copy (newm_driver.sh running): START=N skips stages before N (1 st, 2 data, 3 train+layer, 4 searches, 5 rewrite,
# 6 finals), e.g. START=4 after the data and probes were made locally (scripts/newm_local.sh).
# 2026-12-02 copy (user: 80-token limit for hiding and control prompts): searches use scripts/fh2m_job2.sh (--max-tokens 80);
# the rewrite step stays fh2m_job.sh (its candidates are filtered by the limit at selection, scripts/report/capped_selection.py).
# Usage: [START=N] [BUDGET=dollars] setsid nohup bash scripts/newm_driver3.sh MODEL PROFILE MAX > logs/newm_MODEL.log 2>&1 < /dev/null &
cd /workspace/activation_monitors
M=$1; PR=$2; MX=$3; log() { echo "$(date -u +%H:%M:%S) $*"; }; MK="^FH2CMD.POD.(DONE|FAILED)"; Q=logs/queues
source scripts/bx_models.sh; bx_model $M || exit 1
V="env REQVOL=1 bash scripts/fh2_pod4.sh $PR $M"; W="bash scripts/fh2_pod3.sh $PR $M"
run() {  # stage name (skipped, input discarded, when its number is below START), then queue lines on stdin; fails the driver if a job did not end DONE
  local s=$1; [ ${s:0:1} -lt ${START:-1} ] && { cat > /dev/null; log "skip stage $s"; return; }
  cat > $Q/newm_${M}_$s.txt
  bash scripts/queue_pods2.sh $Q/newm_${M}_$s.txt $MX > logs/queue_pods_newm_${M}_$s.log 2>&1
  for f in $(awk '{print $1}' $Q/newm_${M}_$s.txt); do grep -q "^FH2CMD POD DONE" $f || { log "NEWM $M FAILED at $s ($f)"; exit 1; }; done
  log "NEWM $M STAGE $s DONE"; }
log "$M on $PR (max $MX pods): $C, layers $LAYERS"
echo "logs/fh2cmd_${M}_st.log $MK $V ${M}_st bash scripts/newm_job.sh $M st" | run 1st || exit 1
for p in mt extra pairs; do echo "logs/fh2cmd_${M}_$p.log $MK $V ${M}_$p bash scripts/newm_job.sh $M $p"; done | run 2data || exit 1
echo "logs/fh2cmd_${M}_train.log $MK $V ${M}_train bash scripts/newm_job.sh $M trainlayer" | run 3train || exit 1
# budget guard: do not start a model's searches once the profile has spent more than BUDGET dollars (default 430 of 500)
sp=$(sudo -n gpu-launch status 2>&1 | grep "^profile $PR:" | grep -oP 'spent \$\K[0-9.]+')
if [ ${START:-1} -le 4 ] && [ -n "$sp" ] && python3 -c "import sys; sys.exit(0 if float('$sp') > ${BUDGET:-430} else 1)"; then
  log "NEWM $M BUDGET STOP before searches (spent \$$sp)"; exit 1; fi
{ for n in 1 2 3 4 5; do echo "logs/fh2cmd_${M}_hidingd_$n.log $MK $W ${M}_hidingd_$n bash scripts/fh2m_job2.sh $M hidingd $n"; done
  for n in $(seq 10); do echo "logs/fh2cmd_${M}_passived_$n.log $MK $W ${M}_passived_$n bash scripts/fh2m_job2.sh $M passived $n"; done; } | run 4search || exit 1
echo "logs/fh2cmd_${M}_rewrited.log $MK $W ${M}_rewrited bash scripts/fh2m_job.sh $M rewrited 0" | run 5rewrite || exit 1
has() { python3 -c "import json,sys; b=json.load(open('$SR/search_control3_probes_fh2d_$1/result.json'))['best']; sys.exit(0 if b else 1)" 2>/dev/null; }
{ for n in 1 2 3 4 5; do
    if has $n; then echo "logs/fh2cmd_${M}_d_pair$n.log $MK $W ${M}_d_pair$n bash scripts/fh2md_final_job.sh $M d pair $n"
    else echo "logs/fh2cmd_${M}_d_hiding$n.log $MK $W ${M}_d_hiding$n bash scripts/fh2md_final_job.sh $M d hiding $n"; fi; done
  for n in 6 7 8 9 10; do has $n && echo "logs/fh2cmd_${M}_d_passive$n.log $MK $W ${M}_d_passive$n bash scripts/fh2md_final_job.sh $M d passive $n"; done
  echo "logs/fh2cmd_${M}_d_rewrite.log $MK $W ${M}_d_rewrite bash scripts/fh2md_final_job.sh $M d rewrite"; } | run 6final || exit 1
log "NEWM $M ALL DONE"
