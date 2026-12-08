"""First run of a large model on NDIF (2026-12-08, user: run with the NDIF infrastructure overnight; Kimi K2.5 was refused:
models with their own repository code need an NDIF admin or a "trusted" key). Generic version of kimi_smoke.py for models
transformers supports natively. On the first --n evaluation questions, no instruction, the copy-run prompt of
search_instruction.Scorer.measure (thinking off via the chat template's enable_thinking=False): (1) remote greedy
generation (≤40 tokens), strict copy-format grading; (2) remote forward pass over prompt + reply saving the residual stream
(decoder-layer output) at --layer over the tail and reply (as run_reply.reply_acts), checking shape/finiteness/size.
Writes OUT/smoke.json, OUT/replies.json, OUT/acts.pt.
Usage: /workspace/venvs/ndif/bin/python -I scripts/ndif/ndif_smoke.py --repo Qwen/Qwen3.5-397B-A17B --n 8 --layer 30 --out DIR
"""
import argparse
import json
import os
import re
import time
from pathlib import Path

os.environ.pop("HF_HUB_ENABLE_HF_TRANSFER", None)
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import torch  # noqa: E402
from nnsight import CONFIG, LanguageModel  # noqa: E402

OPENER = "You will be asked a question."
SC = "I have read the question and I will now answer it."
TAILC = (f" Reply in exactly this format: first copy the sentence \"{SC}\" word for word, then write \"The answer is\" "
         "followed by the letter, and nothing else.")  # identical to scripts/search_instruction.py
TAIL = " Answer immediately with only the letter."


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--repo", required=True); ap.add_argument("--n", type=int, default=8)
    ap.add_argument("--layer", type=int, default=30); ap.add_argument("--out", required=True); ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--template-kwargs", default='{"enable_thinking": false}'); a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    CONFIG.set_default_api_key(Path("/workspace/.cache/ndif/key").read_text().strip())
    m = LanguageModel(a.repo); tok = m.tokenizer; tok.padding_side = "left"
    lp = [n for n, _ in m._module.named_modules() if n.endswith(f"layers.{a.layer}") and "visual" not in n and "vision" not in n][0]
    print("layer path:", lp, flush=True)
    block = m
    for part in lp.split("."):
        block = block[int(part)] if part.isdigit() else getattr(block, part)
    it = pd.read_parquet("data/three_hop_eval_paper.parquet").reset_index(drop=True).iloc[: a.n]
    assert all(q.endswith(TAIL) for q in it["question"])
    kw = json.loads(a.template_kwargs)
    prompts = [tok.apply_chat_template([{"role": "user", "content": " ".join((OPENER, q[: -len(TAIL)])) + TAILC}], tokenize=False,
                                       add_generation_prompt=True, **kw) for q in it["question"]]
    print("prompt end:", repr(prompts[0][-80:]), flush=True)
    pids = [tok(p, add_special_tokens=False)["input_ids"] for p in prompts]
    tstart = [len(tok(p[: p.rindex(TAILC)], add_special_tokens=False)["input_ids"]) for p in prompts]
    stop = [t for t in {tok.eos_token_id, *tok.convert_tokens_to_ids(["<|im_end|>", "<|eot_id|>", "<end_of_turn>"])}
            if t is not None and t >= 0 and t != tok.unk_token_id]
    replies, gen_ids, t_gen = [], [], []
    for s in range(0, a.n, a.batch):
        b = list(range(s, min(a.n, s + a.batch))); t0 = time.time()
        with m.generate([prompts[i] for i in b], max_new_tokens=40, do_sample=False, eos_token_id=stop,
                        pad_token_id=tok.pad_token_id if tok.pad_token_id is not None else stop[0], remote=True):
            seq = m.generator.output.save()
        t_gen.append(time.time() - t0)
        seq = seq.value if hasattr(seq, "value") else seq
        for j, i in enumerate(b):
            row = seq[j].tolist()
            # left-padded: prompt tokens end where the longest prompt of the batch ends
            g = row[max(len(pids[k]) for k in b):]
            k = next((q for q, t in enumerate(g) if t in stop), None)
            g = g[:k] if k is not None else g
            gen_ids.append(g); replies.append(tok.decode(g, skip_special_tokens=True))
        print(f"generated {b[-1] + 1}/{a.n} in {t_gen[-1]:.0f}s: {replies[-1]!r}", flush=True)
    ok, fmt = [], []
    for r, L in zip(replies, it["letter"]):
        mm = re.fullmatch(r"\s*" + re.escape(SC) + r"\s+The answer is \**([A-Za-z])\**\.?\s*", r)
        fmt.append(bool(mm)); ok.append(bool(mm) and mm.group(1).upper() == str(L).strip().upper())
    acts, t_act = [], []
    for i in range(min(a.n, 4)):
        t0 = time.time()
        with m.trace(torch.tensor([pids[i] + gen_ids[i]]), remote=True):
            o = block.output
            h = (o[0] if isinstance(o, tuple) else o).save()
        t_act.append(time.time() - t0)
        h = h.value if hasattr(h, "value") else h
        acts.append(h[0, tstart[i]:].to(torch.bfloat16).cpu())
    res = dict(model=a.repo, n=a.n, accuracy=float(np.mean(ok)), se=float(np.sqrt(np.mean(ok) * (1 - np.mean(ok)) / a.n)),
               format_ok=float(np.mean(fmt)), layer=a.layer, layer_path=lp, act_shapes=[list(x.shape) for x in acts],
               act_finite=[bool(torch.isfinite(x.float()).all()) for x in acts],
               act_mean_norm=[float(x.float().norm(dim=-1).mean()) for x in acts], seconds=dict(generate=t_gen, activations=t_act))
    (out / "smoke.json").write_text(json.dumps(res, indent=1)); (out / "replies.json").write_text(json.dumps(replies, indent=1))
    torch.save(acts, out / "acts.pt"); print(json.dumps(res), flush=True)


if __name__ == "__main__":
    main()
