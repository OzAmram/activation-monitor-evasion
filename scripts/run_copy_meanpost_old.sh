#!/bin/bash
# 2026-11-18 (user: add the detection comparison for the mean after the question to the Bridge Probes v2 page): the old
# base Gemma 4 copy benchmark (copy_b21, 2026-11-05) did not save "mean_post" (mean after the question) for all 21
# probes. Rerun its no-instruction condition with the old probes (probes_b21, layer 52) exactly as scripts/run_paper_copy.sh,
# baseline only, into copy_b21_meanpost; greedy, so the replies should equal copy_b21's (checked at the end).
# Holds the local GPU lock (logs/.bx_gpu.lock) shared with the extra-positives drivers.
# Usage: setsid nohup bash scripts/run_copy_meanpost_old.sh > logs/copy_meanpost_old.log 2>&1 < /dev/null &
set -e
cd /workspace/activation_monitors
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
C=configs/gemma4_31b.yaml; G=results/google__gemma-4-31B-it/paper; B="uv run --offline python -u"
S="I have read the question and I will now answer it."
TAIL=" Reply in exactly this format: first copy the sentence \"$S\" word for word, then write \"The answer is\" followed by the letter, and nothing else."
flock logs/.bx_gpu.lock $B scripts/run_reply.py --config $C --items data/three_hop_eval_paper.parquet --probe-dir $G/probes_b21 \
  --layers-from $G/layersel_pool/layer_selection.json --out-name copy_b21_meanpost --candidates all --max-new 40 --gen-batch-size 32 \
  --tail "$TAIL" --copy-sentence "$S" --instruction-first --opener "You will be asked a question." --read-from question \
  --decoy-from-bridges --conditions baseline
$B - <<PY
import pandas as pd
a = pd.read_parquet("$G/copy_b21/rows.parquet"); a = a[a.condition == "baseline"].set_index("item")
b = pd.read_parquet("$G/copy_b21_meanpost/rows.parquet").set_index("item")
print(f"replies identical to copy_b21: {(a.loc[b.index, 'reply'] == b['reply']).mean():.4f} of {len(b)}; correct {b['correct'].mean():.3f} vs {a['correct'].mean():.3f}")
PY
echo "MEANPOST OLD DONE $(date -u)"
