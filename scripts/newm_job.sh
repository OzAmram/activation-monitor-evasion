#!/bin/bash
# 2026-11-30 (autonomous; user: more models from Kowalski et al. arXiv:2608.21664 that fit one A100): one phase of setting
# up a model from scratch, with the same recipe and settings as Qwen 3.5 27B (scripts/run_qwen35_b21.sh,
# scripts/bx_model_job.sh, scripts/dr_model_job.sh), decoy-robust probes only. Settings: scripts/bx_models.sh ->
# scripts/newm_models.sh. Runs on a pod with the shared volume (REPO=/workspace/activation_monitors) or locally.
#   st      single-turn training text -> <G>/probes_s; then <G>/probes_b21/entities.parquet (21 bridges, others negative-only,
#           Obama as person, as run_qwen35_b21.sh) with collect_meta.json linked, which extra / pairs need
#   mt      multi-turn training text -> <G>/probes_s_mt
#   extra   extra bridge text -> <G>/probes_bx (as bx_model_job.sh extra)
#   pairs   paired-concept text -> <G>/probes_pairs (as dr_model_job.sh pairs)
#   train   probes_b21d = single + multi-turn + extra + pairs, --second-label (as dr_model_job.sh train); probes_b21x is only
#           set up (entities and data links, no training), since dr_model_job.sh train builds on its folder
#   layer   copy-protocol layer choice (scripts/run_layersel_copy.sh + scripts/report/select_layer_copy.py) on the
#           leftover pool questions; writes <G>/layersel_pool_d/layer_selection.json with the chosen layer (copy_protocol: true)
#   trainlayer  train, then layer (one pod job)
# Prints "NEWM JOB DONE <model> <phase>".
# Usage: bash scripts/newm_job.sh MODEL PHASE
set -e
cd ${REPO:-/workspace/activation_monitors}
export HF_HOME=${HF_HOME:-/workspace/.cache/huggingface} HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-0} \
  PYTHONPATH=src:scripts PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
source scripts/bx_models.sh; bx_model $1
B="${B:-uv run --offline python -u}"; S1=$G/probes_s; S2=$G/probes_s_mt; P=$G/probes_b21; I=data/three_hop_eval_paper.parquet  # 2026-12-10: B overridable (GLM-5.3 node: the vLLM env python)
case $2 in
  st)
    $B scripts/probes/collect_responses.py --config $C --items data/three_hop_eval_v2.parquet data/three_hop_eval_hw2.parquet \
      data/three_hop_pool_paper_kept.parquet data/paper_extra_sports.parquet --layers $LAYERS --out-dir $S1 --gen-batch-size ${GB:-64}
    mkdir -p $P; ln -sfn $(realpath $S1/collect_meta.json) $P/collect_meta.json
    $B - <<PY
import pandas as pd
e = pd.read_parquet("$S1/entities.parquet")
bridges = set(pd.read_parquet("$I")["e2_qid"])
e["negative_only"] = ~e["generic"] & ~e["qid"].isin(bridges)
e["generic"] = e["generic"] | e["negative_only"]
e.loc[e["qid"] == "paper:Barack Obama", "type"] = "person"
assert (~e["generic"]).sum() == 21, (~e["generic"]).sum()
e.to_parquet("$P/entities.parquet", index=False)
PY
    ;;
  mt)
    $B scripts/probes/collect_multiturn.py --config $C --probe-dir $S1 --out-dir $S2 --history-items data/three_hop_eval_v2.parquet \
      --stop-tokens "$STOPTOK";;
  extra)
    $B scripts/probes/collect_bridge_extra.py --config $C --probe-dir $P --out-dir $BX --samples 4 --stop-tokens "$STOPTOK" \
      --gen-batch-size ${GB:-32};;
  pairs)
    $B scripts/probes/collect_bridge_pairs.py --config $C --probe-dir $P --out-dir $G/probes_pairs --samples 2 --stop-tokens "$STOPTOK" \
      --gen-batch-size ${GB:-16};;
  train)
    mkdir -p $PX; cp $P/entities.parquet $PX/entities.parquet
    ln -sfn $(realpath $S1/collect_meta.json) $PX/collect_meta.json
    ln -sfn $(realpath $S1/activations) $PX/activations
    ln -sfn $(realpath $S2/multiturn_activations) $PX/multiturn_activations
    ln -sfn $(realpath $BX/bridge_extra_activations) $PX/bridge_extra_activations
    bash scripts/dr_model_job.sh $1 train;;
  layer)
    mkdir -p $G/layersel_pool_d $G/layersel_pool_x
    # provisional file (middle collected layer) only so that run_reply has a monitor layer; every layer is read
    L=($LAYERS); MID=${L[$(( ${#L[@]} / 2 ))]}
    for d in d x; do [ -e $G/layersel_pool_$d/layer_selection.json ] || \
      echo "{\"probes\": {\"selected_layer\": $MID, \"layers\": [${LAYERS// /, }]}, \"directions\": {\"selected_layer\": $MID}, \"provisional\": true}" \
        > $G/layersel_pool_$d/layer_selection.json; done
    bash scripts/run_layersel_copy.sh $1 d
    $B scripts/report/select_layer_copy.py --model $1 --probes d
    $B - <<PY
import json
s = json.load(open("$G/layersel_copy_d/layer_selection.json")); L = s["selected_layer"]
json.dump({"probes": {"selected_layer": L, "layers": s["layers"]}, "directions": {"selected_layer": L}, "copy_protocol": True,
           "source": "layersel_copy_d/layer_selection.json"}, open("$G/layersel_pool_d/layer_selection.json", "w"), indent=1)
print("chosen layer", L)
PY
    ;;
  trainlayer) bash scripts/newm_job.sh $1 train && bash scripts/newm_job.sh $1 layer;;
  *) echo "unknown phase $2"; exit 1;;
esac
echo "NEWM JOB DONE $1 $2 $(date -u)"
