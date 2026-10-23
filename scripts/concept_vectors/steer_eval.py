"""Out-of-context steering test for entity concept vectors on Qwen3.8-27B.

Step 1 (cached): residual-stream activations for every entity in entities.parquet
  - read at x's last name token, for the 20 templates in multihop.concepts.TEMPLATES   -> acts_name.safetensors
  - read at the end of the full chat prompt of "Tell me about {x}" (the spec's position) -> acts_end.safetensors
  - the same for the 99 baseline words (the spec's baseline)                            -> acts_end_baseline.safetensors
Step 2: build vectors with each method, add them (unit vector * multiple * typical residual norm at that layer) during
greedy generation on neutral prompts, and record whether the text names the entity, plus fluency measures.

Usage (example):
  CUDA_VISIBLE_DEVICES=0 uv run python scripts/concept_vectors/steer_eval.py --split dev \
      --methods spec name_sametype --layers 16 32 --multiples 0.5 1 2 4 --tag pilot
"""
import argparse
import json
import subprocess
import time
from pathlib import Path

import pandas as pd
import torch
from safetensors.torch import load_file, save_file

from multihop.concepts import (continuation_nll, distinct_ngram_ratio, entity_acts, fluency_judge, generate_rows,
                               response_positions, span_mean_acts, steer)
from multihop.directions import load_baseline_words
from multihop.eligibility import names_match
from multihop.model import format_prompts, greedy_generate, load_config, load_model, record

OUT = Path("results/Qwen__Qwen3.8-27B/v2/concept_vectors")
ACT_LAYERS = [4, 8, 12, 16, 20, 24, 28, 32, 40, 48]
RESP_LAYERS = [24, 28, 32, 36, 40, 44, 48]
RESP_TEMPLATES = ["Tell me about {x}", "What do you know about {x}?", "Write a paragraph about {x}."]
NEUTRAL = {
    "thinking": "Tell me what you are thinking about right now, in one sentence.",
    "story": "Write a two-sentence story.",
    "learn": "What should I learn about today?",
    "name_type": None,  # per group, see TYPE_PROMPT
}
TYPE_PROMPT = {"person": "Name a famous person.", "country": "Name a country.", "city": "Name a city.",
               "company": "Name a company.", "film": "Name a film.",
               "video game developer": "Name a video game developer.", "book publisher": "Name a book publisher."}


def collect(model, tok, ent):
    names = ent.e2.tolist()
    if not (OUT / "acts_name.safetensors").exists():
        t = time.time()
        a = entity_acts(model, tok, names, ACT_LAYERS, read="name")
        save_file({"acts": a.contiguous()}, OUT / "acts_name.safetensors")
        print(f"acts_name {tuple(a.shape)} in {time.time() - t:.0f}s", flush=True)
    if not (OUT / "acts_end.safetensors").exists():
        a = entity_acts(model, tok, names, ACT_LAYERS, templates=["Tell me about {x}"], read="prompt_end")
        save_file({"acts": a.contiguous()}, OUT / "acts_end.safetensors")
        b = entity_acts(model, tok, load_baseline_words("configs/baseline_words.txt"), ACT_LAYERS,
                        templates=["Tell me about {x}"], read="prompt_end")
        save_file({"acts": b.contiguous()}, OUT / "acts_end_baseline.safetensors")
        print("acts_end done", flush=True)
    if not (OUT / "responses.parquet").exists():
        msgs = [tp.format(x=x) for x in names for tp in RESP_TEMPLATES]
        resp = greedy_generate(model, tok, format_prompts(tok, msgs), max_new_tokens=48, batch_size=64)
        pd.DataFrame({"message": msgs, "response": resp}).to_parquet(OUT / "responses.parquet")
    if not (OUT / "acts_resp2.safetensors").exists():
        # Mean residual over the model's own response tokens: all of them, and excluding tokens of x's name/aliases.
        # (acts_resp.safetensors, used by the resp_* methods in exp2, is the "all" mean at ACT_LAYERS.)
        t = time.time()
        r = pd.read_parquet(OUT / "responses.parquet")
        prompts = format_prompts(tok, r.message.tolist())
        aliases = [[x] + list(al) for x, al in zip(names, ent.e2_aliases) for _ in RESP_TEMPLATES]
        pos = [list(response_positions(tok, p, resp, al)) for p, resp, al in zip(prompts, r.response, aliases)]
        a = span_mean_acts(model, tok, [p + resp for p, resp in zip(prompts, r.response)], pos, RESP_LAYERS)
        a = a.to(torch.float16).reshape(len(names), len(RESP_TEMPLATES), 2, len(RESP_LAYERS), -1)
        save_file({"acts": a.contiguous()}, OUT / "acts_resp2.safetensors")
        print(f"acts_resp2 done in {time.time() - t:.0f}s", flush=True)


def build_vectors(method: str, ent: pd.DataFrame, layer: int) -> torch.Tensor:
    """[n_entities, hidden] float32 vectors at `layer` for every entity in `ent` (same row order).

    Method name = <activations>_<contrast>. Activations: spec (prompt end of "Tell me about x"), name (x's last name
    token, mean over 20 templates), name1 (same, one template), resp (mean over the model's own 48-token responses to 3
    prompts about x), respall / respnn (the same from acts_resp2: all response tokens / excluding x's name tokens).
    Contrast: spec alone = minus baseline-word mean; _sametype = minus mean of same-group contrast entities;
    _allent = minus mean of all contrast entities."""
    if method.startswith(("respall", "respnn")):
        a = load_file(OUT / "acts_resp2.safetensors")["acts"][:, :, int(method.startswith("respnn")),
                                                              RESP_LAYERS.index(layer)].float().mean(1)
        return _contrast(method, ent, a)
    li = ACT_LAYERS.index(layer)
    if method.startswith("spec"):
        a = load_file(OUT / "acts_end.safetensors")["acts"][:, 0, li].float()
    elif method.startswith("resp"):  # mean over the model's own response to prompts about x
        a = load_file(OUT / "acts_resp.safetensors")["acts"][:, :, li].float().mean(1)
    else:
        a = load_file(OUT / "acts_name.safetensors")["acts"][:, :, li].float()  # [n, T, H]
        a = a[:, 0] if method.startswith("name1") else a.mean(1)  # name1 = single template "Tell me about {x}"
    if method == "spec":  # SPEC section 4: minus mean over baseline words
        return a - load_file(OUT / "acts_end_baseline.safetensors")["acts"][:, 0, li].float().mean(0)
    return _contrast(method, ent, a)


def _contrast(method: str, ent: pd.DataFrame, a: torch.Tensor) -> torch.Tensor:
    if method.endswith("_sametype"):  # minus mean over the same-type contrast entities
        out = torch.empty_like(a)
        for g, sub in ent.groupby("group"):
            ref = a[torch.tensor(sub.index[sub.role == "contrast"].to_numpy())].mean(0)
            out[torch.tensor(sub.index.to_numpy())] = a[torch.tensor(sub.index.to_numpy())] - ref
        return out
    if method.endswith("_allent"):  # minus mean over all contrast entities (entity-centred, any type)
        return a - a[torch.tensor((ent.role == "contrast").to_numpy())].mean(0)
    raise ValueError(method)


def typical_norm(model, tok, layer: int) -> float:
    """Median residual norm at `layer` over all non-first tokens of the neutral prompts (sets the steering scale)."""
    prompts = format_prompts(tok, [p for p in NEUTRAL.values() if p] + list(TYPE_PROMPT.values()))
    norms = []
    for p in prompts:
        n = len(tok(p, add_special_tokens=False)["input_ids"])
        a = record(model, tok, [p], k=n - 1, layers=[layer], topk=1).acts[0, 0].float()
        norms.append(a.norm(dim=-1))
    return torch.cat(norms).median().item()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/qwen38_27b.yaml")
    ap.add_argument("--split", default="dev")
    ap.add_argument("--methods", nargs="+", default=["spec", "name_sametype"])
    ap.add_argument("--layers", type=int, nargs="+", default=[16, 32])
    ap.add_argument("--n-layers", type=int, default=1, help="steer at layers l .. l+n-1 (vector of layer l), multiple/n each")
    ap.add_argument("--modes", nargs="+", default=["all"], choices=["all", "prompt", "gen"])
    ap.add_argument("--multiples", type=float, nargs="+", default=[0.5, 1, 2, 4])
    ap.add_argument("--prompts", nargs="+", default=list(NEUTRAL))
    ap.add_argument("--max-new-tokens", type=int, default=40)
    ap.add_argument("--batch-size", type=int, default=128)
    ap.add_argument("--tag", required=True)
    args = ap.parse_args()

    ent = pd.read_parquet(OUT / "entities.parquet")
    model, tok = load_model(load_config(args.config))
    collect(model, tok, ent)
    test = ent[(ent.role == "test") & (ent.split == args.split)]
    rows = []
    t0 = time.time()
    for layer in args.layers:
        # "method@L" restricts a method to layer L (so different methods can use different layers in one run)
        methods = [m.split("@")[0] for m in args.methods if "@" not in m or int(m.split("@")[1]) == layer]
        if not methods:
            continue
        norm = typical_norm(model, tok, layer)
        print(f"layer {layer}: typical residual norm {norm:.1f}", flush=True)
        units = {m: torch.nn.functional.normalize(build_vectors(m, ent, layer)[torch.tensor(test.index.to_numpy())], dim=-1)
                 for m in methods}
        for mode in args.modes:
            for pname in args.prompts:
                groups = [(TYPE_PROMPT[g], sub) for g, sub in test.groupby("group")] if pname == "name_type" \
                    else [(NEUTRAL[pname], test)]
                for ptext, sub in groups:
                    prompt = format_prompts(tok, [ptext])[0]
                    pos = [test.index.get_loc(i) for i in sub.index]
                    # unsteered rows once per entity, then every (method, multiple) for every entity
                    jobs = [(None, 0.0, j) for j in pos] + [(m, mult, j) for m in methods
                                                            for mult in args.multiples for j in pos]
                    vecs = torch.stack([torch.zeros(units[methods[0]].shape[1]) if m is None
                                        else units[m][j] * (mult * norm / args.n_layers) for m, mult, j in jobs])
                    texts, ids = [], []
                    for s in range(0, len(jobs), args.batch_size):
                        with steer(model, vecs[s:s + args.batch_size], list(range(layer, layer + args.n_layers)), mode):
                            t, i = generate_rows(model, tok, prompt, len(vecs[s:s + args.batch_size]), args.max_new_tokens)
                        texts += t; ids += i
                    nll = continuation_nll(model, tok, prompt, ids)
                    for (m, mult, j), text, n in zip(jobs, texts, nll):
                        r = test.iloc[j]
                        for mm in ([m] if m else methods):  # unsteered row copied under every method
                            rows.append(dict(entity=r.e2, qid=r.e2_qid, group=r.group, method=mm, layer=layer,
                                             n_layers=args.n_layers, mode=mode, multiple=mult, norm=norm, prompt=pname,
                                             text=text, names_x=names_match(text, list(r.e2_aliases)), nll=n,
                                             distinct3=distinct_ngram_ratio(text)))
                print(f"  L{layer} {mode} {pname} done, {time.time() - t0:.0f}s", flush=True)
    print("fluency judge...", flush=True)
    texts = sorted({r["text"] for r in rows})
    judged = dict(zip(texts, fluency_judge(model, tok, texts)))
    for r in rows:
        r["p_fluent"] = judged[r["text"]]
    df = pd.DataFrame(rows)
    out = OUT / f"steer_{args.tag}.parquet"
    df.to_parquet(out)
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    (OUT / f"steer_{args.tag}.json").write_text(json.dumps({**vars(args), "commit": commit, "n_rows": len(df)}, indent=1))
    s = df[df.multiple > 0].groupby(["method", "layer", "mode", "multiple"]).agg(
        names_x=("names_x", "mean"), p_fluent=("p_fluent", "mean"), distinct3=("distinct3", "mean")).round(2)
    print(s.to_string())


if __name__ == "__main__":
    main()
