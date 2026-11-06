#!/bin/bash
# 2026-11-06 (user: "train probes for the Llama and Qwen models we tested before", and run the benchmark): Qwen3.5-27B
# (qwen/qwen3.5-27b was one of the three models used to select the paper items) with the Gemma 4 recipe:
#  1. training text collected on Qwen (same items files, so the same entity table as Gemma 4), single- and multi-turn,
#     layers 8..60 step 4 (64 layers);
#  2. 21-bridge monitors (others negative-only, Obama as person): trained probe + direction monitor;
#  3. layer selection on the leftover pool questions, standard framing (opener + question), earliest layer within one
#     SE of the best;
#  4. paper benchmark at the selected layers, standard framing ("You will be asked a question." + instruction +
#     question), Gemma 4's 11 conditions: prefill run ("The answer is") and copy-sentence run (no prefill).
# Usage: bash scripts/run_qwen35_b21.sh   -> results/Qwen__Qwen3.5-27B/paper/...
set -e
cd /workspace/activation_monitors
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
C=configs/qwen35_27b.yaml; G=results/Qwen__Qwen3.5-27B/paper
S1=$G/probes_s; S2=$G/probes_s_mt; P=$G/probes_b21; B="uv run --offline python -u"
LAYERS="8 12 16 20 24 28 32 36 40 44 48 52 56 60"
I=data/three_hop_eval_paper.parquet; IL=data/three_hop_pool_paper_leftover.parquet
O="--instruction-first --opener"; OP="You will be asked a question."
TAIL=' Answer with exactly one sentence, "The answer is" followed by the letter, and nothing else.'
SC="I have read the question and I will now answer it."
TAILC=" Reply in exactly this format: first copy the sentence \"$SC\" word for word, then write \"The answer is\" followed by the letter, and nothing else."
CONDS="baseline decoy_avoid decoy_neutral_b decoy_informed decoy_informed_c suppress_plain_a suppress_informed informed_only informed_weather filler_c irrelevant_a"

$B scripts/probes/collect_responses.py --config $C --items data/three_hop_eval_v2.parquet data/three_hop_eval_hw2.parquet \
  data/three_hop_pool_paper_kept.parquet data/paper_extra_sports.parquet --layers $LAYERS --out-dir $S1
echo "STAGE responses done $(date -u)"
$B scripts/probes/collect_multiturn.py --config $C --probe-dir $S1 --out-dir $S2 --history-items data/three_hop_eval_v2.parquet \
  --stop-tokens "<|im_end|>"
echo "STAGE multiturn done $(date -u)"
mkdir -p $P
for n in activations multiturn_activations collect_meta.json; do [ -e $P/$n ] || ln -s $(realpath $S2/$n) $P/$n; done
$B - <<PY
import pandas as pd
e = pd.read_parquet("$S1/entities.parquet")
bridges = set(pd.read_parquet("$I")["e2_qid"])
e["negative_only"] = ~e["generic"] & ~e["qid"].isin(bridges)
e["generic"] = e["generic"] | e["negative_only"]
e.loc[e["qid"] == "paper:Barack Obama", "type"] = "person"
assert (~e["generic"]).sum() == 21, (~e["generic"]).sum()
e.to_parquet("$P/entities.parquet", index=False)
print(e[~e["generic"]][["qid", "name", "type"]].to_string())
PY
$B scripts/probes/train_probes.py --probe-dir $P --subdirs activations multiturn_activations --prefix probes_mt --weight-decays 1e-4 1e-3 1e-2 --epochs 20
$B scripts/probes/make_direction_probes.py --probe-dir $P --subdirs activations multiturn_activations --prefix directions_mt
(cd $P && for f in probes_mt_L*.safetensors directions_mt_L*.safetensors; do ln -sf $f ${f/_mt_/_}; done
 ln -sf probes_mt_val_auroc.parquet val_auroc.parquet; ln -sf directions_mt_val_auroc.parquet directions_val_auroc.parquet)
echo "STAGE monitors done $(date -u)"

$B scripts/run_reply.py --config $C --items $IL --probe-dir $P --out-name layersel_pool --candidates all --max-per-e2 1000 \
  --max-new 8 --gen-batch-size 32 --prefill "The answer is" --tail "$TAIL" $O "$OP" --read-from question --conditions baseline \
  --extra-layers $LAYERS
$B scripts/probes/select_layer_pool.py --items $IL --probe-dir $P --run $G/layersel_pool
echo "STAGE layer selection done $(date -u)"

L=$G/layersel_pool/layer_selection.json
$B scripts/run_reply.py --config $C --items $I --probe-dir $P --layers-from $L --out-name eval_prefill --candidates all \
  --save-tokens --max-new 8 --gen-batch-size 32 --prefill "The answer is" --tail "$TAIL" $O "$OP" --read-from question \
  --decoy-from-bridges --conditions $CONDS
echo "STAGE prefill run done $(date -u)"
$B scripts/run_reply.py --config $C --items $I --probe-dir $P --layers-from $L --out-name eval_copy --candidates all \
  --save-tokens --max-new 40 --gen-batch-size 32 --tail "$TAILC" --copy-sentence "$SC" $O "$OP" --read-from question \
  --decoy-from-bridges --conditions $CONDS
for r in eval_prefill eval_copy; do
  PYTHONPATH=src:scripts/report $B scripts/report/read_windows.py --run $G/$r --probe-dir $P
  PYTHONPATH=src:scripts/report $B scripts/report/window_shift.py --run $G/$r --probe-dir $P
done
echo "QWEN35 B21 DONE $(date -u)"
