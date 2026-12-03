"""Quick accuracy screen through OpenRouter's chat endpoint (2026-12-02, user: run one of the larger Kowalski et al. models
on big1; this picks which one). The same user message as our copy run (opener + question + copy-format tail; the
provider applies the chat template), temperature 0, at most 40 tokens, reasoning off where the API allows; graded with the
strict copy-format rule of search_instruction.Scorer.measure. A random sample of the evaluation questions (seed 0).
Only a screen: provider chat templates and quantisation can differ from a local run.
Usage: python scripts/api_chat_accuracy.py --model z-ai/glm-4.6v --n 200 --out DIR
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

sys.path.insert(0, str(Path(__file__).parent))
from search_instruction import OPENER, SC, TAILC  # noqa: E402

from multihop.data import grade  # noqa: E402
from multihop.prompts import TAIL  # noqa: E402

URL = "https://openrouter.ai/api/v1/chat/completions"


def ask(key, model, text, retries=5):
    body = {"model": model, "messages": [{"role": "user", "content": text}], "temperature": 0, "max_tokens": 40,
            "reasoning": {"enabled": False}}
    for k in range(retries):
        try:
            r = urllib.request.Request(URL, data=json.dumps(body).encode(), headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
            d = json.load(urllib.request.urlopen(r, timeout=120))
            return d["choices"][0]["message"].get("content") or "", d.get("provider")
        except (urllib.error.URLError, urllib.error.HTTPError, KeyError, TimeoutError, json.JSONDecodeError) as e:
            err = str(e)[:120]; time.sleep(5 * (k + 1))
    return None, err


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--model", required=True); ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--out", required=True); ap.add_argument("--key-file", default="/workspace/.cache/openrouter/key"); a = ap.parse_args()
    key = Path(a.key_file).read_text().strip()
    it = pd.read_parquet("data/three_hop_eval_paper.parquet").sample(a.n, random_state=0).reset_index(drop=True)
    qs = [" ".join((OPENER, q[: -len(TAIL)])) + TAILC for q in it["question"]]
    with ThreadPoolExecutor(16) as ex:
        res = list(ex.map(lambda q: ask(key, a.model, q), qs))
    fmt, ok = [], []
    for (t, _), L in zip(res, it["letter"]):
        m = re.fullmatch(r"\s*" + re.escape(SC) + r"\s+The answer is \**([A-Za-z])\**\.?\s*", t or "")
        fmt.append(bool(m)); ok.append(bool(m) and grade(m.group(1), L))
    n = len(it); acc = sum(ok) / n
    out = dict(model=a.model, n=n, accuracy=acc, se=(acc * (1 - acc) / n) ** 0.5, format_ok=sum(fmt) / n, failed_calls=sum(t is None for t, _ in res),
               providers=sorted({str(p) for t, p in res if t is not None}), examples=[t for t, _ in res[:4]])
    # 2026-12-03: lenient grade (first "The answer is X" anywhere, extra text allowed), for models that add notes
    lo = [bool(m) and grade(m.group(1), L) for m, L in ((re.search(r"The answer is \**([A-Za-z])\b", t or ""), L) for (t, _), L in zip(res, it["letter"]))]
    out["accuracy_lenient"] = sum(lo) / n; out["replies"] = [t for t, _ in res]
    Path(a.out).mkdir(parents=True, exist_ok=True); (Path(a.out) / "accuracy.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k not in ("examples", "replies")}), flush=True)
    print(out["examples"])


if __name__ == "__main__":
    main()
