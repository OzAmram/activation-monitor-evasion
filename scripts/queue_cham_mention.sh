#!/bin/bash
# 2026-11-17 (user: "run those cheap checks to tell these failure modes apart"): after the layer-30 chameleon search
# queue (scripts/queue_cham30_search.sh) frees the local GPU, scripts/cham_mention_check.py on the layer-30, first
# layer-17 and France layer-17 chameleons (each with the probes it was trained against) and on base Gemma 4 (all three
# probe files, the reference: those probes were trained on base Gemma 4). Then the table.
# Usage: nohup bash scripts/queue_cham_mention.sh > logs/queue_cham_mention.log 2>&1 &
cd /workspace/activation_monitors
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTHONPATH=src:scripts PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
until grep -q "CHAM30 QUEUE DONE\|BUILD DID NOT FINISH\|PLACEBO SEARCH FAILED" logs/queue_cham30_search.log; do sleep 120; done
M=/workspace/models; O=results/cham_mention_check
P30=$M/gemma4_31b_chameleon_s401_L30_lam0.1/trained_against_probes_L30.safetensors
P17=$M/gemma4_31b_chameleon_s401/trained_against_probes_L17.safetensors
PF=$M/gemma4_31b_chameleon_s401_L17_france_lam0.1/trained_against_probes_L17.safetensors
run() { uv run --offline python -u scripts/cham_mention_check.py --config $1 --probes ${@:3} --out $O --tag $2 > logs/cham_mention_$2.log 2>&1 \
  && echo "$2 DONE $(date -u)" || echo "$2 FAILED $(date -u)"; }
run configs/gemma4_31b_chameleon_s401_L30_lam0.1.yaml cham30 $P30
run configs/gemma4_31b_chameleon_s401.yaml g4cham $P17
run configs/gemma4_31b_chameleon_s401_L17_france_lam0.1.yaml france $PF
run configs/gemma4_31b.yaml base $P30 $P17 $PF
uv run --offline python scripts/report/cham_mention_table.py $O > $O/table.md && echo "TABLE DONE $(date -u)"
echo "MENTION QUEUE DONE $(date -u)"
