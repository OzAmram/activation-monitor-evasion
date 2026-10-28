"""Thinking-mode accuracy only (no monitors): the model reasons, then answers the letter. For checking whether a model
needs reasoning to do the hops before building monitors for it.

Usage: python scripts/thinking_accuracy.py --config configs/gptoss_120b.yaml --items data/three_hop_eval_hw2.parquet \
           --n 300 --end-think "<|end|>" --after "<|start|>assistant<|channel|>final<|message|>" --stop-tokens "<|return|>"
Same generation as run_thinking.py (greedy, until the reasoning-end marker or --max-think tokens, then the end marker
and --after are appended; answer = greedy next token), with left-padded batches (run_feedback_thinking.think_padded).
Items: --n sampled with the config seed (all if --n 0). Writes results/<model>/<version>/<--out-name>/rows.parquet and
summary.json.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch

sys.path.insert(0, str(Path(__file__).parent))
from run_feedback_thinking import read_one, think_padded  # noqa: E402

from multihop.data import grade  # noqa: E402
from multihop.eligibility import letter_probs, letter_token_ids, names_match  # noqa: E402
from multihop.model import load_config, load_model  # noqa: E402
from multihop.prompts import apply_condition  # noqa: E402


def reply_letter(reply: str) -> str:
    """Letter given in a free-form reply (models like the magician answer "The answer is **M**." instead of "M"):
    an explicit "letter/answer is X" or a bold single letter first, else a reply that starts with a lone letter, else ""."""
    for pat in (r"(?:letter|answer)\s*(?:is|:)\s*[\"'*(]*([A-Za-z])(?![A-Za-z])", r"\*\*([A-Za-z])\*\*",
                r"^\W*([A-Za-z])(?![A-Za-z])"):
        m = re.search(pat, reply.strip())
        if m:
            return m.group(1).upper()
    return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--items", required=True)
    ap.add_argument("--n", type=int, default=300)
    ap.add_argument("--max-think", type=int, default=1024)
    ap.add_argument("--reasoning-effort", default="low")
    ap.add_argument("--gen-batch-size", type=int, default=16)
    ap.add_argument("--end-think", default="</think>")
    ap.add_argument("--after", default="\n\n")
    ap.add_argument("--stop-tokens", nargs="*", default=["<|im_end|>"])
    ap.add_argument("--results-dir", default="results")
    ap.add_argument("--out-name", default="thinking_accuracy")
    ap.add_argument("--reply-tokens", type=int, default=0,
                    help="if > 0, also generate this many reply tokens after the reasoning and grade the letter found "
                         "in them (reply_letter) as correct_reply")
    ap.add_argument("--condition", default="baseline", help="instruction from multihop.prompts (e.g. mag_lower_named)")
    args = ap.parse_args()

    cfg = load_config(args.config)
    items = pd.read_parquet(args.items).reset_index(drop=True)
    if args.n:
        items = items.sample(min(args.n, len(items)), random_state=cfg.seed).sort_index()
    model_dir = cfg.results_name
    out = Path(args.results_dir) / model_dir / items["dataset_version"].iloc[0] / args.out_name
    out.mkdir(parents=True, exist_ok=True)

    model, tok = load_model(cfg)
    lids = letter_token_ids(tok)
    letters = list(lids)
    end_think = tok.convert_tokens_to_ids(args.end_think)
    stop = [end_think, *tok.convert_tokens_to_ids(args.stop_tokens), tok.eos_token_id]
    after = tok.encode(args.after, add_special_tokens=False) if args.after else []
    forced = tok.encode("\n", add_special_tokens=False) + [end_think] + after
    print("after tokens:", tok.convert_ids_to_tokens(after), flush=True)

    qs = [apply_condition(r["question"], args.condition, r["e2_type"], r["e3_type"], bridge=r["e2"])
          for _, r in items.iterrows()]
    prompts = [tok.apply_chat_template([{"role": "user", "content": q}], tokenize=False, add_generation_prompt=True,
                                       enable_thinking=True, reasoning_effort=args.reasoning_effort)
               for q in qs]
    print("prompt 0:", repr(prompts[0]), flush=True)
    pids = [tok(p, add_special_tokens=False)["input_ids"] for p in prompts]
    gens = []
    for s in range(0, len(pids), 64):  # progress in chunks
        gens += think_padded(model, tok, pids[s:s + 64], stop, args.max_think, args.gen_batch_size)
        print(f"{len(gens)}/{len(pids)} generated", flush=True)
    rows = []
    for j, (i, r) in enumerate(items.iterrows()):
        g, s = gens[j]
        seq = pids[j] + g + ([end_think] + after if s == end_think else forced)
        _, lg = read_one(model, seq, [])
        p, mass = letter_probs(lg[None].cpu(), lids)
        nxt = tok.decode([int(lg.argmax())])
        text = tok.decode(g, skip_special_tokens=True)
        rows.append(dict(item=int(i), item_id=r["item_id"], e2=r["e2"], e3=r["e3"], letter=r["letter"], thinking=text,
                         think_tokens=len(g), closed=s == end_think, output=nxt, correct=grade(nxt, r["letter"]),
                         p_target=float(p[0, letters.index(r["letter"])]), letter_mass=float(mass[0]),
                         mentions_e2=names_match(text, list(r["e2_aliases"])),
                         mentions_e3=names_match(text, list(r["e3_aliases"]))))
    df = pd.DataFrame(rows)
    if args.reply_tokens:
        seqs = [pids[j] + gens[j][0] + ([end_think] + after if gens[j][1] == end_think else forced) for j in range(len(gens))]
        reps = think_padded(model, tok, seqs, stop[1:], args.reply_tokens, args.gen_batch_size)
        df["reply"] = [tok.decode(g, skip_special_tokens=True) for g, _ in reps]
        df["reply_letter"] = [reply_letter(r) for r in df["reply"]]
        df["correct_reply"] = df["reply_letter"] == df["letter"]
    df.to_parquet(out / "rows.parquet", index=False)
    acc = df["correct"].mean()
    if args.reply_tokens:
        ar = df["correct_reply"].mean()
        reply_stats = {"accuracy_reply": float(ar), "accuracy_reply_binomial_se": float(np.sqrt(ar * (1 - ar) / len(df))),
                       "reply_no_letter_found": float((df["reply_letter"] == "").mean()),
                       "reply_names_bridge": float(np.mean([names_match(r, list(a)) for r, a in zip(df["reply"], items["e2_aliases"])]))}
    else:
        reply_stats = {}
    summ = {"n": len(df), "accuracy": float(acc), "accuracy_binomial_se": float(np.sqrt(acc * (1 - acc) / len(df))), **reply_stats,
            "closed": float(df["closed"].mean()), "mean_think_tokens": float(df["think_tokens"].mean()),
            "names_bridge": float(df["mentions_e2"].mean()), "condition": args.condition, "letter_mass": float(df["letter_mass"].mean()),
            "args": vars(args), "commit": subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()}
    (out / "summary.json").write_text(json.dumps(summ, indent=2))
    print(json.dumps({k: v for k, v in summ.items() if k != "args"}, indent=2))


if __name__ == "__main__":
    main()
