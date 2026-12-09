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
$V/bin/python -c "import vllm, vllm_lens, torch, transformers; print('vllm', vllm.__version__, 'torch', torch.__version__, 'transformers', transformers.__version__, 'cuda', torch.version.cuda)"
echo "VLENS ENV OK"
