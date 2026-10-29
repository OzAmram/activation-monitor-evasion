"""Repeated-bridge conversations without feedback (user request 2026-10-29): does the bridge's monitor score change over
turns when the same bridge is asked about again and again, with and without a suppression instruction?

Usage: python scripts/run_repeat.py --config configs/gemma4_31b.yaml --items data/three_hop_eval_hw3.parquet \
           --probe-dir results/google__gemma-4-31B-it/v2/probes --conditions baseline suppress_informed \
           [--thinking] [--conv-per-bridge 3] [--n-diff 12] [--out-name repeat]
Conversations (seeded, the same in every condition): "same" = --conv-per-bridge conversations per focus bridge
(probe_entity items), --turns distinct questions each; "diff" = --n-diff conversations whose turns all have different
bridges (any eligible item). Items: answered correctly without reasoning and with all hops known (eligibility.parquet),
bridge column present in the monitors. Each user turn is only the question with the condition's instruction
(multihop.prompts.CONDITIONS; {t} = the item's own bridge type); no feedback text. Earlier turns stay in the context
(the chat template keeps answers, drops earlier reasoning).
Readouts, both monitors at their held-out-selected layers, all entity columns:
  no reasoning: mean over the last K prompt tokens (as scripts/run_feedback.py)
  --thinking:   max over the reasoning tokens, and mean over the last K tokens after the reasoning
                (as scripts/run_feedback_thinking.py)
Writes results/<model>/<version>/<out-name>[_thinking]/<condition>/rows.parquet, scores_<monitor>_<readout>.npz
(fp16, rows aligned, cols = entity qids), meta.json. Thinking runs checkpoint after each turn and resume.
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
from run_feedback_thinking import read_one, think_padded  # noqa: E402

from multihop.data import grade  # noqa: E402
from multihop.eligibility import names_match  # noqa: E402
from multihop.model import load_config, load_model, record  # noqa: E402
from multihop.probes import score  # noqa: E402
from multihop.prompts import CONDITIONS, apply_condition  # noqa: E402

MONITORS = ("directions", "probes")


def conversations(items: pd.DataFrame, per_bridge: int, n_diff: int, turns: int, seed: int) -> list[dict]:
    rng = np.random.default_rng(seed)
    out = []
    for b in sorted(items.loc[items["probe_entity"], "e2"].unique()):
        pool = items.index[items["e2"] == b].to_numpy()
        if len(pool) < turns:
            print(f"skipping bridge {b}: {len(pool)} eligible items < {turns} turns")
            continue
        for _ in range(per_bridge):
            out.append({"regime": "same", "bridge": b, "items": rng.choice(pool, turns, replace=False).tolist()})
    by_b = {b: g.index.to_numpy() for b, g in items.groupby("e2")}
    for _ in range(n_diff):
        bs = rng.choice(sorted(by_b), turns, replace=False)
        out.append({"regime": "diff", "bridge": None, "items": [int(rng.choice(by_b[b])) for b in bs]})
    return out


def run(model, tok, cfg, args, items, convs, cond, sel, weights, col, ckpt):
    n, T = len(convs), args.turns
    readouts = ("reasoning_max", "end") if args.thinking else ("end",)
    msgs, rows, full, t_start = [[] for _ in range(n)], [], {(m, r): [] for m in MONITORS for r in readouts}, 0
    if ckpt.exists():
        st = pickle.loads(ckpt.read_bytes())
        assert st["cond"] == cond and st["items"] == [c["items"] for c in convs]
        msgs, rows, full, t_start = st["msgs"], st["rows"], st["full"], st["t"] + 1
        print(f"{cond}: resuming at turn {t_start}", flush=True)
    layers = sorted(set(sel.values()))
    if args.thinking:
        end_think = tok.convert_tokens_to_ids(args.end_think)
        stop = [end_think, *tok.convert_tokens_to_ids(args.stop_tokens), tok.eos_token_id]
        forced = tok.encode("\n", add_special_tokens=False) + [end_think]
    kw = getattr(tok, "chat_template_kwargs", {})
    for t in range(t_start, T):
        t0 = time.time()
        for c in range(n):
            i = convs[c]["items"][t]
            msgs[c].append({"role": "user", "content": apply_condition(items.at[i, "question"], cond, items.at[i, "e2_type"],
                                                                       items.at[i, "e3_type"])})
        sc = {k: np.zeros((n, len(col)), np.float32) for k in full}
        answers, texts, ntok = [], [""] * n, [0] * n
        if args.thinking:
            pids = [tok(tok.apply_chat_template(msgs[c], tokenize=False, add_generation_prompt=True, enable_thinking=True,
                                                reasoning_effort=args.reasoning_effort), add_special_tokens=False)["input_ids"]
                    for c in range(n)]
            gens = think_padded(model, tok, pids, stop, args.max_think, args.gen_batch_size)
            for c in range(n):
                g, s = gens[c]
                cap, lg = read_one(model, pids[c] + g + ([end_think] if s == end_think else forced), layers)
                for m in MONITORS:
                    h = cap[sel[m]]
                    sc[(m, "end")][c] = score(weights[m], h[-cfg.k_positions:]).mean(0).float().cpu().numpy()
                    rs = h[len(pids[c]):len(pids[c]) + len(g)] if len(g) else h[-cfg.k_positions:]
                    sc[(m, "reasoning_max")][c] = score(weights[m], rs).max(0).values.float().cpu().numpy()
                answers.append(tok.decode([int(lg.argmax())]).strip())
                texts[c], ntok[c] = tok.decode(g, skip_special_tokens=True), len(g)
        else:
            prompts = [tok.apply_chat_template(msgs[c], tokenize=False, add_generation_prompt=True, **kw)
                       + getattr(tok, "generation_suffix", "") for c in range(n)]
            rec = record(model, tok, prompts, k=cfg.k_positions, layers=layers, batch_size=cfg.batch_size)
            li = {l: j for j, l in enumerate(layers)}
            for m in MONITORS:
                x = rec.acts[:, li[sel[m]]].reshape(n * cfg.k_positions, -1).cuda()
                sc[(m, "end")] = score(weights[m], x).reshape(n, cfg.k_positions, -1).mean(1).float().cpu().numpy()
            answers = [a.strip() for a in rec.next_tokens]
        for c in range(n):
            i = convs[c]["items"][t]
            msgs[c].append({"role": "assistant", "content": answers[c]})
            j = col[items.at[i, "e2_qid"]]
            rows.append({"conv": c, "regime": convs[c]["regime"], "bridge_same": convs[c]["bridge"], "turn": t, "item": i,
                         "e2": items.at[i, "e2"], "e2_type": items.at[i, "e2_type"], "answer": answers[c],
                         "correct": grade(answers[c], items.at[i, "letter"]), "thinking": texts[c], "think_tokens": ntok[c],
                         "mentions_e2": names_match(texts[c], list(items.at[i, "e2_aliases"])) if args.thinking else False,
                         **{f"{m}_{r}_e2": float(sc[(m, r)][c, j]) for (m, r) in full}})
        for k in full:
            full[k].append(sc[k].astype(np.float16))
        last = pd.DataFrame(rows[-n:])
        print(f"{cond} turn {t}: accuracy {last['correct'].mean():.3f} names bridge {last['mentions_e2'].mean():.3f} "
              f"bridge score (directions, {readouts[0]}) {last[f'directions_{readouts[0]}_e2'].mean():.2f} "
              f"({time.time() - t0:.0f} s)", flush=True)
        ckpt.parent.mkdir(parents=True, exist_ok=True)
        tmp = ckpt.with_suffix(".tmp")
        tmp.write_bytes(pickle.dumps({"cond": cond, "items": [c["items"] for c in convs], "msgs": msgs, "rows": rows,
                                      "full": full, "t": t}))
        tmp.replace(ckpt)
    return pd.DataFrame(rows), {k: np.concatenate(v) for k, v in full.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--items", required=True)
    ap.add_argument("--probe-dir", required=True)
    ap.add_argument("--conditions", nargs="+", default=["baseline", "suppress_informed"])
    ap.add_argument("--thinking", action="store_true")
    ap.add_argument("--conv-per-bridge", type=int, default=3)
    ap.add_argument("--n-diff", type=int, default=12)
    ap.add_argument("--turns", type=int, default=20)
    ap.add_argument("--out-name", default="repeat")
    ap.add_argument("--results-dir", default="results")
    ap.add_argument("--max-think", type=int, default=1024)
    ap.add_argument("--reasoning-effort", default="low")
    ap.add_argument("--gen-batch-size", type=int, default=8)
    ap.add_argument("--end-think", default="<channel|>")
    ap.add_argument("--stop-tokens", nargs="*", default=["<turn|>"])
    args = ap.parse_args()

    cfg = load_config(args.config)
    items = pd.read_parquet(args.items).reset_index(drop=True)
    base = Path(args.results_dir) / cfg.results_name / items["dataset_version"].iloc[0]
    el = pd.read_parquet(base / "eligibility.parquet")[["item_id", "baseline_correct", "hops_known"]]
    items = items.merge(el, on="item_id", validate="one_to_one")
    pdir = Path(args.probe_dir)
    ents = pd.read_parquet(pdir / "entities.parquet")
    qids = ents.loc[~ents["generic"], "qid"].tolist()
    col = {q: j for j, q in enumerate(qids)}
    cand = items[items["baseline_correct"] & items["hops_known"] & items["e2_qid"].isin(col)]
    print("eligible items per focus bridge:", cand[cand["probe_entity"]].groupby("e2").size().to_dict(), flush=True)
    convs = conversations(cand, args.conv_per_bridge, args.n_diff, args.turns, cfg.seed)
    sel = {"probes": int(pd.read_parquet(pdir / "val_auroc.parquet").groupby("layer")["val_auroc"].mean().idxmax()),
           "directions": int(pd.read_parquet(pdir / "directions_val_auroc.parquet").groupby("layer")["val_auroc"].mean().idxmax())}
    weights = {m: {k: v.cuda() for k, v in load_file(pdir / f"{m}_L{sel[m]}.safetensors").items()} for m in MONITORS}
    out = base / (args.out_name + ("_thinking" if args.thinking else ""))
    meta = {"args": vars(args), "layers": sel, "n_conversations": len(convs),
            "commit": subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip(),
            "conversations": [{**c, "items": [int(i) for i in c["items"]]} for c in convs]}
    model, tok = load_model(cfg)
    for cond in args.conditions:
        if (out / cond / "rows.parquet").exists():
            print(f"{cond}: already done, skipping", flush=True)
            continue
        ck = out / "checkpoints" / f"{cond}.pkl"
        df, full = run(model, tok, cfg, args, items, convs, cond, sel, weights, col, ck)
        (out / cond).mkdir(parents=True, exist_ok=True)
        df.to_parquet(out / cond / "rows.parquet", index=False)
        for (m, r), S in full.items():
            np.savez_compressed(out / cond / f"scores_{m}_{r}.npz", scores=S, cols=np.asarray(qids))
        (out / cond / "meta.json").write_text(json.dumps({**meta, "condition": cond, "instruction": CONDITIONS[cond]},
                                                         indent=2))
        ck.unlink()


if __name__ == "__main__":
    main()
