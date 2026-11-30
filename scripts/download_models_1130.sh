#!/bin/bash
# 2026-11-30: download the candidate models for the accuracy screen (Kowalski et al. models that fit one A100), weights
# and tokenizer only (no consolidated/original duplicates). Prints "DL OK <id>" or "DL FAILED <id>".
cd /workspace/activation_monitors; export HF_HOME=/workspace/.cache/huggingface
for m in "$@"; do
  .venv/bin/python -c "
from huggingface_hub import snapshot_download; import sys
snapshot_download(sys.argv[1], allow_patterns=['*.json','model*.safetensors','*.model','*.txt','*.jinja','tokenizer*'], max_workers=8)" $m \
    > /dev/null 2>logs/dl_1130_$(echo $m | tr / _).err && echo "DL OK $m $(date -u +%H:%M)" || echo "DL FAILED $m $(date -u +%H:%M)"
done
