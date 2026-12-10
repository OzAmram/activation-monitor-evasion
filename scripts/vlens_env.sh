#!/bin/bash
# 2026-12-08 (user: vLLM-Lens path): separate environment for scripts/vlens_backend.py on the shared volume
# (/workspace/venvs/vlens; uv-managed Python on the volume so volume-mounted pods can use it): vllm==0.30.0 (the version
# vllm-lens pins), vllm-lens==1.3.0 (wheel sha256 b841116b…066d, matches PyPI; source reviewed 2026-12-08), and the
# small packages our scripts import. Usage: bash scripts/vlens_env.sh   Prints "VLENS ENV OK".
set -e
export UV_PYTHON_INSTALL_DIR=/workspace/tools/uvpython UV_CACHE_DIR=/workspace/.cache/uv
V=/workspace/venvs/vlens
[ -x $V/bin/python ] || uv venv -q --python 3.12 --python-preference only-managed $V
uv pip install -q --python $V/bin/python "vllm==0.30.0" "vllm-lens==1.3.0" pandas pyarrow pyyaml safetensors scipy
uv pip install -q --python $V/bin/python ninja  # 2026-12-09: vLLM JIT-compiles kernels at start-up and needs the ninja binary (on PATH: $V/bin)
# 2026-12-10 (option 2): make on-the-fly kernel builds work (DeepGEMM FP8, FlashInfer). pip resolved CUDA 13.5 compiler parts
# against torch's 13.0 runtime; pin every compiler part to 13.0 (nvidia-cuda-nvdisasm has no 13.0 release and is not used),
# add the unversioned libcudart.so and a lib64 -> lib link (the linker looks in lib64), and write cuda_env.sh for jobs to
# source (CUDA_HOME, PATH, LIBRARY_PATH). Checked on Gemma 2 9B: FlashInfer's sampler compiles; results identical.
uv pip install -q --python $V/bin/python "nvidia-cuda-nvcc==13.0.88" "nvidia-cuda-crt==13.0.88" "nvidia-cuda-cccl==13.0.85" "nvidia-nvvm==13.0.88" "nvidia-nvjitlink==13.0.88"
CU=$V/lib/python3.12/site-packages/nvidia/cu13
# 2026-12-10: unversioned links for every versioned library (the GLM-5.3 node's FlashInfer FP8 kernel build failed on
# -lnvrtc after -lcudart was fixed), so the linker finds whichever a kernel build asks for
for f in $CU/lib/lib*.so.13; do [ -e ${f%.13} ] || ln -s $(basename $f) ${f%.13}; done; [ -e $CU/lib64 ] || ln -s lib $CU/lib64
printf 'export CUDA_HOME=%s PATH=%s/bin:%s/bin:$PATH LIBRARY_PATH=%s/lib:${LIBRARY_PATH:-}\n' $CU $CU $V $CU > $V/cuda_env.sh
$V/bin/python -c "import vllm, vllm_lens, torch, transformers; print('vllm', vllm.__version__, 'torch', torch.__version__, 'transformers', transformers.__version__, 'cuda', torch.version.cuda)"
echo "VLENS ENV OK"
