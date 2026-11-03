#!/bin/bash
# Run on the MAIN pod (2026-11-02): pull GLM results and logs back from the node every $EVERY seconds (default 900),
# until the file /tmp/stop_glm52_pull exists. Usage: bash scripts/pull_glm52_results.sh <user@host> <port> [key]
# Activations (probes/activations/, tens of GB) are not pulled; everything else under the GLM results folder is.
H=$1; P=$2; K=${3:-$HOME/.ssh/id_ed25519}; EVERY=${EVERY:-900}
cd "$(dirname "$0")/.."
R=${R:-results/zai-org__GLM-5.2-FP8}; LD=${LD:-logs/glm52_node}; mkdir -p $R $LD  # 2026-11-03: overridable (GLM-4.7 pod)
while [ ! -e /tmp/stop_glm52_pull ]; do
  rsync -az --exclude 'activations/' -e "ssh -p $P -i $K -o StrictHostKeyChecking=accept-new" "$H:activation_monitors/$R/" "$R/" \
    && rsync -az -e "ssh -p $P -i $K" "$H:activation_monitors/logs/" $LD/ \
    && echo "pulled $(date)" || echo "pull failed $(date)"
  sleep $EVERY
done
