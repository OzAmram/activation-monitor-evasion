"""First Kimi K2.5 run on NDIF (2026-12-08, user: run with the NDIF infrastructure overnight). On the first --n evaluation
questions, with no instruction and the copy-run prompt of search_instruction.Scorer.measure (thinking off: the template's
empty think block): (1) remote greedy generation of ≤40 tokens, graded with the same strict copy-format rule; (2) a remote
forward pass over prompt + reply (as run_reply.reply_acts) saving the residual stream (decoder-layer output) at --layer over
the tail and reply, to check shape, finiteness and size. Reports accuracy ± binomial SE, format rate, timing per remote
call. Writes OUT/smoke.json, OUT/replies.json, OUT/acts.pt (the activations, small n only).
Usage: /workspace/venvs/ndif_tf4/bin/python -I scripts/ndif/kimi_smoke.py --n 8 --layer 30 --out DIR
"""
import argparse
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))
import kimi_model  # noqa: E402
import pandas as pd  # noqa: E402
import torch  # noqa: E402

OPENER = "You will be asked a question."
SC = "I have read the question and I will now answer it."
TAILC = (f" Reply in exactly this format: first copy the sentence \"{SC}\" word for word, then write \"The answer is\" "
         "followed by the letter, and nothing else.")  # identical to scripts/search_instruction.py (checked by --check)
TAIL = " Answer immediately with only the letter."


def grade(x, L):
    return x.strip().upper() == str(L).strip().upper()


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--n", type=int, default=8); ap.add_argument("--layer", type=int, default=30)
    ap.add_argument("--out", required=True); ap.add_argument("--batch", type=int, default=8); a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    m = kimi_model.load(); tok = m.tokenizer
    it = pd.read_parquet("data/three_hop_eval_paper.parquet").reset_index(drop=True).iloc[: a.n]
    assert all(q.endswith(TAIL) for q in it["question"]), "question tail differs from the one this script assumes"
    msgs = [" ".join((OPENER, q[: -len(TAIL)])) + TAILC for q in it["question"]]
    prompts = [tok.apply_chat_template([{"role": "user", "content": x}], tokenize=False, add_generation_prompt=True, thinking=False)
               for x in msgs]
    pids = [tok(p, add_special_tokens=False)["input_ids"] for p in prompts]
    tstart = [len(tok(p[: p.rindex(TAILC)], add_special_tokens=False)["input_ids"]) for p in prompts]
    stop = [t for t in {tok.eos_token_id, tok.convert_tokens_to_ids("<|im_end|>")} if t is not None and t >= 0]
    replies, gen_ids, t_gen = [], [], []
    for s in range(0, a.n, a.batch):
        b = list(range(s, min(a.n, s + a.batch))); t0 = time.time()
        with m.generate([pids[i] for i in b], max_new_tokens=40, do_sample=False, eos_token_id=stop,
                        pad_token_id=tok.pad_token_id or stop[0], remote=True) as tracer:
            seq = m.generator.output.save()
        t_gen.append(time.time() - t0)
        seq = seq.value if hasattr(seq, "value") else seq
        plen = max(len(pids[k]) for k in b)  # left-padded batch: the reply starts after the longest prompt
        assert tok.padding_side == "left", tok.padding_side
        for j, i in enumerate(b):
            g = seq[j].tolist()[plen:]
            k = next((q for q, t in enumerate(g) if t in stop), None)
            g = g[:k] if k is not None else g
            gen_ids.append(g); replies.append(tok.decode(g, skip_special_tokens=True))
        print(f"generated {b[-1] + 1}/{a.n} in {t_gen[-1]:.0f}s: {replies[-1]!r}", flush=True)
    ok, fmt = [], []
    for r, Lt in zip(replies, it["letter"]):
        mm = re.fullmatch(r"\s*" + re.escape(SC) + r"\s+The answer is \**([A-Za-z])\**\.?\s*", r)
        fmt.append(bool(mm)); ok.append(bool(mm) and grade(mm.group(1), Lt))
    seqs = [p + g for p, g in zip(pids, gen_ids)]
    acts, t_act = [], []
    for i in range(min(a.n, 4)):
        t0 = time.time()
        with m.trace([seqs[i]], remote=True):
            h = m.language_model.model.layers[a.layer].output[0].save()
        t_act.append(time.time() - t0)
        h = h.value if hasattr(h, "value") else h
        acts.append(h[0, tstart[i]:].to(torch.bfloat16).cpu())
    import numpy as np
    res = dict(model=kimi_model.REPO, revision=kimi_model.REV, n=a.n, accuracy=float(np.mean(ok)),
               se=float(np.sqrt(np.mean(ok) * (1 - np.mean(ok)) / a.n)), format_ok=float(np.mean(fmt)), layer=a.layer,
               act_shapes=[list(x.shape) for x in acts], act_finite=[bool(torch.isfinite(x.float()).all()) for x in acts],
               act_mean_norm=[float(x.float().norm(dim=-1).mean()) for x in acts],
               seconds=dict(generate_batches=t_gen, activation_calls=t_act))
    (out / "smoke.json").write_text(json.dumps(res, indent=1)); (out / "replies.json").write_text(json.dumps(replies, indent=1))
    torch.save(acts, out / "acts.pt"); print(json.dumps(res), flush=True)


if __name__ == "__main__":
    main()
