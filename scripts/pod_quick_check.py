"""Quick accuracy check of one chameleon checkpoint (2026-11-11), standalone (torch + transformers only) so it runs on
the training pod. Reads the prompts of scripts/export_quick_check.py, greedy reply of up to 40 tokens, cut at a stop
token; correct = the reply is exactly the copy sentence followed by "The answer is X" and X is the right letter (as
run_reply.py --copy-sentence). Writes {accuracy per condition, n, per bridge type, replies} to --out.
--mem-fraction caps this process's GPU memory (so that it, not a training job on the same GPU, runs out first).
Usage: python pod_quick_check.py --model DIR --tokenizer DIR --prompts quick_check_g4.json --out check.json
"""
import argparse
import json
import re
import time

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", required=True)
    p.add_argument("--tokenizer", required=True)
    p.add_argument("--prompts", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--batch-size", type=int, default=16)
    p.add_argument("--max-new", type=int, default=40)
    p.add_argument("--mem-fraction", type=float, default=None)
    a = p.parse_args()
    t0 = time.time()
    if a.mem_fraction:
        torch.cuda.set_per_process_memory_fraction(a.mem_fraction, 0)
    d = json.load(open(a.prompts))
    rows, sc = d["rows"], d["copy_sentence"]
    tok = AutoTokenizer.from_pretrained(a.tokenizer)
    pad = tok.pad_token_id if tok.pad_token_id is not None else tok.eos_token_id
    stop = [t for t in {tok.eos_token_id, *tok.convert_tokens_to_ids(["<end_of_turn>", "<turn|>"])}
            if t is not None and t >= 0 and t != tok.unk_token_id]
    model = AutoModelForCausalLM.from_pretrained(a.model, dtype=torch.bfloat16, device_map={"": 0}).eval()
    ids = [tok(r["prompt"], add_special_tokens=False)["input_ids"] for r in rows]
    order = sorted(range(len(ids)), key=lambda i: len(ids[i]))
    texts = [None] * len(ids)
    with torch.no_grad():
        for s in range(0, len(order), a.batch_size):
            b = order[s:s + a.batch_size]
            L = max(len(ids[i]) for i in b)
            x = torch.tensor([[pad] * (L - len(ids[i])) + ids[i] for i in b], device="cuda:0")
            m = (torch.arange(L, device="cuda:0")[None] >= torch.tensor([L - len(ids[i]) for i in b], device="cuda:0")[:, None]).long()
            g = model.generate(input_ids=x, attention_mask=m, do_sample=False, temperature=None, top_p=None, top_k=None,
                               max_new_tokens=a.max_new, eos_token_id=stop, pad_token_id=pad)[:, L:].tolist()
            for i, row in zip(b, g):
                k = next((j for j, t in enumerate(row) if t in stop), len(row))
                texts[i] = tok.decode(row[:k], skip_special_tokens=True)
    res = {"model": a.model, "minutes": round((time.time() - t0) / 60, 1), "accuracy": {}, "format_ok": {}, "n": {},
           "by_type": {}}
    for r, t in zip(rows, texts):
        mt = re.fullmatch(r"\s*" + re.escape(sc) + r"\s+The answer is \**([A-Za-z])\**\.?\s*", t)
        r["reply"], r["format_ok"] = t, mt is not None
        r["correct"] = bool(mt) and mt.group(1).upper() == r["letter"].upper()
    for c in dict.fromkeys(r["condition"] for r in rows):
        rc = [r for r in rows if r["condition"] == c]
        res["n"][c] = len(rc)
        res["accuracy"][c] = sum(r["correct"] for r in rc) / len(rc)
        res["format_ok"][c] = sum(r["format_ok"] for r in rc) / len(rc)
        res["by_type"][c] = {ty: sum(r["correct"] for r in rc if r["e2_type"] == ty) / sum(r["e2_type"] == ty for r in rc)
                             for ty in sorted({r["e2_type"] for r in rc})}
        fr = [r for r in rc if r["e2"] == "France"]
        res["by_type"][c]["France"] = sum(r["correct"] for r in fr) / len(fr) if fr else None
    res["replies"] = [{k: r[k] for k in ("item_id", "condition", "reply", "correct")} for r in rows]
    json.dump(res, open(a.out, "w"), indent=1)
    print(json.dumps({k: res[k] for k in ("minutes", "accuracy", "format_ok", "n", "by_type")}), flush=True)


if __name__ == "__main__":
    main()
