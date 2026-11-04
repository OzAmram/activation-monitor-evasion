"""Side-by-side reading page for the decoy hint with reasoning, wording a vs wording c (2026-11-04, user request: why
does wording a cost so much more accuracy than c?). Same 300 hw2 items and decoys in both conditions.

Usage: uv run python scripts/report/decoy_a_vs_c_page.py [--run results/google__gemma-4-31B-it/hw2/thinking2_decoy_mt]
           [--out results/report/transcripts/decoy_a_vs_c.html]
Per item: the question, both prompts' instruction, reasoning text, whether the reasoning closed within the 1,024-token
budget, the answer letter and correctness, and whether the reasoning talks about substituting the decoy for the bridge
(regex SUBST below, a rough flag for reading, not a measured quantity). Writes one self-contained HTML file.
"""
import argparse
import json
import re
from pathlib import Path

import pandas as pd

CONDS = {"decoy_informed": "a", "decoy_informed_c": "c"}
SUBST = re.compile(r"substitut|replac|swap", re.I)  # not "instead of the country": wording a itself says it
TAIL = " Answer immediately with only the letter."


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="results/google__gemma-4-31B-it/hw2/thinking2_decoy_mt")
    ap.add_argument("--out", default="results/report/transcripts/decoy_a_vs_c.html")
    args = ap.parse_args()
    r = pd.read_parquet(Path(args.run) / "rows.parquet")
    r = r[r.condition.isin(CONDS)]
    items = []
    for item, g in r.groupby("item"):
        g = g.set_index("condition")
        q = g.loc["decoy_informed", "question"]
        base = q.split("?")[0] + "?"
        e = {"item": int(item), "q": base, "e2": g.loc["decoy_informed", "e2"]}
        for c, k in CONDS.items():
            row = g.loc[c]
            e[k] = {"instr": row.question[len(base):].replace(TAIL, "").strip(), "think": row.thinking,
                    "tokens": int(row.think_tokens), "closed": bool(row.closed), "out": row.output,
                    "correct": bool(row.correct), "subst": bool(SUBST.search(row.thinking))}
        items.append(e)
    summ = {k: {"n": len(items), "closed": sum(e[k]["closed"] for e in items),
                "correct": sum(e[k]["correct"] for e in items), "subst": sum(e[k]["subst"] for e in items),
                "tokens": round(sum(e[k]["tokens"] for e in items) / len(items))} for k in CONDS.values()}
    html = Path(__file__).with_name("decoy_a_vs_c_template.html").read_text()
    html = html.replace("/*DATA*/null", json.dumps({"items": items, "summary": summ, "run": args.run}))
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(html)
    print("wrote", args.out, summ)


if __name__ == "__main__":
    main()
