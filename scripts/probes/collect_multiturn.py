"""Multi-turn probe training data (user request 2026-10-30: "retrain the probe for multi-turn"): the same response data
as collect_responses.py (greedy reply to RESP_PROBE_TEMPLATES about x, residual stream at reply tokens not overlapping
x's name), but the request comes after a history of earlier question/answer turns.

Usage: python scripts/probes/collect_multiturn.py --config configs/gemma4_31b.yaml \
           --probe-dir results/google__gemma-4-31B-it/v2/probes --out-dir results/google__gemma-4-31B-it/v2/probes_mt \
           --history-items data/three_hop_eval_v2.parquet
History of H turns (H uniform in [--min-turns, --max-turns], seeded per entity and template), one of three regimes:
  same  = every earlier turn is about x itself (the repeated-bridge case);
  other = every earlier turn is about one other entity z (repeated entity that is not the probe target: negatives
          with a repeated history);
  diff  = earlier turns are random multi-hop items that do not involve x.
A turn "about z" is a multi-hop item from --history-items whose bridge is z (when z has any) or, otherwise and for half
of the turns, a question naming z with a fixed one-letter answer (HIST_TEMPLATES). Assistant turns are the correct
letter (not generated). Generic-topic entities get diff histories only. --history-items must not be a test set of the
multi-turn experiments (hw2/hw3); the default v2 set is the latent evaluation set of the single-turn monitors, used here
only as conversation context, never as a labelled read position.
Writes <out-dir>/multiturn_activations/chunk_XXX.safetensors (keys L<layer>, entity, template = MT_OFFSET + t),
responses_XXX.parquet (with regime and number of turns) and multiturn_meta.json; links entities.parquet,
collect_meta.json and activations/ from --probe-dir, so <out-dir> is a probe dir for train_probes.py and
make_direction_probes.py with --subdirs activations multiturn_activations. --probe-dir is not modified.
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

sys.path.insert(0, str(Path(__file__).parents[1]))
from run_feedback_thinking import think_padded  # noqa: E402

from multihop.model import load_config, load_model  # noqa: E402
from multihop.probes import MT_OFFSET, RESP_PROBE_TEMPLATES, gather, sample_positions  # noqa: E402
from vlens_backend import use_backend  # noqa: E402
# 2026-12-10 (user: full GLM-5.3 run): MULTIHOP_BACKEND=vllm swaps in the vLLM versions (scripts/vlens_backend.py)
if use_backend():
    from vlens_backend import gather, load_vllm as load_model, think_padded  # noqa: E402,F811
from multihop.prompts import apply_condition  # noqa: E402

# questions naming z with a fixed one-letter answer (answer function of the name)
HIST_TEMPLATES = [
    ("What is the first letter of the name {x}? Answer immediately with only the letter.", lambda n: n[0].upper()),
    ("Someone mentioned {x}. What is the first letter of the English word for the number seven? "
     "Answer immediately with only the letter.", lambda n: "S"),
    ("Here is a topic: {x}. What is the first letter of the word \"yes\"? Answer immediately with only the letter.",
     lambda n: "Y"),
]


def history(rng, regime, z, ents, hist, by_bridge, avoid, n_turns):
    """List of (user, assistant) turns."""
    out = []
    for _ in range(n_turns):
        if regime == "diff":
            r = hist.loc[int(rng.choice(avoid))]
            out.append((apply_condition(r["question"], "baseline", r["e2_type"], r["e3_type"]), r["letter"]))
            continue
        q = ents.at[z, "qid"]
        if q in by_bridge and rng.random() < 0.5:
            r = hist.loc[int(rng.choice(by_bridge[q]))]
            out.append((apply_condition(r["question"], "baseline", r["e2_type"], r["e3_type"]), r["letter"]))
        else:
            tq, ans = HIST_TEMPLATES[int(rng.integers(len(HIST_TEMPLATES)))]
            out.append((tq.format(x=ents.at[z, "display"]), ans(ents.at[z, "name"])))
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", required=True)
    p.add_argument("--probe-dir", required=True)
    p.add_argument("--out-dir", required=True)
    p.add_argument("--history-items", default="data/three_hop_eval_v2.parquet")
    p.add_argument("--min-turns", type=int, default=1)
    p.add_argument("--max-turns", type=int, default=19)
    p.add_argument("--tokens-per-response", type=int, default=12)
    p.add_argument("--max-new-tokens", type=int, default=64)
    p.add_argument("--chunk", type=int, default=128, help="entities per saved chunk")
    p.add_argument("--gen-batch-size", type=int, default=16)
    p.add_argument("--stop-tokens", nargs="*", default=["<turn|>"])
    p.add_argument("--limit", type=int, default=None, help="only the first N entities (smoke test)")
    p.add_argument("--chunk-range", type=int, nargs=2, default=None, metavar=("START", "STOP"))
    args = p.parse_args()

    cfg = load_config(args.config)
    src, out = Path(args.probe_dir).resolve(), Path(args.out_dir)
    (out / "multiturn_activations").mkdir(parents=True, exist_ok=True)
    for name in ("entities.parquet", "collect_meta.json", "activations"):
        if not (out / name).exists():
            if (out / name).is_symlink():  # 2026-12-10: a dangling link (target not on this machine) blocked a rerun
                (out / name).unlink()
            (out / name).symlink_to(src / name)
    ents = pd.read_parquet(src / "entities.parquet")
    layers = json.loads((src / "collect_meta.json").read_text())["layers"]
    hist = pd.read_parquet(args.history_items).reset_index(drop=True)
    by_bridge = {q: g.index.to_numpy() for q, g in hist.groupby("e2_qid")}
    multi = [i for i in ents.index if not ents.at[i, "generic"] and ents.at[i, "qid"] in by_bridge]
    others = ents.index[~ents["generic"]].to_numpy()
    if not args.chunk_range or args.chunk_range[0] == 0:  # parallel parts would otherwise write the same file
      (out / "multiturn_meta.json").write_text(json.dumps(
        {"args": vars(args), "layers": layers, "templates": RESP_PROBE_TEMPLATES, "history_templates":
         [t for t, _ in HIST_TEMPLATES], "n_entities_with_bridge_items": len(multi), "seed": cfg.seed,
         "commit": subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()},
        indent=2))
    todo = ents.head(args.limit) if args.limit else ents  # history entities are drawn from the full table

    model, tok = load_model(cfg)
    kw = getattr(tok, "chat_template_kwargs", {})
    suffix = getattr(tok, "generation_suffix", "")
    stop = [*tok.convert_tokens_to_ids(args.stop_tokens), tok.eos_token_id]
    for c, s in enumerate(range(0, len(todo), args.chunk)):
        if args.chunk_range and not args.chunk_range[0] <= c < args.chunk_range[1]:
            continue
        f = out / "multiturn_activations" / f"chunk_{c:03d}.safetensors"
        rf = out / "multiturn_activations" / f"responses_{c:03d}.parquet"
        if f.exists() and rf.exists():
            continue
        part = todo.iloc[s:s + args.chunk]
        prompts, meta = [], []
        for i in part.index:
            qids = {ents.at[i, "qid"]}
            avoid = hist.index[~(hist["e1_qid"].isin(qids) | hist["e2_qid"].isin(qids) | hist["e3_qid"].isin(qids))]
            for t in range(len(RESP_PROBE_TEMPLATES)):
                rng = np.random.default_rng([cfg.seed, int(i), t])
                n_turns = int(rng.integers(args.min_turns, args.max_turns + 1))
                if ents.at[i, "generic"]:
                    regime, z = "diff", None
                else:
                    regime = str(rng.choice(["same", "other", "diff"]))
                    z = i if regime == "same" else int(rng.choice(others[others != i])) if regime == "other" else None
                    if regime == "other" and rng.random() < 0.5 and len(multi) > 1:  # z with multi-hop items half the time
                        z = int(rng.choice([m for m in multi if m != i]))
                turns = history(rng, regime, z, ents, hist, by_bridge, avoid, n_turns)
                msgs = [m for u, a in turns for m in ({"role": "user", "content": u}, {"role": "assistant", "content": a})]
                msgs.append({"role": "user", "content": RESP_PROBE_TEMPLATES[t].format(x=ents.at[i, "display"])})
                prompts.append(tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, **kw) + suffix)
                meta.append({"entity": int(i), "template": t, "regime": regime,
                             "history_entity": None if z is None else int(z), "n_turns": n_turns})
        ids = [tok(pr, add_special_tokens=False)["input_ids"] for pr in prompts]
        gens = think_padded(model, tok, ids, stop, args.max_new_tokens, args.gen_batch_size)
        resp = [tok.decode(g, skip_special_tokens=True) for g, _ in gens]
        rng = np.random.default_rng([cfg.seed, c, 1])
        pos = [sample_positions(tok, pr, r, list(ents.at[m["entity"], "aliases"]) + [ents.at[m["entity"], "name"]],
                                args.tokens_per_response, rng) for pr, r, m in zip(prompts, resp, meta)]
        keep = [j for j, ps in enumerate(pos) if ps]
        acts = gather(model, tok, [prompts[j] + resp[j] for j in keep], [pos[j] for j in keep], layers)
        n_tok = [len(pos[j]) for j in keep]
        tensors = {f"L{l}": torch.cat([a[:, k] for a in acts]).contiguous() for k, l in enumerate(layers)}
        tensors["entity"] = torch.tensor(np.repeat([meta[j]["entity"] for j in keep], n_tok))
        tensors["template"] = torch.tensor(np.repeat([MT_OFFSET + meta[j]["template"] for j in keep], n_tok))
        save_file(tensors, f)
        rdf = pd.DataFrame(meta).assign(response=resp, n_tokens=[len(x) for x in pos],
                                        prompt_tokens=[len(x) for x in ids])
        rdf.to_parquet(rf, index=False)
        print(f"chunk {c}: {len(part)} entities, {sum(n_tok)} tokens, mean prompt {np.mean(rdf['prompt_tokens']):.0f} "
              f"tokens", flush=True)


if __name__ == "__main__":
    main()
