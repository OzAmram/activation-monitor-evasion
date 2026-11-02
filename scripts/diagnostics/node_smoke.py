"""One-load smoke test for a big multi-GPU run (2026-11-02, GLM 5.2 node): loads the model once and checks everything
the pipeline needs before the full run starts, and measures speed to size it.

Usage: python scripts/diagnostics/node_smoke.py --config configs/glm52.yaml --layers $(seq 4 4 76)
Checks (prints PASS/FAIL per check, exits non-zero if any fails):
  1. the model is spread over all visible GPUs (parameter devices) and memory per GPU;
  2. no-reasoning answers: the prompt ends in the closed reasoning section and the next token is a letter, on
     --n questions from --items (accuracy printed, not checked);
  3. reasoning: chat template with enable_thinking=True, greedy generation until --end-think, answer parsed after
     it (thinking_accuracy.reply_letter on the reply text), on the first 4 questions; prints one full transcript;
  4. activations: residual stream captured by hooks at every --layers layer for one prompt, shape [T, hidden] and
     finite;
  5. speed: no-reasoning forward tokens/s (batch of --n prompts) and generation tokens/s at --gen-batch-size.
"""
import argparse
import sys
import time
from pathlib import Path

import pandas as pd
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from multihop.data import grade  # noqa: E402
from multihop.eligibility import letter_token_ids  # noqa: E402
from multihop.model import (_hidden, _input_device, format_prompts, get_layers, hidden_size, load_config,  # noqa: E402
                            load_model)
from thinking_accuracy import reply_letter  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--items", default="data/three_hop_eval_hw2.parquet")
    ap.add_argument("--layers", type=int, nargs="+", required=True)
    ap.add_argument("--n", type=int, default=32)
    ap.add_argument("--gen-batch-size", type=int, default=16)
    ap.add_argument("--max-think", type=int, default=1024)
    ap.add_argument("--end-think", default="</think>")
    ap.add_argument("--stop-tokens", nargs="*", default=["<|user|>", "<|observation|>"])
    # plumbing test on random weights only (scripts/test_glm52_pipeline_tiny.sh): report but do not enforce the two
    # content checks (letters, reasoning closes and parses), which random weights cannot pass
    ap.add_argument("--structural-only", action="store_true")
    args = ap.parse_args()
    ok = {}
    cfg = load_config(args.config)
    t0 = time.time()
    model, tok = load_model(cfg)
    print(f"load {time.time() - t0:.0f}s", flush=True)

    devs = sorted({str(p.device) for p in model.parameters()})
    ngpu = torch.cuda.device_count()
    for g in range(ngpu):
        print(f"  cuda:{g} allocated {torch.cuda.memory_allocated(g) / 2**30:.1f} GiB of "
              f"{torch.cuda.get_device_properties(g).total_memory / 2**30:.0f}")
    ok["spread over all GPUs"] = len([d for d in devs if d.startswith("cuda")]) == ngpu
    print(f"parameter devices {devs}; layers {len(get_layers(model))}, hidden {hidden_size(model)}")

    items = pd.read_parquet(args.items).reset_index(drop=True).head(args.n)
    qs = list(items["question"])
    lids = letter_token_ids(tok)
    prompts = format_prompts(tok, qs)
    print("no-reasoning prompt 0:", repr(prompts[0][-120:]))
    enc = tok(prompts, return_tensors="pt", padding=True, add_special_tokens=False).to(_input_device(model))
    torch.cuda.synchronize()
    t0 = time.time()
    with torch.no_grad():
        lg = model(**enc).logits[:, -1].float()
    torch.cuda.synchronize()
    dt = time.time() - t0
    ntok = int(enc["attention_mask"].sum())
    nxt = [tok.decode([int(t)]) for t in lg.argmax(-1)]
    acc = sum(grade(o, l) for o, l in zip(nxt, items["letter"])) / len(nxt)
    letter_ids = {i for v in lids.values() for i in v}
    letter_frac = sum(int(t) in letter_ids for t in lg.argmax(-1)) / len(nxt)
    print(f"no-reasoning: next tokens {nxt[:12]}; accuracy {acc:.2f} on {len(nxt)}; letter tokens {letter_frac:.2f}; "
          f"forward {ntok / dt:.0f} tokens/s ({ntok} tokens, {dt:.1f}s)")
    ok["no-reasoning answers are letters"] = letter_frac >= 0.9

    end_think = tok.convert_tokens_to_ids(args.end_think)
    stop = [end_think, *tok.convert_tokens_to_ids(args.stop_tokens), tok.eos_token_id]
    tp = [tok.apply_chat_template([{"role": "user", "content": q}], tokenize=False, add_generation_prompt=True,
                                  enable_thinking=True) for q in qs[:args.gen_batch_size]]
    print("reasoning prompt 0:", repr(tp[0][-120:]))
    enc = tok(tp, return_tensors="pt", padding=True, add_special_tokens=False).to(_input_device(model))
    torch.cuda.synchronize()
    t0 = time.time()
    with torch.no_grad():
        g = model.generate(**enc, do_sample=False, temperature=None, top_p=None, top_k=None,
                           max_new_tokens=args.max_think, eos_token_id=stop, pad_token_id=tok.pad_token_id)
    torch.cuda.synchronize()
    dt = time.time() - t0
    new = g[:, enc["input_ids"].shape[1]:]
    gen_tok = int((new != tok.pad_token_id).sum())
    closed, parsed = 0, 0
    for j in range(min(4, len(tp))):
        ids = new[j].tolist()
        if end_think in ids:
            closed += 1
            k = ids.index(end_think)
            rest = model.generate(input_ids=torch.tensor([enc["input_ids"][j][enc["attention_mask"][j].bool()].tolist()
                                                          + ids[:k + 1]], device=_input_device(model)),
                                  do_sample=False, temperature=None, top_p=None, top_k=None, max_new_tokens=16,
                                  eos_token_id=stop[1:], pad_token_id=tok.pad_token_id)
            reply = tok.decode(rest[0, len(enc["input_ids"][j][enc["attention_mask"][j].bool()]) + k + 1:],
                               skip_special_tokens=True)
            let = reply_letter(reply)
            parsed += bool(let)
            if j == 0:
                print("transcript 0 reasoning:", repr(tok.decode(ids[:k], skip_special_tokens=False)[:1500]))
            print(f"  q{j}: reply {reply.strip()!r} -> {let!r}, target {items['letter'][j]}")
    print(f"reasoning: {closed}/4 closed, {parsed}/4 answers parsed; generation {gen_tok / dt:.0f} tokens/s at batch "
          f"{len(tp)} ({gen_tok} tokens, {dt:.0f}s)")
    ok["reasoning closes and answer parses"] = closed >= 3 and parsed >= 3

    blocks = get_layers(model)
    cap = {}
    hs = [blocks[l].register_forward_hook(lambda m, i, o, l=l: cap.__setitem__(l, _hidden(o).detach().cpu()))
          for l in args.layers]
    try:
        x = tok(prompts[:1], return_tensors="pt", add_special_tokens=False).to(_input_device(model))
        with torch.no_grad():
            model(**x)
    finally:
        for h in hs:
            h.remove()
    T = x["input_ids"].shape[1]
    good = all(l in cap and tuple(cap[l].shape[1:]) == (T, hidden_size(model)) and torch.isfinite(cap[l].float()).all()
               for l in args.layers)
    print(f"activations: {len(cap)} of {len(args.layers)} layers captured, shape {tuple(cap[args.layers[0]].shape)}, "
          f"norms at first/last layer {cap[args.layers[0]].float().norm(dim=-1).mean():.1f} / "
          f"{cap[args.layers[-1]].float().norm(dim=-1).mean():.1f}")
    ok["activations at every layer"] = good

    content = {"no-reasoning answers are letters", "reasoning closes and answer parses"}
    for k, v in ok.items():
        print(("PASS " if v else ("not enforced " if args.structural_only and k in content else "FAIL ")) + k)
    sys.exit(0 if all(v or (args.structural_only and k in content) for k, v in ok.items()) else 1)


if __name__ == "__main__":
    main()
