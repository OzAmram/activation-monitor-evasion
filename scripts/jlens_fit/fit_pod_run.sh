#!/bin/bash
# 2026-11-20: run scripts/jlens_fit/fit_job.sh (J++ lens refit on Gemma 4 31B-it) on one big1 pod (B300 or B200: the
# fit needs ~140-160 GB GPU memory at 24 Jacobian rows per pass; on a B200 12 rows per pass, same result, more passes).
# Pod pattern as scripts/dr_pod_run.sh. The J++ code runs in its own environment (uv sync --extra cu128 in its copy).
# Copy mode: J++ code, our two helpers, the released base lens and the HF token go to /root; the model is downloaded.
# Outputs copied back to results/google__gemma-4-31B-it/paper/jlens/fit_it/ (lenses, evaluation, logs, router; not
# the 55 GB shard sums or the 31 GB expert file). If the job fails after the shards are fitted, the pod is LEFT
# RUNNING so nothing is lost (prints "FIT POD HELD <id>"); otherwise stopped whatever happens.
# Prints "FIT POD DONE", "FIT POD FAILED" or "FIT POD HELD <id>" last.
# Usage: setsid nohup bash scripts/jlens_fit/fit_pod_run.sh > logs/jlens_fit_pod.log 2>&1 < /dev/null &
set -u
cd /workspace/activation_monitors
SO="-o StrictHostKeyChecking=accept-new -o ConnectTimeout=30 -o ServerAliveInterval=60"
log() { echo "$(date -u +%H:%M:%S) $*"; }
CODE=/workspace/models/jpp_lens_code/safety-research-jpp_lens-d7efc0d; LENS=/workspace/models/jpp_lenses/gemma-4-31b/lens.pt
OUT=results/google__gemma-4-31B-it/paper/jlens/fit_it
id=""
for i in $(seq 72); do
  id=$(sudo -n gpu-launch start big1 2>&1 | grep -v -i "token\|key" | grep -oE "^started [a-z0-9]+" | cut -d' ' -f2)
  if [ -n "$id" ]; then
    for k in $(seq 60); do s=$(sudo -n gpu-launch status | grep "^$id" | grep -oP 'ssh=`\K[^`]+'); [ -n "$s" ] && break; sleep 20; done
    set -- $s; H=$2; P=$4; sleep 30
    mem=$(ssh $SO -p $P $H "nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits | head -1" 2>/dev/null)
    log "pod $id: ssh $H -p $P, GPU memory ${mem:-?} MiB"
    [ -n "$mem" ] && [ "$mem" -ge 179000 ] && break
    sudo -n gpu-launch stop $id > /dev/null && log "pod $id too small or unreachable: stopped"; id=""
  else log "attempt $i: no pod"; fi
  sleep 300
done
[ -z "$id" ] && { log "no pod"; echo "FIT POD FAILED"; exit 1; }
ROWS=24; [ "$mem" -lt 250000 ] && ROWS=12
R="ssh -n $SO -p $P $H"
finish() { sudo -n gpu-launch stop $id && log "pod $id stopped"; echo "FIT POD $1"; exit 0; }
if $R "test -d $CODE"; then
  MODE=volume; JD=$CODE; AM=/workspace/activation_monitors/scripts/jlens_fit; BL=$LENS; ENV="HF_HOME=/workspace/.cache/huggingface"; log "shared volume mounted"
else
  MODE=copy; JD=/root/jpp; AM=/root/jfit; BL=/root/base_lens.pt; ENV="HF_HOME=/root/hf"; log "no shared volume: copying"
  $R "mkdir -p /root/jpp /root/jfit /root/hf" || finish FAILED
  rsync -a -e "ssh $SO -p $P" $CODE/ $H:/root/jpp/ && rsync -a -e "ssh $SO -p $P" scripts/jlens_fit/ $H:/root/jfit/ \
    && rsync -a -e "ssh $SO -p $P" $LENS $H:/root/base_lens.pt || finish FAILED
  scp $SO -P $P -q /workspace/.cache/huggingface/token $H:/root/hf/token; $R "chmod 600 /root/hf/token"
fi
# own environment for the J++ code (in volume mode inside the pod's /root, not the shared copy)
$R "cd $JD && (command -v uv >/dev/null || pip install -q uv) && UV_PROJECT_ENVIRONMENT=/root/jppvenv uv sync --frozen --extra cu128 -q" || finish FAILED
if [ $MODE = copy ]; then
  $R "cd $JD && HF_HOME=/root/hf UV_PROJECT_ENVIRONMENT=/root/jppvenv uv run python -c \"from huggingface_hub import snapshot_download as s; s('google/gemma-4-31B-it')\" > /dev/null 2>&1" || finish FAILED
fi
JL=$JD/runs/fit_job.log
$R "mkdir -p $JD/runs && cd $JD && setsid -f bash -c 'env $ENV JD=$JD AM=$AM BASE_LENS=$BL ROWS=$ROWS UV_PROJECT_ENVIRONMENT=/root/jppvenv \
  PATH=/root/jppvenv/bin:\$PATH bash $AM/fit_job.sh > $JL 2>&1; echo EXIT \$? >> $JL' > /dev/null 2>&1 < /dev/null" || finish FAILED
log "job started ($MODE), $ROWS rows per pass"
until $R "grep -q '^EXIT' $JL" 2>/dev/null; do
  $R "grep -aE '^(STAGE|SMOKE|NOTE|FIT JOB)|prompt [0-9]+/|Error' $JL | tail -1" 2>/dev/null; sleep 300; done
$R "grep -avE 'it/s\]|Loading' $JL | tail -6"
mkdir -p $OUT
rsync -a -e "ssh $SO -p $P" --include 'fit_job.log' --include 'smoke.log' --include 'smoke_mem.txt' --include 'correctness.csv' \
  --include 'router_K8.pt' --include 'jpp_it.pt' --include 'rlens_it.pt' --include '*.json' --include 'eval_it*' --exclude '*' \
  $H:$JD/runs/ $OUT/ || { log "COPY BACK FAILED: pod $id left running"; echo "FIT POD HELD $id"; exit 1; }
log "outputs copied back to $OUT"
$R "grep -q '^EXIT 0' $JL" && finish DONE
$R "grep -q '^STAGE shards done' $JL" && { log "job failed after the shards: pod $id left running for recovery"; echo "FIT POD HELD $id"; exit 1; }
finish FAILED
