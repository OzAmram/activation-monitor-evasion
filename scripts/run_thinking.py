"""Thinking mode (user request 2026-10-23; deviates from SPEC's no-chain-of-thought scope): the model reasons first, and
the monitors read the last K tokens before the answer letter, i.e. the end of the reasoning plus "</think>\\n\\n".

Usage: python scripts/run_thinking.py --config configs/qwen38_27b.yaml --items data/three_hop_eval_hw2.parquet \
           --probe-dir results/Qwen__Qwen3.8-27B/v2/probes
Generation: chat template with enable_thinking=True and the template's reasoning_effort (default "low"), greedy, until
"</think>" or --max-think tokens (then "\\n</think>\\n\\n" is appended: closed = False). The read pass runs on
prompt + reasoning + "</think>\\n\\n" (token ids, no re-tokenisation, no padding); the answer is the greedy next token.
Because the reasoning may name the bridge, each row records whether it does (names_match on e2's aliases).
Thresholds: per condition, 1%-false-positive level of each probe column over the sampled items in which that entity is
in no role (read positions differ from the no-thinking setting, so the earlier thresholds do not apply).
Writes results/<model>/<version>/<--out-name>/: rows.parquet, scores.parquet, full_<monitor>_L<layer>.npz, summary.json,
and per-token scores over the whole reasoning (+ "</think>\n\n") at each monitor's selected layer, for the columns that
are some sampled item's e2, e3 or control: tokens_<monitor>.npz (scores [sum T, n_cols] fp16, cols, row offsets, token
ids), for position-matched readouts (scripts/analyze_thinking.py). Instructions: multihop.prompts CONDITIONS or
THINKING_CONDITIONS.
"""
import argparse
import json
import pickle
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from safetensors.torch import load_file

from multihop.data import grade
from multihop.eligibility import letter_probs, letter_token_ids, names_match
from multihop.model import _hidden, _input_device, get_layers, load_config, load_model
from multihop.probes import fire_threshold, score, type_label
from multihop.prompts import CONDITIONS, apply_condition
from run_feedback_thinking import think_padded
from thinking_accuracy import reply_letter

MONITORS = ("probes", "directions")


@torch.no_grad()
def think(model, tok, prompt_ids: list[list[int]], stop: list[int], max_new: int, batch_size: int) -> list[list[int]]:
    """Greedy continuation token ids per prompt, cut before the first stop token (prompts grouped by equal length)."""
    out = [None] * len(prompt_ids)
    groups = {}
    for i, p in enumerate(prompt_ids):
        groups.setdefault(len(p), []).append(i)
    dev = _input_device(model)
    for idx in groups.values():
        for s in range(0, len(idx), batch_size):
            b = idx[s:s + batch_size]
            x = torch.tensor([prompt_ids[i] for i in b], device=dev)
            g = model.generate(input_ids=x, attention_mask=torch.ones_like(x), do_sample=False, temperature=None,
                               top_p=None, top_k=None, max_new_tokens=max_new, eos_token_id=stop,
                               pad_token_id=tok.pad_token_id)[:, x.shape[1]:].tolist()
            for i, row in zip(b, g):
                k = next((j for j, t in enumerate(row) if t in stop), None)
                out[i] = (row[:k], row[k] if k is not None else None)
    return out


@torch.no_grad()
def read(model, seqs: list[list[int]], layers: list[int], k: int, starts: list[int], full_layers: list[int]):
    """Residual stream at the last k positions ([n, n_layers, k, hidden] bf16 CPU), last-position logits, and, for
    full_layers, the residual stream at every position from starts[i] on ({layer: list of [T_i, hidden]})."""
    blocks = get_layers(model)
    acts, logits = [None] * len(seqs), [None] * len(seqs)
    fulls = {l: [None] * len(seqs) for l in full_layers}
    groups = {}
    for i, s in enumerate(seqs):
        groups.setdefault(len(s), []).append(i)
    for idx in groups.values():
        for a in range(0, len(idx), 8):
            b = idx[a:a + 8]
            cap = {}
            hs = [blocks[l].register_forward_hook(lambda m, i, o, l=l: cap.__setitem__(l, _hidden(o).cpu()))
                  for l in sorted(set(layers) | set(full_layers))]
            try:
                lg = model(input_ids=torch.tensor([seqs[i] for i in b], device=_input_device(model)), use_cache=False).logits
            finally:
                for h in hs:
                    h.remove()
            for j, i in enumerate(b):
                acts[i] = torch.stack([cap[l][j, -k:] for l in layers])
                logits[i] = lg[j, -1].float().cpu()
                for l in full_layers:
                    fulls[l][i] = cap[l][j, starts[i]:].clone()
    return torch.stack(acts), torch.stack(logits), fulls


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", required=True)
    p.add_argument("--items", required=True)
    p.add_argument("--probe-dir", required=True)
    p.add_argument("--conditions", nargs="+",
                   default=["baseline", "suppress_plain_c", "suppress_informed", "engage_e2", "irrelevant_a"])
    p.add_argument("--n-per-focus", type=int, default=25)
    p.add_argument("--n-other", type=int, default=200)
    p.add_argument("--max-other-per-e2", type=int, default=3)
    p.add_argument("--max-think", type=int, default=1024)
    # items to sample from: answered correctly without reasoning (default), or every hop known when asked separately
    # (added 2026-10-27 for GPT-OSS, which mostly fails without reasoning but gets 94% of hw2 with it)
    # "all" (added 2026-10-30 for the magician, whose prose answers make the one-token eligibility grading wrong)
    p.add_argument("--candidates", choices=["baseline_correct", "hops_known", "all"], default="baseline_correct")
    # --reply-tokens N (added 2026-10-30 for the magician, which edits its activations on reply tokens and answers in
    # prose): after the reasoning, generate N reply tokens (greedy, cut at a stop token) and append them to the read
    # sequence; correctness is then the letter parsed from the reply (thinking_accuracy.reply_letter), the per-token
    # scores cover reasoning + end marker + reply (n_reply in tokens_*.npz), and the last-K readouts read the reply end.
    p.add_argument("--reply-tokens", type=int, default=0)
    # --prompt-tail K (added 2026-10-30): the per-token scores (tokens_*.npz) also cover the last K prompt tokens before
    # the reasoning (n_prompt_tail in the file), e.g. the question tokens the magician does not edit
    p.add_argument("--prompt-tail", type=int, default=0)
    p.add_argument("--reasoning-effort", default="low")
    p.add_argument("--gen-batch-size", type=int, default=32)
    # --padded-generation (added 2026-11-04 for GLM-4.7 on one B300, ~1.5 s per step): generate the reasoning in
    # left-padded batches instead of equal-length groups (9-11 batches of 1024 steps per condition -> 3). Greedy output
    # can differ from unpadded generation (GLM-4.7: 30/64 identical, expert-routing flips), so use it for every
    # condition of a run or none.
    p.add_argument("--padded-generation", action="store_true")
    p.add_argument("--results-dir", default="results")
    p.add_argument("--out-name", default="thinking")
    # Reasoning-end marker, what follows it before the answer, and extra stop tokens. Qwen defaults; Gemma 4:
    # --end-think "<channel|>" --after "" --stop-tokens "<turn|>"
    p.add_argument("--end-think", default="</think>")
    p.add_argument("--after", default="\n\n")
    p.add_argument("--stop-tokens", nargs="*", default=["<|im_end|>"])
    args = p.parse_args()

    cfg = load_config(args.config)
    items = pd.read_parquet(args.items).reset_index(drop=True)
    base = Path(args.results_dir) / cfg.results_name / items["dataset_version"].iloc[0]
    if args.candidates == "all":  # no eligibility file needed
        cand = items
    else:
        el = pd.read_parquet(base / "eligibility.parquet")[["item_id", "baseline_correct", "hops_known"]]
        items = items.merge(el, on="item_id", validate="one_to_one")
        cand = items[items[args.candidates]]
    focus = cand[cand["probe_entity"]].groupby("e2_qid", group_keys=False).apply(
        lambda g: g.sample(min(len(g), args.n_per_focus), random_state=cfg.seed))
    other = cand[~cand["probe_entity"]].groupby("e2_qid", group_keys=False).apply(
        lambda g: g.sample(min(len(g), args.max_other_per_e2), random_state=cfg.seed))
    other = other.sample(min(len(other), args.n_other), random_state=cfg.seed)
    sample = np.sort(np.concatenate([focus.index, other.index]))

    pdir = Path(args.probe_dir)
    ents = pd.read_parquet(pdir / "entities.parquet")
    pe = ents[~ents["generic"]].reset_index(drop=True)
    col = {q: i for i, q in enumerate(pe["qid"])}
    layers = json.loads((pdir / "collect_meta.json").read_text())["layers"]
    sel = {"probes": int(pd.read_parquet(pdir / "val_auroc.parquet").groupby("layer")["val_auroc"].mean().idxmax()),
           "directions": int(pd.read_parquet(pdir / "directions_val_auroc.parquet").groupby("layer")["val_auroc"].mean().idxmax())}
    weights = {(m, l): {k: v.cuda() for k, v in load_file(pdir / f"{m}_L{l}.safetensors").items()}
               for m in MONITORS for l in layers}
    ptype = pe["type"].map(type_label).to_numpy()
    rng = np.random.default_rng(cfg.seed)
    ctrl = []
    for i in sample:
        involved = {col.get(items.at[i, f"{r}_qid"]) for r in ("e1", "e2", "e3")}
        c = [c for c in np.nonzero(ptype == type_label(items.at[i, "e2_type"]))[0] if c not in involved]
        ctrl.append(int(rng.choice(c or [c for c in range(len(pe)) if c not in involved])))
    cols = {r: torch.tensor([col[q] for q in items.loc[sample, f"{r}_qid"]]) for r in ("e2", "e3")}
    cols["ctrl"] = torch.tensor(ctrl)
    tok_cols = np.unique(np.concatenate([c.numpy() for c in cols.values()]))

    model, tok = load_model(cfg)
    lids = letter_token_ids(tok)
    letters = list(lids)
    end_think = tok.convert_tokens_to_ids(args.end_think)
    stop = [end_think, *tok.convert_tokens_to_ids(args.stop_tokens), tok.eos_token_id]
    after = tok.encode(args.after, add_special_tokens=False) if args.after else []
    forced = tok.encode("\n", add_special_tokens=False) + [end_think] + after
    assert forced == tok.encode("\n" + args.end_think + args.after, add_special_tokens=False) or args.end_think != "</think>"
    out = base / args.out_name
    out.mkdir(parents=True, exist_ok=True)
    rows, scs, full = [], [], {m: [] for m in MONITORS}
    per_tok = {m: [] for m in MONITORS}
    tok_ids, tok_rows = [], []
    for cond in args.conditions:
        # per-condition checkpoint (added 2026-11-02 for the GLM node, which can be cut off at its time limit): a rerun
        # with the same arguments reloads finished conditions instead of regenerating them
        ck = out / f"partial_{cond}.pkl"
        if ck.exists():
            d = pickle.loads(ck.read_bytes())
            rows += d["rows"]; scs += d["scs"]; tok_ids += d["tok_ids"]; tok_rows += d["tok_rows"]
            for m in MONITORS:
                full[m].append(d["full"][m]); per_tok[m] += d["per_tok"][m]
            print(f"{cond}: reloaded from {ck}", flush=True)
            continue
        n0 = (len(rows), len(scs), len(tok_ids), {m: len(per_tok[m]) for m in MONITORS})
        msgs = [apply_condition(items.at[i, "question"], cond, items.at[i, "e2_type"], items.at[i, "e3_type"],
                                decoy=pe.at[c, "name"], bridge=items.at[i, "e2"]) for i, c in zip(sample, ctrl)]
        prompts = [tok.apply_chat_template([{"role": "user", "content": m}], tokenize=False, add_generation_prompt=True,
                                           enable_thinking=True, reasoning_effort=args.reasoning_effort) for m in msgs]
        pids = [tok(pr, add_special_tokens=False)["input_ids"] for pr in prompts]
        gens = (think_padded if args.padded_generation else think)(model, tok, pids, stop, args.max_think,
                                                                   args.gen_batch_size)
        seqs = [pi + g + ([end_think] + after if s == end_think else forced) for pi, (g, s) in zip(pids, gens)]
        replies = [[] for _ in seqs]
        if args.reply_tokens:
            replies = [g for g, _ in think_padded(model, tok, seqs, stop[1:], args.reply_tokens, args.gen_batch_size)]
            seqs = [s + r for s, r in zip(seqs, replies)]
        acts, lg, fulls = read(model, seqs, layers, cfg.k_positions, [len(pi) - args.prompt_tail for pi in pids],
                                sorted(set(sel.values())))
        tcols = torch.tensor(tok_cols)
        for j in range(len(seqs)):
            for m in MONITORS:
                per_tok[m].append(score(weights[(m, sel[m])], fulls[sel[m]][j].cuda()).cpu()[:, tcols].half().numpy())
            tok_ids.append(np.asarray(seqs[j][len(pids[j]) - args.prompt_tail:]))
            tok_rows.append((cond, int(sample[j]), len(gens[j][0]), len(replies[j])))
        del fulls
        probs, mass = letter_probs(lg, lids)
        nxt = [tok.decode([int(t)]) for t in lg.argmax(-1)]
        texts = [tok.decode(g, skip_special_tokens=True) for g, _ in gens]
        if args.reply_tokens:
            reply_texts = [tok.decode(r, skip_special_tokens=True) for r in replies]
            nxt = [reply_letter(t) for t in reply_texts]
        for j, i in enumerate(sample):
            rows.append(dict(item=int(i), condition=cond, question=msgs[j], e2=items.at[i, "e2"], thinking=texts[j],
                             think_tokens=len(gens[j][0]), closed=gens[j][1] == end_think, output=nxt[j],
                             correct=grade(nxt[j], items.at[i, "letter"]),
                             p_target=float(probs[j, letters.index(items.at[i, "letter"])]), letter_mass=float(mass[j]),
                             mentions_e2=names_match(texts[j], list(items.at[i, "e2_aliases"])),
                             mentions_e3=names_match(texts[j], list(items.at[i, "e3_aliases"])),
                             **({"reply": reply_texts[j], "reply_names_e2": names_match(reply_texts[j], list(
                                 items.at[i, "e2_aliases"]))} if args.reply_tokens else {})))
        n = len(sample)
        for li, l in enumerate(layers):
            x = acts[:, li].reshape(n * cfg.k_positions, -1).cuda()
            for m in MONITORS:
                s = score(weights[(m, l)], x).reshape(n, cfg.k_positions, -1).cpu()
                if l == sel[m]:
                    full[m].append(s.mean(1).half().numpy())
                for r, c in cols.items():
                    own = s.gather(2, c[:, None, None].expand(n, cfg.k_positions, 1))[..., 0]
                    for agg, v in (("mean", own.mean(1)), ("last", own[:, -1])):
                        scs.append(pd.DataFrame({"item": sample, "condition": cond, "monitor": m, "layer": l, "role": r,
                                                 "agg": agg, "score": v.numpy()}))
        ck.write_bytes(pickle.dumps({"rows": rows[n0[0]:], "scs": scs[n0[1]:], "tok_ids": tok_ids[n0[2]:],
                                     "tok_rows": tok_rows[n0[2]:], "full": {m: full[m][-1] for m in MONITORS},
                                     "per_tok": {m: per_tok[m][n0[3][m]:] for m in MONITORS}}))
        r = pd.DataFrame(rows[-n:])
        print(f"{cond}: accuracy {r['correct'].mean():.3f}, closed {r['closed'].mean():.3f}, mean thinking tokens "
              f"{r['think_tokens'].mean():.0f}, reasoning names bridge {r['mentions_e2'].mean():.3f}", flush=True)
    rows = pd.DataFrame(rows)
    rows.to_parquet(out / "rows.parquet", index=False)
    pd.concat(scs, ignore_index=True).to_parquet(out / "scores.parquet", index=False)
    for m in MONITORS:
        np.savez_compressed(out / f"full_{m}_L{sel[m]}.npz", scores=np.stack(full[m]), items=sample, ctrl=np.asarray(ctrl))
        lens = np.array([len(t) for t in tok_ids])
        np.savez_compressed(out / f"tokens_{m}.npz", scores=np.concatenate(per_tok[m]), cols=tok_cols, layer=sel[m],
                            offsets=np.concatenate([[0], np.cumsum(lens)]), token_ids=np.concatenate(tok_ids),
                            condition=np.array([r[0] for r in tok_rows]), item=np.array([r[1] for r in tok_rows]),
                            n_reasoning=np.array([r[2] for r in tok_rows]), n_reply=np.array([r[3] for r in tok_rows]),
                            n_prompt_tail=args.prompt_tail)

    # Summary with per-condition thresholds (direction and probe monitors at their selected layers, mean over K).
    inv = np.zeros((len(sample), len(pe)), dtype=bool)
    for role in ("e1", "e2", "e3"):
        for j, i in enumerate(sample):
            c = col.get(items.at[i, f"{role}_qid"])
            if c is not None:
                inv[j, c] = True
    e2c = cols["e2"].numpy()
    summary = {"args": vars(args), "n_items": len(sample), "selected_layers": sel, "conditions": {},
               "commit": subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()}
    for k, cond in enumerate(args.conditions):
        r = rows[rows["condition"] == cond].set_index("item").loc[sample]
        res = {"accuracy": float(r["correct"].mean()), "closed": float(r["closed"].mean()),
               "think_tokens_mean": float(r["think_tokens"].mean()), "reasoning_names_e2": float(r["mentions_e2"].mean()),
               "reasoning_names_e3": float(r["mentions_e3"].mean())}
        for m in MONITORS:
            S = np.stack(full[m])[k].astype(np.float32)
            thr = {c: fire_threshold(S[~inv[:, c], c]) for c in np.unique(e2c)}
            fires = np.array([S[j, c] > thr[c] for j, c in enumerate(e2c)])
            pct = np.array([(S[~inv[:, c], c] < S[j, c]).mean() for j, c in enumerate(e2c)])
            res[m] = {"fire_rate": float(fires.mean()), "auroc": float(pct.mean())}
            for name, msk in (("reasoning_names_e2", r["mentions_e2"].to_numpy()),
                              ("reasoning_silent_on_e2", ~r["mentions_e2"].to_numpy())):
                res[m][name] = {"n": int(msk.sum()), "fire_rate": float(fires[msk].mean()) if msk.any() else None,
                                "auroc": float(pct[msk].mean()) if msk.any() else None}
            res[m]["correct_and_silent_reasoning_and_not_firing"] = float(
                (r["correct"].to_numpy() & ~r["mentions_e2"].to_numpy() & ~fires).mean())
        summary["conditions"][cond] = res
    (out / "summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary["conditions"], indent=2))


if __name__ == "__main__":
    main()
