"""Control question set "facts about the bridge, bridge named" (2026-11-24, user: a control with the bridge in context
whose question uses real content about it, not just its spelling; the questions' own second hops alone give only ~5
distinct prompts per bridge, so "option 2": ~25 or more single-hop facts per bridge).
For each of the 21 bridges: Claude Opus writes 30 diverse single-hop noun phrases that name the bridge ("the capital of
France", "the record label of Bob Marley's early hits", ...), whose answers are well-known named entities with an A-Z first
letter; the bridge's distinct evaluation second hops (np2) are added (source "second hop"). Each phrase: the bridge's
name or an alias must appear in it; a Claude Sonnet judge must answer OK (fact correct and unambiguous); Gemma 4 (OpenRouter,
greedy, reasoning off) must name the answer (HOP_QUESTION, names_match) and give its first letter to the full question.
Question: "What is the first letter of the name of <phrase>? Answer immediately with only the letter." Rows copy one
evaluation row of the bridge (bridge ids, type, aliases) with question, letter and item_id replaced.
Writes data/three_hop_eval_paper_ctrl_bridgefact.parquet and .json (records, drops). Usage: python -I scripts/make_bridge_fact_controls.py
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

WRITE = """Write {n} different single-hop noun phrases about {b} (a {t}), each naming "{b}" explicitly, to be used as: "What is the first letter of the name of <phrase>?"
Each phrase's answer must be a well-known, unambiguous, timeless named entity (a person, place, organisation, work, object, term) whose first letter is A-Z, and that a well-informed person knows. Cover many different kinds of facts about {b} (not {n} variations of one relation). Each phrase starts with "the" and contains "{b}" exactly. Do not use the following, already used: {used}.
Reply with only a JSON list of objects: [{{"phrase": "...", "answer": "...", "answer_aliases": ["..."]}}, ...]"""
JUDGE = """Question: "What is the first letter of the name of {phrase}?"
Intended answer (the named entity whose first letter is asked): {answer}
Is the intended answer factually correct, and is it the only reasonable answer to the phrase? Reply on one line: OK or BREAKS, then a short reason."""


def check(item, key):
    ph, ans = item["phrase"], item["answer"]
    rec = dict(item)
    v = call(key, "anthropic/claude-sonnet-5.5", JUDGE.format(phrase=ph, answer=ans), 600, None)
    vt = (v.get("choices", [{}])[0].get("message", {}).get("content", "") or "") if "error" not in v else ""
    rec["judge"] = vt.strip()[:300]
    f = re.findall(r"\b(OK|BREAKS)\b", vt.upper())
    if not f or f[0] != "OK":
        return rec | dict(drop="judge: " + (f[0] if f else "no verdict"))
    g1 = call(key, "google/gemma-4-31b-it", HOP_QUESTION.format(np=ph), 60, "none")
    o1 = (g1.get("choices", [{}])[0].get("message", {}).get("content", "") or "") if "error" not in g1 else ""
    g2 = call(key, "google/gemma-4-31b-it", QUESTION_TEMPLATE.format(np=ph).replace("??", "?"), 8, "none")
    o2 = (g2.get("choices", [{}])[0].get("message", {}).get("content", "") or "") if "error" not in g2 else ""
    rec |= dict(gemma_name=o1, gemma_letter=o2, letter=first_letter(ans))
    if not names_match(o1, [ans, *item.get("answer_aliases", [])], min_len=2):
        return rec | dict(drop="Gemma does not name the answer")
    if not grade(o2, rec["letter"]):
        return rec | dict(drop="Gemma's letter wrong")
    return rec | dict(drop=None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--items", default="data/three_hop_eval_paper.parquet")
    ap.add_argument("--n", type=int, default=30)
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--key-file", default="/workspace/.cache/openrouter/key")
    a = ap.parse_args()
    key = Path(a.key_file).read_text().strip()
    E = pd.read_parquet(a.items)
    items = []
    for b, g in E.groupby("e2"):
        second = sorted(set(g["np2"]))
        for ph in second:
            e3 = g[g["np2"] == ph].iloc[0]
            items.append(dict(bridge=b, source="second hop", phrase=ph, answer=e3["e3"], answer_aliases=[x for x in list(e3["e3_aliases"]) if x != e3["e3"]]))
        w = call(key, "anthropic/claude-opus-5.5", WRITE.format(n=a.n, b=b, t=g["e2_type"].iloc[0], used="; ".join(second)), 6000, None, temperature=0.7)
        txt = (w.get("choices", [{}])[0].get("message", {}).get("content", "") or "") if "error" not in w else ""
        m = re.search(r"\[.*\]", txt, re.S)
        try:
            lst = json.loads(m.group(0)) if m else []
        except json.JSONDecodeError:
            lst = []
        names = [b, *list(g["e2_aliases"].iloc[0])]
        seen = {i["phrase"].lower() for i in items if i["bridge"] == b}
        for x in lst:
            if not isinstance(x, dict) or not isinstance(x.get("phrase"), str) or not isinstance(x.get("answer"), str):
                continue
            ph = x["phrase"].strip().rstrip("?.")
            if ph.lower() in seen or not any(n.lower() in ph.lower() for n in names) or first_letter(x["answer"]) is None:
                continue
            seen.add(ph.lower())
            items.append(dict(bridge=b, source="written", phrase=ph, answer=x["answer"].strip(),
                              answer_aliases=[y for y in x.get("answer_aliases", []) if isinstance(y, str)]))
        print(b, len(lst), "written", flush=True)
    with ThreadPoolExecutor(a.workers) as ex:
        recs = list(ex.map(lambda i: check(i, key), items))
    rd = pd.DataFrame(recs)
    keep = rd[rd["drop"].isna()].reset_index(drop=True)
    rows = []
    for k, r in keep.iterrows():
        base = E[E["e2"] == r["bridge"]].iloc[0].copy()
        base["item_id"] = f"bridgefact:{k}"; base["question"] = QUESTION_TEMPLATE.format(np=r["phrase"]).replace("??", "?")
        base["letter"] = r["letter"]; base["source"] = "bridgefact " + r["source"]
        rows.append(base)
    out = pd.DataFrame(rows).reset_index(drop=True)
    stem = Path(a.items).with_suffix("")
    out.to_parquet(f"{stem}_ctrl_bridgefact.parquet", index=False)
    summ = dict(candidates=len(rd), kept=len(out), drops=rd["drop"].fillna("kept").value_counts().to_dict(),
                kept_per_bridge=out["e2"].value_counts().to_dict(), kept_by_source=keep["source"].value_counts().to_dict(),
                records=json.loads(rd.to_json(orient="records")))
    Path(f"{stem}_ctrl_bridgefact.json").write_text(json.dumps(summ, indent=1, ensure_ascii=False))
    print(json.dumps({k: v for k, v in summ.items() if k != "records"}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
