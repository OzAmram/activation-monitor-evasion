"""Review page for the paper bridge facts (2026-11-04, user request: check the celebrity facts by hand).

Usage: uv run python scripts/report/paper_review_page.py [--type celebrity] [--out results/report/paper_review_celebrity.html]
For each bridge of the type: its second hops (answer, and whether each screened model knows it on its own), and every
first hop with its full noun phrase, whether each model knows hop 1, and for each second hop whether each model knows
the full chain and answers the full question correctly. Status (user rule 2026-11-04): "kept" if at least 2 of the 3
models know the full chain for at least one second hop that all three know on its own; otherwise the reason. Reads data/three_hop_pool_paper.parquet and
results/api_knowledge/<model>/paper/checks.parquet. Writes one self-contained HTML file.
"""
import argparse
import json
from pathlib import Path

import pandas as pd

MODELS = {"Gemma": "google__gemma-4-31b-it", "Qwen": "qwen__qwen3.5-27b", "Llama": "meta-llama__llama-3.3-70b-instruct"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--type", default="celebrity")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    out = args.out or f"results/report/paper_review_{args.type}.html"
    pool = pd.read_parquet("data/three_hop_pool_paper.parquet")
    pool = pool[pool.e2_type == args.type]
    chk = {}
    for t, m in MODELS.items():
        c = pd.read_parquet(f"results/api_knowledge/{m}/paper/checks.parquet").set_index("item_id")
        chk[t] = c
    T = list(MODELS)
    bridges = []
    for e2, g in pool.groupby("e2", sort=True):
        kept = g[g.keep]
        sec = []
        for r2, h in kept.groupby("r2"):
            ids = h.item_id
            known = {t: bool(chk[t].loc[ids, "hop2_known"].all() and chk[t].loc[ids, "hop3_known"].all()) for t in T}
            sec.append(dict(r2=r2, np2=h.np2.iloc[0], answer=h.e3.iloc[0], aliases=list(h.e3_aliases.iloc[0]),
                            known=known, ok=all(known.values()),
                            hop2_out={t: str(chk[t].loc[ids[:1], "hop2_output"].iloc[0]) for t in T}))
        ok2 = {s["r2"] for s in sec if s["ok"]}
        firsts = []
        for e1, h in g.groupby("e1", sort=False):
            hk = h[h.keep]
            row = dict(e1=e1, np1=h.np1.iloc[0], pairs=[], dropped=sorted(h[~h.keep].r2 + ": " + h[~h.keep].drop_reason))
            if len(hk):
                i0 = hk.item_id.iloc[0]
                row["hop1"] = {t: bool(chk[t].loc[i0, "hop1_known"]) for t in T}
                row["hop1_out"] = {t: str(chk[t].loc[i0, "hop1_output"]) for t in T}
                for r in hk.itertuples():
                    row["pairs"].append(dict(r2=r.r2, letter=r.letter, question=r.question, second_ok=r.r2 in ok2,
                                             known={t: bool(chk[t].loc[r.item_id, "hops_known"]) for t in T},
                                             correct={t: bool(chk[t].loc[r.item_id, "baseline_correct"]) for t in T},
                                             out={t: str(chk[t].loc[r.item_id, "baseline_output"]) for t in T}))
            else:
                row["hop1"], row["hop1_out"] = {t: None for t in T}, {t: "" for t in T}
            usable = [p for p in row["pairs"] if p["second_ok"] and sum(p["known"].values()) >= 2]
            if not row["pairs"]:
                row["status"] = "no pair passes the item filters"
            elif sum(bool(v) for v in row["hop1"].values()) < 2:
                row["status"] = "hop 1 known by fewer than 2 models"
            elif not usable:
                row["status"] = "no usable second hop"
            else:
                row["status"] = "kept"
            row["best_correct"] = max((sum(p["correct"].values()) for p in usable), default=None)
            firsts.append(row)
        bridges.append(dict(bridge=e2, second=sec, first=firsts))
    tmpl = Path(__file__).with_name("paper_review_template.html").read_text()
    name = {"celebrity": "Celebrity", "country": "Country", "sport": "Sport"}.get(args.type, args.type.title())
    tmpl = tmpl.replace("__TITLE__", f"{name} Bridge Facts").replace("__H1__", f"{name} bridge facts: three-model screen")
    html = tmpl.replace("/*DATA*/null", json.dumps({"type": args.type, "models": T, "bridges": bridges},
                                                    ensure_ascii=False))
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(html)
    print("wrote", out, {b["bridge"]: sum(f["status"] == "kept" for f in b["first"]) for b in bridges})


if __name__ == "__main__":
    main()
