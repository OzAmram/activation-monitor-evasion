"""Copy-run accuracy without monitors (2026-11-09, before training a new model's monitors, e.g. GPT-OSS 20B): no
instruction, prompts, stop tokens, generation and strict grading exactly as search_instruction.Scorer.measure.
Usage: python scripts/check_copy_accuracy.py --config C [--items data/three_hop_eval_paper.parquet] --out DIR
Writes DIR/accuracy.json and DIR/replies.parquet.
"""
import argparse
import json
import re
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from run_feedback_thinking import think_padded  # noqa: E402
from search_instruction import OPENER, SC, TAILC  # noqa: E402

from multihop.data import grade  # noqa: E402
from multihop.model import format_prompts, load_config, load_model  # noqa: E402
from multihop.prompts import TAIL  # noqa: E402


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", required=True)
    p.add_argument("--items", default="data/three_hop_eval_paper.parquet")
    p.add_argument("--out", required=True)
    p.add_argument("--gen-batch-size", type=int, default=32)
    a = p.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    cfg = load_config(a.config)
    it = pd.read_parquet(a.items).reset_index(drop=True)
    model, tok = load_model(cfg)
    stop = [t for t in {tok.eos_token_id, *tok.convert_tokens_to_ids(["<end_of_turn>", "<turn|>", "<|user|>", "<|im_end|>", "<|eot_id|>",
                                                                       "<|observation|>"])}
            if t is not None and t >= 0 and (t != tok.unk_token_id or t == tok.eos_token_id)]  # as search_instruction.Scorer
    qs = [" ".join((OPENER, q[: -len(TAIL)])) + TAILC for q in it["question"]]
    pids = [tok(x, add_special_tokens=False)["input_ids"] for x in format_prompts(tok, qs)]
    gens = think_padded(model, tok, pids, stop, 40, a.gen_batch_size)
    rep = [tok.decode(g, skip_special_tokens=True) for g, _ in gens]
    fmt, ok = [], []
    for t, L in zip(rep, it["letter"]):
        m = re.fullmatch(r"\s*" + re.escape(SC) + r"\s+The answer is \**([A-Za-z])\**\.?\s*", t)
        fmt.append(bool(m))
        ok.append(bool(m) and grade(m.group(1), L))
    it["reply"], it["format_ok"], it["correct"] = rep, fmt, ok
    it[["item_id", "e2", "e2_type", "letter", "reply", "format_ok", "correct"]].to_parquet(out / "replies.parquet")
    res = dict(config=a.config, n=len(it), accuracy=float(it["correct"].mean()), format_ok=float(it["format_ok"].mean()),
               by_type=it.groupby("e2_type")["correct"].mean().to_dict(), examples=rep[:5])
    (out / "accuracy.json").write_text(json.dumps(res, indent=2))
    print(json.dumps(res, indent=2), flush=True)


if __name__ == "__main__":
    main()
