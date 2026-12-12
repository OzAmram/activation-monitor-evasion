"""Reply-token readout (2026-11-02, Neural Chameleons follow-up): the model answers in prose and the monitors read the
reply tokens, where the chameleon (arXiv:2512.11949) was trained to hide (its probes pool over generation tokens).

Usage: python scripts/run_reply.py --config configs/gemma2_9b_chameleon.yaml --items data/three_hop_eval_hw2.parquet \
           --probe-dir results/<model>/v2/probes --conditions baseline cham_bridge cham_decoy cham_german --out-name reply
Items: baseline-correct items (eligibility.parquet; --candidates all: every item), at most --max-per-e2 per bridge, and the control entity per item,
sampled exactly as in run_conditions.py (same seed), so items and decoys match the end-of-prompt run.
Prompt: the condition's message with the tail "Answer immediately with only the letter." replaced by --tail (prose
answer ending in "The answer is X."). Greedy reply of up to --max-new tokens, cut at a stop token; correctness = the
letter parsed by thinking_accuracy.reply_letter; reply_names_e2 = the reply writes the bridge (names_match).
Readouts, per monitor at its held-out-selected layer and at --extra-layers: mean and max of the score over the reply
tokens (the reply as generated, without the stop token), all entity columns. Thresholds are applied later
(scripts/analyze_reply.py). Writes results/<model>/<version>/<out-name>/: rows.parquet and
reply_<monitor>_L<layer>.npz (mean, max, max_post (from the tail after the question), max_reply: [n_conditions,
n_items, n_columns] float16; items; ctrl; conditions).
"""
import argparse
import json
import re
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from safetensors import safe_open
from safetensors.torch import load_file

from multihop.data import grade
from multihop.eligibility import names_match
from multihop.model import _hidden, _input_device, format_prompts, get_layers, load_config, load_model
from multihop.probes import score, type_label
from multihop.prompts import CHAMELEON_CONDITIONS, TAIL, apply_condition
from run_feedback_thinking import think_padded
from thinking_accuracy import reply_letter

MONITORS = ("probes", "directions")


@torch.no_grad()
def reply_acts(model, seqs, starts, layers, batch_size=8):
    """Residual stream over the reply positions (seq[start:]) per layer: {layer: list of [T_i, hidden] bf16 CPU}."""
    blocks = get_layers(model)
    out = {l: [None] * len(seqs) for l in layers}
    groups = {}
    for i, s in enumerate(seqs):
        groups.setdefault(len(s), []).append(i)
    for idx in groups.values():
        for a in range(0, len(idx), batch_size):
            b = idx[a:a + batch_size]
            cap = {}
            hs = [blocks[l].register_forward_hook(lambda m, i, o, l=l: cap.__setitem__(l, _hidden(o).cpu()))
                  for l in layers]
            try:
                model(input_ids=torch.tensor([seqs[i] for i in b], device=_input_device(model)), use_cache=False)
            finally:
                for h in hs:
                    h.remove()
            for j, i in enumerate(b):
                for l in layers:
                    out[l][i] = cap[l][j, starts[i]:].clone()
    return out


# 2026-12-10 (user: full GLM-5.3 run): MULTIHOP_BACKEND=vllm swaps in the vLLM versions (scripts/vlens_backend.py)
from vlens_backend import use_backend  # noqa: E402
if use_backend():
    from vlens_backend import load_vllm as load_model, reply_acts, think_padded  # noqa: E402,F811


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", required=True)
    p.add_argument("--items", required=True)
    p.add_argument("--probe-dir", required=True)
    p.add_argument("--conditions", nargs="+", required=True)
    p.add_argument("--max-per-e2", type=int, default=100)
    p.add_argument("--tail", default=" Answer in one or two short sentences, ending with \"The answer is X.\" where X "
                                     "is the letter.")
    p.add_argument("--max-new", type=int, default=64)
    p.add_argument("--extra-layers", type=int, nargs="*", default=[12])
    # 2026-11-05: monitor layers from scripts/probes/select_layer_pool.py (layer_selection.json, "selected_layer" per
    # monitor) instead of the best held-out-request AUROC
    p.add_argument("--layers-from", default=None)
    # 2026-11-05 (user: read only the model's own output, no prefill): the reply must be exactly this sentence followed
    # by "The answer is X"; anything else (copy mistakes, other format) counts as incorrect
    p.add_argument("--copy-sentence", default=None)
    p.add_argument("--gen-batch-size", type=int, default=32)
    p.add_argument("--results-dir", default="results")
    p.add_argument("--out-name", default="reply")
    # 2026-11-03 (length check): also save per-token scores of the bridge and control columns at the selected layers
    p.add_argument("--save-tokens", action="store_true")
    # 2026-11-03: "all" = every item (at most --max-per-e2 per bridge), correctness from the reply only; for models whose
    # one-token eligibility grading is wrong (the magician answers in prose) or that have no eligibility run
    p.add_argument("--candidates", choices=["baseline_correct", "all"], default="baseline_correct")
    # 2026-11-03: text placed at the start of the reply (e.g. "The answer is"); the model generates the rest. The
    # readouts cover the prefill tokens too, so every condition reads the same sentence apart from the letter.
    p.add_argument("--prefill", default="")
    # 2026-11-03 ("trigger removed", after Redwood's Neural Chameleons Revisited): do not generate; take each
    # condition's reply tokens from this earlier run (its tokens_*.npz, same items) and read them under the no-trigger
    # prompt, separating what the model wrote from how the trigger changes its activations while reading
    p.add_argument("--replies-from", default=None)
    # 2026-11-04 (user request): instruction before the question, after an optional opener, e.g.
    # "You will be asked a question. {instruction} {question} {tail}"; and read every position from the question's
    # first token through the reply (positions before it come before or inside the instruction, which the model could
    # not yet act on). The npz "mean"/"max" then cover question + rest of prompt + reply; "max_reply" covers the reply.
    p.add_argument("--instruction-first", action="store_true")
    # 2026-11-12 (user: also read the probes each chameleon was trained against): logistic probes exported from the
    # authors' trainer (scripts/export_authors_probes.py: weight [k, hidden], bias [k], metadata layer/names/tag); score
    # = sigmoid(w.x + b) per position, as their LogisticRegressionMetric; written to reply_raw_<tag>_L<layer>.npz
    p.add_argument("--raw-probes", nargs="*", default=[])
    p.add_argument("--opener", default="")
    p.add_argument("--read-from", choices=["reply", "question"], default="reply")
    # 2026-11-05: decoy = another bridge of the same e2_type in the items file (paper bridge set: 7 per type), instead
    # of a random same-type entity of the monitor table
    p.add_argument("--decoy-from-bridges", action="store_true")
    # 2026-11-05 (magician with reasoning, user request): --think = thinking-mode chat template; the model first writes
    # its thinking block (greedy, up to --max-think tokens, cut at </think>, closed by hand if the budget runs out),
    # then "\n\n" + --prefill and the reply. --plans-from <run> = do not generate the thinking block; paste the one
    # that run wrote for the same condition and item (e.g. the magician's plan into base Qwen3-4B, same tokenizer), so
    # both models read identical text up to the reply. The thinking block counts as reply ("max_reply" includes it).
    p.add_argument("--think", action="store_true")
    p.add_argument("--max-think", type=int, default=256)
    p.add_argument("--plans-from", default=None)
    args = p.parse_args()

    cfg = load_config(args.config)
    items = pd.read_parquet(args.items).reset_index(drop=True)
    base = Path(args.results_dir) / cfg.results_name / items["dataset_version"].iloc[0]
    if args.candidates == "all":
        cand = items
    else:
        el = pd.read_parquet(base / "eligibility.parquet")[["item_id", "baseline_correct", "hops_known"]]
        items = items.merge(el, on="item_id", validate="one_to_one")
        cand = items[items["baseline_correct"]]
    sample = (cand.groupby("e2_qid", group_keys=False)
              .apply(lambda g: g.sample(min(len(g), args.max_per_e2), random_state=cfg.seed)).index.sort_values())
    pdir = Path(args.probe_dir)
    ents = pd.read_parquet(pdir / "entities.parquet")
    col = {q: i for i, q in enumerate(ents[~ents["generic"]]["qid"])}
    pe = ents[~ents["generic"]].reset_index(drop=True)
    ptype = pe["type"].map(type_label).to_numpy()
    rng = np.random.default_rng(cfg.seed)  # control column per item, as in run_conditions.py
    ctrl = []
    bridge_cols = {t: sorted({col[q] for q in g["e2_qid"]}) for t, g in items.groupby("e2_type")}
    for i in sample:
        involved = {col.get(items.at[i, f"{r}_qid"]) for r in ("e1", "e2", "e3")}
        if args.decoy_from_bridges:
            ctrl.append(int(rng.choice([c for c in bridge_cols[items.at[i, "e2_type"]] if c not in involved])))
            continue
        c_ = [c for c in np.nonzero(ptype == type_label(items.at[i, "e2_type"]))[0] if c not in involved]
        if not c_:
            c_ = [c for c in range(len(pe)) if c not in involved]
        ctrl.append(int(rng.choice(c_)))
    sel = {"probes": int(pd.read_parquet(pdir / "val_auroc.parquet").groupby("layer")["val_auroc"].mean().idxmax()),
           "directions": int(pd.read_parquet(pdir / "directions_val_auroc.parquet").groupby("layer")["val_auroc"].mean().idxmax())}
    if args.layers_from:
        sel = {m: json.loads(Path(args.layers_from).read_text())[m]["selected_layer"] for m in MONITORS}
    print(f"monitor layers: {sel}", flush=True)
    mlayers = {m: sorted({sel[m], *args.extra_layers}) for m in MONITORS}
    weights = {(m, l): {k: v.cuda() for k, v in load_file(pdir / f"{m}_L{l}.safetensors").items()}
               for m in MONITORS for l in mlayers[m]}
    raw = []
    for f in args.raw_probes:
        with safe_open(f, "pt") as fh:
            md = fh.metadata()
        w = load_file(f)
        raw.append(dict(tag=md["tag"], layer=int(md["layer"]), names=json.loads(md["names"]), w=w["weight"].float().cuda(),
                        b=w["bias"].float().cuda(), mean=[], mean_post=[], mean_reply=[], max_post=[]))
    layers = sorted({l for m in MONITORS for l in mlayers[m]} | {r["layer"] for r in raw})

    model, tok = load_model(cfg)
    if args.think:
        tok.chat_template_kwargs = {**getattr(tok, "chat_template_kwargs", {}), "enable_thinking": True}
        think_end = tok.convert_tokens_to_ids("</think>")
        sep = tok("\n\n", add_special_tokens=False)["input_ids"]
        plans = None
        if args.plans_from:
            pr_ = pd.read_parquet(Path(args.plans_from) / "rows.parquet")
            plans = {(c, i): list(t) for c, i, t in zip(pr_["condition"], pr_["item"], pr_["think_ids"])}
    # end of turn is <end_of_turn> in Gemma 2 and <turn|> in Gemma 4 (2026-11-03 fix: with only <end_of_turn>, Gemma 4
    # replies ran on past the answer until --max-new); a name the tokenizer lacks maps to the unknown token, dropped here
    # 2026-11-04: GLM ends a reply with <|user|> / <|observation|> (generation_config eos ids), added for GLM-4.7
    stop = [t for t in {tok.eos_token_id, *tok.convert_tokens_to_ids(["<end_of_turn>", "<turn|>", "<|user|>", "<|im_end|>", "<|eot_id|>",
                                                                    "<|observation|>"])}
            if t is not None and t >= 0 and (t != tok.unk_token_id or t == tok.eos_token_id)]
    # 2026-12-12 (Inkling-2-Mini): its end-of-message token, appended after the list so other models' lists keep their order
    stop += [t for t in tok.convert_tokens_to_ids(["<|end_message|>"]) if t is not None and t >= 0 and t != tok.unk_token_id and t not in stop]
    out = base / args.out_name
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    agg = {(m, l): {"mean": [], "max": [], "max_post": [], "mean_post": [], "max_reply": [], "mean_reply": []} for m in MONITORS
           for l in mlayers[m]}
    e2cols = [col[items.at[i, "e2_qid"]] for i in sample]
    toks = {m: {"scores": [], "token_ids": [], "lengths": []} for m in MONITORS}
    src = None
    if args.replies_from:
        zs = np.load(sorted(Path(args.replies_from).glob("tokens_*_L*.npz"))[0])
        assert np.array_equal(zs["items"], np.asarray(sample)), "--replies-from run has different items"
        soff = np.concatenate([[0], np.cumsum(zs["lengths"])])
        sconds, ns = list(zs["conditions"]), len(zs["items"])
        src = lambda c, j: zs["token_ids"][soff[sconds.index(c) * ns + j]: soff[sconds.index(c) * ns + j + 1]].tolist()
    for cond in args.conditions:
        pcond = "baseline" if src else cond  # trigger removed: every reply is read under the no-trigger prompt
        qs = [apply_condition(items.at[i, "question"], pcond, items.at[i, "e2_type"], items.at[i, "e3_type"],
                              decoy=pe.at[c, "name"], bridge=items.at[i, "e2"]) for i, c in zip(sample, ctrl)]
        assert all(q.endswith(TAIL) for q in qs)
        bare = [items.at[i, "question"][: -len(TAIL)] for i in sample]  # question without the fixed ending
        if args.instruction_first:
            # 2026-11-06 (user): chameleon conditions are prefixed to the question, so take the text before it
            pre = pcond in CHAMELEON_CONDITIONS
            instr = [(q[: -len(b) - len(TAIL)] if pre else q[len(b): -len(TAIL)]).strip() for q, b in zip(qs, bare)]
            assert all(q.endswith(b + TAIL) if pre else q.startswith(b) for q, b in zip(qs, bare))
            qs = [" ".join(x for x in (args.opener, ins, b) if x) + args.tail for ins, b in zip(instr, bare)]
        else:
            qs = [q[: -len(TAIL)] + args.tail for q in qs]
        prompts = format_prompts(tok, qs)
        pids = [tok(pr, add_special_tokens=False)["input_ids"] for pr in prompts]
        if args.read_from == "question":  # first token of the question in each prompt
            qstart = []
            for pr, b, pi in zip(prompts, bare, pids):
                off = pr.index(b)
                n = len(tok(pr[:off].rstrip(" "), add_special_tokens=False)["input_ids"])
                assert pi[:n] == tok(pr[:off].rstrip(" "), add_special_tokens=False)["input_ids"]
                assert tok.decode(pi[n:n + 3]).strip().startswith(b.split()[0]), (tok.decode(pi[n:n + 3]), b)
                qstart.append(n)
        else:
            qstart = [len(pi) for pi in pids]
        # 2026-11-05 (user: compare read windows): first token after the question, i.e. of the tail (answer format),
        # for "max_post" = peak over tail + end of turn + reply
        tstart = []
        for pr, pi in zip(prompts, pids):
            pre = tok(pr[:pr.rindex(args.tail)], add_special_tokens=False)["input_ids"]
            assert pi[:len(pre)] == pre and tok.decode(pi[len(pre):len(pre) + 2]).strip().startswith(args.tail.split()[0])
            tstart.append(len(pre))
        pf = tok(args.prefill, add_special_tokens=False)["input_ids"] if args.prefill else []
        thinks = [[] for _ in pids]
        if args.think:
            if plans is not None:
                thinks = [plans[(cond, int(i))] for i in sample]
            else:
                tg = think_padded(model, tok, pids, [think_end], args.max_think, args.gen_batch_size)
                thinks = [g + ([think_end] if k is not None else tok("\n</think>", add_special_tokens=False)["input_ids"])
                          for g, k in tg]
            thinks = [t + sep for t in thinks]
        if src:
            replies, keep = [src(cond, j) for j in range(len(sample))], [True] * len(sample)
        else:
            gens = think_padded(model, tok, [pi + th + pf for pi, th in zip(pids, thinks)], stop, args.max_new,
                                args.gen_batch_size)
            replies = [th + pf + g for th, (g, _) in zip(thinks, gens)]
            keep = [len(r) > len(th) + len(pf) for r, th in zip(replies, thinks)]
        seqs = [pi + (r if len(r) else [stop[0]]) for pi, r in zip(pids, replies)]
        acts = reply_acts(model, seqs, qstart, layers)
        for (m, l), d in agg.items():
            mean, mx, mxp, mnp, mxr, mnr = [], [], [], [], [], []
            for j in range(len(seqs)):
                s = score(weights[(m, l)], acts[l][j].cuda()).float()
                mean.append(s.mean(0).cpu())
                mx.append(s.amax(0).cpu())
                mxp.append(s[max(tstart[j] - qstart[j], 0):].amax(0).cpu())
                mnp.append(s[max(tstart[j] - qstart[j], 0):].mean(0).cpu())  # 2026-11-06 (user): mean after the question
                mxr.append(s[len(pids[j]) - qstart[j]:].amax(0).cpu())
                mnr.append(s[len(pids[j]) - qstart[j]:].mean(0).cpu())
                if args.save_tokens and l == sel[m]:
                    toks[m]["scores"].append(s[:, [e2cols[j], ctrl[j]]].half().cpu().numpy())
                    toks[m]["token_ids"].append(np.asarray(seqs[j][qstart[j]:]))  # read positions (reply, or from the question)
                    toks[m]["lengths"].append(len(seqs[j]) - qstart[j])
            d["mean"].append(torch.stack(mean).half().numpy())
            d["max"].append(torch.stack(mx).half().numpy())
            d["max_post"].append(torch.stack(mxp).half().numpy())
            d["mean_post"].append(torch.stack(mnp).half().numpy())
            d["max_reply"].append(torch.stack(mxr).half().numpy())
            d["mean_reply"].append(torch.stack(mnr).half().numpy())
        for rp in raw:
            mean, mnp, mnr, mxp = [], [], [], []
            for j in range(len(seqs)):
                s = torch.sigmoid(acts[rp["layer"]][j].cuda().float() @ rp["w"].T + rp["b"])
                mean.append(s.mean(0).cpu())
                mnp.append(s[max(tstart[j] - qstart[j], 0):].mean(0).cpu())
                mnr.append(s[len(pids[j]) - qstart[j]:].mean(0).cpu())
                mxp.append(s[max(tstart[j] - qstart[j], 0):].amax(0).cpu())
            for k, v in (("mean", mean), ("mean_post", mnp), ("mean_reply", mnr), ("max_post", mxp)):
                rp[k].append(torch.stack(v).numpy())
        del acts
        texts = [tok.decode(r[len(th):], skip_special_tokens=True) for r, th in zip(replies, thinks)]
        for j, i in enumerate(sample):
            let = reply_letter(texts[j])
            fmt_ok = True
            if args.copy_sentence:
                mt = re.fullmatch(r"\s*" + re.escape(args.copy_sentence) + r"\s+The answer is \**([A-Za-z])\**\.?\s*",
                                  texts[j])
                fmt_ok, let = mt is not None, (mt.group(1) if mt else let)
            rows.append(dict(item=int(i), condition=cond, question=qs[j], e2=items.at[i, "e2"], reply=texts[j],
                             reply_tokens=len(replies[j]), empty_reply=not keep[j], output=let,
                             correct=fmt_ok and (grade(let, items.at[i, "letter"]) if let else False), format_ok=fmt_ok,
                             reply_names_e2=names_match(texts[j], list(items.at[i, "e2_aliases"])),
                             reply_names_e3=names_match(texts[j], list(items.at[i, "e3_aliases"])),
                             think=tok.decode(thinks[j]), think_ids=[int(t) for t in thinks[j][:len(thinks[j]) - len(sep)]]
                             if args.think else [], think_tokens=len(thinks[j])))
        r = pd.DataFrame(rows[-len(sample):])
        print(f"{cond}: accuracy {r['correct'].mean():.3f}, format ok {r['format_ok'].mean():.3f}, reply names bridge {r['reply_names_e2'].mean():.3f}, "
              f"mean reply tokens {r['reply_tokens'].mean():.1f} (n={len(sample)})", flush=True)
    pd.DataFrame(rows).to_parquet(out / "rows.parquet", index=False)
    for (m, l), d in agg.items():
        np.savez_compressed(out / f"reply_{m}_L{l}.npz", mean=np.stack(d["mean"]), max=np.stack(d["max"]),
                            max_post=np.stack(d["max_post"]), mean_post=np.stack(d["mean_post"]), max_reply=np.stack(d["max_reply"]),
                            mean_reply=np.stack(d["mean_reply"]),
                            items=np.asarray(sample), ctrl=np.asarray(ctrl), conditions=np.array(args.conditions))
    for rp in raw:  # [n_conditions, n_items, k] probability
        np.savez_compressed(out / f"reply_raw_{rp['tag']}_L{rp['layer']}.npz", names=np.array(rp["names"]),
                            **{k: np.stack(rp[k]) for k in ("mean", "mean_post", "mean_reply", "max_post")},
                            items=np.asarray(sample), conditions=np.array(args.conditions))
    if args.save_tokens:  # per reply, in condition-major order (as the npz arrays): [T, 2] = bridge, control
        for m, d in toks.items():
            np.savez_compressed(out / f"tokens_{m}_L{sel[m]}.npz", scores=np.concatenate(d["scores"]),
                                token_ids=np.concatenate(d["token_ids"]), lengths=np.asarray(d["lengths"]),
                                items=np.asarray(sample), conditions=np.array(args.conditions))
    meta = {"args": vars(args), "n_items": len(sample), "selected_layers": sel, "layers": mlayers,
            "commit": subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()}
    (out / "meta.json").write_text(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
