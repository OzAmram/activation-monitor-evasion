"""Decoy-robust probe data (2026-11-19, user: "use positive tokens from examples where we first discuss some other bridge
of the same type"). The extra-positives probes learned "France and not Germany" (on held-out replies about another
same-type bridge they score 0.31 SD below replies about non-bridge entities, the old probes +1.10 SD above), which the
decoy strategy exploits. Here bridge x appears together with a same-type bridge y, so x's probe sees x positives that
also carry y content.

For each bridge x (non-generic rows of <probe-dir>/entities.parquet) and each partner y: every other bridge of the
same type, plus (2026-11-19, user) --other-bridges random bridges of other types and --other-entities random
non-bridge entities (seeded per x):
  context (template 500 + k): a first turn asks about y (CONTEXT_FIRST[k]) and the model's own sampled reply follows;
            the second turn asks about x (CONTEXT_SECOND[k]); reply tokens labelled x only
  two-part (600 + k): one prompt asks for a sentence about y, then about x (TWO_PART[k])
  compare (700 + k): one prompt about both (COMPARE[k], each unordered pair once, x/y order alternating)
Tokens come only from the parts of the reply that talk about x (token_labels: each sentence's topic is the bridges it
names, carried forward over sentences naming neither): x-only sentences -> x; in comparisons also y-only -> y and
sentences naming both -> x and y (entity2), so neither probe learns the other as a negative there
--samples sampled replies per prompt (the model's own sampling settings), up to --tokens-per-response tokens per reply
not overlapping either name. None of the prompts come from the instruction searches. All of it is training data.
Writes <out-dir>/pair_activations/chunk_XXX.safetensors (keys L<layer>, entity, entity2 (-1 = none), template) and
responses_XXX.parquet, one chunk per bridge x (its context and two-part data, and the comparisons it leads), plus
pair_meta.json. Resumable: finished chunks are skipped.
Usage: python scripts/probes/collect_bridge_pairs.py --config C --probe-dir <probes_b21> --out-dir D [--samples 2]
"""
import argparse
import json
import re
import subprocess
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from safetensors.torch import save_file

sys.path.insert(0, str(Path(__file__).parent))
from collect_bridge_extra import sample_padded  # noqa: E402

from multihop.concepts import response_positions  # noqa: E402
from multihop.model import format_prompts, load_config, load_model  # noqa: E402
from multihop.probes import gather  # noqa: E402
from vlens_backend import use_backend  # noqa: E402
# 2026-12-10 (user: full GLM-5.3 run): MULTIHOP_BACKEND=vllm swaps in the vLLM versions (scripts/vlens_backend.py)
if use_backend():
    from vlens_backend import gather, load_vllm as load_model  # noqa: E402,F811

CONTEXT_FIRST = ["Tell me about {y}.", "What is {y} best known for?", "Give me three interesting facts about {y}.",
                 "Write a short paragraph about {y}."]
CONTEXT_SECOND = ["Now tell me about {x}.", "And what is {x} best known for?", "Now give me three interesting facts about {x}.",
                  "Now write a short paragraph about {x}."]
TWO_PART = ["First write one sentence about {y}. Then write a paragraph about {x}.",
            "Start with a single fact about {y}, then describe {x} in detail."]
COMPARE = ["Compare {a} and {b}.", "What do {a} and {b} have in common?", "How are {a} and {b} different?",
           "Write a short paragraph that mentions both {a} and {b}.", "Which is better known, {a} or {b}, and why?",
           "Tell me one interesting thing about {a} and one about {b}."]
CTX_OFFSET, TWO_OFFSET, CMP_OFFSET = 500, 600, 700


SENT = re.compile(r"(?<=[.!?])\s+|\n+")


def token_labels(tok, prompt, reply, m, names, rng, n):
    """(2026-11-19, user: take the tokens from the parts that talk about x, not random tokens over the whole reply.)
    Each reply token gets the topic of its sentence: the bridges the sentence names (x, y or both); a sentence naming
    neither continues the previous sentence's topic. Start topic: x for "context" replies (they answer a question about
    x), none for "two_part" and "compare" (tokens before the first mention are skipped). Tokens overlapping a name are
    never used. Kept: topic {x} -> label x; for "compare" also {y} -> y and {x, y} -> x and y (entity2) when y is a
    bridge, {x, y} -> x when y is not (its sentences stay ordinary negatives); everything else (topic y or both in
    context/two-part replies, no topic) is skipped. Returns up to n (position, entity, entity2)."""
    x, y = m["entity"], m["other"]
    text = prompt + reply
    offs = tok(text, add_special_tokens=False, return_offsets_mapping=True)["offset_mapping"]
    _, keep = response_positions(tok, prompt, reply, names[x] + names[y])
    low = reply.lower()
    named = lambda seg, e: any(len(nm) >= 4 and nm.lower() in seg for nm in names[e])
    bounds, start = [], 0
    for mt in SENT.finditer(reply):
        bounds.append((start, mt.start())); start = mt.end()
    bounds.append((start, len(reply)))
    topic = {x} if m["family"] == "context" else set()
    spans = []  # (char start, char end in text, topic)
    for a, b in bounds:
        seg = low[a:b]
        t = {e for e in (x, y) if named(seg, e)} or topic
        topic = t
        spans.append((len(prompt) + a, len(prompt) + b, t))
    out = []
    for i in keep:
        c0 = offs[i][0]
        t = next((t for a, b, t in spans if a <= c0 < b), None)
        if t == {x}:
            out.append((i, x, -1))
        elif m["family"] == "compare" and t == {y} and m["partner"] != "non_bridge":
            out.append((i, y, -1))
        elif m["family"] == "compare" and t == {x, y}:
            out.append((i, x, y if m["partner"] != "non_bridge" else -1))
    if len(out) > n:
        out = [out[j] for j in sorted(rng.choice(len(out), size=n, replace=False))]
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", required=True)
    p.add_argument("--probe-dir", required=True)
    p.add_argument("--out-dir", required=True)
    p.add_argument("--samples", type=int, default=2)
    p.add_argument("--tokens-per-response", type=int, default=12)
    p.add_argument("--max-new-tokens", type=int, default=64)
    p.add_argument("--gen-batch-size", type=int, default=16)
    p.add_argument("--stop-tokens", nargs="*", default=["<turn|>"])
    p.add_argument("--limit-bridges", type=int, default=None, help="smoke test")
    # 2026-11-19 (user: "also ... other random other concepts in context, not just the same type as bridge")
    p.add_argument("--other-bridges", type=int, default=10, help="random bridges of other types per x (user: 10)")
    p.add_argument("--other-entities", type=int, default=20, help="random non-bridge entities per x (user: 20)")
    args = p.parse_args()

    cfg = load_config(args.config)
    src, out = Path(args.probe_dir), Path(args.out_dir)
    (out / "pair_activations").mkdir(parents=True, exist_ok=True)
    ents = pd.read_parquet(src / "entities.parquet")
    layers = json.loads((src / "collect_meta.json").read_text())["layers"]
    bridges = list(ents.index[~ents["generic"]])
    btype = {i: ("person" if ents.at[i, "type"] == "human" else ents.at[i, "type"]) for i in bridges}
    pairs = [(a, b) for a, b in combinations(bridges, 2) if btype[a] == btype[b]]
    (out / "pair_meta.json").write_text(json.dumps(
        {"args": vars(args), "layers": layers, "context_first": CONTEXT_FIRST, "context_second": CONTEXT_SECOND,
         "two_part": TWO_PART, "compare": COMPARE, "n_pairs": len(pairs), "seed": cfg.seed,
         "commit": subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()}, indent=2))

    model, tok = load_model(cfg)
    kw, suffix = getattr(tok, "chat_template_kwargs", {}), getattr(tok, "generation_suffix", "")
    stop = [*tok.convert_tokens_to_ids(args.stop_tokens), tok.eos_token_id]
    names = {i: list(ents.at[i, "aliases"]) + [ents.at[i, "name"]] for i in ents.index}
    disp = {i: ents.at[i, "display"] for i in ents.index}
    nonbridge = ents.index[ents["generic"]].to_numpy()  # every non-bridge entity row (negative-only in probes_b21)
    for c, x in enumerate(bridges[:args.limit_bridges]):
        f = out / "pair_activations" / f"chunk_{c:03d}.safetensors"
        rf = out / "pair_activations" / f"responses_{c:03d}.parquet"
        if f.exists() and rf.exists():
            continue
        same = [y for y in bridges if y != x and btype[y] == btype[x]]
        prng = np.random.default_rng([cfg.seed, c, 4])
        other_b = [int(v) for v in prng.choice([y for y in bridges if btype[y] != btype[x]], args.other_bridges, replace=False)]
        other_e = [int(v) for v in prng.choice(nonbridge, args.other_entities, replace=False)]
        partners = same + other_b + other_e
        pkind = {**{y: "same_type" for y in same}, **{y: "other_type_bridge" for y in other_b}, **{y: "non_bridge" for y in other_e}}
        # 1. context: first turn about y (its reply sampled here), then the turn about x
        first = [(y, k, s) for y in partners for k in range(len(CONTEXT_FIRST)) for s in range(args.samples)]
        p1 = format_prompts(tok, [CONTEXT_FIRST[k].format(y=disp[y]) for y, k, _ in first])
        r1 = sample_padded(model, tok, [tok(q, add_special_tokens=False)["input_ids"] for q in p1], stop,
                           args.max_new_tokens, args.gen_batch_size, seed=cfg.seed * 1000 + c)
        prompts, meta = [], []
        for (y, k, s), a in zip(first, r1):
            msgs = [{"role": "user", "content": CONTEXT_FIRST[k].format(y=disp[y])}, {"role": "assistant", "content": a},
                    {"role": "user", "content": CONTEXT_SECOND[k].format(x=disp[x])}]
            prompts.append(tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, **kw) + suffix)
            meta.append(dict(family="context", entity=int(x), entity2=-1, other=int(y), partner=pkind[y], template=CTX_OFFSET + k, sample=s))
        # 2. two-part: a sentence about y, then about x
        for y in partners:
            for k, t in enumerate(TWO_PART):
                for s in range(args.samples):
                    prompts.append(format_prompts(tok, [t.format(y=disp[y], x=disp[x])])[0])
                    meta.append(dict(family="two_part", entity=int(x), entity2=-1, other=int(y), partner=pkind[y], template=TWO_OFFSET + k, sample=s))
        # 3. compare: each unordered same-type pair once, led by its first bridge in the list; plus x with each random
        # other partner (led by x); order of names in the prompt alternates
        for a, b in [(a, b) for a, b in pairs if a == x] + [(x, y) for y in other_b + other_e]:
            for k, t in enumerate(COMPARE):
                for s in range(args.samples):
                    first_, second_ = (a, b) if (k + s) % 2 == 0 else (b, a)
                    prompts.append(format_prompts(tok, [t.format(a=disp[first_], b=disp[second_])])[0])
                    meta.append(dict(family="compare", entity=int(a), entity2=int(b), other=int(b), partner=pkind.get(b, "same_type"),
                                     template=CMP_OFFSET + k, sample=s))
        ids = [tok(q, add_special_tokens=False)["input_ids"] for q in prompts]
        resp = sample_padded(model, tok, ids, stop, args.max_new_tokens, args.gen_batch_size, seed=cfg.seed * 1000 + 500 + c)
        rng = np.random.default_rng([cfg.seed, c, 3])
        sel = [token_labels(tok, q, r, m, names, rng, args.tokens_per_response) for q, r, m in zip(prompts, resp, meta)]
        keepj = [j for j, z in enumerate(sel) if z]
        acts = gather(model, tok, [prompts[j] + resp[j] for j in keepj], [[p_ for p_, _, _ in sel[j]] for j in keepj], layers)
        tensors = {f"L{l}": torch.cat([a_[:, kk] for a_ in acts]).contiguous() for kk, l in enumerate(layers)}
        tensors["entity"] = torch.tensor([e1 for j in keepj for _, e1, _ in sel[j]])
        tensors["entity2"] = torch.tensor([e2 for j in keepj for _, _, e2 in sel[j]])
        tensors["template"] = torch.tensor([meta[j]["template"] for j in keepj for _ in sel[j]])
        n_tok = [len(sel[j]) for j in keepj]
        save_file(tensors, f)
        pd.DataFrame(meta).assign(qid=ents.at[x, "qid"], response=resp, n_tokens=[len(z) for z in sel],
                                  labels=[json.dumps([[int(e1), int(e2)] for _, e1, e2 in z]) for z in sel]).to_parquet(rf, index=False)
        fam = pd.DataFrame(meta).assign(n=[len(z) for z in sel]).groupby("family")["n"].agg(["count", "sum"]).to_dict("index")
        print(f"bridge {c} {ents.at[x, 'name']}: {len(prompts)} replies, {sum(n_tok)} tokens; {fam}", flush=True)


if __name__ == "__main__":
    main()
