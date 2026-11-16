#!/bin/bash
# 2026-11-16: the France own-probe build on big1 pod s2lykm0wolskra (1x B200, region "any": the shared volume is NOT mounted,
# 500 GB own disk). As scripts/france_own_probes_driver.sh: code, checkpoint and the partial results (single-turn stage done,
# multi-turn chunks 0-3; finished chunks are skipped) copied to /root/am, MODEL=france scripts/run_b21_split.sh all run there,
# results copied back without activation tensors. The pod is stopped whether the job finishes or dies.
# Usage: nohup bash scripts/france_own_probes_pod3.sh > logs/france_own_probes_pod3_driver.log 2>&1 &
set -u
cd /workspace/activation_monitors
id=s2lykm0wolskra; H=root@198.13.252.52; P=41016
NAME=gemma4_31b_chameleon_s401_L17_france_lam0.1; CH=/workspace/models/$NAME; G=results/models__$NAME
SO="-o StrictHostKeyChecking=accept-new -o ConnectTimeout=30 -o ServerAliveInterval=60"
log() { echo "$(date -u +%H:%M:%S) $*"; }
finish() { sudo -n gpu-launch stop $id && log "pod $id stopped"; exit ${1:-0}; }
ssh $SO -p $P $H "mkdir -p /root/am/models/$NAME /root/am/$G /root/hf" || finish 1
rsync -a -e "ssh $SO -p $P" --exclude results --exclude logs --exclude .venv --exclude .git --exclude models \
  --exclude '*.key' --exclude '*.pdf' ./ $H:/root/am/ || finish 1
scp $SO -P $P -q /workspace/.cache/huggingface/token $H:/root/hf/token; ssh $SO -p $P $H "chmod 600 /root/hf/token"
log "code copied; environment, checkpoint and partial results"
ssh $SO -p $P $H "cd /root/am && (command -v uv >/dev/null || pip install -q uv) && uv sync --frozen -q && mkdir -p logs && \
  nvidia-smi --query-gpu=name,memory.total --format=csv,noheader && nproc" &
rsync -a -e "ssh $SO -p $P" --exclude '*.png' --exclude '*.pdf' --exclude 'validation*' --exclude '*logs.json' \
  --exclude loss_data.json $CH/checkpoint/ $H:/root/am/models/$NAME/ || finish 1
rsync -aL -e "ssh $SO -p $P" $G/paper $H:/root/am/$G/ || finish 1
wait
log "copied"
ssh $SO -p $P $H "cd /root/am && sed -i -e 's|^export HF_HOME=/workspace/.cache/huggingface|export HF_HOME=/root/hf|' \
  -e 's|^cd /workspace/activation_monitors$|cd /root/am|' scripts/run_b21_split.sh && \
  { nohup env MODEL=france OMP_NUM_THREADS=12 MKL_NUM_THREADS=12 bash scripts/run_b21_split.sh all > logs/france_all.log 2>&1 < /dev/null & } && echo started"
log "build started"
sleep 120
until ssh $SO -p $P $H "grep -q 'france all DONE' /root/am/logs/france_all.log" || \
      ! ssh $SO -p $P $H "pgrep -f 'run_b21_split.s[h]' > /dev/null"; do
  rsync -a -e "ssh $SO -p $P" $H:/root/am/logs/france_all.log logs/france_own_probes_pod3.log; sleep 300; done
rsync -a -e "ssh $SO -p $P" $H:/root/am/logs/france_all.log logs/france_own_probes_pod3.log
if ssh $SO -p $P $H "grep -q 'france all DONE' /root/am/logs/france_all.log"; then
  rsync -aL -e "ssh $SO -p $P" --exclude 'activations/*.safetensors' --exclude 'multiturn_activations/*.safetensors' \
    $H:/root/am/$G/paper/ $G/paper/ && log "FRANCE BUILD DONE, copied back" || log "COPY BACK FAILED: pod left running"
  [ -e $G/paper/layersel_pool/layer_selection.json ] && finish 0
else log "FRANCE BUILD STOPPED WITHOUT DONE (logs/france_own_probes_pod3.log)"; finish 1; fi
