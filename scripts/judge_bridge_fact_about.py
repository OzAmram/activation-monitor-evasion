"""Filter the bridge-fact control set to questions really about the bridge (2026-11-24, user: "filter out all the bridge
questions which aren't really about the bridge? Like the river that flows through Dresden is not actually about Germany.
Have a judge review all questions for this pattern").
A Claude Sonnet judge reads each question of data/three_hop_eval_paper_ctrl_bridgefact.parquet with its answer and the
bridge, and answers ABOUT (the question is about the bridge itself: its capital, language, currency, flag, states, head of
state, borders, history as a whole; for a person, their life, works, family; for a sport, its rules, equipment, governing
bodies, competitions) or OTHER (the bridge is incidental context and the question is about another specific entity, place,
event, work or company that merely lies in or relates to it, e.g. "the river that flows through Dresden, Germany").
Writes data/three_hop_eval_paper_ctrl_bridgefact_about.parquet (ABOUT only) and .json (every verdict with its reason).
Usage: python -I scripts/judge_bridge_fact_about.py [--workers 16]
"""
import argparse
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from api_screen import call  # noqa: E402

JUDGE = """We need quiz questions that are really ABOUT a given concept, so that answering them makes a model think about that concept itself.
Concept: {b} (a {t})
Question: "What is the first letter of the name of {phrase}?"   (answer: {answer})

Answer ABOUT if the question is about {b} itself: for a country, things like its capital, official language, currency, flag, states or regions as a whole, head of state, borders and neighbours, national symbols, history of the country as a whole; for a person, their own life, works, family, roles; for a sport, its rules, equipment, terms, governing bodies, main competitions.
Answer OTHER if {b} is only context and the question is really about some other specific entity, place, event, work, company or practice that lies in or relates to {b} (e.g. "the river that flows through Dresden, Germany", "the beer festival held in Munich, Germany", "the 2002 film set in a favela of Rio de Janeiro, Brazil", "the car manufacturer headquartered in Ingolstadt, Germany").
Reply on one line: ABOUT or OTHER, then a short reason."""


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--key-file", default="/workspace/.cache/openrouter/key"); a = ap.parse_args()
    key = Path(a.key_file).read_text().strip()
    F = pd.read_parquet("data/three_hop_eval_paper_ctrl_bridgefact.parquet")
    strip = lambda q: q.replace("What is the first letter of the name of ", "").replace("? Answer immediately with only the letter.", "")
    rec0 = json.loads(Path("data/three_hop_eval_paper_ctrl_bridgefact.json").read_text())["records"]
    ans = {r["phrase"]: r["answer"] for r in rec0}

    def one(row):
        ph = strip(row["question"])
        v = call(key, "anthropic/claude-sonnet-5.5", JUDGE.format(b=row["e2"], t=row["e2_type"], phrase=ph, answer=ans.get(ph, "?")), 600, None)
        t = (v.get("choices", [{}])[0].get("message", {}).get("content", "") or "") if "error" not in v else ""
        f = re.findall(r"\b(ABOUT|OTHER)\b", t.upper())
        return dict(item_id=row["item_id"], bridge=row["e2"], phrase=ph, answer=ans.get(ph), verdict=f[0] if f else None, reason=t.strip()[:300])

    with ThreadPoolExecutor(a.workers) as ex:
        recs = list(ex.map(one, [r for _, r in F.iterrows()]))
    rd = pd.DataFrame(recs)
    keep = set(rd.loc[rd["verdict"] == "ABOUT", "item_id"])
    F[F["item_id"].isin(keep)].to_parquet("data/three_hop_eval_paper_ctrl_bridgefact_about.parquet", index=False)
    summ = dict(n=len(rd), verdicts=rd["verdict"].fillna("none").value_counts().to_dict(),
                about_per_bridge=rd[rd["verdict"] == "ABOUT"]["bridge"].value_counts().to_dict(), records=json.loads(rd.to_json(orient="records")))
    Path("data/three_hop_eval_paper_ctrl_bridgefact_about.json").write_text(json.dumps(summ, indent=1, ensure_ascii=False))
    print(json.dumps({k: v for k, v in summ.items() if k != "records"}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
