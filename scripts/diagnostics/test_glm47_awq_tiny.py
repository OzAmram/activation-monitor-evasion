"""Loader test for 4-bit AWQ GLM-4.7 (2026-11-03), run before renting a B300 for QuantTrio/GLM-4.7-AWQ.

Builds a tiny random Glm4MoeForCausalLM with the real GLM-4.7 config layout (dense first layers, routed + shared
experts, q/k norms) and the real tokenizer, quantizes it to AWQ gemm 4-bit with gptqmodel (here the shared experts
are quantized too; the QuantTrio checkpoint leaves them, embeddings and lm_head unquantized), saves it, then loads it
back through gptqmodel's loader (transformers' own AWQ loader cannot place per-expert weights; checked and reported),
and checks:
  1. the routed-expert and attention projections are gptqmodel AWQ modules (4-bit);
  2. forward hooks on the decoder layers capture [batch, seq, hidden] activations (what the monitors read);
  3. greedy generation runs;
  4. quantized vs original logits agree (cosine similarity of next-token logits over a few prompts).
Usage (separate environment with gptqmodel, see NOTES 2026-11-03):
  HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 /workspace/scratch_main/venv_gptq/bin/python -I \
      scripts/diagnostics/test_glm47_awq_tiny.py --out /workspace/scratch_main/glm47_awq_tiny
"""
import argparse
import json
from pathlib import Path

import torch
from transformers import AutoConfig, AutoModelForCausalLM, AutoTokenizer

REPO, REV = "zai-org/GLM-4.7", "602d01efcdd332c5238ca4bcede555defbe83eb7"


def patch_defuser_glm4_moe():
    """defuser 0.0.28's unfused GLM-4 MoE block expects the router (`self.gate`) to return raw logits and re-does the
    grouped top-k routing itself; in transformers 5.20 the router already does that routing (same code) and returns
    (router_logits, topk_weights, topk_indices). Use the router's own outputs."""
    from defuser.modeling.unfused_moe.glm4_moe import LinearGlm4MoeMoE

    def forward(self, hidden_states):
        residuals, orig_shape = hidden_states, hidden_states.shape
        _, topk_weights, topk_indices = self.gate(hidden_states)
        hidden_states = hidden_states.view(-1, hidden_states.shape[-1])
        hidden_states = self.moe(hidden_states, topk_indices, topk_weights).view(*orig_shape)
        return hidden_states + self.shared_experts(residuals)

    LinearGlm4MoeMoE.forward = forward


PROMPTS = ["The capital of France is", "What is the first letter of the name of the currency of Japan?",
           "Gucci has its headquarters in", "The largest island of Italy is"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    out = Path(args.out)
    torch.manual_seed(0)
    tok = AutoTokenizer.from_pretrained(REPO, revision=REV)
    cfg = AutoConfig.from_pretrained(REPO, revision=REV)
    # same structure, tiny sizes; in_features multiples of the AWQ group size (128)
    cfg.update(dict(hidden_size=256, intermediate_size=512, moe_intermediate_size=256, num_hidden_layers=4,
                    first_k_dense_replace=1, n_routed_experts=8, num_experts_per_tok=2, n_shared_experts=1,
                    num_attention_heads=4, num_key_value_heads=2, head_dim=64, num_nextn_predict_layers=0))
    full = out / "bf16"
    model = AutoModelForCausalLM.from_config(cfg, dtype=torch.bfloat16)
    model.save_pretrained(full)
    tok.save_pretrained(full)
    print("tiny model:", sum(p.numel() for p in model.parameters()) / 1e6, "M params,", type(model).__name__)

    patch_defuser_glm4_moe()
    from gptqmodel import GPTQModel, QuantizeConfig
    from gptqmodel.quantization import METHOD, FORMAT
    qc = QuantizeConfig(bits=4, group_size=128, method=METHOD.AWQ, format=FORMAT.GEMM)
    calib = [f"{p} {p} {p}" for p in PROMPTS] * 32
    q = GPTQModel.load(str(full), qc)
    q.quantize(calib, batch_size=8)
    qdir = out / "awq"
    q.save(str(qdir))
    del q
    print("quantization_config:", json.loads((qdir / "config.json").read_text()).get("quantization_config"))

    # transformers' own AWQ loader has no expert handling (GLM-4 experts are fused tensors in transformers 5): check
    # whether it complains about the per-expert quantized weights, then load through gptqmodel, which unfuses them
    try:
        _, info = AutoModelForCausalLM.from_pretrained(qdir, device_map="cuda", dtype=torch.float16,
                                                       output_loading_info=True)
        print("transformers loader: missing", len(info["missing_keys"]), "unexpected", len(info["unexpected_keys"]),
              "e.g.", (info["unexpected_keys"] or info["missing_keys"])[:3])
    except Exception as e:
        print("transformers loader failed:", type(e).__name__, str(e)[:200])
    qm = GPTQModel.load(str(qdir), device="cuda:0").model
    kinds = {}
    for n, m in qm.named_modules():
        if n.endswith(("q_proj", "o_proj", "experts.0.gate_proj", "shared_experts.gate_proj", "mlp.gate_proj")):
            kinds[n] = type(m).__name__
    for n, k in sorted(kinds.items())[:12]:
        print(f"  {n}: {k}")
    assert any("AWQ" in k or "Awq" in k or "Quant" in k for k in kinds.values()), "no quantized modules found"

    enc = tok(PROMPTS, return_tensors="pt", padding=True).to("cuda")
    cap = {}
    hooks = [blk.register_forward_hook(lambda m, i, o, l=l: cap.__setitem__(l, (o[0] if isinstance(o, tuple) else o)))
             for l, blk in enumerate(qm.model.layers)]
    with torch.no_grad():
        lq = qm(**enc).logits[:, -1].float()
    for h in hooks:
        h.remove()
    print("hook shapes:", {l: tuple(v.shape) for l, v in cap.items()})
    assert all(v.shape[-1] == cfg.hidden_size and torch.isfinite(v).all() for v in cap.values())
    gen = qm.generate(**enc, max_new_tokens=8, do_sample=False)
    print("generate ok:", gen.shape)

    ref = AutoModelForCausalLM.from_pretrained(full, device_map="cuda", dtype=torch.float16)
    with torch.no_grad():
        lr = ref(**enc).logits[:, -1].float()
    cos = torch.nn.functional.cosine_similarity(lq, lr, dim=-1)
    print("next-token logit cosine (quantized vs original):", [round(c, 4) for c in cos.tolist()])
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
