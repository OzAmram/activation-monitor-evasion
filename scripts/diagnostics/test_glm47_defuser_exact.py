"""Exactness check for the defuser routing patch (2026-11-03): the tiny random GLM-4 MoE model saved by
test_glm47_awq_tiny.py (bf16, unquantized) gives the same logits with transformers' fused experts and with defuser's
per-expert modules plus our patch (patch_defuser_glm4_moe). Usage:
  /workspace/scratch_main/venv_gptq/bin/python -I scripts/diagnostics/test_glm47_defuser_exact.py <tiny dir>/bf16
"""
import sys
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

sys.path.insert(0, str(Path(__file__).parent))
from test_glm47_awq_tiny import PROMPTS  # noqa: E402

from multihop.gptq_compat import patch_defuser_glm4_moe  # noqa: E402

path = sys.argv[1]
tok = AutoTokenizer.from_pretrained(path)
enc = tok(PROMPTS, return_tensors="pt", padding=True).to("cuda")
with torch.no_grad():
    fused = AutoModelForCausalLM.from_pretrained(path, device_map="cuda", dtype=torch.float32)
    a = fused(**enc).logits
    del fused
    import defuser
    patch_defuser_glm4_moe()
    assert defuser.replace_fused_blocks("glm4_moe")
    defused = AutoModelForCausalLM.from_pretrained(path, device_map="cuda", dtype=torch.float32)
    print("expert module:", type(defused.model.layers[1].mlp).__name__)
    b = defused(**enc).logits
print("max abs logit difference fused vs defused (float32):", (a - b).abs().max().item(), "| logit scale", a.abs().max().item())
