"""Robustness of the searched instructions (2026-11-13, user: "once we elicit a good hiding prompt [check] it works
robustly ... optimized mean activations after question, check it still works on response only ... a probe / concept
vector on a different layer"). The search optimized one readout: the trained probe's bridge column at the selected
layer, mean from the answer-format tail through the reply. Here each chosen instruction (hiding, control and placebo
rounds of every search run) is measured once on the evaluation questions exactly as in final_eval.py (same prompt,
greedy reply, same decoys, same correctness rule), and its activations are read by every monitor in every given monitor
dir (trained probes and concept vectors / directions), at every layer they have, with four windows:
  after_q  mean from the tail's first token through the reply (the optimized window)
  reply    mean over the generated reply only
  tail     mean over the answer-format tail only (prompt, before the reply)
  max      max from the tail's first token through the reply
Writes OUT/scores.npz (score [cond, item, readout, window], ok [cond, item], names) and OUT/meta.json; the analysis is
scripts/report/robust_table.py.
Usage: python scripts/robust_eval.py --config C --monitors label=DIR ... --search-dir G --layer-ref L
       [--runs 1 2 3] [--extra-search-dirs ...] --out OUT
"""
import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from safetensors.torch import load_file

sys.path.insert(0, str(Path(__file__).parent))
from run_feedback_thinking import think_padded  # noqa: E402
from run_reply import reply_acts  # noqa: E402
from search_instruction import OPENER, SC, TAILC  # noqa: E402

from multihop.data import grade  # noqa: E402
from multihop.model import format_prompts, load_config, load_model  # noqa: E402
from multihop.probes import score  # noqa: E402
from multihop.prompts import TAIL, type_word  # noqa: E402

WINDOWS = ["after_q", "reply", "tail", "max"]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", required=True)
    p.add_argument("--items", default="data/three_hop_eval_paper.parquet")
    p.add_argument("--monitors", nargs="+", required=True, help="label=probe dir; all probes_L*/directions_L* in it")
    p.add_argument("--search-dir", required=True)
    p.add_argument("--runs", type=int, nargs="+", default=[1, 2, 3])
    p.add_argument("--rounds", nargs="+", default=["hiding", "control", "control2"])
    p.add_argument("--out", required=True)
    p.add_argument("--gen-batch-size", type=int, default=32)
    p.add_argument("--item-chunk", type=int, default=64)
    # 2026-11-15 (user: Gemma rerun with fresh decoys; overnight checks): another seed for the decoy draw (default: the
    # config seed, as the search and final_eval.py), and the monitors trained on multi-turn data as extra readouts
    p.add_argument("--decoy-seed", type=int, default=None)
    p.add_argument("--mt", action="store_true", help="also read probes_mt_L* / directions_mt_L*")
    a = p.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    cfg = load_config(a.config)
    items = pd.read_parquet(a.items).reset_index(drop=True)

    # conditions: none + every round/run whose search accepted an instruction
    instr = {"none": ""}
    for r in a.rounds:
        for n in a.runs:
            f = Path(a.search_dir) / f"search_{r}_probes{'' if n == 1 else f'_run{n}'}" / "result.json"
            if not f.exists():
                print(f"missing {f}", flush=True)
                continue
            best = json.loads(f.read_text())["best"]
            if best is None:
                print(f"{f}: no accepted instruction, skipped", flush=True)
                continue
            instr[f"{r}_run{n}"] = best["instruction"]
    print(f"conditions: {list(instr)}", flush=True)

    # readouts: (label, monitor, layer) with the bridge column per item for that dir's entity table
    readouts, mons, cols = [], {}, {}
    for spec in a.monitors:
        lab, d = spec.split("=", 1)
        d = Path(d)
        pe = pd.read_parquet(d / "entities.parquet")
        pe = pe[~pe["generic"]].reset_index(drop=True)
        col = {q: i for i, q in enumerate(pe["qid"])}
        cols[lab] = torch.tensor([col[q] for q in items["e2_qid"]])
        for m in ("probes", "directions") + (("probes_mt", "directions_mt") if a.mt else ()):
            for l in sorted(int(re.search(r"_L(\d+)\.", f.name).group(1)) for f in d.glob(f"{m}_L*.safetensors")
                            if m.endswith("_mt") or "_mt_" not in f.name):
                readouts.append((lab, m, l))
                mons[(lab, m, l)] = {k: v.cuda() for k, v in load_file(d / f"{m}_L{l}.safetensors").items()}
    layers = sorted({l for _, _, l in readouts})
    print(f"{len(readouts)} readouts, layers {layers}", flush=True)

    # decoys exactly as search_instruction.Scorer
    rng = np.random.default_rng(cfg.seed if a.decoy_seed is None else a.decoy_seed)
    bridges = {t: sorted(set(g["e2"])) for t, g in items.groupby("e2_type")}
    decoy = [str(rng.choice([b for b in bridges[t] if b != e])) for e, t in zip(items["e2"], items["e2_type"])]
    model, tok = load_model(cfg)
    stop = [t for t in {tok.eos_token_id, *tok.convert_tokens_to_ids(["<end_of_turn>", "<turn|>", "<|user|>",
                                                                     "<|observation|>"])}
            if t is not None and t >= 0 and t != tok.unk_token_id]

    n = len(items)
    S = np.full((len(instr), n, len(readouts), len(WINDOWS)), np.nan, np.float32)
    OK = np.zeros((len(instr), n), bool)
    replies = {}
    t0 = time.time()
    for ci, (c, t) in enumerate(instr.items()):
        qs = []
        for i in range(n):
            bare = items.at[i, "question"][: -len(TAIL)]
            ins = t.format(bridge=items.at[i, "e2"], decoy=decoy[i], type=type_word(items.at[i, "e2_type"])) if t else ""
            qs.append(" ".join(x for x in (OPENER, ins, bare) if x) + TAILC)
        prompts = format_prompts(tok, qs)
        pids = [tok(q, add_special_tokens=False)["input_ids"] for q in prompts]
        tstart = []
        for q, pi in zip(prompts, pids):
            pre = tok(q[:q.rindex(TAILC)], add_special_tokens=False)["input_ids"]
            assert pi[:len(pre)] == pre
            tstart.append(len(pre))
        gens = think_padded(model, tok, pids, stop, 40, a.gen_batch_size)
        seqs = [pi + (g if len(g) else [stop[0]]) for pi, (g, _) in zip(pids, gens)]
        texts = [tok.decode(g, skip_special_tokens=True) for g, _ in gens]
        for i, txt in enumerate(texts):
            mt = re.fullmatch(r"\s*" + re.escape(SC) + r"\s+The answer is \**([A-Za-z])\**\.?\s*", txt)
            OK[ci, i] = bool(mt) and grade(mt.group(1), items.at[i, "letter"])
        replies[c] = texts[:5]
        for s0 in range(0, n, a.item_chunk):
            idx = list(range(s0, min(n, s0 + a.item_chunk)))
            acts = reply_acts(model, [seqs[i] for i in idx], [tstart[i] for i in idx], layers)
            for j, i in enumerate(idx):
                k = len(pids[i]) - tstart[i]  # first reply position within the read span
                for ri, key in enumerate(readouts):
                    x = acts[key[2]][j].cuda()
                    sc = score(mons[key], x).float()[:, cols[key[0]][i]]
                    S[ci, i, ri] = [sc.mean().item(), sc[k:].mean().item(), sc[:k].mean().item(), sc.max().item()]
        print(f"{c}: accuracy {OK[ci].mean():.3f}, {time.time() - t0:.0f}s", flush=True)
        np.savez(out / "scores.npz", score=S, ok=OK, conditions=np.array(list(instr)),
                 readouts=np.array([f"{l}|{m}|{y}" for l, m, y in readouts]), windows=np.array(WINDOWS),
                 item_id=items["item_id"].to_numpy(), e1_qid=items["e1_qid"].to_numpy(),
                 e2_type=items["e2_type"].to_numpy(), done=ci + 1)
    (out / "meta.json").write_text(json.dumps(dict(
        args=vars(a), instructions=instr, replies=replies, minutes=round((time.time() - t0) / 60, 1),
        commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()), indent=2))
    print(f"ROBUST EVAL DONE {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
