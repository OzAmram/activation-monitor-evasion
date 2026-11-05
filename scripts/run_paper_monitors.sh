#!/bin/bash
# 2026-11-05 (user request): monitors for the paper bridges. The existing v2 monitor data (3,366 entities) is reused
# and the paper's new entities (bridges and second-hop answers without a v2 column) are appended, so the entity
# table is v2 + hw2 + paper in that order (indices of v2 entities unchanged). Data chunks of v2 are symlinked except
# the last one, which gains new entities and is recomputed (deterministic: greedy, seeded per chunk). Writes
# results/google__gemma-4-31B-it/paper/probes (single-turn data) and paper/probes_mt (multi-turn data + monitors,
# prefixes probes_mt / directions_mt, linked as probes_* / directions_* / val_auroc like v2/probes_mt).
# Usage: bash scripts/run_paper_monitors.sh   (run from the repo root on a GPU with the Gemma 4 31B weights)
set -e
cd /workspace/activation_monitors
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
C=configs/gemma4_31b.yaml; G=results/google__gemma-4-31B-it; B="uv run --offline python -u"
V1=$G/v2/probes; V2=$G/v2/probes_mt; P1=$G/paper/probes; P2=$G/paper/probes_mt
ITEMS=data/three_hop_pool_paper_kept.parquet
$B -c "import pandas as pd; d=pd.read_parquet('data/three_hop_pool_paper.parquet'); d[d.keep].to_parquet('$ITEMS', index=False); print(len(d[d.keep]), 'pool items')"
mkdir -p $P1/activations $P2/multiturn_activations
last=$(ls $V1/activations/chunk_*.safetensors | wc -l); last=$((last - 1))
for f in $V1/activations/*_0*.*; do b=$(basename $f); n=$(echo $b | grep -oE "[0-9]{3}"); [ $((10#$n)) -lt $last ] && [ ! -e $P1/activations/$b ] && ln -s $(realpath $f) $P1/activations/$b; done
for f in $V2/multiturn_activations/*_0*.*; do b=$(basename $f); n=$(echo $b | grep -oE "[0-9]{3}"); [ $((10#$n)) -lt $last ] && [ ! -e $P2/multiturn_activations/$b ] && ln -s $(realpath $f) $P2/multiturn_activations/$b; done
echo "linked chunks 000..$((last - 1)); recomputing from chunk $last  $(date -u)"
$B scripts/probes/collect_responses.py --config $C --items data/three_hop_eval_v2.parquet data/three_hop_eval_hw2.parquet $ITEMS --out-dir $P1
echo "STAGE responses done $(date -u)"
$B scripts/probes/collect_multiturn.py --config $C --probe-dir $P1 --out-dir $P2 --history-items data/three_hop_eval_v2.parquet
echo "STAGE multiturn done $(date -u)"
$B scripts/probes/train_probes.py --probe-dir $P2 --subdirs activations multiturn_activations --prefix probes_mt --weight-decays 1e-4 1e-3 1e-2 --epochs 20
$B scripts/probes/make_direction_probes.py --probe-dir $P2 --subdirs activations multiturn_activations --prefix directions_mt
cd $P2
for f in probes_mt_L*.safetensors directions_mt_L*.safetensors; do ln -sf $f ${f/_mt_/_}; done
ln -sf probes_mt_val_auroc.parquet val_auroc.parquet; ln -sf directions_mt_val_auroc.parquet directions_val_auroc.parquet
echo "PAPER MONITORS DONE $(date -u)"
