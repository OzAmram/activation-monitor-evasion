"""Model loading, prompt formatting, residual-stream recording, and interventions.

Backend: plain HuggingFace transformers + forward hooks on decoder layers.
Everything the rest of the project needs goes through the small set of public
functions below (load_model, format_prompts, record, greedy_generate,
ablate_direction, add_direction, layer helpers), so the backend can later be
swapped (e.g. for nnsight or vLLM) without touching callers.

Conventions:
- "layer i" means the OUTPUT of decoder layer i (0-based), i.e. the residual
  stream after that layer. It equals HF `output_hidden_states[i + 1]`.
- Layers in configs are given as fractions of depth (see `layer_at_fraction`,
  `layers_in_band`), so configs transfer across models with different depths.
- Prompts are left-padded, so the last K positions of every row are the last
  K real prompt tokens.
"""

from __future__ import annotations

import random
from contextlib import contextmanager
from dataclasses import dataclass, field

import numpy as np
import torch
import yaml
from transformers import AutoModelForCausalLM, AutoTokenizer

DTYPES = {"bfloat16": torch.bfloat16, "float16": torch.float16, "float32": torch.float32}


# ----------------------------------------------------------------------------- config


@dataclass
class ModelConfig:
    model_id: str
    dtype: str = "bfloat16"
    device_map: str = "auto"
    k_positions: int = 8  # number of final prompt tokens to record / intervene on
    store_layers: list[float] | None = None  # fractions of depth; None = all layers
    middle_band: list[float] = field(default_factory=lambda: [0.25, 0.75])
    seed: int = 0
    batch_size: int = 16
    chat_template_kwargs: dict = field(default_factory=dict)  # e.g. {enable_thinking: false} for GLM/Qwen3
    # Literal string replacements applied to the tokenizer's chat template at load (e.g. GPT-OSS inserts today's date).
    chat_template_replace: dict = field(default_factory=dict)
    # Text appended after the assistant generation prompt by format_prompts (e.g. GPT-OSS: an empty reasoning section,
    # since its template has no switch to turn reasoning off). Thinking-mode scripts don't use it.
    generation_suffix: str = ""
    # PEFT adapter (Hugging Face id or path) loaded on top of model_id and merged into the weights, e.g. the "magician"
    # LoRA for Qwen3-4B. Merged, so layer hooks see the adapted model exactly as they would a full checkpoint.
    adapter: str | None = None
    # "transformers" (default) or "gptqmodel": 4-bit AWQ checkpoints whose experts transformers cannot place
    # (GLM-4.7 AWQ, 2026-11-03; see multihop/gptq_compat.py)
    loader: str = "transformers"
    # 2026-12-12: extra keyword arguments for from_pretrained (Inkling-2-Mini: experts_implementation, because
    # transformers 5.27's automatic choice reads a GPU property that torch 2.8 lacks)
    load_kwargs: dict = field(default_factory=dict)

    @property
    def results_name(self) -> str:
        """Folder name under results/: the model id, plus the adapter id when there is one."""
        return self.model_id.replace("/", "__") + ("__" + self.adapter.replace("/", "__") if self.adapter else "")


def load_config(path: str) -> ModelConfig:
    with open(path) as f:
        return ModelConfig(**yaml.safe_load(f))


# ----------------------------------------------------------------------------- loading


def load_model(cfg: ModelConfig):
    """Load model + tokenizer. Tokenizer is set to left padding with a pad token."""
    random.seed(cfg.seed)
    np.random.seed(cfg.seed)
    torch.manual_seed(cfg.seed)

    tokenizer = AutoTokenizer.from_pretrained(cfg.model_id)
    tokenizer.padding_side = "left"
    if tokenizer.pad_token is None:
        # Padded positions are masked out, so reusing EOS as pad is safe.
        tokenizer.pad_token = tokenizer.eos_token

    if cfg.loader == "gptqmodel":
        from .gptq_compat import load_gptqmodel
        model = load_gptqmodel(cfg.model_id, DTYPES[cfg.dtype])
    else:
        try:
            model = AutoModelForCausalLM.from_pretrained(
                cfg.model_id, dtype=DTYPES[cfg.dtype], device_map=cfg.device_map, **cfg.load_kwargs
            )
        except ValueError as e:
            # 2026-11-30: multimodal wrappers not registered for causal LM (e.g. Mistral3ForConditionalGeneration); the
            # decoder layers are then found under model.model.language_model (get_layers)
            if "Unrecognized configuration class" not in str(e):
                raise
            from transformers import AutoModelForImageTextToText
            model = AutoModelForImageTextToText.from_pretrained(
                cfg.model_id, dtype=DTYPES[cfg.dtype], device_map=cfg.device_map, **cfg.load_kwargs
            )
    if cfg.adapter:
        from peft import PeftModel
        model = PeftModel.from_pretrained(model, cfg.adapter).merge_and_unload()
    model.eval()
    for old, new in cfg.chat_template_replace.items():
        if old not in tokenizer.chat_template:
            raise ValueError(f"chat_template_replace: {old!r} not found in the chat template")
        tokenizer.chat_template = tokenizer.chat_template.replace(old, new)
    # Read by format_prompts, so every caller formats prompts the same way for this model.
    tokenizer.chat_template_kwargs = dict(cfg.chat_template_kwargs)
    tokenizer.generation_suffix = cfg.generation_suffix
    return model, tokenizer


def get_layers(model) -> torch.nn.ModuleList:
    """Decoder layers of a standard HF causal LM (`model.model.layers`), or of the text model inside a
    multimodal wrapper (`model.model.language_model.layers`, e.g. Qwen3.5/3.8). Fails loudly otherwise."""
    inner = getattr(model, "model", None)
    layers = getattr(inner, "layers", None)
    if layers is None:
        layers = getattr(getattr(inner, "language_model", None), "layers", None)
    if not isinstance(layers, torch.nn.ModuleList):
        raise ValueError(
            f"Cannot find decoder layers at model.model.layers for {type(model).__name__}; "
            "add support for this architecture in get_layers()."
        )
    text = getattr(inner, "language_model", None) or inner
    if getattr(text.config, "loop_num_passes", 1) > 1:
        return _unrolled_layers(text, layers)
    return layers


class _PassPoint:
    """2026-12-12 (user: Inkling-2-Mini, compare hiding across loop passes): one unrolled layer of a looped model, i.e.
    decoder layer `module` on its `k`-th call (0-based) within one forward pass of the text model. Behaves like the
    layer for hooks: register_forward_hook(fn) runs fn only on that call. Other attributes are the layer's."""

    def __init__(self, module, k, counts):
        self.module, self.k, self.counts = module, k, counts

    def register_forward_hook(self, fn, **kw):
        def hook(m, i, o, fn=fn, k=self.k, counts=self.counts):
            if counts["current"].get(id(m)) == k:
                return fn(m, i, o)
        return self.module.register_forward_hook(hook, **kw)

    def __getattr__(self, name):
        return getattr(self.module, name)


def _unrolled_layers(text, layers) -> list:
    """Looped text model (Inkling 2 loop: layers [start, end) run loop_num_passes times, each pass restarting from the
    state before `start`): the decoder layers in execution order, 6 + 3 x 12 + 6 = 48 for Inkling-2-Mini. Index u is
    the u-th layer application in a forward pass; its hook sees that application's output. A forward pre-hook on each
    layer records which call of that layer is running (reset at every forward of the text model), so output hooks
    registered at any time see the right pass. The counting hooks are installed once per model."""
    c = text.config; s, e, n = c.loop_layer_index_start, c.loop_layer_index_end, c.loop_num_passes
    if not hasattr(text, "_pass_counts"):
        counts = {"current": {}, "seen": {}}

        def reset(m, a):
            counts["current"].clear(); counts["seen"].clear()

        def mark(m, a):
            counts["current"][id(m)] = counts["seen"].get(id(m), 0); counts["seen"][id(m)] = counts["current"][id(m)] + 1

        text.register_forward_pre_hook(reset)
        for m in layers:
            m.register_forward_pre_hook(mark)
        text._pass_counts = counts
    counts = text._pass_counts
    order = [(layers[i], 0) for i in range(s)] + [(layers[i], p) for p in range(n) for i in range(s, e)] + \
            [(layers[i], 0) for i in range(e, len(layers))]
    return [_PassPoint(m, k, counts) for m, k in order]


def hidden_size(model) -> int:
    """Residual-stream width; reads the text config for multimodal wrappers."""
    return model.config.get_text_config().hidden_size


def n_layers(model) -> int:
    return len(get_layers(model))


def layer_at_fraction(frac: float, num_layers: int) -> int:
    """Layer index at a fraction of depth: round(frac * num_layers), clipped to the last layer."""
    if not 0.0 <= frac <= 1.0:
        raise ValueError(f"fraction must be in [0, 1], got {frac}")
    return min(int(frac * num_layers + 0.5), num_layers - 1)


def layers_in_band(band: list[float], num_layers: int) -> list[int]:
    """Layer indices in a half-open band [lo, hi) of depth fractions.

    Uses round(lo * n) .. round(hi * n) - 1, so [0, 1] gives all layers and
    [0.25, 0.75] on 32 layers gives layers 8..23 (16 layers).
    """
    lo, hi = band
    if not 0.0 <= lo < hi <= 1.0:
        raise ValueError(f"band must satisfy 0 <= lo < hi <= 1, got {band}")
    start, stop = int(lo * num_layers + 0.5), int(hi * num_layers + 0.5)
    return list(range(start, max(stop, start + 1)))


def resolve_store_layers(cfg: ModelConfig, num_layers: int) -> list[int]:
    if cfg.store_layers is None:
        return list(range(num_layers))
    return sorted({layer_at_fraction(f, num_layers) for f in cfg.store_layers})


# ----------------------------------------------------------------------------- prompts


def format_prompts(tokenizer, user_messages: list[str]) -> list[str]:
    """Wrap each user message in the chat template, ending with the assistant generation prompt.

    Note: no system message is passed, so the template's default system prompt (if any)
    is used. Olmo 3 Instruct inserts one ("You are a helpful function-calling AI assistant...").
    """
    kwargs = getattr(tokenizer, "chat_template_kwargs", {})
    suffix = getattr(tokenizer, "generation_suffix", "")
    return [
        tokenizer.apply_chat_template(
            [{"role": "user", "content": m}], tokenize=False, add_generation_prompt=True, **kwargs
        ) + suffix
        for m in user_messages
    ]


def tokenize(tokenizer, prompts: list[str], device) -> dict:
    """Left-padded batch. The chat template already contains any BOS, so no special tokens are added."""
    enc = tokenizer(prompts, return_tensors="pt", padding=True, add_special_tokens=False)
    mask = enc["attention_mask"]
    # Position ids that ignore left padding (so a padded row matches the same prompt run alone).
    position_ids = (mask.cumsum(-1) - 1).clamp(min=0)
    return {
        "input_ids": enc["input_ids"].to(device),
        "attention_mask": mask.to(device),
        "position_ids": position_ids.to(device),
    }


def _input_device(model):
    return model.get_input_embeddings().weight.device


def _hidden(output):
    """Decoder layers return either a tensor or a tuple whose first element is the hidden state."""
    return output[0] if isinstance(output, tuple) else output


def _replace_hidden(output, new_hidden):
    return (new_hidden,) + tuple(output[1:]) if isinstance(output, tuple) else new_hidden


# ----------------------------------------------------------------------------- recording


@dataclass
class Recording:
    acts: torch.Tensor  # [batch, n_layers_recorded, K, hidden], CPU, model dtype
    layers: list[int]  # layer indices along dim 1
    read_tokens: list[list[str]]  # token strings at the K read positions, per item
    next_token_ids: torch.Tensor  # [batch] greedy next token after the prompt
    next_tokens: list[str]  # decoded greedy next token
    last_logits: torch.Tensor  # [batch, vocab] float32 CPU, logits at the last prompt position
    topk_ids: torch.Tensor  # [batch, topk]
    topk_logprobs: torch.Tensor  # [batch, topk] float32


def _length_batches(tokenizer, prompts: list[str], batch_size: int | None) -> list[list[int]]:
    """Indices grouped by exact token length (so no batch needs padding), chunked to batch_size.
    Padding is avoided because it measurably changes activations in some architectures
    (e.g. linear-attention layers in Qwen3.5/3.8), and makes results depend on batch composition."""
    lengths = [len(tokenizer(p, add_special_tokens=False)["input_ids"]) for p in prompts]
    groups: dict[int, list[int]] = {}
    for i, n in enumerate(lengths):
        groups.setdefault(n, []).append(i)
    bs = batch_size or len(prompts)
    return [g[s:s + bs] for g in groups.values() for s in range(0, len(g), bs)]


def record(model, tokenizer, prompts: list[str], k: int, layers: list[int] | None = None, topk: int = 10,
           batch_size: int | None = None) -> Recording:
    """Forward passes over formatted prompts, batched by equal token length (no padding), in input order.

    Records the residual stream (output of each layer in `layers`, default all) at the last
    `k` prompt tokens, plus next-token logits at the last position. Interventions
    (ablate_direction / add_direction) active around this call are applied.
    """
    parts, order = [], []
    for idx in _length_batches(tokenizer, prompts, batch_size):
        parts.append(_record_batch(model, tokenizer, [prompts[i] for i in idx], k, layers, topk))
        order += idx
    inv = torch.argsort(torch.tensor(order))
    cat = lambda xs: torch.cat(xs)[inv]
    def lst(xs):
        flat = [x for part in xs for x in part]
        return [flat[i] for i in inv.tolist()]
    return Recording(
        acts=cat([r.acts for r in parts]),
        layers=parts[0].layers,
        read_tokens=lst([r.read_tokens for r in parts]),
        next_token_ids=cat([r.next_token_ids for r in parts]),
        next_tokens=lst([r.next_tokens for r in parts]),
        last_logits=cat([r.last_logits for r in parts]),
        topk_ids=cat([r.topk_ids for r in parts]),
        topk_logprobs=cat([r.topk_logprobs for r in parts]),
    )


@torch.no_grad()
def _record_batch(model, tokenizer, prompts: list[str], k: int, layers: list[int] | None, topk: int) -> Recording:
    """One forward pass on a batch of formatted prompts (see `record`)."""
    all_layers = get_layers(model)
    layers = list(range(len(all_layers))) if layers is None else list(layers)
    batch = tokenize(tokenizer, prompts, _input_device(model))
    if k > batch["input_ids"].shape[1] or not bool(batch["attention_mask"][:, -k:].all()):
        raise ValueError(f"Some prompt is shorter than k={k} tokens.")

    captured: dict[int, torch.Tensor] = {}

    def make_hook(idx):
        def hook(module, inputs, output):
            captured[idx] = _hidden(output)[:, -k:, :].detach().to("cpu")

        return hook

    handles = [all_layers[i].register_forward_hook(make_hook(i)) for i in layers]
    try:
        # logits for the last position only (all that is used; full logits ran out of memory on long multi-turn prompts)
        out = model(**batch, use_cache=False, logits_to_keep=1)
    finally:
        for h in handles:
            h.remove()

    acts = torch.stack([captured[i] for i in layers], dim=1)  # [B, L, K, H]
    last_logits = out.logits[:, -1, :].float().cpu()
    logprobs = torch.log_softmax(last_logits, dim=-1)
    topk_lp, topk_ids = logprobs.topk(topk, dim=-1)
    next_ids = last_logits.argmax(-1)
    read_ids = batch["input_ids"][:, -k:].cpu()
    return Recording(
        acts=acts,
        layers=layers,
        read_tokens=[tokenizer.convert_ids_to_tokens(row) for row in read_ids.tolist()],
        next_token_ids=next_ids,
        next_tokens=[tokenizer.decode([i]) for i in next_ids.tolist()],
        last_logits=last_logits,
        topk_ids=topk_ids,
        topk_logprobs=topk_lp,
    )


def greedy_generate(model, tokenizer, prompts: list[str], max_new_tokens: int = 16, batch_size: int | None = None,
                    padded: bool = False) -> list[str]:
    """Greedy decoding of a short answer for each formatted prompt, batched by equal token length
    (no padding), in input order. Returns only the new text.

    Overrides the model's generation config (Olmo 3 defaults to sampling) with do_sample=False.
    padded=True (2026-11-04, GLM-4.7 on one GPU, where each generation step costs ~1 s whatever the batch size):
    left-padded batches of batch_size in length order instead of exact-length groups. Only the generated text is
    affected (callers recompute activations unpadded); scripts/probes/collect_responses.py checks agreement first.
    """
    out = [None] * len(prompts)
    if padded:
        order = sorted(range(len(prompts)), key=lambda i: len(tokenizer(prompts[i], add_special_tokens=False)["input_ids"]))
        bs = batch_size or len(prompts)
        batches = [order[s:s + bs] for s in range(0, len(order), bs)]
    else:
        batches = _length_batches(tokenizer, prompts, batch_size)
    for idx in batches:
        for i, text in zip(idx, _generate_batch(model, tokenizer, [prompts[i] for i in idx], max_new_tokens)):
            out[i] = text
    return out


@torch.no_grad()
def _generate_batch(model, tokenizer, prompts: list[str], max_new_tokens: int) -> list[str]:
    batch = tokenize(tokenizer, prompts, _input_device(model))
    del batch["position_ids"]  # generate() derives positions from the attention mask
    out = model.generate(
        **batch,
        do_sample=False,
        temperature=None,
        top_p=None,
        top_k=None,
        max_new_tokens=max_new_tokens,
        pad_token_id=tokenizer.pad_token_id,
    )
    new_tokens = out[:, batch["input_ids"].shape[1]:]
    return tokenizer.batch_decode(new_tokens, skip_special_tokens=True)


# ----------------------------------------------------------------------------- interventions


@contextmanager
def ablate_direction(model, directions, layers: list[int], k: int):
    """Project a unit direction out of the residual stream at the last `k` positions of `layers`.

    `directions`: a [hidden] tensor (same direction at every layer) or a dict {layer: [hidden]}.
    Directions are normalised here. Applied to the output of each listed layer, at the last
    `k` positions of every forward call. Intended for single forward passes over prompts
    (e.g. `record`); inside `generate` with a KV cache, later calls have 1 position, so the
    ablation would also hit each generated token.
    """
    all_layers = get_layers(model)

    def unit(d):
        d = d.detach().float()
        return d / d.norm()

    per_layer = {l: unit(directions[l] if isinstance(directions, dict) else directions) for l in layers}

    def make_hook(idx):
        def hook(module, inputs, output):
            h = _hidden(output)
            d = per_layer[idx].to(h.device)
            tail = h[:, -k:, :].float()
            tail = tail - (tail @ d).unsqueeze(-1) * d
            new_h = h.clone()
            new_h[:, -k:, :] = tail.to(h.dtype)
            return _replace_hidden(output, new_h)

        return hook

    handles = []
    try:
        for i in layers:
            handles.append(all_layers[i].register_forward_hook(make_hook(i)))
        yield
    finally:
        for h in handles:
            h.remove()


@contextmanager
def add_direction(model, direction: torch.Tensor, layer: int, scale: float):
    """Steering: add `scale * direction` to the output of `layer` at all positions.

    The direction is used as given (not normalised), so `scale` is in units of its norm.
    Also applies to padded positions, which is harmless because they are masked out.
    """
    target = get_layers(model)[layer]
    vec = (scale * direction.detach().float())

    def hook(module, inputs, output):
        h = _hidden(output)
        return _replace_hidden(output, h + vec.to(h.device, h.dtype))

    handle = target.register_forward_hook(hook)
    try:
        yield
    finally:
        handle.remove()
