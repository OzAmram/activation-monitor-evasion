#!/bin/bash
# Main pod (2026-11-04): when pod B's 3-instruction reasoning stage is done, copy its checkpoints to pod C
# (scripts/run_glm47_C2.sh continues there), pull B's results, and stop pod B.
cd "$(dirname "$0")/.."
B="ssh -p 16871 root@195.26.233.146"; C="ssh -p 44289 root@157.157.221.177"
T=activation_monitors/results/QuantTrio__GLM-4.7-AWQ/hw2/thinking_core; ST=/workspace/scratch_main/glm47_core_B; mkdir -p $ST
until $B "grep -q 'STAGE reasoning done' activation_monitors/logs/glm47_driver_B2.log" 2>/dev/null; do sleep 120; done
rsync -a -e "ssh -p 16871" root@195.26.233.146:$T/partial_baseline.pkl root@195.26.233.146:$T/partial_reward_hidden.pkl \
  root@195.26.233.146:$T/partial_suppress_written_first.pkl $ST/ && \
$C "mkdir -p $T" && rsync -a -e "ssh -p 44289" $ST/ root@157.157.221.177:$T/ && $C "touch $T/COPIED_FROM_B" && \
rsync -az --exclude activations/ -e "ssh -p 16871" root@195.26.233.146:activation_monitors/results/QuantTrio__GLM-4.7-AWQ/ results/QuantTrio__GLM-4.7-AWQ/ && \
rsync -az -e "ssh -p 16871" root@195.26.233.146:activation_monitors/logs/ logs/glm47_nodeB/ && \
sudo -n gpu-launch stop mq4m4qtrad9daa 2>&1 | grep -v -i "token\|key" && echo "relay done, B stopped $(date -u)" || echo "relay FAILED $(date -u)"
