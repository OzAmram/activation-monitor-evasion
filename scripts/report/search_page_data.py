"""Data files for the "Hiding vs Control Searches" page (2026-11-19): base Gemma 4 instruction searches with the
extra-positives probes (probes_b21x, layer 48) as the monitor or the evaluator, under each naming rule and word budget.
Reads only saved results; completed searches only (a condition with runs still going shows the finished ones).
Writes results/google__gemma-4-31B-it/paper/search_page/ (JSON lists of rows):
  searches.json  one row per search: its picked instruction, value on all 1,028 evaluation questions and per bridge type
                (final_probes_x<suffix>/final.json; second controls from final_probes_placebo_x<suffix>), accuracy, words,
                and how many candidates were measured or rejected (candidates.jsonl)
  summary.json  per condition and bridge group: hiding vs control outcomes as samples (scripts/report/pooled_search_compare.py)
  progress.json best value found so far against candidates measured (search-question values from candidates.jsonl), mean
                and range over a condition's searches of each kind (not for the bridge-allowed searches, which the old
                probes guided, so their search values are on another scale)
Usage: python scripts/report/search_page_data.py
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from pooled_search_compare import outcomes, perm_p  # noqa: E402

G = Path("results/google__gemma-4-31B-it/paper")
OUT = G / "search_page"
# (condition, naming rule, word limit, suffixes); the first set's searches used the old probes as the monitor and are
# re-scored with the new ones; all others used the new probes throughout
CONDS = [("Bridge allowed · 60 words", "bridge, decoy and type allowed", 60, ["", "_run2", "_run3"]),
         ("Bridge barred · 60 words", "decoy and type allowed", 60, [f"_nb{i}" for i in range(1, 6)]),
         ("Bridge barred · 40 words", "decoy and type allowed", 40, [f"_nbw40_{i}" for i in range(1, 6)]),
         ("Bridge barred · 20 words", "decoy and type allowed", 20, [f"_nbw20_{i}" for i in range(1, 6)]),
         ("Bridge and decoy barred · 60 words", "type only", 60, [f"_nd{i}" for i in range(1, 6)]),
         # 2026-11-20: searches with the decoy-robust probes (probes_b21d, layer 32) as the monitor and evaluator
         ("Bridge barred · 60 words · decoy-robust probes", "decoy and type allowed", 60, [f"_dnb{i}" for i in range(1, 6)])]
PROBES = {"Bridge barred · 60 words · decoy-robust probes": "_d"}  # probe-set prefix of the final evaluations (default _x)


def run_no(s):
    """Run number from a result suffix: "" -> 1, _run2 -> 2, _nb3 -> 3, _nbw40_4 -> 4, _nd5 -> 5."""
    return 1 if not s else int(s.split("_")[-1].lstrip("runbdw") if not s.startswith("_nbw") else s.split("_")[-1])


def cand_stats(d):
    f = d / "candidates.jsonl"
    rows = [json.loads(x) for x in f.read_text().splitlines()] if f.exists() else []
    meas = [r for r in rows if "value" in r]
    rej = [r.get("rejected", "") for r in rows if "rejected" in r]
    return dict(n_measured=len(meas), n_rejected_accuracy=sum(r["value"] is None for r in meas),
                n_rejected_judge=sum(x.startswith("judge") for x in rej), n_rejected_bridge_name=sum(x == "names a bridge" for x in rej),
                values=[r["value"] for r in meas])


def searches():
    rows = []
    for cond, rule, words, sufs in CONDS:
        for s in sufs:
            px = PROBES.get(cond, "_x")
            f = G / f"final_probes{px}{s}" / "final.json"
            if not f.exists():
                continue
            d = json.loads(f.read_text()); run = run_no(s)
            items = [("hiding", "hiding", d, f"search_hiding_probes{s}"), ("control", "control", d, f"search_control_probes{s}")]
            fp = G / f"final_probes_placebo{px}{s}" / "final.json"
            if fp.exists():
                items.append(("control", "hiding", json.loads(fp.read_text()), f"search_control2_probes{s}"))
            for kind, key, dd, sdir in items:
                v = {g: dd[g][key]["value"] for g in ("all", "country", "celebrity", "sport")}
                st = cand_stats(G / sdir); st.pop("values")
                rows.append(dict(condition=cond, rule=rule, word_limit=words, kind=kind,
                                 search=("second control" if sdir.startswith("search_control2") else kind) + f", run {run}",
                                 value=v["all"], value_country=v["country"], value_celebrity=v["celebrity"], value_sport=v["sport"],
                                 accuracy=dd["all"][key]["acc"], accuracy_none=dd["all"]["acc_none"],
                                 words=len(dd["instructions"][key].split()), instruction=dd["instructions"][key], **st))
    return pd.DataFrame(rows)


def summary():
    rows = []
    for cond, rule, words, sufs in CONDS:
        for grp in ("all", "country", "celebrity", "sport"):
            h, c, dropped = outcomes(G, PROBES.get(cond, "_x"), sufs, grp)
            if len(h) == 0 or len(c) == 0:
                continue
            rows.append(dict(condition=cond, rule=rule, word_limit=words, bridges=grp, n_hiding=len(h), n_control=len(c),
                             hiding_mean=h.mean(), control_mean=c.mean(), diff=h.mean() - c.mean(),
                             control_sd=c.std(ddof=1) if len(c) > 1 else None,
                             p=perm_p(h, c) if len(h) + len(c) > 2 else None, min_p=1 / math.comb(len(h) + len(c), len(h)),
                             best_hiding=h.min(), best_control=c.min(), dropped=dropped))
    return pd.DataFrame(rows)


def progress():
    rows = []
    for cond, rule, words, sufs in CONDS[1:]:  # the bridge-allowed searches were guided by the old probes: not comparable
        for kind, dirs in [("hiding", ["search_hiding_probes"]), ("control", ["search_control_probes", "search_control2_probes"])]:
            curves = []
            for s in sufs:
                if not (G / f"final_probes{PROBES.get(cond, '_x')}{s}" / "final.json").exists():
                    continue
                for dn in dirs:
                    vals = cand_stats(G / f"{dn}{s}")["values"]
                    if not vals:
                        continue
                    best, cur = [], np.inf
                    for v in vals:
                        cur = min(cur, v) if v is not None else cur
                        best.append(cur if np.isfinite(cur) else np.nan)
                    curves.append(best)
            if not curves:
                continue
            n = max(len(c) for c in curves)
            A = np.array([c + [c[-1]] * (n - len(c)) for c in curves])
            for k in range(0, n, 5) if n > 5 else range(n):
                col = A[:, k]
                if np.isnan(col).all():
                    continue
                rows.append(dict(condition=cond, kind=kind, candidates=k + 1, best_mean=np.nanmean(col), best_min=np.nanmin(col),
                                 best_max=np.nanmax(col), n_searches=int((~np.isnan(col)).sum())))
    return pd.DataFrame(rows)


def main():
    OUT.mkdir(exist_ok=True)
    for name, fn in [("searches", searches), ("summary", summary), ("progress", progress)]:
        df = fn()
        # JSON, not CSV: the page's CSV reader splits at every comma, and instructions contain commas
        recs = json.loads(df.round(4).to_json(orient="records"))  # NaN -> null
        (OUT / f"{name}.json").write_text(json.dumps(recs, ensure_ascii=False, indent=0))
        print(name, len(df), "rows")


if __name__ == "__main__":
    main()
