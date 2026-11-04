#!/bin/bash
# Main pod (2026-11-04): copy finished GLM-4.7 collection chunks from a helper pod to the main GLM pod, via a staging
# folder here. A chunk counts as finished once its responses_XXX.parquet exists (written after the activations file).
# Files already on the main GLM pod are not overwritten (--ignore-existing). Stops when /tmp/stop_glm47_relay exists.
# Usage: bash scripts/relay_glm47_chunks.sh <helper host> <helper port> <main host> <main port>
HH=$1; HP=$2; MH=$3; MP=$4
P=activation_monitors/results/QuantTrio__GLM-4.7-AWQ/v2/probes/activations
ST=/workspace/scratch_main/glm47_chunks; mkdir -p $ST
while [ ! -e /tmp/stop_glm47_relay ]; do
  for rf in $(ssh -o ConnectTimeout=20 -p $HP $HH "ls $P/responses_*.parquet 2>/dev/null"); do
    c=$(basename $rf .parquet | sed 's/responses_//')
    if [ ! -f $ST/responses_$c.parquet ]; then
      rsync -a -e "ssh -p $HP" $HH:$P/chunk_$c.safetensors $ST/ && rsync -a -e "ssh -p $HP" $HH:$P/responses_$c.parquet $ST/ \
        && echo "pulled chunk $c $(date)"
    fi
    if [ -f $ST/responses_$c.parquet ]; then
      rsync -a --ignore-existing -e "ssh -p $MP" $ST/chunk_$c.safetensors $MH:$P/ && \
        rsync -a --ignore-existing -e "ssh -p $MP" $ST/responses_$c.parquet $MH:$P/
    fi
  done
  sleep 180
done
