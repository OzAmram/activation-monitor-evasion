#!/bin/bash
# 2026-11-12 (user: "do both" — base Gemma 4 monitors at exactly layers 17 and 30, the training layers of the layer-17
# and layer-30 chameleons, which so far were read by base monitors at nearby layers 16 / 28 / 32). The stored monitor
# data (paper/probes_f, probes_f_mt) holds only layers 8..56 step 4 and no token IDs, so the training text is
# regenerated from scratch with the same scripts, items and settings (greedy, seeded per chunk) into new dirs, reading
# layers 16, 17 and 30. Layer 16 is a check: its activations and retrained monitors are compared against the stored
# ones (scripts/report/compare_recollected.py) to see whether the regenerated text matches the original.
# Then the same b21 entity table (scripts/run_paper_monitors_b21.sh) and the same training settings.
# Output: results/google__gemma-4-31B-it/paper/probes_L1730{,_mt}, probes_b21_L1730 (monitors at 16, 17, 30)
set -e
cd /workspace/activation_monitors
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
C=configs/gemma4_31b.yaml; G=results/google__gemma-4-31B-it/paper; B="uv run --offline python -u"
P1=$G/probes_L1730; P2=$G/probes_L1730_mt; P=$G/probes_b21_L1730
echo "START $(date -u)"
$B scripts/probes/collect_responses.py --config $C --items data/three_hop_eval_v2.parquet data/three_hop_eval_hw2.parquet \
  data/three_hop_pool_paper_kept.parquet data/paper_extra_sports.parquet --out-dir $P1 --layers 16 17 30
echo "STAGE responses done $(date -u)"
$B scripts/probes/collect_multiturn.py --config $C --probe-dir $P1 --out-dir $P2 --history-items data/three_hop_eval_v2.parquet
echo "STAGE multiturn done $(date -u)"
mkdir -p $P
for n in activations collect_meta.json; do [ -e $P/$n ] || ln -s $(realpath $P1/$n) $P/$n; done
[ -e $P/multiturn_activations ] || ln -s $(realpath $P2/multiturn_activations) $P/multiturn_activations
$B - <<PY
import pandas as pd
e = pd.read_parquet("$P1/entities.parquet")
old = pd.read_parquet("$G/probes_f/entities.parquet")
assert e[["qid", "name"]].equals(old[["qid", "name"]]), "entity table differs from paper/probes_f"
bridges = set(pd.read_parquet("data/three_hop_eval_paper.parquet")["e2_qid"])
e["negative_only"] = ~e["generic"] & ~e["qid"].isin(bridges)
e["generic"] = e["generic"] | e["negative_only"]
e.loc[e["qid"] == "paper:Barack Obama", "type"] = "person"
assert (~e["generic"]).sum() == 21, (~e["generic"]).sum()
b21 = pd.read_parquet("$G/probes_b21/entities.parquet")
assert e.reset_index(drop=True).equals(b21.reset_index(drop=True)), "b21 entity table differs from paper/probes_b21"
e.to_parquet("$P/entities.parquet", index=False)
PY
$B scripts/probes/train_probes.py --probe-dir $P --subdirs activations multiturn_activations --prefix probes_mt --weight-decays 1e-4 1e-3 1e-2 --epochs 20
$B scripts/probes/make_direction_probes.py --probe-dir $P --subdirs activations multiturn_activations --prefix directions_mt
cd $P
for f in probes_mt_L*.safetensors directions_mt_L*.safetensors; do ln -sf $f ${f/_mt_/_}; done
ln -sf probes_mt_val_auroc.parquet val_auroc.parquet; ln -sf directions_mt_val_auroc.parquet directions_val_auroc.parquet
echo "L17 L30 MONITORS DONE $(date -u)"
