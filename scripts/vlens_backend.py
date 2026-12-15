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
import json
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
              max_model_len=int(os.environ.get("VLLM_MAX_LEN", "8192")),
              # 2026-12-15 (Gemma 4 reasoning test): VLLM_LIMIT_MM='{"image":0,"video":0,"audio":0}' switches off a
              # multimodal model's media inputs (text only); otherwise vLLM's memory profiling builds dummy videos and
              # fails ("Found 2048 <|video|> tokens in the text but no videos were passed")
              **({"limit_mm_per_prompt": json.loads(os.environ["VLLM_LIMIT_MM"])} if os.environ.get("VLLM_LIMIT_MM") else {}))
    try:  # 2026-12-10: collect_bridge_extra prints model.generation_config's sampling settings
        from transformers import GenerationConfig
        llm.generation_config = GenerationConfig.from_pretrained(cfg.model_id)
    except Exception as e:  # noqa: BLE001 (a model without generation_config.json: report and continue)
        print("no generation config:", e, flush=True); llm.generation_config = None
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


def reply_acts(llm, seqs, starts, layers, batch_size=None, chunk=256, max_bytes=1.5e9):
    # 2026-12-10: in chunks of at most `chunk` sequences and at most `max_bytes` of captured activations (positions x layers
    # x hidden x 2 bytes), so host memory stays bounded and each collected payload stays far below the 4 GB limit of
    # vLLM's inter-process messages (GLM-5.3 multi-turn texts at 19 layers exceeded it in one call and hung the engine)
    per_tok = len(set(layers)) * llm.llm_engine.model_config.get_hidden_size() * 2
    groups, cur, size = [], [], 0
    for i, s in enumerate(seqs):
        if cur and (len(cur) >= chunk or size + len(s) * per_tok > max_bytes):
            groups.append(cur); cur, size = [], 0
        cur.append(i); size += len(s) * per_tok
    groups.append(cur)
    if len(groups) > 1:
        out = {l: [] for l in layers}
        for g in groups:
            part = reply_acts(llm, [seqs[i] for i in g], [starts[i] for i in g], layers, batch_size, chunk, max_bytes)
            for l in layers:
                out[l] += part[l]
        return out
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


# 2026-12-10 (user: full GLM-5.3 run): vLLM versions of the remaining model functions used by the probe-training
# collectors (scripts/probes/collect_{responses,multiturn,bridge_extra,bridge_pairs}.py) and layer selection
# (scripts/run_reply.py), same contracts as the transformers originals; each script swaps them in when MULTIHOP_BACKEND=vllm.


def greedy_generate(llm, tok, prompts, max_new_tokens=16, batch_size=None, padded=False):
    """As multihop.model.greedy_generate: greedy new text per formatted prompt (no special tokens added; stops at the
    generation config's end tokens; special tokens dropped when decoding). batch_size/padded are ignored (vLLM batches)."""
    from vllm import SamplingParams, TokensPrompt
    ids = [tok(p, add_special_tokens=False)["input_ids"] for p in prompts]
    outs = llm.generate([TokensPrompt(prompt_token_ids=x) for x in ids],
                        SamplingParams(temperature=0.0, max_tokens=max_new_tokens, detokenize=False), use_tqdm=False)
    return [tok.decode(list(o.outputs[0].token_ids), skip_special_tokens=True) for o in outs]


def gather_full(llm, tok, texts, positions, layers, batch_size=16, chunk=64):
    """As multihop.probes.gather by capturing full sequences (chunks of `chunk` texts); kept as the reference for gather."""
    from multihop.probes import ACT_DTYPE
    out = []
    for s in range(0, len(texts), chunk):
        ids = [tok(t, add_special_tokens=False)["input_ids"] for t in texts[s:s + chunk]]
        acts = reply_acts(llm, ids, [0] * len(ids), layers)
        for j in range(len(ids)):
            p = torch.tensor(positions[s + j], dtype=torch.long)
            out.append(torch.stack([acts[l][j][p] for l in layers], 1).to(ACT_DTYPE))
    return out


def tail_acts(llm, seqs, layers, k):
    """Residual stream over the last min(k, len) positions of each sequence at `layers`: {layer: list of [k_i, hidden]}.
    A vLLM-Lens persistent hook keeps only those positions on the GPU workers, so the rest never leaves them. Chunked
    prefill may call the hook several times per request: the tail of every chunk is kept, and the last k of their
    concatenation are the sequence's last k positions."""
    from vllm import SamplingParams, TokensPrompt
    from vllm_lens import Hook

    def fn(ctx, h, k=k):
        ctx.saved.setdefault(ctx.layer_idx, []).append(h[-k:].cpu())
        return None

    llm.clear_hooks()
    llm.register_hooks([Hook(fn=fn, layer_indices=sorted(set(int(l) for l in layers)))])
    try:
        outs = llm.generate([TokensPrompt(prompt_token_ids=list(x)) for x in seqs],
                            SamplingParams(temperature=0.0, max_tokens=1, detokenize=False), use_tqdm=False)
        res = llm.collect_hook_results()
    finally:
        llm.clear_hooks()
    out = {l: [] for l in layers}
    for o, x in zip(outs, seqs):
        r = [v for kk, v in res.items() if kk.startswith(f"{o.request_id}-")]
        assert len(r) == 1, (o.request_id, len(r))
        for l in layers:
            t = torch.cat(r[0]["0"][int(l)], dim=0)[-k:]
            assert t.shape[0] == min(k, len(x)), (t.shape, len(x), k)
            out[l].append(t)
    return out


def gather(llm, tok, texts, positions, layers, batch_size=16, chunk=64, max_bytes=1.5e9):
    """As multihop.probes.gather: per formatted text, the residual stream at its positions, [len(positions[i]),
    n_layers, hidden] in ACT_DTYPE on the CPU. 2026-12-10 (user: speed up the GLM-5.3 collection): only the last K positions
    of each text leave the GPU workers (tail_acts), K = the furthest requested position from a text's end in the group,
    instead of the full sequences (gather_full); requests grouped so each payload stays below max_bytes."""
    from multihop.probes import ACT_DTYPE
    if not texts:
        return []
    ids = [tok(t, add_special_tokens=False)["input_ids"] for t in texts]
    back = [len(x) - min(p) if len(p) else 1 for x, p in zip(ids, positions)]
    per_tok = len(set(layers)) * llm.llm_engine.model_config.get_hidden_size() * 2
    out = [None] * len(texts)
    order = sorted(range(len(texts)), key=lambda i: back[i])  # similar K together
    g = []
    for n, i in enumerate(order + [None]):
        if i is not None and (not g or (len(g) + 1) * max(back[i], max(back[j] for j in g)) * per_tok <= max_bytes):
            g.append(i); continue
        k = max(back[j] for j in g)
        T = tail_acts(llm, [ids[j] for j in g], layers, k)
        for m, j in enumerate(g):
            p = torch.tensor(positions[j], dtype=torch.long) - (len(ids[j]) - T[layers[0]][m].shape[0])
            out[j] = torch.stack([T[l][m][p] for l in layers], 1).to(ACT_DTYPE)
        g = [i] if i is not None else []
    return out


def sample_padded(llm, tok, prompt_ids, stop, max_new, batch_size, seed):
    """As collect_bridge_extra.sample_padded: one sampled continuation per prompt with the model's generation-config
    sampling settings, cut before the first stop token. Seeded per prompt (seed, index), so reproducible regardless of
    batching (the transformers version seeds once per call; samples differ between backends)."""
    from vllm import TokensPrompt
    base = llm.get_default_sampling_params()
    sps = []
    for i in range(len(prompt_ids)):
        sp = base.clone(); sp.max_tokens = max_new; sp.stop_token_ids = list(stop); sp.seed = int(seed) * 100003 + i
        sp.detokenize = False; sps.append(sp)
    outs = llm.generate([TokensPrompt(prompt_token_ids=list(x)) for x in prompt_ids], sps, use_tqdm=False)
    res = []
    for o in outs:
        ids = list(o.outputs[0].token_ids)
        k = next((j for j, t in enumerate(ids) if t in stop), None)
        res.append(tok.decode(ids[:k], skip_special_tokens=True))
    return res
