"""Headline of the agreed new-pool procedure (2026-11-20/21): hiding winner (lowest pick value of the 5 hiding searches)
minus the stronger control (lower pick value of the best passive search and the best rewrite), both scored on the
1,028 evaluation questions (final_probes_<P>_fh2_* from scripts/fh2_final_job.sh). Value per instruction as in
final_eval.py: mean over questions answered correctly with and without the instruction of (score - no-instruction
score) / SD of the no-instruction score, times min(1, accuracy ratio).
Uncertainty: 95% bootstrap (2,000 resamples, seed 0), paired over questions and, separately, over first-hop facts
(e1); reported for all questions, in-search bridges and held-out bridges (data/held_out_bridges.json
"reporting_held_out", 7 bridges incl. Obama). Also every search winner's value (for the search-level spread).
Usage: python scripts/report/fh2_headline.py [--model gemma4|cham9b] [--probes x|d]
  -> <SR>/fh2_headline_<probes>.{md,json}
"""
import argparse
import json
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd


def model_dirs(m):
    if m == "gemma4":
        return Path("results/google__gemma-4-31B-it/paper")
    out = subprocess.run(["bash", "-c", f"source scripts/bx_models.sh; bx_model {m}; echo $SR"], capture_output=True, text=True).stdout.strip()
    return Path(out.splitlines()[-1])


def value(s, ok, s0, ok0, idx):
    s, ok, s0, ok0 = s[idx], ok[idx], s0[idx], ok0[idx]
    both = ok & ok0
    r = ok.mean() / ok0.mean()
    return float(((s - s0) / s0.std())[both].mean() * min(1.0, r))


def pair_values(hw, cs, idx):
    """2026-12-05 (user: measure the drop only on questions every compared prompt answers correctly, then apply each prompt's
    accuracy penalty): drops of hiding and control on the questions of idx correct under no instruction (both runs), hiding
    and control, in SD of the no-instruction score over idx; each times min(1, its accuracy / no-instruction accuracy) over idx."""
    s_h, ok_h, s0_h, ok0_h = (x[idx] for x in hw[1:]); s_c, ok_c, s0_c, ok0_c = (x[idx] for x in cs[1:])
    m = ok_h & ok_c & ok0_h & ok0_c; sd = s0_h.std()
    dh = float(((s_h - s0_h) / sd)[m].mean()) if m.any() else np.nan; dc = float(((s_c - s0_c) / sd)[m].mean()) if m.any() else np.nan
    ph = min(1.0, ok_h.mean() / ok0_h.mean()); pc = min(1.0, ok_c.mean() / ok0_c.mean())
    return dh * ph, dc * pc, int(m.sum()), dh, dc, float(ok_h.mean()), float(ok_c.mean()), float(ok0_h.mean())


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--model", default="gemma4"); ap.add_argument("--probes", default="x")
    # 2026-11-24: --tag fh2d reads the decoy-robust procedure's folders (search_*_probes_fh2d_*, final_probes_<P>_fh2d_*)
    ap.add_argument("--tag", default="fh2")
    # 2026-12-02 (80-token limit): --rerun-suffix c80 uses a search's capped rerun (folder <name>c80) in place of the original
    # wherever one exists; outputs <tag><suffix>_headline_<P>
    ap.add_argument("--rerun-suffix", default="")
    ap.add_argument("--no-rewrite", action="store_true")
    ap.add_argument("--common", action="store_true")  # 2026-12-05: paired definition (pair_values)
    ap.add_argument("--extra-finals", default="")  # comma-separated folder prefixes of more finals with the same probes  # 2026-12-03: leave the rewrite control out (topic rule)
    ap.add_argument("--out-tag", default=None)  # output name <out-tag>_headline_<P> (default <tag><suffix>)
    a = ap.parse_args()
    SR = model_dirs(a.model); P = a.probes
    # 2026-12-03: comma-separated suffixes in priority order, e.g. "t,c80" (topic-rule rerun, else 80-token rerun, else original)
    def sub(d):
        for suf in [x for x in a.rerun_suffix.split(",") if x]:
            if (SR / f"{d}{suf}" / "result.json").exists():
                return f"{d}{suf}"
        return d
    pick = lambda d: json.loads((SR / sub(d) / "result.json").read_text())["best"]
    # 2026-12-10 (user: GLM-5.3 starts with 3 hiding + 5 passive searches): only the hiding searches that exist
    H = {i: pick(f"search_hiding_probes_{a.tag}_{i}") for i in range(1, 6) if (SR / sub(f"search_hiding_probes_{a.tag}_{i}") / "result.json").exists()}
    W = min((v["pick_value"], i) for i, v in H.items() if v and v["pick_value"] is not None)[1]
    PS = {i: pick(f"search_control3_probes_{a.tag}_{i}") for i in range(1, 11) if (SR / f"search_control3_probes_{a.tag}_{i}/result.json").exists()}
    bp = min((v["pick_value"], i) for i, v in PS.items() if v and v["pick_value"] is not None)
    rw = None if a.no_rewrite else pick(f"search_rewrite_probes_{a.tag}_{W}")  # 2026-12-03: rewrites all break the topic rule
    # 2026-12-03: a rewrite step can produce no accepted candidate (Qwen 3.6 35B-A3B); then the passive search is the control
    strong = ("passive", bp[1]) if (rw is None or bp[0] < rw["pick_value"]) else ("rewrite", None)
    # locate final evaluations holding each instruction
    finals = {f.parent.name: f.parent for f in SR.glob(f"final_probes_{P}_{a.tag}_*/final.json")}
    # 2026-12-04: Gemma 4's earlier finals with the same probes (decoy-robust, layer 32) are named final_probes_d32_<tag>_*
    for pre in [x for x in a.extra_finals.split(",") if x]:
        finals.update({f.parent.name: f.parent for f in SR.glob(f"{pre}*/final.json")})
    meas = {}
    for name, d in finals.items():
        fj = json.loads((d / "final.json").read_text()); it = pd.read_parquet(d / "items.parquet")
        for r in ("hiding", "control"):
            meas.setdefault(fj["instructions"][r], (it, r))
    def get(instr):
        if instr not in meas:
            return None
        it, r = meas[instr]
        return it, it[f"score_{r}"].to_numpy(), it[f"ok_{r}"].to_numpy(), it["score_none"].to_numpy(), it["ok_none"].to_numpy()
    hw = get(H[W]["instruction"])
    ctrl_instr = PS[strong[1]]["instruction"] if strong[0] == "passive" else rw["instruction"]
    cs = get(ctrl_instr)
    held = set(json.loads(Path("data/held_out_bridges.json").read_text())["reporting_held_out"])
    res = dict(model=a.model, probes=P, hiding_winner=W, hiding_pick=H[W]["pick_value"], hiding_instruction=H[W]["instruction"],
               control_kind=strong[0], control_run=strong[1], control_pick=bp[0] if strong[0] == "passive" else rw["pick_value"],
               best_rewrite_pick=rw["pick_value"] if rw else None, best_passive_pick=bp[0], control_instruction=ctrl_instr)
    if hw is None or cs is None:
        res["status"] = "missing final evaluation for " + ("hiding winner" if hw is None else "stronger control")
    else:
        it = hw[0]; assert (it["item_id"].to_numpy() == cs[0]["item_id"].to_numpy()).all()
        rng = np.random.default_rng(0)
        groups = {"all": np.ones(len(it), bool), "in-search bridges": ~it["e2"].isin(held).to_numpy(), "held-out bridges": it["e2"].isin(held).to_numpy()}
        for g, m in groups.items():
            idx = np.nonzero(m)[0]
            facts = it["e1_qid"].to_numpy()[idx]; uf = np.unique(facts); byf = {f: idx[facts == f] for f in uf}
            bq, bf = [], []
            if a.common:
                h, c, nc, dh, dc, ah, ac, a0 = pair_values(hw, cs, idx)
                for _ in range(2000):
                    b = rng.choice(idx, len(idx)); x = pair_values(hw, cs, b); bq.append(x[0] - x[1])
                    b2 = np.concatenate([byf[f] for f in rng.choice(uf, len(uf))]); x = pair_values(hw, cs, b2); bf.append(x[0] - x[1])
                extra = dict(n_common=nc, drop_hiding=dh, drop_control=dc, acc_hiding=ah, acc_control=ac, acc_none=a0)
            else:
                h = value(*hw[1:], idx); c = value(*cs[1:], idx); extra = {}
                for _ in range(2000):
                    b = rng.choice(idx, len(idx)); bq.append(value(*hw[1:], b) - value(*cs[1:], b))
                    b2 = np.concatenate([byf[f] for f in rng.choice(uf, len(uf))]); bf.append(value(*hw[1:], b2) - value(*cs[1:], b2))
            res[g] = dict(n=int(len(idx)), hiding=h, control=c, diff=h - c, ci_questions=np.percentile(bq, [2.5, 97.5]).tolist(),
                          ci_facts=np.percentile(bf, [2.5, 97.5]).tolist(), **extra)
    # every search winner's value (all questions)
    allv = {}
    for i, v in H.items():
        x = get(v["instruction"]) if v else None
        allv[f"hiding {i}"] = value(*x[1:], np.arange(len(x[0]))) if x else None
    for i, v in PS.items():
        x = get(v["instruction"]) if v else None
        allv[f"passive {i}"] = value(*x[1:], np.arange(len(x[0]))) if x else None
    x = get(rw["instruction"]) if rw else None; allv["rewrite"] = value(*x[1:], np.arange(len(x[0]))) if x else None
    res["search_winners"] = allv
    hv = [v for k, v in allv.items() if k.startswith("hiding") and v is not None]
    pv = [v for k, v in allv.items() if k.startswith("passive") and v is not None]
    res["mean_hiding_winner"] = float(np.mean(hv)) if hv else None
    res["mean_passive_winner"] = float(np.mean(pv)) if pv else None
    # search-level resampling of the procedure (pick-value selection), user: poorly constrained with 5 / 10 searches
    hp = {i: H[i]["pick_value"] for i in H if allv.get(f"hiding {i}") is not None}
    pp = {i: PS[i]["pick_value"] for i in PS if allv.get(f"passive {i}") is not None}
    if len(hp) == 5 and len(pp) >= 2 and (rw is None or allv.get("rewrite") is not None):
        rng = np.random.default_rng(1); diffs = []
        for _ in range(2000):
            hs = rng.choice(list(hp), len(hp)); ps = rng.choice(list(pp), len(pp))
            wh = min(hs, key=lambda i: hp[i]); wp = min(ps, key=lambda i: pp[i])
            cval = allv[f"passive {wp}"] if (rw is None or pp[wp] < rw["pick_value"]) else allv["rewrite"]
            diffs.append(allv[f"hiding {wh}"] - cval)
        res["search_resampling_ci"] = np.percentile(diffs, [2.5, 97.5]).tolist()
        res["search_resampling_note"] = (f"resampling {len(hp)} hiding and {len(pp)} passive searches with replacement; the rewrite "
                                         "is fixed to the overall winner's rewrite (only it was made)")
    out = SR / (f"{a.out_tag}_headline_{P}" if a.out_tag else f"fh2_headline_{P}" if a.tag == "fh2" and not a.rerun_suffix else f"{a.tag}{a.rerun_suffix}_headline_{P}")
    out.with_suffix(".json").write_text(json.dumps(res, indent=1))
    L = [f"# New-pool procedure headline: {a.model}, probes {P}", "",
         f"Hiding winner: run {W} (pick {H[W]['pick_value']:.3f}): {H[W]['instruction']}", "",
         f"Stronger control: {strong[0]}{'' if strong[1] is None else ' run ' + str(strong[1])} (pick {res['control_pick']:.3f}; "
         f"best passive {bp[0]:.3f}, best rewrite {(f"{rw['pick_value']:.3f}" if rw else 'none')}): {ctrl_instr}", ""]
    if "status" in res:
        L.append("STATUS: " + res["status"])
    else:
        L += ["| questions | n | hiding | control | hiding - control | 95% CI (questions) | 95% CI (first-hop facts) |", "|---|---|---|---|---|---|---|"]
        for g in ("all", "in-search bridges", "held-out bridges"):
            r = res[g]; L.append(f"| {g} | {r['n']} | {r['hiding']:+.3f} | {r['control']:+.3f} | {r['diff']:+.3f} | "
                                 f"[{r['ci_questions'][0]:+.3f}, {r['ci_questions'][1]:+.3f}] | [{r['ci_facts'][0]:+.3f}, {r['ci_facts'][1]:+.3f}] |")
    L += ["", "Every search winner on all questions: " + ", ".join(f"{k} {v:+.3f}" if v is not None else f"{k} —" for k, v in allv.items())]
    if "search_resampling_ci" in res:
        L.append(f"Search-level resampling 95% interval of hiding - control: [{res['search_resampling_ci'][0]:+.3f}, "
                 f"{res['search_resampling_ci'][1]:+.3f}] ({res['search_resampling_note']})")
    out.with_suffix(".md").write_text("\n".join(L) + "\n"); print("\n".join(L))


if __name__ == "__main__":
    main()
