#!/bin/bash
# 2026-12-10 (user: OK for the GLM-5.3 node to copy the weights over): runs ON an 8-GPU node that has no shared volume.
# Expects our code in /root/am (sent by scripts/node8_vlens_run.sh). Installs the vLLM environment in /root/vlens (same
# pins as scripts/vlens_env.sh: vllm 0.30.0, vllm-lens 1.3.0, ninja) and downloads the model to /root/hf anonymously
# (public model; keeps the transfer off our Hugging Face account's quota). Prints "NODE SETUP OK" when done.
# Usage (on the node): bash /root/am/scripts/node8_copy_setup.sh REPO
set -e
REPO=$1; export UV_PYTHON_INSTALL_DIR=/root/uvpython UV_CACHE_DIR=/root/uvcache HF_HOME=/root/hf
command -v uv >/dev/null || pip install -q uv
[ -x /root/vlens/bin/python ] || uv venv -q --python 3.12 --python-preference only-managed /root/vlens
uv pip install -q --python /root/vlens/bin/python "vllm==0.30.0" "vllm-lens==1.3.0" ninja pandas pyarrow pyyaml safetensors scipy hf_transfer
/root/vlens/bin/python -c "import vllm, vllm_lens; print('vllm', vllm.__version__)"
t0=$(date +%s)
HF_HUB_ENABLE_HF_TRANSFER=1 /root/vlens/bin/python -c "from huggingface_hub import snapshot_download as s; s('$REPO', token=False, allow_patterns=['*.json', '*.safetensors', 'tokenizer*', '*.jinja', '*.txt', '*.py'])"
echo "download $(du -sh /root/hf | cut -f1) in $(( $(date +%s) - t0 )) s"
echo "NODE SETUP OK"
