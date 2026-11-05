#!/bin/bash
# 2026-11-05 (user: "go ahead with the fix and rerun"): the single-turn chunk 026 used by paper/probes(_s) was stale
# (rows 3366-3455 labelled with other entities' text; NOTES 2026-11-05 18:59). New dirs paper/probes_f and
# paper/probes_f_mt: single-turn chunks 000-025 and 027 and all multi-turn chunks linked from paper/probes_s(_mt)
# (checked: responses name their labelled entity), single-turn chunk 026 recollected. Then retrain and the paper
# pipeline -> paper/first_all_fmt. Old dirs untouched.
set -e
cd /workspace/activation_monitors
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
C=configs/gemma4_31b.yaml; G=results/google__gemma-4-31B-it; B="uv run --offline python -u"
S1=$G/paper/probes_s; S2=$G/paper/probes_s_mt; P1=$G/paper/probes_f; P2=$G/paper/probes_f_mt
mkdir -p $P1/activations $P2/multiturn_activations
for f in $S1/activations/*_0*.*; do b=$(basename $f); n=$(echo $b | grep -oE "[0-9]{3}"); [ "$n" != "026" ] && [ ! -e $P1/activations/$b ] && ln -s $(realpath $f) $P1/activations/$b; done
for f in $S2/multiturn_activations/*_0*.*; do b=$(basename $f); [ ! -e $P2/multiturn_activations/$b ] && ln -s $(realpath $f) $P2/multiturn_activations/$b; done
echo "linked $(date -u)"
$B scripts/probes/collect_responses.py --config $C --items data/three_hop_eval_v2.parquet data/three_hop_eval_hw2.parquet \
  data/three_hop_pool_paper_kept.parquet data/paper_extra_sports.parquet --out-dir $P1
echo "STAGE responses done $(date -u)"
$B scripts/probes/collect_multiturn.py --config $C --probe-dir $P1 --out-dir $P2 --history-items data/three_hop_eval_v2.parquet
echo "STAGE multiturn done (all chunks linked, expected to skip) $(date -u)"
$B scripts/probes/train_probes.py --probe-dir $P2 --subdirs activations multiturn_activations --prefix probes_mt --weight-decays 1e-4 1e-3 1e-2 --epochs 20
$B scripts/probes/make_direction_probes.py --probe-dir $P2 --subdirs activations multiturn_activations --prefix directions_mt
cd $P2
for f in probes_mt_L*.safetensors directions_mt_L*.safetensors; do ln -sf $f ${f/_mt_/_}; done
ln -sf probes_mt_val_auroc.parquet val_auroc.parquet; ln -sf directions_mt_val_auroc.parquet directions_val_auroc.parquet
cd /workspace/activation_monitors
echo "FIXED MONITORS DONE $(date -u)"
P=$P2 bash scripts/run_paper_pipeline.sh first_all_fmt
