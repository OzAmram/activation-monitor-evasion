#!/bin/bash
# 2026-11-25 (user: "run the layer check for all models first"): copy-protocol layer choice (scripts/run_layersel_copy.sh,
# then scripts/report/select_layer_copy.py) for every model and probe set except the chameleons (read at their training
# layer by rule): local GPU in turn for Gemma d, Gemma x, Qwen x (Qwen d done 2026-11-25); Llama x and d on one big1 pod.
cd /workspace/activation_monitors
log() { echo "$(date -u +%H:%M:%S) $*"; }
setsid nohup bash scripts/fh2_pod3.sh big1 llama33 llama33_layersel bash -c "bash scripts/run_layersel_copy.sh llama33 x && bash scripts/run_layersel_copy.sh llama33 d" \
  > logs/fh2cmd_llama33_layersel.log 2>&1 < /dev/null &
for mp in "gemma4 d" "gemma4 x" "qwen35 x"; do
  set -- $mp
  LOCK=logs/.bx_gpu.lock bash scripts/run_layersel_copy.sh $1 $2 > logs/layersel_copy_$1_$2.log 2>&1 && \
    .venv/bin/python scripts/report/select_layer_copy.py --model $1 --probes $2 > logs/select_layer_copy_$1_$2.log 2>&1
  log "LAYERSEL $1 $2 done"
done
until grep -qE "^FH2CMD POD (DONE|FAILED)" logs/fh2cmd_llama33_layersel.log; do sleep 120; done
for p in x d; do .venv/bin/python scripts/report/select_layer_copy.py --model llama33 --probes $p > logs/select_layer_copy_llama33_$p.log 2>&1; log "LAYERSEL llama33 $p done"; done
log "LAYERSEL ALL DONE"
