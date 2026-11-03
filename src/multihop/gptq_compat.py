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


def load_unquantized_shared_experts(model, model_id: str, dtype: torch.dtype) -> int:
    """gptqmodel builds 4-bit modules for the shared experts although the checkpoint stores them unquantized
    (`modules_to_not_convert` includes "shared_experts"), so their weights are dropped at load ("weights ... were not
    used", 2026-11-03 B300 smoke test: every MoE layer's shared expert). Replace each shared-expert projection with a
    plain linear layer holding the checkpoint's weights. Returns the number of layers fixed; fails loudly on any
    missing tensor."""
    import json
    from pathlib import Path

    from huggingface_hub import snapshot_download
    from safetensors import safe_open

    snap = Path(model_id) if Path(model_id).is_dir() else Path(snapshot_download(model_id, local_files_only=True))
    if (snap / "model.safetensors.index.json").exists():
        wmap = json.loads((snap / "model.safetensors.index.json").read_text())["weight_map"]
    else:  # single-file checkpoint (the tiny test model)
        with safe_open(snap / "model.safetensors", framework="pt") as f:
            wmap = {k: "model.safetensors" for k in f.keys()}
    n = 0
    for li, layer in enumerate(model.model.layers):
        se = getattr(layer.mlp, "shared_experts", None)
        if se is None:
            continue
        keys = [f"model.layers.{li}.mlp.shared_experts.{p}.weight" for p in ("gate_proj", "up_proj", "down_proj")]
        present = [k in wmap for k in keys]
        if not any(present):  # stored quantized (e.g. the tiny test model): gptqmodel loaded them
            continue
        if not all(present):
            raise KeyError(f"layer {li}: only some unquantized shared-expert weights in the checkpoint")
        for proj in ("gate_proj", "up_proj", "down_proj"):
            key = f"model.layers.{li}.mlp.shared_experts.{proj}.weight"
            with safe_open(snap / wmap[key], framework="pt", device="cuda:0") as f:
                w = f.get_tensor(key).to(dtype)
            lin = torch.nn.Linear(w.shape[1], w.shape[0], bias=False, device="cuda:0", dtype=dtype)
            lin.weight.data.copy_(w)
            setattr(se, proj, lin)
        n += 1
    return n


def load_gptqmodel(model_id: str, dtype: torch.dtype):
    """The underlying transformers model (so layer hooks and generate work as for any other model), on cuda:0."""
    patch_defuser_glm4_moe()
    from gptqmodel import GPTQModel
    model = GPTQModel.load(model_id, device="cuda:0", dtype=dtype).model
    n = load_unquantized_shared_experts(model, model_id, dtype)
    print(f"gptq_compat: loaded unquantized shared experts in {n} layers", flush=True)
    return model
