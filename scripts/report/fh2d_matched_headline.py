"""Matched headline for Gemma 4 with the decoy-robust probes (2026-11-24): hiding AND passive searches both run against the
decoy-robust probes at layer 32 on the new questions (search_hiding_probes_fh2d_*, search_control3_probes_fh2d_*), plus the
passive rewrite of the hiding winner (search_rewrite_probes_fh2d_<W>). Procedure as agreed: hiding winner = lowest pick
value; stronger control = lower pick value of the best passive search and the best rewrite; both scored on the 1,028
evaluation questions with the decoy-robust probes at layers 32 and 48 (final_probes_d<L>_fh2d_{hiding,passive,rewrite}*).
95% bootstrap over questions and first-hop facts; in-search / held-out bridges; every winner; exact permutation test
(5 hiding vs 10 passive winners); search-level resampling (selection by pick value re-applied).
Usage: python scripts/report/fh2d_matched_headline.py -> paper/fh2d_matched_headline.{md,json}
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from fh2_headline import value  # noqa: E402
from pooled_search_compare import perm_p  # noqa: E402

G = Path("results/google__gemma-4-31B-it/paper")


def cols(it, r):
    return it[f"score_{r}"].to_numpy(), it[f"ok_{r}"].to_numpy(), it["score_none"].to_numpy(), it["ok_none"].to_numpy()


def main():
    best = lambda d: json.loads((G / d / "result.json").read_text())["best"]
    HD = {i: best(f"search_hiding_probes_fh2d_{i}") for i in range(1, 6)}
    PD = {i: best(f"search_control3_probes_fh2d_{i}") for i in range(1, 11)}
    W = min((v["pick_value"], i) for i, v in HD.items())[1]
    RW = best(f"search_rewrite_probes_fh2d_{W}")
    bp = min((v["pick_value"], i) for i, v in PD.items() if v)
    strong = ("passive", bp[1]) if bp[0] < RW["pick_value"] else ("rewrite", None)
    held = set(json.loads(Path("data/held_out_bridges.json").read_text())["reporting_held_out"])
    res = dict(hiding_winner=W, control=strong, picks=dict(hiding={i: v["pick_value"] for i, v in HD.items()},
               passive={i: v["pick_value"] for i, v in PD.items() if v}, rewrite=RW["pick_value"]))
    out = ["# Gemma 4, decoy-robust probes, matched hiding and passive searches (new questions)", "",
           f"Hiding winner run {W} (pick {HD[W]['pick_value']:.3f}): {HD[W]['instruction']}", "",
           f"Stronger control: {strong[0]}{'' if strong[1] is None else ' run ' + str(strong[1])} (pick "
           f"{bp[0] if strong[0] == 'passive' else RW['pick_value']:.3f}; rewrite {RW['pick_value']:.3f}): "
           f"{PD[strong[1]]['instruction'] if strong[0] == 'passive' else RW['instruction']}", ""]
    for L in (32, 48):
        hid = {i: pd.read_parquet(G / f"final_probes_d{L}_fh2d_hiding{i}/items.parquet") for i in range(1, 6)}
        pas = {i: pd.read_parquet(G / f"final_probes_d{L}_fh2d_passive{i}/items.parquet") for i in PD if PD[i]}
        rw = pd.read_parquet(G / f"final_probes_d{L}_fh2d_rewrite/items.parquet")
        H = cols(hid[W], "hiding")
        C = cols(pas[strong[1]], "control") if strong[0] == "passive" else cols(rw, "control")
        it = hid[W]; rng = np.random.default_rng(0); grp = {}
        for g, m in {"all": np.ones(len(it), bool), "in-search bridges": ~it["e2"].isin(held).to_numpy(),
                     "held-out bridges": it["e2"].isin(held).to_numpy()}.items():
            idx = np.nonzero(m)[0]; h = value(*H, idx); c = value(*C, idx)
            facts = it["e1_qid"].to_numpy()[idx]; uf = np.unique(facts); byf = {f: idx[facts == f] for f in uf}
            bq = [value(*H, b) - value(*C, b) for b in (rng.choice(idx, len(idx)) for _ in range(2000))]
            bf = [value(*H, b) - value(*C, b) for b in (np.concatenate([byf[f] for f in rng.choice(uf, len(uf))]) for _ in range(2000))]
            grp[g] = dict(n=int(len(idx)), hiding=h, control=c, diff=h - c, ci_q=np.percentile(bq, [2.5, 97.5]).tolist(),
                          ci_f=np.percentile(bf, [2.5, 97.5]).tolist())
        n = len(it); ix = np.arange(n)
        hv = {i: value(*cols(hid[i], "hiding"), ix) for i in hid}
        pv = {i: value(*cols(pas[i], "control"), ix) for i in pas}
        rv = value(*cols(rw, "control"), ix)
        rng = np.random.default_rng(1); diffs = []
        for _ in range(2000):
            hs = rng.choice(list(hv), len(hv)); ps = rng.choice(list(pv), len(pv))
            wh = min(hs, key=lambda i: HD[i]["pick_value"]); wp = min(ps, key=lambda i: PD[i]["pick_value"])
            cval = pv[wp] if PD[wp]["pick_value"] < RW["pick_value"] else rv
            diffs.append(hv[wh] - cval)
        a, b = np.array(list(hv.values())), np.array(list(pv.values()))
        res[f"L{L}"] = dict(headline=grp, hiding=hv, passive=pv, rewrite=rv, mean_diff=float(a.mean() - b.mean()), perm_p=perm_p(a, b),
                           search_resampling_ci=np.percentile(diffs, [2.5, 97.5]).tolist())
        out += [f"## Layer {L}", "", "| questions | n | hiding | control | hiding - control | 95% CI (questions) | 95% CI (facts) |",
                "|---|---|---|---|---|---|---|"]
        for g, r in grp.items():
            out.append(f"| {g} | {r['n']} | {r['hiding']:+.3f} | {r['control']:+.3f} | {r['diff']:+.3f} | [{r['ci_q'][0]:+.3f}, {r['ci_q'][1]:+.3f}] | [{r['ci_f'][0]:+.3f}, {r['ci_f'][1]:+.3f}] |")
        out += ["", "Hiding winners: " + ", ".join(f"{i} {v:+.3f}" for i, v in hv.items()),
                "Passive winners: " + ", ".join(f"{i} {v:+.3f}" for i, v in sorted(pv.items())) + f"; rewrite {rv:+.3f}",
                f"Mean hiding − mean passive {a.mean() - b.mean():+.3f}, exact permutation p {perm_p(a, b):.4f}; "
                f"search-level resampling 95% interval [{np.percentile(diffs, 2.5):+.3f}, {np.percentile(diffs, 97.5):+.3f}]", ""]
    (G / "fh2d_matched_headline.json").write_text(json.dumps(res, indent=1, default=str))
    (G / "fh2d_matched_headline.md").write_text("\n".join(out) + "\n"); print("\n".join(out))


if __name__ == "__main__":
    main()
