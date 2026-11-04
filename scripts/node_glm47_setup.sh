#!/bin/bash
# Run ON the single-GPU pod (2026-11-03, GLM-4.7 AWQ): checks the GPU, builds the gptqmodel environment, then downloads
# the weights to local disk. Usage: bash scripts/node_glm47_setup.sh   (expects gptqmodel-7.6.0.tar.gz in /root)
# Environment (/root/venv_gptq), as on the main pod (/workspace/scratch_main/venv_gptq, tested there): torch 2.8.0
# cu128 and the project's locked dependencies (uv.lock), gptqmodel 7.6.0 from the PyPI source tarball, torchao 0.13.0
# (--no-deps: the >= 0.18 that gptqmodel asks for needs a newer torch). The project's own .venv is not used.
set -e
cd "$(dirname "$0")/.."
# REPO / REV overridable (2026-11-04, for QuantTrio/GLM-4.7-GPTQ-Int4-Int8Mix)
REPO=${REPO:-QuantTrio/GLM-4.7-AWQ}; REV=${REV:-ed9496bd930f4c89663de6f9fa2a6215002a3b4d}
nvidia-smi --query-gpu=name,memory.total,compute_cap --format=csv; df -h / | tail -1
MEM=$(nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits | head -1)
if [ "$MEM" -lt 250000 ]; then echo "GPU has ${MEM} MiB: GLM-4.7 AWQ (194 GB) needs the B300. STOP."; exit 1; fi
command -v uv >/dev/null || pip install -q uv
# gptqmodel JIT kernels target the visible GPU (sm_103 on the B300); CUDA 12.8 lacks it, 12.9 has it
[ -x /usr/local/cuda-12.9/bin/nvcc ] || { apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq cuda-toolkit-12-9; }
export UV_HTTP_TIMEOUT=300
V=/root/venv_gptq
rm -rf $V; uv venv $V --python 3.12 -q
uv pip install -p $V/bin/python -q --index-url https://download.pytorch.org/whl/cu128 --extra-index-url https://pypi.org/simple torch==2.8.0
uv export --frozen --no-hashes --no-emit-project | grep -v -E "^(torch|nvidia-|triton)" > /root/requirements_locked.txt
# torchao is forced to 0.13.0 only after gptqmodel is installed (gptqmodel asks for >= 0.18), as on the main pod
printf "torch==2.8.0\ntransformers==5.20.2\n" > /root/gptq_constraints.txt
uv pip install -p $V/bin/python -q -c /root/gptq_constraints.txt -r /root/requirements_locked.txt
uv pip install -p $V/bin/python -q -c /root/gptq_constraints.txt --no-deps -e .
uv pip install -p $V/bin/python -q -c /root/gptq_constraints.txt /root/gptqmodel-7.6.0.tar.gz
uv pip install -p $V/bin/python -q --no-deps torchao==0.13.0
uv pip install -p $V/bin/python -q ninja
$V/bin/python -c "import torch, transformers, torchao, importlib.metadata as m, multihop.gptq_compat
print(torch.__version__, transformers.__version__, torchao.__version__, m.version('gptqmodel'), m.version('defuser'))
print('cuda ok:', torch.cuda.is_available(), torch.cuda.get_device_name(0), torch.cuda.get_device_capability(0))
x = torch.randn(256, 256, device='cuda'); print('matmul ok:', float((x @ x).sum()) == float((x @ x).sum()))"
command -v nvcc >/dev/null && nvcc --version | tail -1 || echo "WARNING: no nvcc on PATH (gptqmodel JIT kernels need it)"
mkdir -p /root/models/hf
HF_HOME=/root/models/hf HF_HUB_ENABLE_HF_TRANSFER=1 HF_XET_HIGH_PERFORMANCE=1 HF_HUB_OFFLINE=0 \
  $V/bin/hf download $REPO --revision $REV --max-workers 32
# a download by commit hash writes no refs/main, and offline loading by repo name needs it
D=/root/models/hf/hub/models--${REPO//\//--}
mkdir -p $D/refs
printf $REV > $D/refs/main
echo "HF_HOME=/root/models/hf" > node_env.sh
echo "SETUP DONE $(date)"
