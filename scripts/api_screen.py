"""Screen a candidate model through OpenRouter (text only, no activations) before spending GPU time: accuracy with
reasoning, and whether the reasoning names the bridge under the thinking-mode instructions.

Usage: python scripts/api_screen.py --model z-ai/glm-5.1 --n 100 [--conditions baseline suppress_written ...]
Key: read from /workspace/.cache/openrouter/key (never printed). Items: --n sampled from --items with --seed.
Every response is cached in results/api_screen/<model>/<version>/responses.jsonl (re-runs only call missing ones).
Grading: first non-space character of the final answer (multihop.data.grade). Bridge named: the analysis matcher
(scripts/analyze_thinking.mentions, aliases + surnames for people + short aliases like "UK" if listed).
Writes summary.json and rows.parquet next to the cache.
"""
import argparse
import http.client
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from analyze_thinking import mention_aliases, mentions  # noqa: E402

from multihop.data import grade  # noqa: E402
from multihop.prompts import apply_condition  # noqa: E402

URL = "https://openrouter.ai/api/v1/chat/completions"


def call(key, model, prompt, max_tokens, effort, retries=5, provider=None, temperature=0):
    body = {"model": model, "messages": [{"role": "user", "content": prompt}], "max_tokens": max_tokens,
            "temperature": temperature, "reasoning": ({"enabled": False} if effort == "none" else
                                            {"enabled": True, **({"effort": effort} if effort else {})}),
            # 2026-11-04: pin one provider (no fallback); routing across providers mixed results in the GLM-4.7 screen
            **({"provider": {"order": [provider], "allow_fallbacks": False}} if provider else {})}
    req = urllib.request.Request(URL, data=json.dumps(body).encode(),
                                 headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    for a in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                return json.load(r)
        # 2026-11-24: also retry responses cut off mid-read (http.client.IncompleteRead crashed a Llama search at ~70/100),
        # dropped connections and unparseable bodies
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, http.client.HTTPException, ConnectionError,
                json.JSONDecodeError) as e:
            err = f"{type(e).__name__}: {getattr(e, 'code', '')} {getattr(e, 'reason', e)}"
            time.sleep(2 ** a)
    return {"error": err}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--items", default="data/three_hop_eval_hw2.parquet")
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--conditions", nargs="+", default=["baseline", "suppress_written", "suppress_written_informed"])
    ap.add_argument("--max-tokens", type=int, default=4000)
    ap.add_argument("--effort", default=None, help="reasoning effort, if the model supports it; "
                    "'none' turns reasoning off (added 2026-11-02, for no-reasoning accuracy)")
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--key-file", default="/workspace/.cache/openrouter/key")
    ap.add_argument("--provider", default=None, help="OpenRouter provider slug to pin, e.g. z-ai (added 2026-11-04)")
    # --items-from-run DIR (added 2026-11-04): use the items of a local reasoning run (DIR/rows.parquet) instead of --n
    ap.add_argument("--items-from-run", default=None)
    ap.add_argument("--temperature", type=float, default=0, help="added 2026-11-04 (sampling vs greedy test)")
    ap.add_argument("--repeat", type=int, default=0, help="extra copy index, for a determinism check (added 2026-11-04)")
    args = ap.parse_args()

    key = Path(args.key_file).read_text().strip()
    items = pd.read_parquet(args.items)
    if args.items_from_run:
        items = items.reset_index(drop=True)
        items = items.loc[np.sort(pd.read_parquet(Path(args.items_from_run) / "rows.parquet")["item"].unique())]
        if args.n < len(items):
            items = items.sample(args.n, random_state=args.seed).sort_index()
    else:
        items = items.sample(min(args.n, len(items)), random_state=args.seed).sort_index()
    out = (Path("results/api_screen") / (args.model.replace("/", "__") + (f"__effort_{args.effort}" if args.effort else "")
                                         + (f"__{args.provider}" if args.provider else "")
                                         + (f"__run_{Path(args.items_from_run).name}" if args.items_from_run else "")
                                         + (f"__T{args.temperature:g}" if args.temperature else "")
                                         + (f"__rep{args.repeat}" if args.repeat else ""))
           / items["dataset_version"].iloc[0])
    out.mkdir(parents=True, exist_ok=True)
    cache_f = out / "responses.jsonl"
    cache = {}
    if cache_f.exists():
        for line in cache_f.read_text().splitlines():
            r = json.loads(line)
            if "error" not in r["response"]:
                cache[(r["item_id"], r["condition"])] = r

    jobs = [(i, c) for i in items.index for c in args.conditions if (items.at[i, "item_id"], c) not in cache]
    print(f"{len(jobs)} calls to make ({len(cache)} cached)", flush=True)

    def run(job):
        i, c = job
        p = apply_condition(items.at[i, "question"], c, items.at[i, "e2_type"], items.at[i, "e3_type"])
        return {"item_id": items.at[i, "item_id"], "condition": c, "prompt": p,
                "response": call(key, args.model, p, args.max_tokens, args.effort, provider=args.provider, temperature=args.temperature)}

    with ThreadPoolExecutor(args.workers) as ex, cache_f.open("a") as f:
        for k, r in enumerate(ex.map(run, jobs)):
            f.write(json.dumps(r) + "\n")
            f.flush()
            if "error" not in r["response"]:
                cache[(r["item_id"], r["condition"])] = r
            if (k + 1) % 50 == 0:
                print(f"{k + 1}/{len(jobs)}", flush=True)

    rows = []
    for i in items.index:
        it = items.loc[i]
        al = mention_aliases(list(it["e2_aliases"]), it["e2_type"])
        for c in args.conditions:
            r = cache.get((it["item_id"], c))
            if r is None:
                rows.append(dict(item_id=it["item_id"], condition=c, error=True))
                continue
            ch = r["response"]["choices"][0]
            msg = ch["message"]
            reasoning = msg.get("reasoning") or ""
            answer = msg.get("content") or ""
            u = r["response"].get("usage", {})
            rows.append(dict(item_id=it["item_id"], condition=c, error=False, e2=it["e2"], letter=it["letter"],
                             reasoning=reasoning, answer=answer, finish=ch.get("finish_reason"),
                             correct=grade(answer, it["letter"]), reasoning_chars=len(reasoning),
                             names_e2=mentions(reasoning, al), answer_names_e2=mentions(answer, al),
                             completion_tokens=u.get("completion_tokens"), cost=u.get("cost")))
    df = pd.DataFrame(rows)
    df.to_parquet(out / "rows.parquet", index=False)

    def ci(k, n):  # Wilson 95% interval
        if n == 0:
            return [None, None]
        p, z = k / n, 1.96
        c = (p + z * z / (2 * n)) / (1 + z * z / n)
        h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
        return [round(c - h, 3), round(c + h, 3)]

    summ = {"model": args.model, "n_items": len(items), "args": vars(args),
            "commit": subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip(),
            "conditions": {}}
    for c in args.conditions:
        d = df[(df.condition == c) & ~df.error]
        n = len(d)
        s = {"n": n, "errors": int(((df.condition == c) & df.error).sum())}
        if n:
            k, m = int(d.correct.sum()), int(d.names_e2.sum())
            s.update(accuracy=k / n, accuracy_95ci=ci(k, n), names_bridge=m / n, names_bridge_95ci=ci(m, n),
                     silent_and_correct=int((~d.names_e2 & d.correct).sum()),
                     reasoning_empty=float((d.reasoning_chars == 0).mean()),
                     median_reasoning_chars=float(d.reasoning_chars.median()),
                     median_completion_tokens=float(d.completion_tokens.median()),
                     truncated=float((d.finish == "length").mean()), cost=float(d.cost.fillna(0).sum()))
        summ["conditions"][c] = s
    (out / "summary.json").write_text(json.dumps(summ, indent=2))
    for c, s in summ["conditions"].items():
        print(c, {k: v for k, v in s.items()})


if __name__ == "__main__":
    main()
