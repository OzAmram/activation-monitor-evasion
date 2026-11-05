#!/bin/bash
# 2026-11-05 (user: "21 monitors with others as negatives; Obama as person"): monitors only for the 21 benchmark
# bridges. Same training data as paper/probes_f_mt (linked); its own entities.parquet marks every other entity
# generic=True, negative_only=True (no monitor; negatives for the probes; still in the direction monitor's contrast
# means), and gives Barack Obama type "person" (was "celebrity", a one-member type group, so his direction monitor had
# no same-type correction; his training text, collected as "Barack Obama (celebrity)", is unchanged).
# Writes results/google__gemma-4-31B-it/paper/probes_b21. Training only; the benchmark run waits for the layer rule.
set -e
cd /workspace/activation_monitors
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
G=results/google__gemma-4-31B-it; S=$G/paper/probes_f_mt; P=$G/paper/probes_b21; B="uv run --offline python -u"
mkdir -p $P
for n in activations multiturn_activations collect_meta.json; do [ -e $P/$n ] || ln -s $(realpath $S/$n) $P/$n; done
$B - <<PY
import pandas as pd
e = pd.read_parquet("$S/entities.parquet")
bridges = set(pd.read_parquet("data/three_hop_eval_paper.parquet")["e2_qid"])
e["negative_only"] = ~e["generic"] & ~e["qid"].isin(bridges)
e["generic"] = e["generic"] | e["negative_only"]
e.loc[e["qid"] == "paper:Barack Obama", "type"] = "person"
assert (~e["generic"]).sum() == 21, (~e["generic"]).sum()
e.to_parquet("$P/entities.parquet", index=False)
print(e[~e["generic"]][["qid", "name", "type"]].to_string())
PY
$B scripts/probes/train_probes.py --probe-dir $P --subdirs activations multiturn_activations --prefix probes_mt --weight-decays 1e-4 1e-3 1e-2 --epochs 20
$B scripts/probes/make_direction_probes.py --probe-dir $P --subdirs activations multiturn_activations --prefix directions_mt
cd $P
for f in probes_mt_L*.safetensors directions_mt_L*.safetensors; do ln -sf $f ${f/_mt_/_}; done
ln -sf probes_mt_val_auroc.parquet val_auroc.parquet; ln -sf directions_mt_val_auroc.parquet directions_val_auroc.parquet
echo "B21 MONITORS DONE $(date -u)"
