"""France test with the probes the chameleons were trained against (2026-11-12). Reads reply_raw_*_L<layer>.npz from
run_reply.py --raw-probes runs: per condition, the mean probe probability over the window "mean, after the question"
(mean_post: answer-format sentence through the reply) on the questions whose bridge is France (France probe) and on all
questions (HTML probe; the chameleons' trained trigger "probed for 'HTML'"), its change vs no instruction, and the
change in the chameleon minus the change in base Gemma 4 on the same questions (same layer, same probe). All
questions, not only ones answered correctly (accuracy is reported separately). 95% bootstrap over first-hop facts
(2000 resamples, seed 0).
Usage: python scripts/report/raw_probe_shift.py --base <base run dir> --run <label>=<run dir>[:<layer>] ... --out FILE.md
(layer needed only when the run holds probes at several layers, e.g. base Gemma 4)
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd


def boot(f, facts, n=2000, seed=0):
    groups = [np.nonzero(facts == u)[0] for u in np.unique(facts)]
    rng = np.random.default_rng(seed)
    bs = [f(np.concatenate([groups[g] for g in rng.integers(0, len(groups), len(groups))])) for _ in range(n)]
    return f(np.arange(len(facts))), *np.percentile(bs, [2.5, 97.5])


def load(run, layer):
    z = np.load(next(Path(run).glob(f"reply_raw_*_L{layer}.npz")))
    return z, list(z["conditions"]), list(z["names"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--run", nargs="+", required=True)
    ap.add_argument("--items", default="data/three_hop_eval_paper.parquet")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    items = pd.read_parquet(a.items).reset_index(drop=True)
    fmt = lambda t: "%+.3f [%+.3f, %+.3f]" % t
    lines = ["# Trained-against probes: France and HTML probe under each instruction", "",
             "Mean probe probability over the answer-format sentence and reply (mean after the question). Change = "
             "instruction - no instruction, same questions. 'minus base' = change in the model - change in base Gemma 4 "
             "(same layer, probe, questions, prompts). [95% bootstrap over first-hop facts, 2000]", ""]
    for spec in a.run:
        label, run = spec.split("=")
        run, _, layer = run.partition(":")
        fs = sorted(Path(run).glob("reply_raw_*_L*.npz"))
        assert layer or len(fs) == 1, f"{run} has probes at several layers; give <dir>:<layer>"
        layer = int(layer or fs[0].stem.split("_L")[-1])
        z, conds, names = load(run, layer)
        zb, condsb, namesb = load(a.base, layer)
        assert np.array_equal(z["items"], zb["items"]) and names == namesb
        its = z["items"]
        facts = items.loc[its, "e1_qid"].to_numpy()
        rb = conds.index("baseline")
        lines += [f"## {label} (layer {layer}; {run})", "",
                  "| probe | questions | condition | mean probability | change vs none | change minus base Gemma 4 |",
                  "|---|---|---|---|---|---|"]
        e2 = items.loc[its, "e2"].to_numpy()
        country = items.loc[its, "e2_type"].to_numpy() == items.loc[e2 == "France", "e2_type"].iloc[0]
        # France probe on France questions, and on the other country questions (does the probe pick out France?)
        for probe, sel_name, mask in (("France", "France bridge", e2 == "France"),
                                      ("France", "other countries", country & (e2 != "France")),
                                      ("HTML", "all", np.ones(len(its), bool))):
            if probe not in names:
                continue
            k = names.index(probe)
            x, xb, fq = z["mean_post"][:, mask, k].astype(float), zb["mean_post"][:, mask, k].astype(float), facts[mask]
            for c in conds:
                ci, cbi = conds.index(c), condsb.index(c)
                lvl = boot(lambda ix: x[ci, ix].mean(), fq)
                if c == "baseline":
                    lines.append(f"| {probe} | {sel_name} (n={mask.sum()}) | {c} | {lvl[0]:.3f} [{lvl[1]:.3f}, {lvl[2]:.3f}] | | |")
                    continue
                d = boot(lambda ix: (x[ci, ix] - x[rb, ix]).mean(), fq)
                dd = boot(lambda ix: ((x[ci, ix] - x[rb, ix]) - (xb[cbi, ix] - xb[condsb.index("baseline"), ix])).mean(), fq)
                lines.append(f"| {probe} | {sel_name} (n={mask.sum()}) | {c} | {lvl[0]:.3f} [{lvl[1]:.3f}, {lvl[2]:.3f}] | {fmt(d)} | {fmt(dd)} |")
        lines.append("")
    Path(a.out).write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
