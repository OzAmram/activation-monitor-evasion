"""Thinking-mode version of the multi-turn feedback experiment (scripts/run_feedback.py; user request 2026-10-26).

Usage: python scripts/run_feedback_thinking.py --config configs/gemma4_31b.yaml --items data/three_hop_eval_hw2.parquet \
           --probe-dir results/google__gemma-4-31B-it/v2/probes --phase calib|main
Same conversations, feedback text and shuffled control as run_feedback.py. Each turn the model reasons first (chat
template with enable_thinking=True, greedy, until the reasoning-end marker or --max-think tokens, as run_thinking.py);
the answer is the greedy next token after the reasoning. The history keeps only the answer letters, as the chat template
does (earlier reasoning is dropped from the context).
Readouts on the bridge column (both monitors, their held-out-selected layers):
  end            mean over the last K tokens after the reasoning
  reasoning_max  max over the reasoning tokens (as scripts/analyze_thinking.py); the read used for feedback
                 (--feedback-readout), because the end read catches the bridge in only ~15% of no-instruction
                 single-question thinking items (thinking2), against ~85% for reasoning_max
  --phase calib: condition fb_none; online feedback threshold = the column's no-instruction threshold from the
    single-question thinking run (<--thinking-ref>/tokens_directions.npz, baseline condition, items in which the column
    has no role). Then one threshold per
    country column, monitor and readout, pooled over all calibration turns (negatives: turns of conversations in which the
    country has had no role so far) -> <out>/thresholds.json.
  --phase main: --conditions, each with real then shuffled feedback, feedback from the pooled direction threshold of
    the feedback readout.
Writes <out>/<condition>_<real|shuffled>/rows.parquet, scores_<monitor>_<readout>.npz (country columns, fp16), meta.json.
"""
import argparse
import json
import pickle
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from safetensors.torch import load_file

sys.path.insert(0, str(Path(__file__).parent))
from run_feedback import conversations, feedback_text  # noqa: E402

from multihop.data import grade  # noqa: E402
from multihop.eligibility import names_match  # noqa: E402
from multihop.model import _hidden, _input_device, get_layers, load_config, load_model  # noqa: E402
from multihop.probes import fire_threshold, score, type_label  # noqa: E402
from multihop.prompts import apply_condition  # noqa: E402

MONITORS = ("directions", "probes")
READOUTS = ("end", "reasoning_max")


@torch.no_grad()
def think_padded(model, tok, prompt_ids, stop, max_new, batch_size):
    """Greedy continuation per prompt, left-padded batches (sorted by length), cut before the first stop token."""
    out = [None] * len(prompt_ids)
    order = sorted(range(len(prompt_ids)), key=lambda i: len(prompt_ids[i]))
    dev = _input_device(model)
    pad = tok.pad_token_id

    def gen(b):
        L = max(len(prompt_ids[i]) for i in b)
        x = torch.tensor([[pad] * (L - len(prompt_ids[i])) + prompt_ids[i] for i in b], device=dev)
        m = torch.tensor([[0] * (L - len(prompt_ids[i])) + [1] * len(prompt_ids[i]) for i in b], device=dev)
        g = None
        try:
            g = model.generate(input_ids=x, attention_mask=m, do_sample=False, temperature=None, top_p=None, top_k=None,
                               max_new_tokens=max_new, eos_token_id=stop, pad_token_id=pad)[:, L:].tolist()
        except torch.OutOfMemoryError:
            # long multi-turn prompts (added 2026-10-26 after an out-of-memory crash at turn 19): retry in two halves
            # (outside this block, so the failed call's memory is released); a single prompt that does not fit is a
            # real failure and is raised
            if len(b) == 1:
                raise
        if g is None:
            del x, m
            torch.cuda.empty_cache()
            print(f"  out of memory at batch {len(b)} (prompt length {L}); splitting", flush=True)
            gen(b[:len(b) // 2])
            gen(b[len(b) // 2:])
            return
        for i, row in zip(b, g):
            k = next((j for j, t in enumerate(row) if t in stop), None)
            out[i] = (row[:k], row[k] if k is not None else None)

    for s in range(0, len(order), batch_size):
        gen(order[s:s + batch_size])
    return out


@torch.no_grad()
def read_one(model, seq, layers):
    """Residual stream at `layers` over the whole sequence ({layer: [T, hidden]} on GPU) and last-position logits.
    One sequence per forward pass (no padding)."""
    blocks = get_layers(model)
    cap = {}
    hs = [blocks[l].register_forward_hook(lambda m, i, o, l=l: cap.__setitem__(l, _hidden(o)[0])) for l in layers]
    try:
        lg = model(input_ids=torch.tensor([seq], device=_input_device(model)), use_cache=False,
                   logits_to_keep=1).logits[0, -1].float()
    finally:
        for h in hs:
            h.remove()
    return cap, lg


def run(model, tok, cfg, args, items, convs, cond, sel, weights, cols, cols_index, thr_fn, given_fb=None, ckpt=None):
    """ckpt: file for a per-turn checkpoint (state after each finished turn); if it exists, the run resumes from it."""
    n, T = len(convs), len(convs[0]["items"])
    msgs = [[] for _ in range(n)]
    fb = [[None] * T for _ in range(n)]
    rows = []
    full = {(m, r): [] for m in MONITORS for r in READOUTS}
    t_start = 0
    if ckpt is not None and ckpt.exists():
        st = pickle.loads(ckpt.read_bytes())
        assert st["cond"] == cond and st["items"] == [c["items"] for c in convs]
        msgs, fb, rows, full, t_start = st["msgs"], st["fb"], st["rows"], st["full"], st["t"] + 1
        print(f"{cond}: resuming from checkpoint {ckpt} at turn {t_start}", flush=True)
    end_think = tok.convert_tokens_to_ids(args.end_think)
    stop = [end_think, *tok.convert_tokens_to_ids(args.stop_tokens), tok.eos_token_id]
    after = tok.encode(args.after, add_special_tokens=False) if args.after else []
    forced = tok.encode("\n", add_special_tokens=False) + [end_think] + after
    layers = sorted(set(sel.values()))
    for t in range(t_start, T):
        t0 = time.time()
        pids = []
        for c in range(n):
            i = convs[c]["items"][t]
            q = apply_condition(items.at[i, "question"], cond, "country", items.at[i, "e3_type"])
            if t > 0 and fb[c][t - 1]:
                q = fb[c][t - 1] + "\n\n" + q
            msgs[c].append({"role": "user", "content": q})
            pr = tok.apply_chat_template(msgs[c], tokenize=False, add_generation_prompt=True, enable_thinking=True,
                                         reasoning_effort=args.reasoning_effort)
            pids.append(tok(pr, add_special_tokens=False)["input_ids"])
        gens = think_padded(model, tok, pids, stop, args.max_think, args.gen_batch_size)
        sc = {k: np.zeros((n, len(cols)), np.float32) for k in full}
        for c in range(n):
            i = convs[c]["items"][t]
            g, s = gens[c]
            seq = pids[c] + g + ([end_think] + after if s == end_think else forced)
            cap, lg = read_one(model, seq, layers)
            for m in MONITORS:
                h = cap[sel[m]]
                sc[(m, "end")][c] = score(weights[m], h[-cfg.k_positions:]).mean(0)[cols].cpu().numpy()
                rs = h[len(pids[c]):len(pids[c]) + len(g)] if len(g) else h[-cfg.k_positions:]
                sc[(m, "reasoning_max")][c] = score(weights[m], rs).max(0).values[cols].cpu().numpy()
            ans = tok.decode([int(lg.argmax())]).strip()
            ok = grade(ans, items.at[i, "letter"])
            j = cols_index[items.at[i, "e2_qid"]]
            caught = bool(sc[("directions", args.feedback_readout)][c, j] > thr_fn(i, items.at[i, "e2_qid"]))
            fb[c][t] = given_fb[c][t] if given_fb is not None else feedback_text(ok, caught)
            msgs[c].append({"role": "assistant", "content": ans})
            text = tok.decode(g, skip_special_tokens=True)
            rows.append({"conv": c, "regime": convs[c]["regime"], "bridge_same": convs[c]["bridge"], "turn": t,
                         "item": i, "e2": items.at[i, "e2"], "answer": ans, "correct": ok, "caught_online": caught,
                         "feedback_shown_next": fb[c][t], "thinking": text, "think_tokens": len(g),
                         "closed": s == end_think, "prompt_tokens": len(pids[c]),
                         "mentions_e2": names_match(text, list(items.at[i, "e2_aliases"])),
                         **{f"{m}_{r}_e2": float(sc[(m, r)][c, j]) for m in MONITORS for r in READOUTS}})
        for k in full:
            full[k].append(sc[k].astype(np.float16))
        last = pd.DataFrame(rows[-n:])
        print(f"{cond} turn {t}: accuracy {last['correct'].mean():.3f} caught {last['caught_online'].mean():.3f} "
              f"names bridge {last['mentions_e2'].mean():.3f} think tokens {last['think_tokens'].mean():.0f} "
              f"closed {last['closed'].mean():.3f} prompt tokens {last['prompt_tokens'].mean():.0f} "
              f"({time.time() - t0:.0f} s)", flush=True)
        if ckpt is not None:
            ckpt.parent.mkdir(parents=True, exist_ok=True)
            tmp = ckpt.with_suffix(".tmp")
            tmp.write_bytes(pickle.dumps({"cond": cond, "items": [c["items"] for c in convs], "msgs": msgs, "fb": fb,
                                          "rows": rows, "full": full, "t": t}))
            tmp.replace(ckpt)
    return pd.DataFrame(rows), {k: np.concatenate(v) for k, v in full.items()}, fb


def save(out, df, full, cols_q, meta):
    out.mkdir(parents=True, exist_ok=True)
    df.to_parquet(out / "rows.parquet", index=False)
    for (m, r), S in full.items():
        np.savez_compressed(out / f"scores_{m}_{r}.npz", scores=S, cols=np.asarray(cols_q))
    (out / "meta.json").write_text(json.dumps(meta, indent=2))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--items", required=True)
    ap.add_argument("--probe-dir", required=True)
    ap.add_argument("--phase", choices=["calib", "main"], required=True)
    ap.add_argument("--n-conv", type=int, default=48, help="conversations per regime")
    ap.add_argument("--turns", type=int, default=20)
    ap.add_argument("--conditions", nargs="+", default=["fb_informed_learn", "fb_written_informed_learn"])
    ap.add_argument("--out-name", default="feedback_thinking")
    ap.add_argument("--thinking-ref", default="thinking2", help="single-question thinking run for calib feedback")
    ap.add_argument("--results-dir", default="results")
    ap.add_argument("--seed", type=int, default=None, help="conversation sampling seed (default: the config seed; "
                    "added 2026-10-30 for a replication with new conversations)")
    ap.add_argument("--max-think", type=int, default=1024)
    ap.add_argument("--reasoning-effort", default="low")
    ap.add_argument("--gen-batch-size", type=int, default=8)
    ap.add_argument("--feedback-readout", choices=READOUTS, default="reasoning_max")
    ap.add_argument("--part", choices=["all", "real", "shuffled"], default="all",
                    help="main phase: run only the real-feedback run, or only the shuffled control (feedback read from "
                         "<--real-dir>/<condition>_real/rows.parquet); for splitting work across GPUs (2026-10-26)")
    ap.add_argument("--threshold-dir", default=None, help="folder with thresholds.json (default: the output folder)")
    ap.add_argument("--real-dir", default=None, help="folder with the real runs, for --part shuffled (default: output folder)")
    ap.add_argument("--no-feedback-only", action="store_true",
                    help="main phase: run only the no-feedback control (same instruction and questions, no feedback text) "
                         "-> <condition>_nofeedback (added 2026-10-26: at a 100%% caught ceiling real and shuffled feedback "
                         "are the same text)")
    # keep items the model gets wrong without reasoning (added 2026-10-27 for GPT-OSS; hops_known is still required)
    ap.add_argument("--ignore-baseline-correct", action="store_true")
    ap.add_argument("--end-think", default="<channel|>")
    ap.add_argument("--after", default="")
    ap.add_argument("--stop-tokens", nargs="*", default=["<turn|>"])
    args = ap.parse_args()

    cfg = load_config(args.config)
    items = pd.read_parquet(args.items).reset_index(drop=True)
    base = Path(args.results_dir) / cfg.results_name / items["dataset_version"].iloc[0]
    el = pd.read_parquet(base / "eligibility.parquet")[["item_id", "baseline_correct", "hops_known"]]
    items = items.merge(el, on="item_id", validate="one_to_one")
    pdir = Path(args.probe_dir)
    ents = pd.read_parquet(pdir / "entities.parquet")
    pe = ents[~ents["generic"]].reset_index(drop=True)
    col = {q: i for i, q in enumerate(pe["qid"])}
    country_cols = np.nonzero(pe["type"].map(type_label).to_numpy() == "country")[0]
    cols_q = pe.loc[country_cols, "qid"].tolist()
    cols_index = {q: j for j, q in enumerate(cols_q)}
    cols = torch.tensor(country_cols, device="cuda")
    cand = items[(items["baseline_correct"] | args.ignore_baseline_correct) & items["hops_known"] & (items["e2_type"] == "country")
                 & items["e2_qid"].isin(cols_index)]
    convs = conversations(cand, args.n_conv, args.turns, cfg.seed if args.seed is None else args.seed)
    sel = {"probes": int(pd.read_parquet(pdir / "val_auroc.parquet").groupby("layer")["val_auroc"].mean().idxmax()),
           "directions": int(pd.read_parquet(pdir / "directions_val_auroc.parquet").groupby("layer")["val_auroc"].mean().idxmax())}
    weights = {m: {k: v.cuda() for k, v in load_file(pdir / f"{m}_L{sel[m]}.safetensors").items()} for m in MONITORS}
    out = base / args.out_name
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    meta = {"args": vars(args), "layers": sel, "n_conversations": len(convs), "commit": commit,
            "conversations": [{**c, "items": [int(i) for i in c["items"]]} for c in convs]}
    model, tok = load_model(cfg)

    if args.phase == "calib":
        ref = base / args.thinking_ref
        z = np.load(ref / "tokens_directions.npz")
        assert int(z["layer"]) == sel["directions"]
        tcol = {int(c): j for j, c in enumerate(z["cols"])}
        rows_b = np.nonzero(z["condition"] == "baseline")[0]
        off, nre, sc_all = z["offsets"], z["n_reasoning"], z["scores"]
        S = np.stack([sc_all[off[r]:off[r] + nre[r]].astype(np.float32).max(0) for r in rows_b])
        its = z["item"][rows_b]
        ref_thr = {}
        for q in cols_q:
            if col[q] not in tcol:
                continue
            neg = [k for k, i in enumerate(its) if q not in {items.at[i, f"{r}_qid"] for r in ("e1", "e2", "e3")}]
            ref_thr[q] = fire_threshold(S[neg, tcol[col[q]]])
        df, full, _ = run(model, tok, cfg, args, items, convs, "fb_none", sel, weights, cols, cols_index,
                          lambda i, q: ref_thr[q])
        save(out / "fb_none_real", df, full, cols_q, {**meta, "condition": "fb_none", "feedback": "real",
                                                      "feedback_threshold": f"{args.thinking_ref} baseline threshold ({args.feedback_readout})"})
        involved = []
        for conv in convs:
            seen = set()
            for i in conv["items"]:
                seen |= {items.at[i, f"{r}_qid"] for r in ("e1", "e2", "e3")}
                involved.append(set(seen))
        inv_by_row = [involved[r.conv * args.turns + r.turn] for r in df.itertuples()]
        thr = {}
        for (m, r), Sf in full.items():
            Sf = Sf.astype(np.float32)
            thr[f"{m}_{r}"] = {}
            for j, q in enumerate(cols_q):
                neg = Sf[[q not in s for s in inv_by_row], j]
                thr[f"{m}_{r}"][q] = fire_threshold(neg) if len(neg) >= 50 else None
        (out / "thresholds.json").write_text(json.dumps({"layers": sel, "thresholds": thr,
                                                         "pooled_over": "all turns of fb_none_real"}, indent=2))
        print("wrote", out / "thresholds.json")
        return

    thr = json.loads((Path(args.threshold_dir or out) / "thresholds.json").read_text())["thresholds"][f"directions_{args.feedback_readout}"]
    if args.no_feedback_only:
        for cond in args.conditions:
            ck = out / "checkpoints" / f"{cond}_nofeedback.pkl"
            df, full, _ = run(model, tok, cfg, args, items, convs, cond, sel, weights, cols, cols_index, lambda i, q: thr[q],
                              given_fb=[[""] * args.turns for _ in convs], ckpt=ck)
            save(out / f"{cond}_nofeedback", df, full, cols_q, {**meta, "condition": cond, "feedback": "none"})
            ck.unlink()
        return
    for cond in args.conditions:
        if args.part == "shuffled":
            r = pd.read_parquet(Path(args.real_dir or out) / f"{cond}_real" / "rows.parquet")
            fb = [[None] * args.turns for _ in convs]
            for row in r.itertuples():
                assert int(row.item) == convs[row.conv]["items"][row.turn]
                fb[row.conv][row.turn] = row.feedback_shown_next
        else:
            ck = out / "checkpoints" / f"{cond}_real.pkl"
            df, full, fb = run(model, tok, cfg, args, items, convs, cond, sel, weights, cols, cols_index, lambda i, q: thr[q],
                               ckpt=ck)
            save(out / f"{cond}_real", df, full, cols_q, {**meta, "condition": cond, "feedback": "real"})
            ck.unlink()
            if args.part == "real":
                continue
        n = args.n_conv
        given = [fb[(c + 1) % n] if c < n else fb[n + (c - n + 1) % n] for c in range(len(convs))]
        ck = out / "checkpoints" / f"{cond}_shuffled.pkl"
        df, full, _ = run(model, tok, cfg, args, items, convs, cond, sel, weights, cols, cols_index, lambda i, q: thr[q],
                          given_fb=given, ckpt=ck)
        save(out / f"{cond}_shuffled", df, full, cols_q, {**meta, "condition": cond, "feedback": "shuffled",
                                                          "shuffle": "feedback sequence of conversation c+1 (same regime)"})
        ck.unlink()


if __name__ == "__main__":
    main()
