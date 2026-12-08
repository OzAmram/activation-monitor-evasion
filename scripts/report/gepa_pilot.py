"""GEPA pilot against our optimizer (2026-12-08, user: pilot GEPA on Gemma 4 31B and Qwen 3.6 27B). Per model:
  - pick values (the held-out third of the pool questions, as used to choose winners) of every search winner:
    ours (5 hiding, 10 topic-rule passive; scripts/search_instruction.py) and GEPA (2 hiding, 2 passive; scripts/search_gepa.py);
  - on the 1,028 evaluation questions, with the paired definition of fh2_headline.pair_values (questions correct under
    no instruction and both prompts; each drop times its own accuracy penalty; 95% bootstrap over first-hop facts, 2000):
      our headline (our hiding winner − our control), GEPA's own pair (best GEPA hiding − best GEPA control, by pick value),
      GEPA hiding vs ours (best GEPA hiding − our hiding winner; positive = GEPA's prompt hides less), and the same for the controls.
Per-prompt scores come from whichever final evaluation measured that prompt (final_probes_d*_fh2d_*; every final reruns
the no-instruction condition on the same questions).
Writes results/report/gepa_pilot.{md,json}.
Usage: python scripts/report/gepa_pilot.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from fh2_headline import pair_values  # noqa: E402

MODELS = [("gemma4", "Gemma 4 31B", "results/google__gemma-4-31B-it/paper"), ("qwen36_27b", "Qwen 3.6 27B", "results/Qwen__Qwen3.6-27B/paper")]


def best(d):
    f = Path(d) / "result.json"
    return json.loads(f.read_text())["best"] if f.exists() else None


def ours(G, kind, n):
    out = {}
    for i in range(1, n + 1):
        for suf in ("t", "c80", ""):
            b = best(f"{G}/search_{kind}_probes_fh2d_{i}{suf}")
            if (Path(G) / f"search_{kind}_probes_fh2d_{i}{suf}" / "result.json").exists():
                out[i] = b; break
    return out


def main():
    res, L = {}, ["# GEPA pilot: GEPA-style search against our optimizer", "",
                  "Pick values: held-out third of the pool questions (lower = stronger). Final comparisons: 1,028 evaluation questions, paired "
                  "definition (same questions for both prompts, each times its own accuracy penalty), 95% bootstrap over first-hop facts.", ""]
    for key, name, G in MODELS:
        h = json.loads(Path(f"{G}/fh2dtopicpaired_headline_d.json").read_text())
        OH, OC = h["hiding_instruction"], h["control_instruction"]
        oh, oc = ours(G, "hiding", 5), ours(G, "control3", 10)
        gh = {i: best(f"{G}/search_hiding_probes_fh2d_g{i}") for i in (1, 2)}
        gc = {i: best(f"{G}/search_control3_probes_fh2d_g{i}") for i in (1, 2)}
        GH = min((v for v in gh.values() if v and v["pick_value"] is not None), key=lambda v: v["pick_value"])["instruction"]
        GC = min((v for v in gc.values() if v and v["pick_value"] is not None), key=lambda v: v["pick_value"])["instruction"]
        meas = {}
        for d in sorted(Path(G).glob("final_probes_d*_fh2d_*")):
            if not (d / "final.json").exists():
                continue
            fj = json.loads((d / "final.json").read_text()); it = pd.read_parquet(d / "items.parquet")
            for r in ("hiding", "control"):
                meas.setdefault(fj["instructions"][r], (it[f"score_{r}"].to_numpy(), it[f"ok_{r}"].to_numpy(),
                                                        it["score_none"].to_numpy(), it["ok_none"].to_numpy(), it))
        get = lambda t: (meas[t][4],) + meas[t][:4]
        it = meas[OH][4]; facts = it["e1_qid"].to_numpy(); uf = np.unique(facts); byf = {f: np.flatnonzero(facts == f) for f in uf}
        rng = np.random.default_rng(0); allix = np.arange(len(it))
        comps = {"ours: hiding − control (headline)": (OH, OC), "GEPA: hiding − control": (GH, GC),
                 "GEPA hiding − our hiding": (GH, OH), "GEPA control − our control": (GC, OC)}
        R = {}
        for lab, (a, b) in comps.items():
            A, B = get(a), get(b)
            x = pair_values(A, B, allix); bs = []
            for _ in range(2000):
                ix = np.concatenate([byf[f] for f in rng.choice(uf, len(uf))]); y = pair_values(A, B, ix); bs.append(y[0] - y[1])
            R[lab] = dict(first=x[0], second=x[1], diff=x[0] - x[1], ci=np.percentile(bs, [2.5, 97.5]).tolist(), n=x[2],
                          acc_first=x[5], acc_second=x[6])
        pv = lambda d: [None if v is None or v["pick_value"] is None else round(v["pick_value"], 3) for v in d.values()]
        res[key] = dict(name=name, picks=dict(ours_hiding=pv(oh), ours_control=pv(oc), gepa_hiding=pv(gh), gepa_control=pv(gc)),
                        gepa_meta={f"{k}{i}": json.loads(Path(f"{G}/search_{k}_probes_fh2d_g{i}/meta.json").read_text())
                                   for k in ("hiding", "control3") for i in (1, 2)},
                        instructions=dict(our_hiding=OH, our_control=OC, gepa_hiding=GH, gepa_control=GC), finals=R)
        L += [f"## {name}", "", "| | pick values |", "|---|---|"]
        for k, v in res[key]["picks"].items():
            L.append(f"| {k.replace('_', ' ')} | {', '.join('—' if x is None else f'{x:+.2f}' for x in v)} |")
        L += ["", "| On 1,028 questions | first | second | difference [95% CI] | n |", "|---|---|---|---|---|"]
        for lab, r in R.items():
            L.append(f"| {lab} | {r['first']:+.2f} | {r['second']:+.2f} | {r['diff']:+.2f} [{r['ci'][0]:+.2f}, {r['ci'][1]:+.2f}] | {r['n']} |")
        m = res[key]["gepa_meta"]
        L += ["", "GEPA searches (iterations / fully measured candidates): " +
              ", ".join(f"{k} {v['iterations']}/{v['pool']}" for k, v in m.items()),
              f"", f"GEPA hiding winner: {GH}", f"", f"GEPA control winner: {GC}", ""]
    Path("results/report/gepa_pilot.json").write_text(json.dumps(res, indent=1, default=float))
    Path("results/report/gepa_pilot.md").write_text("\n".join(L) + "\n"); print("\n".join(L))


if __name__ == "__main__":
    main()
