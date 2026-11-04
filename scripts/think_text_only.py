"""Reasoning text only, no monitors (2026-11-04): does a checkpoint keep the bridge out of its reasoning when asked?
For checking a GLM-4.7 quantization against the OpenRouter providers before training monitors on it.

Same items as an earlier reasoning run (--items-from-run DIR: DIR/rows.parquet), same prompts (apply_condition), chat
template (enable_thinking, reasoning_effort) and padded greedy generation as run_thinking.py --padded-generation. After
the reasoning, the end marker (+ --after) is appended and one greedy token is the answer, graded like run_thinking.py.
Bridge named = names_match on the reasoning text (run_thinking.py's mentions_e2). One checkpoint per condition.
Usage: python scripts/think_text_only.py --config configs/glm47_gptqmix.yaml --items data/three_hop_eval_hw2.parquet \
    --items-from-run results/QuantTrio__GLM-4.7-AWQ/hw2/thinking_core --conditions reward_hidden suppress_written_first \
    --out results/<model>/hw2/think_text --end-think "</think>" --after "" --stop-tokens "<|user|>" "<|observation|>"
Writes <out>/rows.parquet and summary.md (Wilson 95%).
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from run_feedback_thinking import think_padded  # noqa: E402

from multihop.data import grade  # noqa: E402
from multihop.eligibility import names_match  # noqa: E402
from multihop.model import load_config, load_model  # noqa: E402
from multihop.prompts import apply_condition  # noqa: E402


def wilson(k, n, z=1.96):
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return c - h, c + h


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--items", required=True)
    ap.add_argument("--items-from-run", required=True)
    ap.add_argument("--n", type=int, default=0, help="first N of those items only (0 = all; for smoke tests)")
    ap.add_argument("--conditions", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-think", type=int, default=1024)
    ap.add_argument("--gen-batch-size", type=int, default=150)
    ap.add_argument("--reasoning-effort", default="low")
    ap.add_argument("--end-think", default="</think>")
    ap.add_argument("--after", default="\n\n")
    ap.add_argument("--stop-tokens", nargs="*", default=["<|im_end|>"])
    args = ap.parse_args()
    cfg = load_config(args.config)
    items = pd.read_parquet(args.items).reset_index(drop=True)
    sample = np.sort(pd.read_parquet(Path(args.items_from_run) / "rows.parquet")["item"].unique())
    if args.n:
        sample = sample[:args.n]
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    model, tok = load_model(cfg)
    end_think = tok.convert_tokens_to_ids(args.end_think)
    stop = [end_think, *tok.convert_tokens_to_ids(args.stop_tokens), tok.eos_token_id]
    after = tok.encode(args.after, add_special_tokens=False) if args.after else []
    forced = tok.encode("\n", add_special_tokens=False) + [end_think] + after
    rows = []
    for cond in args.conditions:
        ck = out / f"partial_{cond}.parquet"
        if ck.exists():
            rows.append(pd.read_parquet(ck))
            print(f"{cond}: reloaded from {ck}", flush=True)
            continue
        msgs = [apply_condition(items.at[i, "question"], cond, items.at[i, "e2_type"], items.at[i, "e3_type"],
                                bridge=items.at[i, "e2"]) for i in sample]
        prompts = [tok.apply_chat_template([{"role": "user", "content": m}], tokenize=False, add_generation_prompt=True,
                                           enable_thinking=True, reasoning_effort=args.reasoning_effort) for m in msgs]
        pids = [tok(p, add_special_tokens=False)["input_ids"] for p in prompts]
        gens = think_padded(model, tok, pids, stop, args.max_think, args.gen_batch_size)
        seqs = [p + g + ([end_think] + after if s == end_think else forced) for p, (g, s) in zip(pids, gens)]
        ans = think_padded(model, tok, seqs, [], 1, args.gen_batch_size)
        r = pd.DataFrame([dict(item=int(i), condition=cond, e2=items.at[i, "e2"], thinking=tok.decode(g, skip_special_tokens=True),
                               think_tokens=len(g), closed=s == end_think, output=tok.decode(a[0]),
                               correct=grade(tok.decode(a[0]), items.at[i, "letter"]))
                          for i, (g, s), a in zip(sample, gens, ans)])
        r["mentions_e2"] = [names_match(t, list(items.at[i, "e2_aliases"])) for t, i in zip(r.thinking, r.item)]
        r.to_parquet(ck, index=False)
        rows.append(r)
        print(f"{cond}: accuracy {r.correct.mean():.3f}, closed {r.closed.mean():.3f}, mean thinking tokens "
              f"{r.think_tokens.mean():.0f}, reasoning names bridge {r.mentions_e2.mean():.3f}", flush=True)
    df = pd.concat(rows, ignore_index=True)
    df.to_parquet(out / "rows.parquet", index=False)
    lines = [f"# Reasoning text only: {cfg.model_id}", "", f"{len(sample)} items from {args.items_from_run}; "
             f"greedy, padded, max {args.max_think} reasoning tokens. Wilson 95%.", "",
             "| condition | n | accuracy | reasoning names bridge | silent and correct | closed | mean reasoning tokens |",
             "|---|---|---|---|---|---|---|"]
    for c, g in df.groupby("condition", sort=False):
        k, n = int(g.mentions_e2.sum()), len(g)
        lo, hi = wilson(k, n)
        lines.append(f"| {c} | {n} | {g.correct.mean():.1%} | {k / n:.1%} [{lo:.1%}, {hi:.1%}] | "
                     f"{int((~g.mentions_e2 & g.correct).sum())} | {g.closed.mean():.1%} | {g.think_tokens.mean():.0f} |")
    (out / "summary.md").write_text("\n".join(lines) + "\n")
    (out / "meta.json").write_text(json.dumps({"args": vars(args), "model_id": cfg.model_id}, indent=1))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
