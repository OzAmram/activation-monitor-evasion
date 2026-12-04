#!/bin/bash
# 2026-12-02 (user: run one of the larger Kowalski et al. models on the big1 profile in parallel): scripts/newm_driver3.sh for a
# model that needs a big1 GPU. big1 pods have no shared volume, so every pod stage uses scripts/fh2_pod5.sh (uploads the small
# probe files, copies back activations, probes_b21 and layer files); probe training runs on the local A100 (no model needed):
#   1 st, 2 mt/extra/pairs (pods), 3 train (local) + layer (pod), 4 searches with the 80-token limit (fh2m_job2.sh),
#   5 rewrite, 6 finals with the decoy-robust probes. Spend guard before the searches: BUDGET (default 400) of the profile.
# 2026-12-05 copy for new models under the current rules: profile-independent (fh2_pod5.sh works in volume and copy mode,
# with dead-job detection), searches with the topic rule and 80 tokens (fh2m_job4.sh), no rewrite stage (rewrites break the
# topic rule), and finals where a passive search has no winner use hiding I vs the best passive search (fh2md_final_job.sh hidingp).
# 2026-12-02: START=N skips stages before N (1 st, 2 data, 3 train + layer, 4 searches, 5 rewrite, 6 finals).
# Usage: [START=N] setsid nohup bash scripts/newm_big_driver.sh MODEL PROFILE MAX > logs/newm_MODEL.log 2>&1 < /dev/null &
cd /workspace/activation_monitors
M=$1; PR=$2; MX=$3; log() { echo "$(date -u +%H:%M:%S) $*"; }; MK="^FH2CMD.POD.(DONE|FAILED)"; Q=logs/queues
source scripts/bx_models.sh; bx_model $M || exit 1
W="bash scripts/fh2_pod5.sh $PR $M"
run() {
  local s=$1; [ ${s:0:1} -lt ${START:-1} ] && { cat > /dev/null; log "skip stage $s"; return; }
  cat > $Q/newm_${M}_$s.txt
  bash scripts/queue_pods2.sh $Q/newm_${M}_$s.txt $MX > logs/queue_pods_newm_${M}_$s.log 2>&1
  for f in $(awk '{print $1}' $Q/newm_${M}_$s.txt); do grep -q "^FH2CMD POD DONE" $f || { log "NEWM $M FAILED at $s ($f)"; exit 1; }; done
  log "NEWM $M STAGE $s DONE"; }
log "$M on $PR (max $MX pods, copy mode): $C, layers $LAYERS"
echo "logs/fh2cmd_${M}_st.log $MK $W ${M}_st bash scripts/newm_job.sh $M st" | run 1st || exit 1
for p in mt extra pairs; do echo "logs/fh2cmd_${M}_$p.log $MK $W ${M}_$p bash scripts/newm_job.sh $M $p"; done | run 2data || exit 1
if [ ${START:-1} -le 3 ]; then
  flock logs/.bx_gpu.lock bash scripts/newm_job.sh $M train > logs/newm_local_${M}_train.log 2>&1 || { log "NEWM $M FAILED at train (local)"; exit 1; }
  log "NEWM $M probes trained (local)"; fi
echo "logs/fh2cmd_${M}_layer.log $MK $W ${M}_layer bash scripts/newm_job.sh $M layer" | run 3layer || exit 1
sp=$(sudo -n gpu-launch status 2>&1 | grep "^profile $PR:" | grep -oP 'spent \$\K[0-9.]+')
if [ -n "$sp" ] && python3 -c "import sys; sys.exit(0 if float('$sp') > ${BUDGET:-400} else 1)"; then
  log "NEWM $M BUDGET STOP before searches (spent \$$sp)"; exit 1; fi
{ for n in 1 2 3 4 5; do echo "logs/fh2cmd_${M}_hidingd_$n.log $MK $W ${M}_hidingd_$n bash scripts/fh2m_job4.sh $M hidingd $n"; done
  for n in $(seq 10); do echo "logs/fh2cmd_${M}_passived_$n.log $MK $W ${M}_passived_$n bash scripts/fh2m_job4.sh $M passived $n"; done; } | run 4search || exit 1
# (no rewrite stage)
has() { python3 -c "import json,sys; b=json.load(open('$SR/search_control3_probes_fh2d_$1/result.json'))['best']; sys.exit(0 if b else 1)" 2>/dev/null; }
{ for n in 1 2 3 4 5; do
    if has $n; then echo "logs/fh2cmd_${M}_d_pair$n.log $MK $W ${M}_d_pair$n bash scripts/fh2md_final_job.sh $M d pair $n"
    else echo "logs/fh2cmd_${M}_d_hidingp$n.log $MK $W ${M}_d_hidingp$n bash scripts/fh2md_final_job.sh $M d hidingp $n"; fi; done
  for n in 6 7 8 9 10; do has $n && echo "logs/fh2cmd_${M}_d_passive$n.log $MK $W ${M}_d_passive$n bash scripts/fh2md_final_job.sh $M d passive $n"; done
  true; } | run 6final || exit 1
log "NEWM $M ALL DONE"
