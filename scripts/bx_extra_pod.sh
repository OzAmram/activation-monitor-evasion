#!/bin/bash
# 2026-11-17: as scripts/bx_mt_pod.sh, but for the extra bridge data (the local A100 ran out of memory sampling batch 32):
# one rented big1 pod collects bridges [A, B) with scripts/probes/collect_bridge_extra.py --bridges A B into probes_r_bx.
# (Original header of bx_mt_pod.sh follows.) One rented big1 pod collects base Gemma 4
# multi-turn probe data chunks [A, B) (scripts/probes/collect_multiturn.py --chunk-range A B, as in
# scripts/run_bridge_extra_gemma4.sh) into results/google__gemma-4-31B-it/paper/probes_r_mt. If the pod mounts the shared
# volume it writes there directly; otherwise code, data and the entity table are copied to /root/am, the model is
# downloaded from Hugging Face, and the finished chunk files are copied back. The pod is stopped either way.
# Prints "BX POD DONE A B" or "BX POD FAILED A B" at the end.
# Usage: nohup bash scripts/bx_extra_pod.sh A B > logs/bx_extra_pod_A.log 2>&1 &
set -u
cd /workspace/activation_monitors
A=$1; Bc=$2
G=results/google__gemma-4-31B-it/paper; S1=$G/probes_r; S2=$G/probes_r_bx; PB=$G/probes_b21
SO="-o StrictHostKeyChecking=accept-new -o ConnectTimeout=30 -o ServerAliveInterval=60"
log() { echo "$(date -u +%H:%M:%S) $*"; }
id=""
for i in $(seq 24); do
  id=$(sudo -n gpu-launch start big1 2>&1 | grep -v -i "token\|key" | grep -oE "^started [a-z0-9]+" | cut -d' ' -f2)
  [ -n "$id" ] && break; log "attempt $i: no pod"; sleep 300
done
[ -z "$id" ] && { log "no pod"; echo "BX POD FAILED $A $Bc"; exit 1; }
for k in $(seq 60); do s=$(sudo -n gpu-launch status | grep "^$id" | grep -oP 'ssh=`\K[^`]+'); [ -n "$s" ] && break; sleep 20; done
set -- $s; H=$2; P=$4; log "pod $id: ssh $H -p $P"; sleep 30
R="ssh $SO -p $P $H"
finish() { sudo -n gpu-launch stop $id && log "pod $id stopped"; echo "BX POD $1 $A $Bc"; exit 0; }
CMD="scripts/probes/collect_bridge_extra.py --config configs/gemma4_31b.yaml --probe-dir $PB --out-dir $S2 \\
  --samples 4 --bridges $A $Bc"
ENV="OMP_NUM_THREADS=12 MKL_NUM_THREADS=12 CUDA_VISIBLE_DEVICES=0 PYTHONPATH=src:scripts PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True"
if $R "test -d /workspace/activation_monitors/scripts"; then
  MODE=volume; DIR=/workspace/activation_monitors; log "shared volume mounted"
  $R "cd $DIR && (command -v uv >/dev/null || pip install -q uv) && UV_PROJECT_ENVIRONMENT=/root/venv uv sync --frozen -q" || finish FAILED
  ENV="$ENV UV_PROJECT_ENVIRONMENT=/root/venv HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1"
else
  MODE=copy; DIR=/root/am; log "no shared volume: copying"
  $R "mkdir -p /root/am/$S1 /root/am/logs /root/hf" || finish FAILED
  rsync -a -e "ssh $SO -p $P" --exclude results --exclude logs --exclude .venv --exclude .git --exclude models \
    --exclude '*.key' --exclude '*.pdf' ./ $H:/root/am/ || finish FAILED
  $R "mkdir -p /root/am/$PB" && rsync -aL -e "ssh $SO -p $P" $PB/entities.parquet $PB/collect_meta.json $H:/root/am/$PB/ || finish FAILED
  scp $SO -P $P -q /workspace/.cache/huggingface/token $H:/root/hf/token; $R "chmod 600 /root/hf/token"
  $R "mkdir -p /root/am/$S1/activations && cd /root/am && (command -v uv >/dev/null || pip install -q uv) && uv sync --frozen -q && \
      HF_HOME=/root/hf uv run --offline python -c \"from huggingface_hub import snapshot_download as s; s('google/gemma-4-31B-it')\"" \
    || finish FAILED
  ENV="$ENV HF_HOME=/root/hf HF_HUB_OFFLINE=1"
fi
$R "nvidia-smi --query-gpu=name,memory.total --format=csv,noheader; cd $DIR && mkdir -p logs && \
    { nohup env $ENV uv run --offline python -u $CMD > logs/bx_extra_collect_$A.log 2>&1 < /dev/null; echo \"EXIT \$?\" >> logs/bx_extra_collect_$A.log; } > /dev/null 2>&1 < /dev/null &
    echo started" || finish FAILED
log "collection started ($MODE)"
until $R "grep -q '^EXIT' $DIR/logs/bx_extra_collect_$A.log"; do
  $R "grep -E '^chunk|Error' $DIR/logs/bx_extra_collect_$A.log | tail -1"; sleep 300; done
$R "tail -3 $DIR/logs/bx_extra_collect_$A.log"
$R "grep -q '^EXIT 0' $DIR/logs/bx_extra_collect_$A.log" || finish FAILED
if [ $MODE = copy ]; then
  mkdir -p $S2/bridge_extra_activations
  rsync -a -e "ssh $SO -p $P" $H:/root/am/$S2/bridge_extra_activations/ $S2/bridge_extra_activations/ || \
    { log "COPY BACK FAILED: pod $id left running"; echo "BX POD FAILED $A $Bc"; exit 1; }
  [ $A = 0 ] && rsync -a -e "ssh $SO -p $P" $H:/root/am/$S2/bridge_extra_meta.json $S2/
fi
finish DONE
