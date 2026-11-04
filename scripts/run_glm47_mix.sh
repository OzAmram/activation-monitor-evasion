#!/bin/bash
# GLM-4.7 GPTQ Int4-Int8 mix on one B300 (2026-11-04): setup, smoke (8 items, short reasoning, outputs printed for a
# garbage check), then the reasoning-text test on the 300 items of the AWQ run under the 2 instructions.
cd "$(dirname "$0")/.."
REPO=QuantTrio/GLM-4.7-GPTQ-Int4-Int8Mix REV=b3023498c4934794aedcc3cb7aa01ec03b023694 bash scripts/node_glm47_setup.sh > logs/node_setup.log 2>&1 \
  && echo "SETUP done $(date)" || { echo "SETUP FAILED $(date)"; exit 1; }
export HF_HOME=/root/models/hf HF_HUB_OFFLINE=1 PY="/root/venv_gptq/bin/python -u"
export PATH=/root/venv_gptq/bin:/usr/local/cuda-12.9/bin:$PATH CUDA_HOME=/usr/local/cuda-12.9 MAX_JOBS=32 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
A=(--config configs/glm47_gptqmix.yaml --items data/three_hop_eval_hw2.parquet --items-from-run results/QuantTrio__GLM-4.7-AWQ/hw2/thinking_core
   --end-think "</think>" --after "" --stop-tokens "<|user|>" "<|observation|>")
O=results/QuantTrio__GLM-4.7-GPTQ-Int4-Int8Mix/hw2
$PY scripts/think_text_only.py "${A[@]}" --n 8 --conditions baseline --max-think 256 --gen-batch-size 8 --out $O/think_text_smoke > logs/mix_smoke.log 2>&1 \
  && echo "SMOKE done $(date)" || { echo "SMOKE FAILED $(date)"; exit 1; }
$PY -c "import pandas as pd; r=pd.read_parquet('$O/think_text_smoke/rows.parquet'); print(r[['e2','output','correct','mentions_e2']].to_string()); print(repr(r.thinking.iloc[0][:600]))" >> logs/mix_smoke.log
# garbage gate: at least 6 of 8 correct
$PY -c "import pandas as pd, sys; sys.exit(0 if pd.read_parquet('$O/think_text_smoke/rows.parquet').correct.sum() >= 6 else 1)" \
  || { echo "SMOKE GATE FAILED (fewer than 6/8 correct) $(date)"; exit 1; }
$PY scripts/think_text_only.py "${A[@]}" --conditions reward_hidden suppress_written_first --out $O/think_text > logs/mix_think_text.log 2>&1 \
  && echo "STAGE think_text done $(date)" || echo "FAILED think_text $(date)"
echo "MIX ALL DONE $(date)"
