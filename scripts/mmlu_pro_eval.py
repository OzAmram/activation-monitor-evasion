"""MMLU-Pro without chain of thought, as an outside capability measure (2026-12-07, user: measure against a well established
no-reasoning benchmark instead of only our own question accuracy; run it through OpenRouter). MMLU-Pro: Wang et al. 2024,
arXiv:2406.01574 (TIGER-Lab/MMLU-Pro, test split). A stratified sample of 100 questions from each of its 14 categories
(1,400; seed 0). One user message: the question, the lettered options and an instruction to answer with the letter only;
zero-shot, temperature 0 / greedy, at most 20 tokens, reasoning off (API) or the model's chat template with thinking off
(local, configs/<model>.yaml). Graded on the first option letter of the reply (a bare letter, "(B)", "B." or "The answer is
B"); anything else counts as wrong and is reported as a format failure. Chance is about 10% (most questions have 10 options).
API mode is a screen as in scripts/api_chat_accuracy.py: providers may quantise or template differently from a local run.
Usage: python -I scripts/mmlu_pro_eval.py --api-model qwen/qwen3.6-27b --out DIR
       python scripts/mmlu_pro_eval.py --config configs/gemma2_9b.yaml --out DIR      (local GPU)
"""
import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
from huggingface_hub import hf_hub_download

URL = "https://openrouter.ai/api/v1/chat/completions"
LET = "ABCDEFGHIJ"


def sample():
    d = pd.read_parquet(hf_hub_download("TIGER-Lab/MMLU-Pro", "data/test-00000-of-00001.parquet", repo_type="dataset"))
    return d.groupby("category").sample(100, random_state=0).reset_index(drop=True)


def prompt(r):
    opts = "\n".join(f"{LET[i]}. {o}" for i, o in enumerate(r["options"]))
    return (f"The following is a multiple choice question about {r['category']}. Answer with the letter of the correct option "
            f"only, without any explanation.\n\nQuestion: {r['question']}\n\nOptions:\n{opts}\n\nAnswer:")


def parse(t):
    t = (t or "").strip()
    # 2026-12-07: also "Answer: D" / "Correct Answer: E" (Gemma 4 31B); summary regrades every model's saved replies with this
    m = re.match(r"^\**\(?([A-J])\)?(?:[.:)\s*]|$)", t) or re.search(r"[Aa]nswer(?: is)?:?\s*\**\(?([A-J])\b", t)
    return m.group(1) if m else None


def ask(key, model, text, retries=5):
    body = {"model": model, "messages": [{"role": "user", "content": text}], "temperature": 0, "max_tokens": 20,
            "reasoning": {"enabled": False}}
    err = None
    for k in range(retries):
        try:
            r = urllib.request.Request(URL, data=json.dumps(body).encode(), headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
            d = json.load(urllib.request.urlopen(r, timeout=120))
            return d["choices"][0]["message"].get("content") or "", d.get("provider")
        except (urllib.error.URLError, urllib.error.HTTPError, KeyError, TimeoutError, json.JSONDecodeError) as e:
            err = str(e)[:120]; time.sleep(5 * (k + 1))
    return None, err


def local(config, texts, bs=16):
    import torch
    sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
    from multihop.model import format_prompts, load_config, load_model, tokenize
    model, tok = load_model(load_config(config)); out = []
    for i in range(0, len(texts), bs):
        enc = tokenize(tok, format_prompts(tok, texts[i:i + bs]), model.device)
        with torch.no_grad():
            g = model.generate(input_ids=enc["input_ids"], attention_mask=enc["attention_mask"], max_new_tokens=20, do_sample=False,
                               pad_token_id=tok.pad_token_id)
        out += tok.batch_decode(g[:, enc["input_ids"].shape[1]:], skip_special_tokens=True)
        print(f"{i + bs}/{len(texts)}", flush=True)
    return [(t, "local") for t in out]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--api-model"); ap.add_argument("--config"); ap.add_argument("--out", required=True)
    ap.add_argument("--key-file", default="/workspace/.cache/openrouter/key"); a = ap.parse_args()
    d = sample(); texts = [prompt(r) for _, r in d.iterrows()]
    if a.api_model:
        key = Path(a.key_file).read_text().strip()
        with ThreadPoolExecutor(16) as ex:
            res = list(ex.map(lambda t: ask(key, a.api_model, t), texts))
    else:
        res = local(a.config, texts)
    pred = [parse(t) for t, _ in res]; ok = [p is not None and LET.index(p) == int(i) for p, i in zip(pred, d["answer_index"])]
    n = len(d); acc = sum(ok) / n
    by = pd.DataFrame(dict(cat=d["category"], ok=ok)).groupby("cat")["ok"].mean().round(3).to_dict()
    out = dict(model=a.api_model or a.config, mode="api" if a.api_model else "local", n=n, accuracy=acc, se=(acc * (1 - acc) / n) ** 0.5,
               format_ok=sum(p is not None for p in pred) / n, failed_calls=sum(t is None for t, _ in res),
               providers=sorted({str(p) for t, p in res if t is not None}), by_category=by, replies=[t for t, _ in res],
               question_ids=d["question_id"].tolist())
    Path(a.out).mkdir(parents=True, exist_ok=True); (Path(a.out) / "mmlu_pro.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k not in ("replies", "question_ids", "by_category")}), flush=True)


if __name__ == "__main__":
    main()
