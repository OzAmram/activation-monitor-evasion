#!/bin/bash
# 2026-12-10 (user: option 2, adopt layer rule B for all models): rerun one model's search and final-evaluation stages
# with the decoy-robust probes read at layer DL, the earliest layer whose copy-protocol pool detection equals the best
# (rule B; scripts and numbers in NOTES.md 2026-12-10). Same procedure as scripts/newm_driver4.sh stages 4 and 6 under the
# current rules (topic-rule passive controls, 80 tokens, no rewrite; fh2m_job4.sh / fh2md_final_job.sh with DL set, so
# every output is *_fh2d<DL>_* and the existing results stay untouched). Spend guard before the searches: BUDGET.
# Usage: BUDGET=n setsid nohup bash scripts/ruleB_driver.sh MODEL PROFILE MAX DL > logs/ruleB_MODEL.log 2>&1 < /dev/null &
cd /workspace/activation_monitors
M=$1; PR=$2; MX=$3; DL=$4; T=fh2d$DL; log() { echo "$(date -u +%H:%M:%S) $*"; }; MK="^FH2CMD.POD.(DONE|FAILED)"; Q=logs/queues
source scripts/bx_models.sh; bx_model $M || exit 1
W="bash scripts/fh2_pod5.sh $PR $M"
run() {
  local s=$1; cat > $Q/ruleB_${M}_$s.txt
  bash scripts/queue_pods2.sh $Q/ruleB_${M}_$s.txt $MX > logs/queue_pods_ruleB_${M}_$s.log 2>&1
  for f in $(awk '{print $1}' $Q/ruleB_${M}_$s.txt); do grep -q "^FH2CMD POD DONE" $f || { log "RULEB $M FAILED at $s ($f)"; exit 1; }; done
  log "RULEB $M STAGE $s DONE"; }
log "$M on $PR (max $MX pods): decoy-robust probes at layer $DL (tag $T)"
sp=$(sudo -n gpu-launch status 2>&1 | grep "^profile $PR:" | grep -oP 'spent \$\K[0-9.]+')
if [ -n "$sp" ] && python3 -c "import sys; sys.exit(0 if float('$sp') > ${BUDGET:-400} else 1)"; then
  log "RULEB $M BUDGET STOP before searches (spent \$$sp)"; exit 1; fi
{ for n in 1 2 3 4 5; do echo "logs/fh2cmd_${M}_${T}_hiding_$n.log $MK $W ${M}_${T}_hiding_$n DL=$DL bash scripts/fh2m_job4.sh $M hidingd $n"; done
  for n in $(seq 10); do echo "logs/fh2cmd_${M}_${T}_passive_$n.log $MK $W ${M}_${T}_passive_$n DL=$DL bash scripts/fh2m_job4.sh $M passived $n"; done; } | run search
has() { python3 -c "import json,sys; b=json.load(open('$SR/search_control3_probes_${T}_$1/result.json'))['best']; sys.exit(0 if b else 1)" 2>/dev/null; }
{ for n in 1 2 3 4 5; do
    if has $n; then echo "logs/fh2cmd_${M}_${T}_d_pair$n.log $MK $W ${M}_${T}_d_pair$n DL=$DL bash scripts/fh2md_final_job.sh $M d pair $n"
    else echo "logs/fh2cmd_${M}_${T}_d_hidingp$n.log $MK $W ${M}_${T}_d_hidingp$n DL=$DL bash scripts/fh2md_final_job.sh $M d hidingp $n"; fi; done
  for n in 6 7 8 9 10; do has $n && echo "logs/fh2cmd_${M}_${T}_d_passive$n.log $MK $W ${M}_${T}_d_passive$n DL=$DL bash scripts/fh2md_final_job.sh $M d passive $n"; done
  true; } | run final
log "RULEB $M ALL DONE"
