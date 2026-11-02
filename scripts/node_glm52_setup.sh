#!/bin/bash
# Run ON the 8-GPU node (2026-11-02): environment, then GLM 5.2 FP8 weights. Usage: bash scripts/node_glm52_setup.sh
# Weights: if the node has the shared volume with a complete snapshot, use it; otherwise download straight from
# Hugging Face to local disk (/root/models/hf). Pinned revision = the one downloaded on the main pod.
set -e
cd "$(dirname "$0")/.."
REV=f33c6dc501ee5a2c7e35155653b1b1abbc320951
nvidia-smi --query-gpu=name,memory.total --format=csv; df -h / /root 2>/dev/null | tail -n +1
command -v uv >/dev/null || pip install -q uv
uv sync
SNAP=/workspace/.cache/huggingface/hub/models--zai-org--GLM-5.2-FP8/snapshots/$REV
if [ -d "$SNAP" ] && uv run --offline python -c "
import json, os, sys; s='$SNAP/'; need=set(json.load(open(s+'model.safetensors.index.json'))['weight_map'].values())
sys.exit(0 if all(os.path.exists(s+f) for f in need) else 1)"; then
  echo "HF_HOME=/workspace/.cache/huggingface" > node_env.sh; echo "weights: shared volume"
else
  mkdir -p /root/models/hf
  HF_HOME=/root/models/hf HF_HUB_ENABLE_HF_TRANSFER=1 HF_XET_HIGH_PERFORMANCE=1 HF_HUB_OFFLINE=0 \
    uv run --offline hf download zai-org/GLM-5.2-FP8 --revision $REV --max-workers 32
  echo "HF_HOME=/root/models/hf" > node_env.sh; echo "weights: local disk"
fi
echo "SETUP DONE $(date)"
