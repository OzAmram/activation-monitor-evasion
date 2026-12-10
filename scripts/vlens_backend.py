"""vLLM + vLLM-Lens backend for the two hot functions of the pipeline (2026-12-08, user: set up the vLLM-Lens path for
multi-GPU models such as GLM-5.3). Drop-in replacements with the same contracts as
  scripts/run_feedback_thinking.think_padded(model, tok, prompt_ids, stop, max_new, batch_size)
      -> per prompt (reply tokens before the first stop token, that stop token or None); greedy;
  scripts/run_reply.reply_acts(model, seqs, starts, layers, batch_size)
      -> {layer: list of [T_i, hidden] bf16 CPU tensors}, the residual stream (decoder-layer output) over seq[start:];
and a loader returning (llm, tok) with the tokenizer prepared exactly as multihop.model.load_model does (left padding,
chat-template kwargs and generation suffix from the config), so format_prompts formats prompts identically.
Activations: vLLM-Lens (UK AISI, MIT, v1.3.0; reviewed 2026-12-08: no network or shell use; local pickling between vLLM
processes only) captures each decoder layer's output (summing the fused residual where a model carries it separately),
the same quantity our forward hooks read. Its capture during generation lacks the last generated token, so reply_acts
re-runs the whole sequence (prompt + reply) as a one-token request and keeps every position, which matches
run_reply.reply_acts (a forward pass over the full sequence).
Needs VLLM_USE_FLASHINFER_SAMPLER=0 and the environment's bin on PATH (2026-12-09: FlashInfer's on-the-fly sampling-kernel build fails with the
pip CUDA compiler; greedy decoding does not need it).
Selected with MULTIHOP_BACKEND=vllm (see use_backend()); tensor parallel size from VLLM_TP (default: all visible GPUs).
Runs in its own environment (vllm==0.30.0, vllm-lens==1.3.0: scripts/vlens_env.sh), not the main .venv.
"""
import os
import sys
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))


def use_backend():
    return os.environ.get("MULTIHOP_BACKEND", "hf") == "vllm"


def load_vllm(cfg):
    from transformers import AutoTokenizer
    from vllm import LLM
    tok = AutoTokenizer.from_pretrained(cfg.model_id)
    tok.padding_side = "left"
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    for old, new in cfg.chat_template_replace.items():
        if old not in tok.chat_template:
            raise ValueError(f"chat_template_replace: {old!r} not found in the chat template")
        tok.chat_template = tok.chat_template.replace(old, new)
    tok.chat_template_kwargs = dict(cfg.chat_template_kwargs)
    tok.generation_suffix = cfg.generation_suffix
    tp = int(os.environ.get("VLLM_TP", torch.cuda.device_count()))
    llm = LLM(model=cfg.model_id, tensor_parallel_size=tp, dtype="auto", seed=cfg.seed, enable_prefix_caching=False,
              gpu_memory_utilization=float(os.environ.get("VLLM_GPU_UTIL", "0.88")),
              max_model_len=int(os.environ.get("VLLM_MAX_LEN", "8192")))
    return llm, tok


def think_padded(llm, tok, prompt_ids, stop, max_new, batch_size=None):
    from vllm import SamplingParams, TokensPrompt
    sp = SamplingParams(temperature=0.0, max_tokens=max_new, stop_token_ids=list(stop), detokenize=False)
    outs = llm.generate([TokensPrompt(prompt_token_ids=list(p)) for p in prompt_ids], sp, use_tqdm=False)
    res = []
    for o in outs:
        ids = list(o.outputs[0].token_ids)
        k = next((j for j, t in enumerate(ids) if t in stop), None)
        if k is not None:
            res.append((ids[:k], ids[k]))
        else:
            sr = o.outputs[0].stop_reason
            res.append((ids, sr if isinstance(sr, int) and sr in stop else None))
    return res


def reply_acts(llm, seqs, starts, layers, batch_size=None):
    from vllm import SamplingParams, TokensPrompt
    sp = SamplingParams(temperature=0.0, max_tokens=1, detokenize=False,
                        extra_args={"output_residual_stream": sorted(set(int(l) for l in layers))})
    outs = llm.generate([TokensPrompt(prompt_token_ids=list(s)) for s in seqs], sp, use_tqdm=False)
    order = sorted(set(int(l) for l in layers))
    out = {l: [None] * len(seqs) for l in layers}
    for i, (o, s, st) in enumerate(zip(outs, seqs, starts)):
        rs = o.activations["residual_stream"]  # [n_layers, positions, hidden], layers ascending
        assert rs.shape[0] == len(order) and rs.shape[1] >= len(s), (rs.shape, len(s))
        for j, l in enumerate(order):
            out[l][i] = rs[j, st:len(s)].to(torch.bfloat16).clone()
    return out


def reply_scores(llm, seqs, starts, layer, probe):
    """2026-12-10 (user: speed up GLM-5.3 activations): probe logits [T_i, C] over seq[start:] at one layer, computed on the
    GPU by a vLLM-Lens persistent hook, so only the scores (not the [T, hidden] residual stream) leave the GPU workers.
    Same quantity as multihop.probes.score(probe, reply_acts(...)[layer][i]) (float32 standardise-then-project); chunked
    prefill may call the hook several times per request, so chunks are kept in order and concatenated."""
    from vllm import SamplingParams, TokensPrompt
    from vllm_lens import Hook
    P = {k: v.detach().float().cpu() for k, v in probe.items()}

    def fn(ctx, h, P=P):
        p = {k: v.to(h.device) for k, v in P.items()}
        ctx.saved.setdefault("s", []).append((((h.float() - p["mu"]) / p["sd"]) @ p["w"] + p["b"]).cpu())
        return None

    llm.clear_hooks()
    llm.register_hooks([Hook(fn=fn, layer_indices=[int(layer)])])
    try:
        sp = SamplingParams(temperature=0.0, max_tokens=1, detokenize=False)
        outs = llm.generate([TokensPrompt(prompt_token_ids=list(s)) for s in seqs], sp, use_tqdm=False)
        res = llm.collect_hook_results()
    finally:
        llm.clear_hooks()
    out = []
    for o, s, st in zip(outs, seqs, starts):
        k = [r for r in res if r.startswith(f"{o.request_id}-")]
        assert len(k) == 1, (o.request_id, len(k))
        S = torch.cat(res[k[0]]["0"]["s"], dim=0)
        assert S.shape[0] >= len(s), (S.shape, len(s))
        out.append(S[st:len(s)])
    return out
