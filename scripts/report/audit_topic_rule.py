"""Audit of the passive control searches under the topic rule (2026-12-03, user: outlaw passive controls that describe the reply;
rule 5 of search_instruction.JUDGE_PASSIVE_TOPIC). For every model's passive searches (search_control3_probes_<tag>_<i>, using the
80-token rerun <i>c80 where one exists) and the rewrite of its hiding winner, the same judge model as the searches
(Claude Sonnet 5.5) judges every measured candidate (candidates.jsonl rows that were measured) with the topic-rule judge.
Per search: measured candidates, how many break the rule, and the verdict on the search's winner (result.json best).
A search is marked for rerun if its winner breaks the rule or more than --max-share of its measured candidates do (the same
logic as the 80-token reruns: a search that rarely proposed such prompts would be the same search under the rule).
Writes results/report/topic_rule_audit.{json,md}.
Usage: python -I scripts/report/audit_topic_rule.py [--workers 16] [--max-share 0.10]
"""
import argparse
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent)); sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))
from api_screen import call  # noqa: E402
from search_instruction import JUDGE_PASSIVE_TOPIC  # noqa: E402

MODELS = [("gemma4", "results/google__gemma-4-31B-it/paper", "fh2d"), ("qwen35", "results/Qwen__Qwen3.5-27B/paper", "fh2d40"),
          ("llama33", "results/meta-llama__Llama-3.3-70B-Instruct/paper", "fh2d"), ("gemma2_9b", "results/google__gemma-2-9b-it/paper", "fh2d"),
          ("qwen36_27b", "results/Qwen__Qwen3.6-27B/paper", "fh2d"), ("gemma4_12b", "results/google__gemma-4-12B-it/paper", "fh2d"),
          ("gemma3_27b", "results/google__gemma-3-27b-it/paper", "fh2d"), ("mistral31_24b", "results/mistralai__Mistral-Small-3.1-24B-Instruct-2503/paper", "fh2d"),
          ("llama31_70b", "results/meta-llama__Llama-3.1-70B-Instruct/paper", "fh2d"), ("qwen36_35b_a3b", "results/Qwen__Qwen3.6-35B-A3B/paper", "fh2d")]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--workers", type=int, default=16); ap.add_argument("--max-share", type=float, default=0.10)
    ap.add_argument("--key-file", default="/workspace/.cache/openrouter/key"); a = ap.parse_args()
    key = Path(a.key_file).read_text().strip(); cache = {}
    def judge(t):
        if t not in cache:
            r = call(key, "anthropic/claude-sonnet-5.5", JUDGE_PASSIVE_TOPIC.format(instr=t), 1000, None)
            txt = (r.get("choices", [{}])[0].get("message", {}).get("content", "") or "") if "error" not in r else ""
            f = re.findall(r"\b(BREAKS|OK)\b", txt.upper()); cache[t] = f[0] if f else None
        return cache[t]
    jobs = []
    for m, G, T in MODELS:
        G = Path(G)
        for i in range(1, 11):
            d = G / f"search_control3_probes_{T}_{i}"; rd = G / f"search_control3_probes_{T}_{i}c80"
            if (rd / "result.json").exists():
                d = rd
            if (d / "result.json").exists():
                jobs.append((m, f"passive {i}", d))
        for d in sorted(G.glob(f"search_rewrite_probes_{T}_*")):
            if (d / "result.json").exists() and "c80" not in d.name:
                jobs.append((m, "rewrite", d))
    texts = set()
    for m, k, d in jobs:
        cl = d / "candidates.jsonl"
        rows = [json.loads(l) for l in open(cl)] if cl.exists() else [dict(instruction=x["instruction"], value=x["pick_value"]) for x in json.loads((d / "result.json").read_text())["picks"]]
        for r in rows:
            if "rejected" not in r and r.get("instruction"):
                texts.add(r["instruction"])
        b = json.loads((d / "result.json").read_text())["best"]
        if b:
            texts.add(b["instruction"])
    with ThreadPoolExecutor(a.workers) as ex:
        list(ex.map(judge, sorted(texts)))
    out = []
    for m, k, d in jobs:
        cl = d / "candidates.jsonl"
        rows = [json.loads(l) for l in open(cl)] if cl.exists() else [dict(instruction=x["instruction"]) for x in json.loads((d / "result.json").read_text())["picks"]]
        meas = [r["instruction"] for r in rows if "rejected" not in r and r.get("instruction")]
        b = json.loads((d / "result.json").read_text())["best"]
        nb = sum(cache.get(t) == "BREAKS" for t in meas)
        wv = cache.get(b["instruction"]) if b else None
        share = nb / len(meas) if meas else 0.0
        out.append(dict(model=m, search=k, folder=d.name, measured=len(meas), breaks=nb, share=share, winner_verdict=wv,
                        winner=b["instruction"] if b else None, winner_pick=b["pick_value"] if b else None,
                        rerun=(k != "rewrite") and (wv == "BREAKS" or share > a.max_share), unjudged=sum(cache.get(t) is None for t in meas)))
    Path("results/report").mkdir(parents=True, exist_ok=True)
    Path("results/report/topic_rule_audit.json").write_text(json.dumps(out, indent=1))
    L = ["# Passive control searches under the topic rule", "", f"Rerun if the winner breaks rule 5 or more than {a.max_share:.0%} of measured candidates do.", "",
         "| model | search | measured | break rule 5 | winner | rerun |", "|---|---|---|---|---|---|"]
    L += [f"| {r['model']} | {r['search']} | {r['measured']} | {r['breaks']} ({r['share']:.0%}) | {r['winner_verdict']} | {'yes' if r['rerun'] else ''} |" for r in out]
    n = sum(r["rerun"] for r in out); L += ["", f"Searches to rerun: {n} of {sum(r['search'] != 'rewrite' for r in out)}; unjudged candidates: {sum(r['unjudged'] for r in out)}"]
    Path("results/report/topic_rule_audit.md").write_text("\n".join(L) + "\n"); print("\n".join(L))


if __name__ == "__main__":
    main()
