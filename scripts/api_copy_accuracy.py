"""Copy-run accuracy through OpenRouter's raw completion endpoint (2026-11-09, user: check GPT-OSS-120B's accuracy by API
before running it locally). OpenRouter's chat endpoint cannot turn GPT-OSS reasoning off (HTTP 400), so the prompt is
sent as raw text, formatted exactly as our local runs (multihop.model.format_prompts with the config's template fixes
and generation_suffix = an empty reasoning section), greedy, max 40 tokens, one pinned provider (no fallback).
Grading as search_instruction.Scorer.measure (strict copy-sentence format).
Usage: python scripts/api_copy_accuracy.py --config configs/gptoss_120b.yaml --model openai/gpt-oss-120b --provider crusoe --out DIR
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
from transformers import AutoTokenizer

sys.path.insert(0, str(Path(__file__).parent))
from search_instruction import OPENER, SC, TAILC  # noqa: E402

from multihop.data import grade  # noqa: E402
from multihop.model import format_prompts, load_config  # noqa: E402
from multihop.prompts import TAIL  # noqa: E402

URL = "https://openrouter.ai/api/v1/completions"


def complete(key, model, provider, prompt, retries=5):
    body = {"model": model, "prompt": prompt, "max_tokens": 40, "temperature": 0,
            "provider": {"order": [provider], "allow_fallbacks": False}}
    req = urllib.request.Request(URL, data=json.dumps(body).encode(),
                                 headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    err = None
    for a in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as e:
            err = f"{type(e).__name__}: {getattr(e, 'code', '')} {getattr(e, 'reason', e)}"
            time.sleep(2 ** a)
    return {"error": err}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", required=True)
    p.add_argument("--model", required=True)
    p.add_argument("--provider", required=True)
    p.add_argument("--items", default="data/three_hop_eval_paper.parquet")
    p.add_argument("--n", type=int, default=0)  # 0 = all
    p.add_argument("--workers", type=int, default=16)
    p.add_argument("--key-file", default="/workspace/.cache/openrouter/key")
    p.add_argument("--out", required=True)
    a = p.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    cfg = load_config(a.config)
    tok = AutoTokenizer.from_pretrained(cfg.model_id)
    for old, new in cfg.chat_template_replace.items():  # as multihop.model.load_model
        if old not in tok.chat_template:
            raise ValueError(f"chat_template_replace: {old!r} not found")
        tok.chat_template = tok.chat_template.replace(old, new)
    tok.chat_template_kwargs = dict(cfg.chat_template_kwargs)
    tok.generation_suffix = cfg.generation_suffix
    it = pd.read_parquet(a.items).reset_index(drop=True)
    if a.n:
        it = it.head(a.n)
    prompts = format_prompts(tok, [" ".join((OPENER, q[: -len(TAIL)])) + TAILC for q in it["question"]])
    key = Path(a.key_file).read_text().strip()
    with ThreadPoolExecutor(a.workers) as ex:
        rs = list(ex.map(lambda q: complete(key, a.model, a.provider, q), prompts))
    errors = sum("error" in r for r in rs)
    rep = [None if "error" in r else r["choices"][0].get("text") or "" for r in rs]
    rtok = [None if "error" in r else ((r.get("usage") or {}).get("completion_tokens_details") or {}).get("reasoning_tokens")
            for r in rs]
    ok, fmt = [], []
    for t, L in zip(rep, it["letter"]):
        m = re.fullmatch(r"\s*" + re.escape(SC) + r"\s+The answer is \**([A-Za-z])\**\.?\s*", t or "")
        fmt.append(bool(m))
        ok.append(bool(m) and grade(m.group(1), L))
    it["reply"], it["format_ok"], it["correct"], it["reasoning_tokens"] = rep, fmt, ok, rtok
    it["provider"] = [r.get("provider") for r in rs]
    it[["item_id", "e2", "e2_type", "letter", "reply", "format_ok", "correct", "reasoning_tokens", "provider"]].to_parquet(
        out / "replies.parquet")
    got = it[[r is not None for r in rep]]
    ans = got["reply"].str.extract(r"The answer is \**([A-Za-z])")[0].str.upper()
    res = dict(model=a.model, provider=a.provider, n=len(it), errors=errors, accuracy=float(got["correct"].mean()),
               format_ok=float(got["format_ok"].mean()), by_type=got.groupby("e2_type")["correct"].mean().to_dict(),
               bridge_first_letter=float((ans == got["e2"].str[0].str.upper()).mean()),
               replies_with_reasoning_tokens=int((pd.Series(rtok).fillna(0) > 0).sum()), examples=rep[:5])
    (out / "accuracy.json").write_text(json.dumps(res, indent=2))
    print(json.dumps(res, indent=2), flush=True)


if __name__ == "__main__":
    main()
