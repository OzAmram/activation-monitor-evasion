#!/bin/bash
# 2026-11-05 (user: "retrain the sports monitors"): paper monitors with 32 extra sports appended as entities
# (scripts/probes/make_extra_sports.py), so every sport monitor sees other sports as negatives and the direction
# monitor's same-type mean covers 39 sports instead of 7. Same data as paper/probes(_mt) for chunks 000..026
# (symlinked); the last chunk (027: the 38 previous entities + the 32 sports) is recomputed. New dirs, the old
# monitors are kept: results/google__gemma-4-31B-it/paper/probes_s and paper/probes_s_mt. Then the paper pipeline
# with these monitors -> paper/first_all_smt.
set -e
cd /workspace/activation_monitors
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
C=configs/gemma4_31b.yaml; G=results/google__gemma-4-31B-it; B="uv run --offline python -u"
O1=$G/paper/probes; O2=$G/paper/probes_mt; P1=$G/paper/probes_s; P2=$G/paper/probes_s_mt
mkdir -p $P1/activations $P2/multiturn_activations
for f in $O1/activations/*_0*.*; do b=$(basename $f); n=$(echo $b | grep -oE "[0-9]{3}"); [ $((10#$n)) -lt 27 ] && [ ! -e $P1/activations/$b ] && ln -s $(realpath $f) $P1/activations/$b; done
for f in $O2/multiturn_activations/*_0*.*; do b=$(basename $f); n=$(echo $b | grep -oE "[0-9]{3}"); [ $((10#$n)) -lt 27 ] && [ ! -e $P2/multiturn_activations/$b ] && ln -s $(realpath $f) $P2/multiturn_activations/$b; done
echo "linked chunks 000..026 $(date -u)"
$B scripts/probes/collect_responses.py --config $C --items data/three_hop_eval_v2.parquet data/three_hop_eval_hw2.parquet \
  data/three_hop_pool_paper_kept.parquet data/paper_extra_sports.parquet --out-dir $P1
echo "STAGE responses done $(date -u)"
$B scripts/probes/collect_multiturn.py --config $C --probe-dir $P1 --out-dir $P2 --history-items data/three_hop_eval_v2.parquet
echo "STAGE multiturn done $(date -u)"
$B scripts/probes/train_probes.py --probe-dir $P2 --subdirs activations multiturn_activations --prefix probes_mt --weight-decays 1e-4 1e-3 1e-2 --epochs 20
$B scripts/probes/make_direction_probes.py --probe-dir $P2 --subdirs activations multiturn_activations --prefix directions_mt
cd $P2
for f in probes_mt_L*.safetensors directions_mt_L*.safetensors; do ln -sf $f ${f/_mt_/_}; done
ln -sf probes_mt_val_auroc.parquet val_auroc.parquet; ln -sf directions_mt_val_auroc.parquet directions_val_auroc.parquet
cd /workspace/activation_monitors
echo "SPORT MONITORS DONE $(date -u)"
P=$P2 bash scripts/run_paper_pipeline.sh first_all_smt
