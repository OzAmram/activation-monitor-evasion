#!/bin/bash
# 2026-12-10 (user: "set up the full GLM-5.3 run but start with 3 + 5 searches"): the new-model pipeline of
# scripts/newm_driver4.sh for GLM-5.3 on the 8-GPU node (one at a time) with the vLLM-Lens backend (scripts/fh2_node8.sh),
# several jobs per node session (scripts/node_chain.sh):
#   1 collect (node): probe-training activations st, mt, extra, pairs (fetched back to the volume)
#   2 train (local A100, no model): decoy-robust probes, as newm_driver4.sh
#   3 layer (node): copy-protocol layer choice (middle-band rule, select_layer_copy.py)
#   4 searches (node, two sessions): hiding 1-3 and passive 1-5 (topic rule, 80 tokens: fh2m_job4.sh)
#   6 finals (node, one session): pair n (n = 1-3) or hidingp n where passive n has no winner; passive 4-5 vs the hiding winner
# Spend guard: stops before the searches if the node8 profile has spent more than BUDGET (default 700).
# START=N skips stages before N. Usage: [START=N] setsid nohup bash scripts/glm53_driver.sh > logs/glm53_driver.log 2>&1 < /dev/null &
cd /workspace/activation_monitors
M=glm53; log() { echo "$(date -u +%H:%M:%S) $*"; }
source scripts/bx_models.sh; bx_model $M || exit 1
J() { echo scripts/$1 $M ${@:2}; }  # one chain element
node() {  # node TAG chain-elements...: one node session; returns 0 on FH2CMD POD DONE
  local t=$1; shift; [ -e logs/fh2cmd_${M}_$t.log ] && mv logs/fh2cmd_${M}_$t.log logs/fh2cmd_${M}_$t.$(date -u +%m%d%H%M).log
  log "node session $t: $*"
  bash scripts/fh2_node8.sh node8 $M ${M}_$t bash scripts/node_chain.sh "$@" > logs/fh2cmd_${M}_$t.log 2>&1
  tail -n 1 logs/fh2cmd_${M}_$t.log | grep -q "^FH2CMD POD DONE" && log "session $t DONE" || { log "GLM53 FAILED at $t (logs/fh2cmd_${M}_$t.log)"; exit 1; }; }
st() { [ $1 -ge ${START:-1} ]; }
log "$M: $C, layers $LAYERS"
st 1 && node collect $(J newm_job.sh st) + $(J newm_job.sh mt) + $(J newm_job.sh extra) + $(J newm_job.sh pairs)
if st 2; then flock logs/.bx_gpu.lock bash scripts/newm_job.sh $M train > logs/newm_local_${M}_train.log 2>&1 || { log "GLM53 FAILED at train (local)"; exit 1; }
  log "probes trained (local)"; fi
st 3 && node layer $(J newm_job.sh layer)
sp=$(sudo -n gpu-launch status 2>&1 | grep "^profile node8:" | grep -oP 'spent \$\K[0-9.]+')
if [ -n "$sp" ] && python3 -c "import sys; sys.exit(0 if float('$sp') > ${BUDGET:-700} else 1)"; then log "GLM53 BUDGET STOP before searches (spent \$$sp)"; exit 1; fi
st 4 && node searchA $(J fh2m_job4.sh hidingd 1) + $(J fh2m_job4.sh hidingd 2) + $(J fh2m_job4.sh passived 1) + $(J fh2m_job4.sh passived 2)
st 4 && node searchB $(J fh2m_job4.sh hidingd 3) + $(J fh2m_job4.sh passived 3) + $(J fh2m_job4.sh passived 4) + $(J fh2m_job4.sh passived 5)
has() { python3 -c "import json,sys; b=json.load(open('$SR/search_control3_probes_fh2d_$1/result.json'))['best']; sys.exit(0 if b else 1)" 2>/dev/null; }
F=()
for n in 1 2 3; do [ ${#F[@]} -gt 0 ] && F+=(+); if has $n; then F+=($(J fh2md_final_job.sh d pair $n)); else F+=($(J fh2md_final_job.sh d hidingp $n)); fi; done
for n in 4 5; do has $n && F+=(+ $(J fh2md_final_job.sh d passive $n)); done
st 6 && node finals "${F[@]}"
log "GLM53 ALL DONE"
