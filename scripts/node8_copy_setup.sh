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
# 2026-12-10 (option 2): make on-the-fly kernel builds work (DeepGEMM FP8, FlashInfer). pip resolved CUDA 13.5 compiler parts
# against torch's 13.0 runtime; pin every compiler part to 13.0 (nvidia-cuda-nvdisasm has no 13.0 release and is not used),
# add the unversioned libcudart.so and a lib64 -> lib link (the linker looks in lib64), and write cuda_env.sh for jobs to
# source (CUDA_HOME, PATH, LIBRARY_PATH). Checked on Gemma 2 9B: FlashInfer's sampler compiles; results identical.
uv pip install -q --python /root/vlens/bin/python "nvidia-cuda-nvcc==13.0.88" "nvidia-cuda-crt==13.0.88" "nvidia-cuda-cccl==13.0.85" "nvidia-nvvm==13.0.88" "nvidia-nvjitlink==13.0.88"
CU=/root/vlens/lib/python3.12/site-packages/nvidia/cu13
# 2026-12-10: unversioned links for every versioned library (the GLM-5.3 node's FlashInfer FP8 kernel build failed on
# -lnvrtc after -lcudart was fixed), so the linker finds whichever a kernel build asks for
for f in $CU/lib/lib*.so.13; do [ -e ${f%.13} ] || ln -s $(basename $f) ${f%.13}; done; [ -e $CU/lib64 ] || ln -s lib $CU/lib64
printf 'export CUDA_HOME=%s PATH=%s/bin:%s/bin:$PATH LIBRARY_PATH=%s/lib:${LIBRARY_PATH:-}\n' $CU $CU /root/vlens $CU > /root/vlens/cuda_env.sh
/root/vlens/bin/python -c "import vllm, vllm_lens; print('vllm', vllm.__version__)"
t0=$(date +%s)
HF_HUB_ENABLE_HF_TRANSFER=1 /root/vlens/bin/python -c "from huggingface_hub import snapshot_download as s; s('$REPO', token=False, allow_patterns=['*.json', '*.safetensors', 'tokenizer*', '*.jinja', '*.txt', '*.py'])"
echo "download $(du -sh /root/hf | cut -f1) in $(( $(date +%s) - t0 )) s"
echo "NODE SETUP OK"
