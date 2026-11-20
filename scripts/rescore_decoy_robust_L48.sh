#!/bin/bash
# 2026-11-20 (user: "yes re-score at layer 48 too"): the decoy-robust probes (probes_b21d) were read at layer 32, the
# layer their selection picked (tied at 1.000 with 48 and 56; earliest wins); the extra-positives probes at 48. Re-score
# the no-bridge and no-bridge-or-decoy instructions with probes_b21d at layer 48 to separate the data change from the
# layer change -> final_probes_d48_nb1..5, _nd1..5. Local GPU under the shared lock.
cd /workspace/activation_monitors
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTHONPATH=src:scripts PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
G=results/google__gemma-4-31B-it/paper
for S in _nb1 _nb2 _nb3 _nb4 _nb5 _nd1 _nd2 _nd3 _nd4 _nd5; do
  flock logs/.bx_gpu.lock uv run --offline python -u scripts/final_eval.py --config configs/gemma4_31b.yaml --probe-dir $G/probes_b21d \
    --layers-from $G/layersel_pool_d/layer_selection.json --layer 48 --monitor probes --search-dir $G --suffix $S \
    --out $G/final_probes_d48$S --gen-batch-size 32 || { echo "RESCORE L48 FAILED $S"; exit 1; }
done
echo "RESCORE L48 DONE $(date -u)"
