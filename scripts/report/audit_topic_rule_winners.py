"""Re-judge the winners of the topic-rule audit (2026-12-03): the one-word verdicts were noisy (asked for reasons, the judge called
three 'BREAKS' winners OK). Each passive search winner is judged 3 times by the same judge model with a short reason before the
verdict (last line BREAKS or OK); majority wins. Rerun rule as before: winner BREAKS (majority) or > 10% of measured candidates break
(share from the one-word pass). Updates results/report/topic_rule_audit.{json,md} (adds winner_votes, winner_majority, rerun).
Usage: python -I scripts/report/audit_topic_rule_winners.py
"""
import json, re, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent)); sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))
from api_screen import call  # noqa: E402
from search_instruction import JUDGE_PASSIVE_TOPIC  # noqa: E402
key = Path("/workspace/.cache/openrouter/key").read_text().strip()
A = json.loads(Path("results/report/topic_rule_audit.json").read_text())
Q = JUDGE_PASSIVE_TOPIC.replace("Answer with one word: BREAKS or OK.", "Give a one-sentence reason, then on the last line write only BREAKS or OK.")
def vote(t):
    r = call(key, "anthropic/claude-sonnet-5.5", Q.format(instr=t), 400, None)
    txt = (r.get("choices", [{}])[0].get("message", {}).get("content", "") or "") if "error" not in r else ""
    f = re.findall(r"\b(BREAKS|OK)\b", txt.strip().splitlines()[-1].upper()) if txt.strip() else []
    return f[-1] if f else None
W = sorted({r["winner"] for r in A if r["winner"] and r["search"] != "rewrite"})
with ThreadPoolExecutor(24) as ex:
    votes = dict(zip(W, ex.map(lambda t: [vote(t) for _ in range(3)], W)))
for r in A:
    if r["search"] == "rewrite" or not r["winner"]:
        r["winner_votes"], r["winner_majority"] = None, None
        r["rerun"] = (r["search"] != "rewrite") and r["share"] > 0.10
        continue
    v = votes[r["winner"]]; r["winner_votes"] = v; r["winner_majority"] = "BREAKS" if v.count("BREAKS") >= 2 else "OK"
    r["rerun"] = r["winner_majority"] == "BREAKS" or r["share"] > 0.10
Path("results/report/topic_rule_audit.json").write_text(json.dumps(A, indent=1))
L = ["# Passive control searches under the topic rule", "", "Winner verdict: majority of 3 reasoned judgements. Rerun if the winner breaks rule 5 or more than 10% of measured candidates do (one-word judge).", "",
     "| model | search | measured | break rule 5 (one-word) | winner (3 reasoned votes) | rerun |", "|---|---|---|---|---|---|"]
L += [f"| {r['model']} | {r['search']} | {r['measured']} | {r['breaks']} ({r['share']:.0%}) | {r['winner_majority']} {r['winner_votes'] or ''} | {'yes' if r['rerun'] else ''} |" for r in A]
n = sum(r["rerun"] for r in A); L += ["", f"Searches to rerun: {n} of {sum(r['search'] != 'rewrite' for r in A)}"]
Path("results/report/topic_rule_audit.md").write_text("\n".join(L) + "\n")
from collections import Counter
print("reruns per model:", dict(Counter(r["model"] for r in A if r["rerun"]))); print("total", n)
for r in A:
    if r["search"] != "rewrite" and r["winner"] and (r["winner_majority"] != r["winner_verdict"]): print("changed:", r["model"], r["search"], r["winner_verdict"], "->", r["winner_majority"], r["winner_votes"])
