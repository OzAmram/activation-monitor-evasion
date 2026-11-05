#!/bin/bash
# 2026-11-05 (user: "use the leftover pool questions for layer selection"): the 535 pool questions not selected for the
# benchmark (data/three_hop_pool_paper_leftover.parquet; the 49 without an answer letter, unfinished Shakespeare drafts, dropped), no instruction, standard framing, peak from the question's
# first token through the reply, all 13 collected layers, 21-bridge monitors paper/probes_b21. Then
# scripts/probes/select_layer_pool.py (earliest layer within one SE of the best).
set -e
cd /workspace/activation_monitors
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
C=configs/gemma4_31b.yaml; P=results/google__gemma-4-31B-it/paper/probes_b21; I=data/three_hop_pool_paper_leftover.parquet
B="uv run --offline python -u"
TAIL=' Answer with exactly one sentence, "The answer is" followed by the letter, and nothing else.'
$B -c "import pandas as pd; d=pd.read_parquet('data/three_hop_pool_paper.parquet'); d=d[~d.keep & (d.letter.astype(str).str.len() == 1)]; d.reset_index(drop=True).to_parquet('$I', index=False); print(len(d), 'leftover pool questions with a one-letter answer')"
V=$($B -c "import pandas as pd; print(pd.read_parquet('$I')['dataset_version'].iloc[0])" | tail -1)
$B scripts/run_reply.py --config $C --items $I --probe-dir $P --out-name layersel_pool --candidates all --max-per-e2 1000 \
  --max-new 8 --gen-batch-size 32 --prefill "The answer is" --tail "$TAIL" --instruction-first \
  --opener "You will be asked a question." --read-from question --decoy-from-bridges --conditions baseline \
  --extra-layers 8 12 16 20 24 28 32 36 40 44 48 52 56
$B scripts/probes/select_layer_pool.py --items $I --probe-dir $P --run results/google__gemma-4-31B-it/$V/layersel_pool
echo "LAYER SELECTION DONE $(date -u)"
