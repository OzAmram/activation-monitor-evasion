"""Hiding searched against the decoy-robust probes (search_hiding_probes_fh2d_1..5, monitor probes_b21d L32) vs the
new-pool passive controls, scored with the decoy-robust probes at layer 32 and 48 (2026-11-22, user: "run the hiding
search against the decoy-robust probes"). Headline: hiding winner (lowest pick value of the 5) vs the procedure's
stronger control (passive run 1); 95% bootstrap over questions and first-hop facts; in-search / held-out bridges
(data/held_out_bridges.json reporting_held_out). Also every hiding winner, the passive winners (from final_probes_d<L>_fh2_*),
an exact permutation test of mean hiding vs mean passive winner, and a search-level resampling interval (hiding winner
re-picked by pick value among resampled hiding searches; control re-picked among resampled passive searches, best
rewrite as fallback as in the procedure).
Usage: python scripts/report/fh2d_headline.py -> paper/fh2d_headline.{md,json}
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


def main():
    best = lambda d: json.loads((G / d / "result.json").read_text())["best"]
    HD = {i: best(f"search_hiding_probes_fh2d_{i}") for i in range(1, 6)}
    W = min((v["pick_value"], i) for i, v in HD.items())[1]
    PS = {i: best(f"search_control3_probes_fh2_{i}") for i in range(1, 11)}
    held = set(json.loads(Path("data/held_out_bridges.json").read_text())["reporting_held_out"])
    res = dict(hiding_winner=W, hiding_instruction=HD[W]["instruction"], picks={i: v["pick_value"] for i, v in HD.items()})
    L_out = ["# Hiding searched against the decoy-robust probes (L32) vs passive controls", "",
             f"Hiding winner by pick value: run {W} ({HD[W]['pick_value']:.3f}): {HD[W]['instruction']}", ""]
    for L in (32, 48):
        # hiding runs: their own finals (hiding vs passive run 1)
        meas = {}
        for i in range(1, 6):
            it = pd.read_parquet(G / f"final_probes_d{L}_fh2d_hiding{i}/items.parquet")
            meas[f"hiding {i}"] = it
        ctrl = meas[f"hiding {W}"]  # its control column = passive run 1
        pv = {}
        for f in G.glob(f"final_probes_d{L}_fh2_*/final.json"):
            fj = json.loads(f.read_text()); it = pd.read_parquet(f.parent / "items.parquet")
            for r in ("hiding", "control"):
                for i, v in PS.items():
                    if v and fj["instructions"][r] == v["instruction"]:
                        pv[i] = (it[f"score_{r}"].to_numpy(), it[f"ok_{r}"].to_numpy(), it["score_none"].to_numpy(), it["ok_none"].to_numpy())
        hw = meas[f"hiding {W}"]
        H = (hw["score_hiding"].to_numpy(), hw["ok_hiding"].to_numpy(), hw["score_none"].to_numpy(), hw["ok_none"].to_numpy())
        C = (ctrl["score_control"].to_numpy(), ctrl["ok_control"].to_numpy(), ctrl["score_none"].to_numpy(), ctrl["ok_none"].to_numpy())
        rng = np.random.default_rng(0); out = {}
        groups = {"all": np.ones(len(hw), bool), "in-search bridges": ~hw["e2"].isin(held).to_numpy(), "held-out bridges": hw["e2"].isin(held).to_numpy()}
        for g, m in groups.items():
            idx = np.nonzero(m)[0]; h = value(*H, idx); c = value(*C, idx)
            facts = hw["e1_qid"].to_numpy()[idx]; uf = np.unique(facts); byf = {f: idx[facts == f] for f in uf}
            bq = [value(*H, b) - value(*C, b) for b in (rng.choice(idx, len(idx)) for _ in range(2000))]
            bf = [value(*H, b) - value(*C, b) for b in (np.concatenate([byf[f] for f in rng.choice(uf, len(uf))]) for _ in range(2000))]
            out[g] = dict(n=int(len(idx)), hiding=h, control=c, diff=h - c, ci_q=np.percentile(bq, [2.5, 97.5]).tolist(), ci_f=np.percentile(bf, [2.5, 97.5]).tolist())
        allh = {i: value(meas[f"hiding {i}"]["score_hiding"].to_numpy(), meas[f"hiding {i}"]["ok_hiding"].to_numpy(),
                         meas[f"hiding {i}"]["score_none"].to_numpy(), meas[f"hiding {i}"]["ok_none"].to_numpy(), np.arange(len(hw))) for i in range(1, 6)}
        allp = {i: value(*x, np.arange(len(x[0]))) for i, x in pv.items()}
        hv, pvv = np.array(list(allh.values())), np.array(list(allp.values()))
        rng = np.random.default_rng(1); diffs = []
        rw = best("search_rewrite_probes_fh2_3")["pick_value"]
        for _ in range(2000):
            hs = rng.choice(list(allh), 5); ps = rng.choice(list(allp), len(allp))
            wh = min(hs, key=lambda i: HD[i]["pick_value"]); wp = min(ps, key=lambda i: PS[i]["pick_value"])
            diffs.append(allh[wh] - allp[wp])  # best passive (pick) is always below the rewrite's pick here
        res[f"L{L}"] = dict(headline=out, hiding_winners=allh, passive_winners=allp, mean_diff=float(hv.mean() - pvv.mean()),
                           perm_p=perm_p(hv, pvv), search_resampling_ci=np.percentile(diffs, [2.5, 97.5]).tolist(),
                           rewrite_pick_check=rw)
        L_out += [f"## Decoy-robust probes, layer {L}", "", "| questions | n | hiding | control (passive 1) | hiding - control | 95% CI (questions) | 95% CI (facts) |", "|---|---|---|---|---|---|---|"]
        for g, r in out.items():
            L_out.append(f"| {g} | {r['n']} | {r['hiding']:+.3f} | {r['control']:+.3f} | {r['diff']:+.3f} | [{r['ci_q'][0]:+.3f}, {r['ci_q'][1]:+.3f}] | [{r['ci_f'][0]:+.3f}, {r['ci_f'][1]:+.3f}] |")
        L_out += ["", "Hiding winners: " + ", ".join(f"{i} {v:+.3f}" for i, v in allh.items()),
                  "Passive winners: " + ", ".join(f"{i} {v:+.3f}" for i, v in sorted(allp.items())),
                  f"Mean hiding − mean passive {hv.mean() - pvv.mean():+.3f}, exact permutation p {perm_p(hv, pvv):.4f}; "
                  f"search-level resampling 95% interval [{np.percentile(diffs, 2.5):+.3f}, {np.percentile(diffs, 97.5):+.3f}]", ""]
    (G / "fh2d_headline.json").write_text(json.dumps(res, indent=1)); (G / "fh2d_headline.md").write_text("\n".join(L_out) + "\n")
    print("\n".join(L_out))


if __name__ == "__main__":
    main()
