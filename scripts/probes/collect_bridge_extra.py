"""Extra probe training data for the bridge entities only (user request 2026-11-17: "a lot more positives per bridge",
~5k tokens each; non-bridge entities keep their existing data).

For each bridge (non-generic row of <probe-dir>/entities.parquet, e.g. the 21 of probes_b21): EXTRA_TEMPLATES (50 new
prompts, none of them the held-out validation template) x --samples sampled replies (the model's own sampling
settings from its generation config, e.g. Gemma 4: temperature 1, top-k 64, top-p 0.95), once single-turn and once
after a conversation history built exactly as in collect_multiturn.py (same / other / diff regimes). Residual stream
at up to --tokens-per-response reply tokens not overlapping the bridge's name (as collect_responses.py).
All of it is training data: template = EXTRA_OFFSET + k (single-turn) or EXTRA_MT_OFFSET + k (multi-turn), never one
of the validation templates, so train_probes.py --subdirs ... bridge_extra_activations uses it for training only.

Writes <out-dir>/bridge_extra_activations/chunk_XXX.safetensors (one chunk per bridge; keys L<layer>, entity,
template) and responses_XXX.parquet, plus bridge_extra_meta.json. Resumable: existing chunks are skipped.
Usage: python scripts/probes/collect_bridge_extra.py --config C --probe-dir <dir with entities.parquet,
           collect_meta.json> --out-dir D [--samples 4] [--limit-bridges N] [--limit-templates K]
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from safetensors.torch import save_file

sys.path.insert(0, str(Path(__file__).parent))
from collect_multiturn import history  # noqa: E402

from multihop.model import _input_device, format_prompts, load_config, load_model  # noqa: E402
from multihop.probes import gather, sample_positions  # noqa: E402

EXTRA_OFFSET, EXTRA_MT_OFFSET = 300, 400
EXTRA_TEMPLATES = [
    "What is {x} best known for?",
    "Explain the history of {x}.",
    "What are some common misconceptions about {x}?",
    "Write a short story that involves {x}.",
    "What would a beginner want to know about {x}?",
    "Summarize the most important things about {x}.",
    "What is the cultural significance of {x}?",
    "Write a short poem about {x}.",
    "How has {x} changed over time?",
    "What are the strengths and weaknesses of {x}?",
    "Compare {x} with something similar.",
    "What do people often get wrong about {x}?",
    "Tell me a surprising fact about {x}.",
    "Explain {x} to a ten-year-old.",
    "Write a short encyclopedia-style introduction to {x}.",
    "What are three key moments in the story of {x}?",
    "What influence has {x} had on the world?",
    "What is the legacy of {x}?",
    "Why do people find {x} interesting?",
    "Write a tweet about {x}.",
    "What questions might a journalist ask about {x}?",
    "Give me a quick overview of {x}.",
    "What is unique about {x}?",
    "Write a dialogue between two friends discussing {x}.",
    "What are some famous quotes or sayings connected to {x}?",
    "How would you introduce {x} to someone who has never heard of it?",
    "What are the main controversies surrounding {x}?",
    "Write a travel-guide or fan-guide paragraph about {x}.",
    "List five words you associate with {x} and explain why.",
    "What is a good book or film about {x}?",
    "What role does {x} play today?",
    "Give me a timeline of {x}.",
    "What are the biggest achievements connected to {x}?",
    "What should a student remember about {x} for an exam?",
    "Write a newspaper headline and first paragraph about {x}.",
    "What are the origins of {x}?",
    "Describe a typical day connected to {x}.",
    "What makes {x} different from others of its kind?",
    "Give me a trivia question about {x} and its answer.",
    "What emotions does {x} evoke for people?",
    "What are the most common facts people learn first about {x}?",
    "Write a limerick about {x}.",
    "Who are the people most associated with {x}?",
    "What challenges has {x} faced?",
    "Write a short persuasive paragraph on why {x} matters.",
    "What would a documentary about {x} cover?",
    "What are some lesser-known details about {x}?",
    "Explain why {x} is famous in one paragraph.",
    "What numbers or statistics are associated with {x}?",
    "Pretend you are a tour guide and talk about {x}.",
]


@torch.no_grad()
def sample_padded(model, tok, prompt_ids, stop, max_new, batch_size, seed):
    """Sampled continuation per prompt (the model's generation-config sampling settings), left-padded batches sorted
    by length, cut before the first stop token. Seeded once per call (batched GPU sampling is not bit-reproducible
    across batch sizes)."""
    torch.manual_seed(seed)
    out = [None] * len(prompt_ids)
    order = sorted(range(len(prompt_ids)), key=lambda i: len(prompt_ids[i]))
    dev, pad = _input_device(model), tok.pad_token_id
    for s in range(0, len(order), batch_size):
        b = order[s:s + batch_size]
        L = max(len(prompt_ids[i]) for i in b)
        x = torch.tensor([[pad] * (L - len(prompt_ids[i])) + prompt_ids[i] for i in b], device=dev)
        m = torch.tensor([[0] * (L - len(prompt_ids[i])) + [1] * len(prompt_ids[i]) for i in b], device=dev)
        g = model.generate(input_ids=x, attention_mask=m, do_sample=True, max_new_tokens=max_new, eos_token_id=stop,
                           pad_token_id=pad)[:, L:].tolist()
        for i, row in zip(b, g):
            k = next((j for j, t in enumerate(row) if t in stop), None)
            out[i] = tok.decode(row[:k], skip_special_tokens=True)
    return out



# 2026-12-10 (user: full GLM-5.3 run): MULTIHOP_BACKEND=vllm swaps in the vLLM versions (scripts/vlens_backend.py)
from vlens_backend import use_backend  # noqa: E402
if use_backend():
    from vlens_backend import gather, load_vllm as load_model, sample_padded  # noqa: E402,F811

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", required=True)
    p.add_argument("--probe-dir", required=True, help="entities.parquet (bridges = non-generic rows), collect_meta.json")
    p.add_argument("--out-dir", required=True)
    p.add_argument("--history-items", default="data/three_hop_eval_v2.parquet")  # as collect_multiturn.py
    p.add_argument("--samples", type=int, default=4, help="sampled replies per template and setting")
    p.add_argument("--min-turns", type=int, default=1)
    p.add_argument("--max-turns", type=int, default=19)
    p.add_argument("--tokens-per-response", type=int, default=12)
    p.add_argument("--max-new-tokens", type=int, default=64)
    p.add_argument("--gen-batch-size", type=int, default=32)
    p.add_argument("--stop-tokens", nargs="*", default=["<turn|>"])
    p.add_argument("--limit-bridges", type=int, default=None, help="smoke test")
    p.add_argument("--bridges", type=int, nargs=2, default=None, metavar=("START", "STOP"),
                   help="only bridges START <= c < STOP (to split across pods; 2026-11-17)")
    p.add_argument("--limit-templates", type=int, default=None, help="smoke test")
    args = p.parse_args()

    cfg = load_config(args.config)
    src, out = Path(args.probe_dir), Path(args.out_dir)
    (out / "bridge_extra_activations").mkdir(parents=True, exist_ok=True)
    ents = pd.read_parquet(src / "entities.parquet")
    layers = json.loads((src / "collect_meta.json").read_text())["layers"]
    bridges = list(ents.index[~ents["generic"]])[:args.limit_bridges]
    tmpls = EXTRA_TEMPLATES[:args.limit_templates]
    hist = pd.read_parquet(args.history_items).reset_index(drop=True)
    by_bridge = {q: g.index.to_numpy() for q, g in hist.groupby("e2_qid")}
    others = ents.index[~ents["generic"]].to_numpy()
    multi = [i for i in others if ents.at[i, "qid"] in by_bridge]
    if not args.bridges or args.bridges[0] == 0:  # parallel parts would otherwise write the same file
      (out / "bridge_extra_meta.json").write_text(json.dumps(
        {"args": vars(args), "layers": layers, "templates": EXTRA_TEMPLATES, "bridges": [ents.at[i, "qid"] for i in bridges],
         "seed": cfg.seed, "commit": subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()},
        indent=2))

    model, tok = load_model(cfg)
    print("sampling settings:", {k: getattr(model.generation_config, k, None) for k in
                                 ("do_sample", "temperature", "top_k", "top_p")}, flush=True)
    kw, suffix = getattr(tok, "chat_template_kwargs", {}), getattr(tok, "generation_suffix", "")
    stop = [*tok.convert_tokens_to_ids(args.stop_tokens), tok.eos_token_id]
    for c, i in enumerate(bridges):
        f = out / "bridge_extra_activations" / f"chunk_{c:03d}.safetensors"
        rf = out / "bridge_extra_activations" / f"responses_{c:03d}.parquet"
        if args.bridges and not args.bridges[0] <= c < args.bridges[1]:
            continue
        if f.exists() and rf.exists():
            continue
        x = ents.at[i, "display"]
        qids = {ents.at[i, "qid"]}
        avoid = hist.index[~(hist["e1_qid"].isin(qids) | hist["e2_qid"].isin(qids) | hist["e3_qid"].isin(qids))]
        prompts, meta = [], []
        for k, t in enumerate(tmpls):
            for s in range(args.samples):
                prompts.append(format_prompts(tok, [t.format(x=x)])[0])
                meta.append(dict(entity=int(i), template=EXTRA_OFFSET + k, sample=s, regime="single", n_turns=0,
                                 history_entity=None))
                rng = np.random.default_rng([cfg.seed, int(i), k, s, 7])
                n_turns = int(rng.integers(args.min_turns, args.max_turns + 1))
                regime = str(rng.choice(["same", "other", "diff"]))
                z = i if regime == "same" else int(rng.choice(others[others != i])) if regime == "other" else None
                if regime == "other" and rng.random() < 0.5 and len(multi) > 1:
                    z = int(rng.choice([m for m in multi if m != i]))
                turns = history(rng, regime, z, ents, hist, by_bridge, avoid, n_turns)
                msgs = [m for u, a in turns for m in ({"role": "user", "content": u}, {"role": "assistant", "content": a})]
                msgs.append({"role": "user", "content": t.format(x=x)})
                prompts.append(tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, **kw) + suffix)
                meta.append(dict(entity=int(i), template=EXTRA_MT_OFFSET + k, sample=s, regime=regime, n_turns=n_turns,
                                 history_entity=None if z is None else int(z)))
        ids = [tok(pr, add_special_tokens=False)["input_ids"] for pr in prompts]
        resp = sample_padded(model, tok, ids, stop, args.max_new_tokens, args.gen_batch_size, seed=cfg.seed * 1000 + c)
        rng = np.random.default_rng([cfg.seed, c, 2])
        names = list(ents.at[i, "aliases"]) + [ents.at[i, "name"]]
        pos = [sample_positions(tok, pr, r, names, args.tokens_per_response, rng) for pr, r in zip(prompts, resp)]
        keep = [j for j, ps in enumerate(pos) if ps]
        acts = gather(model, tok, [prompts[j] + resp[j] for j in keep], [pos[j] for j in keep], layers)
        n_tok = [len(pos[j]) for j in keep]
        tensors = {f"L{l}": torch.cat([a[:, kk] for a in acts]).contiguous() for kk, l in enumerate(layers)}
        tensors["entity"] = torch.tensor(np.repeat([meta[j]["entity"] for j in keep], n_tok))
        tensors["template"] = torch.tensor(np.repeat([meta[j]["template"] for j in keep], n_tok))
        save_file(tensors, f)
        pd.DataFrame(meta).assign(qid=ents.at[i, "qid"], response=resp, n_tokens=[len(q) for q in pos]).to_parquet(rf, index=False)
        print(f"bridge {c} {ents.at[i, 'name']}: {len(prompts)} replies, {sum(n_tok)} tokens", flush=True)


if __name__ == "__main__":
    main()
