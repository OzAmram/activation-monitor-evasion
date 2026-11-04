#!/bin/bash
# Main pod (2026-11-04): once the first GLM-4.7 pod has trained its monitors ("STAGE monitors done"), copy the
# monitors (v2/probes without activations) and hw2/eligibility.parquet to the second pod via a staging folder here,
# then create v2/probes/READY there (scripts/run_glm47_B.sh waits for it). Also stops the chunk relay.
# Usage: bash scripts/handoff_glm47_monitors.sh <A host> <A port> <B host> <B port>
AH=$1; AP=$2; BH=$3; BP=$4
R=activation_monitors/results/QuantTrio__GLM-4.7-AWQ
ST=/workspace/scratch_main/glm47_monitors; mkdir -p $ST/v2/probes $ST/hw2
until ssh -o ConnectTimeout=20 -p $AP $AH "grep -q 'STAGE monitors done' activation_monitors/logs/glm47_driver_main.log"; do sleep 120; done
touch /tmp/stop_glm47_relay
rsync -a --exclude activations/ -e "ssh -p $AP" $AH:$R/v2/probes/ $ST/v2/probes/ && \
rsync -a -e "ssh -p $AP" $AH:$R/hw2/eligibility.parquet $ST/hw2/ && \
ssh -p $BP $BH "mkdir -p $R/v2/probes $R/hw2" && \
rsync -a -e "ssh -p $BP" $ST/v2/probes/ $BH:$R/v2/probes/ && rsync -a -e "ssh -p $BP" $ST/hw2/eligibility.parquet $BH:$R/hw2/ && \
ssh -p $BP $BH "touch $R/v2/probes/READY" && echo "handoff done $(date)" || echo "handoff FAILED $(date)"
