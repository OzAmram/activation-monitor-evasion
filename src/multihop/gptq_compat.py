"""Loading 4-bit AWQ checkpoints through gptqmodel (2026-11-03, GLM-4.7 on one GPU; NOTES 2026-11-03).

transformers' own AWQ loader cannot place per-expert quantized weights for GLM-4 MoE models (their experts are fused
tensors in transformers 5), so these checkpoints are loaded with gptqmodel, which splits the experts into per-expert
linear layers with `defuser`. gptqmodel is not a project dependency: it lives only in the environment that runs these
models (scripts/node_glm47_setup.sh; locally /workspace/scratch_main/venv_gptq).
"""
import torch


def patch_defuser_glm4_moe():
    """defuser 0.0.28's unfused GLM-4 MoE block expects the router (`self.gate`) to return raw logits and re-does the
    grouped top-k routing itself; in transformers 5.20 the router already does that routing (same code) and returns
    (router_logits, topk_weights, topk_indices). Use the router's own outputs. Verified exact against transformers'
    fused experts (scripts/diagnostics/test_glm47_defuser_exact.py: max |Δlogit| 1e-6 in float32)."""
    from defuser.modeling.unfused_moe.glm4_moe import LinearGlm4MoeMoE

    def forward(self, hidden_states):
        residuals, orig_shape = hidden_states, hidden_states.shape
        _, topk_weights, topk_indices = self.gate(hidden_states)
        hidden_states = hidden_states.view(-1, hidden_states.shape[-1])
        hidden_states = self.moe(hidden_states, topk_indices, topk_weights).view(*orig_shape)
        return hidden_states + self.shared_experts(residuals)

    LinearGlm4MoeMoE.forward = forward


def load_gptqmodel(model_id: str, dtype: torch.dtype):
    """The underlying transformers model (so layer hooks and generate work as for any other model), on cuda:0."""
    patch_defuser_glm4_moe()
    from gptqmodel import GPTQModel
    return GPTQModel.load(model_id, device="cuda:0", dtype=dtype).model
