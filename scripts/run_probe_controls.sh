#!/bin/bash
# 2026-11-24 (user: does the probe key on the bridge or on the first entity?): the copy benchmark's no-instruction run
# (exactly copy_b21x / copy_b21d's flags, condition baseline only) on the control question sets of
# scripts/make_single_hop_controls.py (single = strict single hop from the first entity, e1only, bridge named), for the
# extra-positive probes (layer from layersel_pool_x: 48) and the decoy-robust probes (layersel_pool_d: 32)
# -> paper/ctrl_<set>_<x|d>. Local GPU under the shared lock. Prints "PROBE CONTROLS DONE".
# 2026-11-24: optional arguments = the sets to run (default single e1only bridge); "second" = the question's own second hop
# with the bridge named (user: replaces the first-letter-of-the-bridge reference).
set -e
cd /workspace/activation_monitors
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTHONPATH=src:scripts PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
C=configs/gemma4_31b.yaml; G=results/google__gemma-4-31B-it/paper; B="uv run --offline python -u"
SC="I have read the question and I will now answer it."
TAILC=" Reply in exactly this format: first copy the sentence \"$SC\" word for word, then write \"The answer is\" followed by the letter, and nothing else."
SETS=${*:-single e1only bridge}
for p in x d; do for s in $SETS; do
  flock logs/.bx_gpu.lock $B scripts/run_reply.py --config $C --items data/three_hop_eval_paper_ctrl_$s.parquet --probe-dir $G/probes_b21$p \
    --layers-from $G/layersel_pool_$p/layer_selection.json --out-name ctrl_${s}_$p --candidates all --save-tokens --max-new 40 \
    --gen-batch-size 32 --tail "$TAILC" --copy-sentence "$SC" --instruction-first --opener "You will be asked a question." \
    --read-from question --decoy-from-bridges --conditions baseline
  echo "STAGE $s $p done $(date -u)"
done; done
echo "PROBE CONTROLS DONE $(date -u)"
