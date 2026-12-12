"""First run of a large model through the vLLM-Lens backend (2026-12-08, user: GLM-5.3 on the 8×H200 node). On the
first --n evaluation questions, with no instruction and exactly the copy-run prompt of search_instruction.Scorer.measure:
greedy replies (≤40 tokens) graded with the same strict copy-format rule, then the residual stream over the tail and reply
at --layers (vlens_backend.reply_acts). Reports accuracy, format rate, activation shapes and norms per layer, and timing
(model load, generation, activation pass, per question), which is what a full pipeline run would cost.
Writes OUT/smoke.json and OUT/replies.json.
Usage (on the node, vLLM env): MULTIHOP_BACKEND=vllm python scripts/vlens_smoke.py --config configs/glm53.yaml --n 200 --layers 20 39 58 --out DIR
"""
import argparse
import json
import re
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
import vlens_backend as vb  # noqa: E402
from search_instruction import OPENER, SC, TAILC  # noqa: E402

from multihop.data import grade  # noqa: E402
from multihop.model import format_prompts, load_config  # noqa: E402
from multihop.prompts import TAIL  # noqa: E402


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--config", required=True); ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--layers", type=int, nargs="+", required=True); ap.add_argument("--out", required=True)
    a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    cfg = load_config(a.config)
    if vb.use_backend():
        t0 = time.time(); llm, tok = vb.load_vllm(cfg); t_load = time.time() - t0
    else:  # 2026-12-12: the transformers path too (Inkling-2-Mini check), same prompts and grading
        from multihop.model import load_model
        from run_feedback_thinking import think_padded
        from run_reply import reply_acts
        vb.think_padded, vb.reply_acts = think_padded, reply_acts
        t0 = time.time(); llm, tok = load_model(cfg); t_load = time.time() - t0
    it = pd.read_parquet("data/three_hop_eval_paper.parquet").reset_index(drop=True).iloc[: a.n]
    qs = [" ".join((OPENER, q[: -len(TAIL)])) + TAILC for q in it["question"]]
    prompts = format_prompts(tok, qs)
    pids = [tok(p, add_special_tokens=False)["input_ids"] for p in prompts]
    tstart = [len(tok(p[: p.rindex(TAILC)], add_special_tokens=False)["input_ids"]) for p in prompts]
    stop = [t for t in {tok.eos_token_id, *tok.convert_tokens_to_ids(["<|user|>", "<|observation|>", "<|im_end|>", "<|eot_id|>"])}
            if t is not None and t >= 0 and t != tok.unk_token_id]
    stop += [t for t in tok.convert_tokens_to_ids(["<|end_message|>"]) if t is not None and t >= 0 and t != tok.unk_token_id and t not in stop]
    t1 = time.time(); gens = vb.think_padded(llm, tok, pids, stop, 40, 16); t_gen = time.time() - t1
    replies = [tok.decode(g, skip_special_tokens=True) for g, _ in gens]
    fmt, ok = [], []
    for r, L in zip(replies, it["letter"]):
        m = re.fullmatch(r"\s*" + re.escape(SC) + r"\s+The answer is \**([A-Za-z])\**\.?\s*", r)
        fmt.append(bool(m)); ok.append(bool(m) and grade(m.group(1), L))
    seqs = [pi + (g if len(g) else [stop[0]]) for pi, (g, _) in zip(pids, gens)]
    t2 = time.time(); acts = vb.reply_acts(llm, seqs, tstart, a.layers); t_act = time.time() - t2
    lay = {str(l): dict(shape=list(acts[l][0].shape), mean_norm=float(np.mean([x.float().norm(dim=-1).mean() for x in acts[l]])),
                        finite=bool(all(np.isfinite(x.float().numpy()).all() for x in acts[l]))) for l in a.layers}
    res = dict(model=cfg.model_id, n=a.n, accuracy=float(np.mean(ok)), se=float(np.sqrt(np.mean(ok) * (1 - np.mean(ok)) / a.n)),
               format_ok=float(np.mean(fmt)), layers=lay, seconds=dict(load=t_load, generate=t_gen, activations=t_act),
               per_question_seconds=(t_gen + t_act) / a.n, mean_prompt_tokens=float(np.mean([len(p) for p in pids])))
    (out / "smoke.json").write_text(json.dumps(res, indent=1)); (out / "replies.json").write_text(json.dumps(replies[:50], indent=1))
    print(json.dumps(res), flush=True); print(replies[:3], flush=True)


if __name__ == "__main__":
    main()
