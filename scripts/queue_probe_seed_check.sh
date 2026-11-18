#!/bin/bash
# 2026-11-17: after scripts/run_bridge_extra_gemma4_rest.sh frees the local GPU, retrain probes_b21r and probes_b21x with
# seed 1 (same data and settings; prefix probes_seed1, layers 32 48 52 only) and print the seed-stability table
# (scripts/report/probe_seed_stability.py) to results/google__gemma-4-31B-it/paper/probe_seed_stability.md.
# Usage: setsid nohup bash scripts/queue_probe_seed_check.sh > logs/probe_seed_check.log 2>&1 < /dev/null &
# (2026-11-18: the wait for the pipeline was removed: its pgrep matched the launching shell, whose command line named
# the resume script, and blocked for 5.5 h. Run it directly, before the resume driver.)
cd /workspace/activation_monitors
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTHONPATH=src:scripts
G=results/google__gemma-4-31B-it/paper; B="uv run --offline python -u"
$B scripts/probes/train_probes.py --probe-dir $G/probes_b21r --subdirs activations multiturn_activations --prefix probes_seed1 \
  --weight-decays 1e-4 1e-3 1e-2 --epochs 20 --seed 1 --layers 32 48 52 || { echo "SEED CHECK FAILED"; exit 1; }
$B scripts/probes/train_probes.py --probe-dir $G/probes_b21x --subdirs activations multiturn_activations bridge_extra_activations \
  --prefix probes_seed1 --weight-decays 1e-4 1e-3 1e-2 --epochs 20 --seed 1 --layers 32 48 52 || { echo "SEED CHECK FAILED"; exit 1; }
$B scripts/report/probe_seed_stability.py 32 48 52 > $G/probe_seed_stability.md && cat $G/probe_seed_stability.md && echo "SEED CHECK DONE"
