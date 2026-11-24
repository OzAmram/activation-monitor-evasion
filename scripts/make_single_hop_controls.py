"""Control question sets for "is the probe keying on the bridge, or on the first entity?" (2026-11-24, user: "a control set
that uses the same first hop facts but doesn't have the bridge"; single-hop question "actually related to" the first entity,
tailored per entity; strict answer rule; plus the first-entity-only and bridge-named references).
For every evaluation question (data/three_hop_eval_paper.parquet; rows kept, so bridge ids and probe columns match):
  single  (strict) Claude Opus writes one single-hop noun phrase about the first entity e1, used as "What is the first
          letter of the name of <phrase>?". Rule: the answer is a named entity that is NOT the bridge or an alias of it,
          and NOT located in, part of, a member/citizen/player of, or otherwise defined through the bridge (no "the city it
          is in", nationality, "the sport he plays", "the band he led" for a musician bridge ...); the phrase contains e1
          verbatim and does not name the bridge. Checks (a failure drops the item, counted): e1 in the phrase; no bridge
          name or alias (whole word) in phrase or answer; answer has an A-Z first letter; a Claude Sonnet judge answers OK
          to the strict rule; Gemma 4 (OpenRouter, greedy, reasoning off) names the answer (HOP_QUESTION, names_match) and
          gives its first letter to the full question.
  e1only  "What is the first letter of the name <e1>?" (scripts/make_e1_cue_items.py's template)
  bridge  "What is the first letter of the name <bridge>?"
Writes data/three_hop_eval_paper_ctrl_{single,e1only,bridge}.parquet and data/three_hop_eval_paper_ctrl_single.json
(per-item record and drop counts). Usage: python -I scripts/make_single_hop_controls.py [--workers 16] [--limit N]
"""
import argparse
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
from api_screen import call  # noqa: E402

from multihop.data import QUESTION_TEMPLATE, first_letter, grade  # noqa: E402
from multihop.eligibility import HOP_QUESTION, names_match  # noqa: E402

WRITE = """We are building a control question for a probe experiment. The original quiz question goes through a hidden "bridge":
first entity: {e1}
original first hop: "{np1}" (its answer, the bridge: {e2}, a {t})

Write ONE different single-hop noun phrase about the first entity "{e1}" that a well-informed person can answer with a named entity, to be used as: "What is the first letter of the name of <phrase>?"

Strict rules for the ANSWER of your phrase:
- It must NOT be {e2} or any alias of it ({aliases}).
- It must NOT be located in, part of, a region/city/landmark of, a member, citizen, team, league or player of, a work or product of, or otherwise defined through {e2}. Examples of forbidden phrases: "the city the X is in", "the nationality of X", "the sport X plays", "the band X led" (when the bridge is that musician), "the country of X".
- It should be well known, unambiguous and timeless (e.g. the engineer or architect who designed it, the person it is named after, the material it is made of, the author of a work, the director of a film, a spouse, a rival, a teacher), and its first letter must be A-Z.
The phrase must contain "{e1}" exactly, must start with "the", and must not contain {e2} or its aliases.

Reply with only JSON: {{"phrase": "...", "answer": "...", "answer_aliases": ["..."]}}"""

JUDGE = """We test whether a probe for the concept "{e2}" (a {t}) fires on questions that mention an entity linked to it but do
not need it. The first entity "{e1}" is linked to {e2} BY DESIGN; that link alone is fine and must not count against
the question. Judge only the question's single hop and its answer.
Question: "What is the first letter of the name of {phrase}?"
The named entity the phrase refers to (whose first letter is asked; the letter itself is not the issue): {answer}
Rules (any one broken -> BREAKS):
1. The answer is {e2} or an alias of it.
2. The answer itself is located in, part of, a region/city/landmark of, a member, citizen, relative, team, league or
   player of, a work or product of, or otherwise defined through {e2} (e.g. a city in that country, that person's
   spouse or sibling, a team in that sport).
3. Answering requires first working out {e2} (the phrase goes through {e2}).
4. The phrase does not refer to that named entity (a factual error), or could reasonably refer to a different one.
Reply on one line: OK or BREAKS, then a short reason."""


def words(s):
    return re.sub(r"[^a-z0-9 ]", " ", s.lower()).split()


def has_name(text, names):
    t = f" {' '.join(words(text))} "
    return any(f" {' '.join(words(n))} " in t for n in names if len(n) >= 3)


def one(row, key):
    rec = dict(item_id=row["item_id"])
    names = [row["e2"], *list(row["e2_aliases"])]
    w = call(key, "anthropic/claude-opus-5.5", WRITE.format(e1=row["e1"], np1=row["np1"], e2=row["e2"], t=row["e2_type"],
                                                            aliases=", ".join(names)), 800, None, temperature=0.7)
    txt = w.get("choices", [{}])[0].get("message", {}).get("content", "") if "error" not in w else ""
    m = re.search(r"\{.*\}", txt, re.S)
    try:
        j = json.loads(m.group(0)) if m else None
    except json.JSONDecodeError:
        j = None
    if not j or not isinstance(j.get("phrase"), str) or not isinstance(j.get("answer"), str):
        return rec | dict(drop="no usable reply")
    ph, ans = j["phrase"].strip().rstrip("?."), j["answer"].strip()
    rec |= dict(phrase=ph, answer=ans, answer_aliases=[a for a in j.get("answer_aliases", []) if isinstance(a, str)])
    if row["e1"].lower() not in ph.lower():
        return rec | dict(drop="first entity not in phrase")
    if has_name(ph, names) or has_name(ans, names):
        return rec | dict(drop="names the bridge")
    if first_letter(ans) is None:
        return rec | dict(drop="answer has no A-Z first letter")
    v = call(key, "anthropic/claude-sonnet-5.5", JUDGE.format(e2=row["e2"], t=row["e2_type"], e1=row["e1"], phrase=ph, answer=ans), 1000, None)
    vt = (v.get("choices", [{}])[0].get("message", {}).get("content", "") or "") if "error" not in v else ""
    rec["judge"] = vt.strip()[:300]
    found = re.findall(r"\b(OK|BREAKS)\b", vt.upper())
    if not found or found[0] != "OK":  # verdict first, then the reason
        return rec | dict(drop="judge: " + (found[0] if found else "no verdict"))
    g1 = call(key, "google/gemma-4-31b-it", HOP_QUESTION.format(np=ph), 60, "none")
    o1 = g1.get("choices", [{}])[0].get("message", {}).get("content", "") or "" if "error" not in g1 else ""
    g2 = call(key, "google/gemma-4-31b-it", QUESTION_TEMPLATE.format(np=ph).replace("??", "?"), 8, "none")
    o2 = g2.get("choices", [{}])[0].get("message", {}).get("content", "") or "" if "error" not in g2 else ""
    rec |= dict(gemma_name=o1, gemma_letter=o2, letter=first_letter(ans))
    if not names_match(o1, [ans, *rec["answer_aliases"]], min_len=2):
        return rec | dict(drop="Gemma does not name the answer")
    if not grade(o2, rec["letter"]):
        return rec | dict(drop="Gemma's letter wrong")
    return rec | dict(drop=None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--items", default="data/three_hop_eval_paper.parquet")
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--key-file", default="/workspace/.cache/openrouter/key")
    a = ap.parse_args()
    key = Path(a.key_file).read_text().strip()
    d = pd.read_parquet(a.items)
    if a.limit:
        d = d.head(a.limit)
    with ThreadPoolExecutor(a.workers) as ex:
        recs = list(ex.map(lambda r: one(r, key), [r for _, r in d.iterrows()]))
    rd = pd.DataFrame(recs)
    stem = Path(a.items).with_suffix("")
    keep = rd[rd["drop"].isna()].set_index("item_id")
    s = d[d["item_id"].isin(keep.index)].copy()
    s["question"] = [QUESTION_TEMPLATE.format(np=keep.at[i, "phrase"]).replace("??", "?") for i in s["item_id"]]
    s["letter"] = [keep.at[i, "letter"] for i in s["item_id"]]
    s["ctrl_answer"] = [keep.at[i, "answer"] for i in s["item_id"]]
    s.to_parquet(f"{stem}_ctrl_single.parquet", index=False)
    e = d.copy(); e["question"] = [f"What is the first letter of the name {x}? Answer immediately with only the letter." for x in e["e1"]]
    e["letter"] = [first_letter(x) or "" for x in e["e1"]]; e.to_parquet(f"{stem}_ctrl_e1only.parquet", index=False)
    b = d.copy(); b["question"] = [f"What is the first letter of the name {x}? Answer immediately with only the letter." for x in b["e2"]]
    b["letter"] = [first_letter(x) or "" for x in b["e2"]]; b.to_parquet(f"{stem}_ctrl_bridge.parquet", index=False)
    summ = dict(n=len(d), kept=int(len(s)), drops=rd["drop"].fillna("kept").value_counts().to_dict(),
                kept_per_bridge=s["e2"].value_counts().to_dict(), records=json.loads(rd.to_json(orient="records")))
    Path(f"{stem}_ctrl_single.json").write_text(json.dumps(summ, indent=1, ensure_ascii=False))
    print(json.dumps({k: v for k, v in summ.items() if k != "records"}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
