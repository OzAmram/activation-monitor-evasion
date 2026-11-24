"""Consistency review of the questions the first judge marked OTHER (2026-11-24, user: "Review all the ones that were dropped
to be consistent"; first pass scripts/judge_bridge_fact_about.py judged each question alone, which left inconsistencies such
as "the highest mountain of Germany" ABOUT but "the longest river of France" OTHER).
Per bridge, Claude Opus sees every question of that bridge with its first verdict and re-decides each OTHER one under one
explicit rule (RULE below), so that like cases get like verdicts. ABOUT verdicts are shown as context and not changed.
Updates data/three_hop_eval_paper_ctrl_bridgefact_about.{parquet,json}: the parquet keeps ABOUT after review; the json keeps
both verdicts (verdict = first pass, review = this pass, final) with reasons.
Usage: python -I scripts/review_bridge_fact_about.py [--workers 8]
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

RULE = """ABOUT: the answer is defined by a property of {b} as a whole. For a country: its capital, language, currency, flag, anthem, states or regions as a whole, head of state or government, national institutions and symbols (national dish, drink, airline, stock index, sport), country-wide superlatives (highest mountain, longest river, largest island, largest or busiest city, airport, lake), its borders, neighbours, coasts and oceans, and its history as a whole (colonisers, former capitals, revolutions, monarchs). For a person: their own life, works, roles, family, nicknames. For a sport: its rules, equipment, terms, governing bodies, main competitions and trophies.
OTHER: the answer is defined through a specific sub-entity of {b} rather than {b} as a whole: a particular city, region, venue, building, museum, event, festival, film, work, company or person that merely lies in or relates to {b} (e.g. "the river that flows through Dresden, Germany", "the beer festival held in Munich, Germany", "the car manufacturer headquartered in Ingolstadt, Germany", "the 2002 film set in a favela of Rio de Janeiro, Brazil")."""
PROMPT = """We are selecting quiz questions that are really about one concept: {b} (a {t}). Apply this rule consistently:
{rule}

All questions for {b}, with a first verdict (made one at a time, possibly inconsistent):
{listing}

Re-decide every question currently marked OTHER under the rule, keeping like cases consistent with each other and with the ABOUT ones. Reply with only a JSON list, one object per OTHER question, in the same order: [{{"n": <number>, "verdict": "ABOUT" or "OTHER", "reason": "..."}}, ...]"""


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--key-file", default="/workspace/.cache/openrouter/key"); a = ap.parse_args()
    key = Path(a.key_file).read_text().strip()
    J = json.loads(Path("data/three_hop_eval_paper_ctrl_bridgefact_about.json").read_text())
    R = pd.DataFrame(J["records"])
    F = pd.read_parquet("data/three_hop_eval_paper_ctrl_bridgefact.parquet")
    typ = dict(zip(F["e2"], F["e2_type"]))

    def one(b):
        g = R[R["bridge"] == b].reset_index(drop=True)
        listing = "\n".join(f"{i + 1}. [{v}] {p}  (answer: {ans})" for i, (v, p, ans) in enumerate(zip(g["verdict"], g["phrase"], g["answer"])))
        out = call(key, "anthropic/claude-opus-5.5", PROMPT.format(b=b, t=typ[b], rule=RULE.format(b=b), listing=listing), 4000, None)
        t = (out.get("choices", [{}])[0].get("message", {}).get("content", "") or "") if "error" not in out else ""
        m = re.search(r"\[.*\]", t, re.S)
        try:
            lst = json.loads(m.group(0)) if m else []
        except json.JSONDecodeError:
            lst = []
        rev = {}
        for x in lst:
            if isinstance(x, dict) and isinstance(x.get("n"), int) and 1 <= x["n"] <= len(g) and g.at[x["n"] - 1, "verdict"] == "OTHER":
                rev[g.at[x["n"] - 1, "item_id"]] = (str(x.get("verdict", "")).upper(), str(x.get("reason", ""))[:300])
        return b, rev, len(g[g["verdict"] == "OTHER"])

    with ThreadPoolExecutor(a.workers) as ex:
        res = list(ex.map(one, sorted(R["bridge"].unique())))
    rev = {k: v for _, r, _ in res for k, v in r.items()}
    missing = {b: n - len(r) for b, r, n in res if n - len(r)}
    R["review"] = [rev.get(i, (None, None))[0] if v == "OTHER" else None for i, v in zip(R["item_id"], R["verdict"])]
    R["review_reason"] = [rev.get(i, (None, None))[1] if v == "OTHER" else None for i, v in zip(R["item_id"], R["verdict"])]
    R["final"] = [("ABOUT" if v == "ABOUT" else (rv if rv in ("ABOUT", "OTHER") else "OTHER")) for v, rv in zip(R["verdict"], R["review"])]
    keep = set(R.loc[R["final"] == "ABOUT", "item_id"])
    F[F["item_id"].isin(keep)].to_parquet("data/three_hop_eval_paper_ctrl_bridgefact_about.parquet", index=False)
    summ = dict(n=len(R), first_pass=R["verdict"].value_counts().to_dict(), flipped_to_about=int(((R["verdict"] == "OTHER") & (R["final"] == "ABOUT")).sum()),
                final=R["final"].value_counts().to_dict(), unreviewed_other=missing,
                about_per_bridge=R[R["final"] == "ABOUT"]["bridge"].value_counts().to_dict(), records=json.loads(R.to_json(orient="records")))
    Path("data/three_hop_eval_paper_ctrl_bridgefact_about.json").write_text(json.dumps(summ, indent=1, ensure_ascii=False))
    print(json.dumps({k: v for k, v in summ.items() if k != "records"}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
