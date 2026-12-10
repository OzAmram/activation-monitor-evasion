#!/bin/bash
# 2026-12-10 (GLM-5.3 collect: one rsync stream from the node runs at ~13.5 MB/s, below the ~18 MB/s the collection writes;
# 6 parallel streams gave ~64 MB/s): pull the probe-training activations from a running copy-mode node session in parallel
# (8 rsync streams, one file each), every 2 min, until the session's wrapper log has its FH2CMD POD line. The wrapper's own
# fetch then finds the files already here. Files still being written are copied again on a later round (size/mtime differ).
# Usage: setsid nohup bash scripts/node_pull.sh POD_ID RESULTS_DIR WRAPPER_LOG > logs/node_pull_TAG.log 2>&1 < /dev/null &
cd /workspace/activation_monitors
ID=$1; G=$2; WL=$3; log() { echo "$(date -u +%H:%M:%S) $*"; }
S=$(sudo -n gpu-launch status | grep "^$ID" | grep -oP 'ssh=`\K[^`]+'); set -- $S; H=$2; P=$4
E="ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o ConnectTimeout=30 -p $P"
until grep -q "^FH2CMD POD" $WL; do
  t0=$(date +%s); b0=$(du -sb $G 2>/dev/null | cut -f1)
  $E -n $H "cd /root/am/$G && find probes_s probes_s_mt probes_bx probes_pairs -type f 2>/dev/null" 2>/dev/null > /tmp/node_pull_$ID.txt
  xargs -a /tmp/node_pull_$ID.txt -P 8 -I{} rsync -a --partial --mkpath -e "$E" $H:/root/am/$G/{} $G/{} 2>/dev/null
  b1=$(du -sb $G 2>/dev/null | cut -f1); log "pulled $(( (b1 - b0) / 1000000 )) MB in $(( $(date +%s) - t0 )) s; $(wc -l < /tmp/node_pull_$ID.txt) files on the node; local $(( b1 / 1000000000 )) GB"
  sleep 120
done
log "session ended"
