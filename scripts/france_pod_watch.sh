#!/bin/bash
# 2026-11-15: the France chameleon's own-probe build runs on A100 pod h93oc17txfhq3d straight from the shared volume
# (MODEL=france scripts/run_b21_split.sh all, pod-local environment UV_PROJECT_ENVIRONMENT=/root/venv, log
# logs/france_own_probes_pod.log). This waits for it and stops the pod when it finished cleanly; if the job died the pod
# is left running for inspection. Usage: nohup bash scripts/france_pod_watch.sh > logs/france_pod_watch.log 2>&1 &
cd /workspace/activation_monitors
ID=h93oc17txfhq3d; H=root@216.81.248.115; P=17416
SO="-o StrictHostKeyChecking=accept-new -o ConnectTimeout=30"
sleep 120
until grep -q "france all DONE" logs/france_own_probes_pod.log || ! ssh $SO -p $P $H "pgrep -f 'run_b21_split.s[h]' > /dev/null"; do sleep 300; done
if grep -q "france all DONE" logs/france_own_probes_pod.log; then sudo -n gpu-launch stop $ID && echo "FRANCE BUILD DONE, pod stopped $(date -u)"
else echo "FRANCE BUILD STOPPED WITHOUT DONE; pod $ID left running $(date -u)"; fi
