"""Placebo from two existing control searches (2026-11-15): value(control_runA) - value(control_runB) read from a
scripts/robust_eval.py output. Two independent control searches under the same rules differ only by search noise, the
same thing the second-control placebo measures. Used for the first layer-17 chameleon, whose placebo search had no
accepted pick. Values as final_eval.wvalue; 95% bootstrap over first-hop facts.
Usage: python scripts/report/control_pair_placebo.py RUN_DIR --a control_run3 --b control_run1 --readouts R ... [--out F]
"""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parents[1]))
from final_eval import wvalue  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--a", required=True)
    ap.add_argument("--b", required=True)
    ap.add_argument("--readouts", nargs="+", required=True)
    ap.add_argument("--n-boot", type=int, default=1000)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    z = np.load(Path(a.run) / "scores.npz", allow_pickle=True)
    S, OK = z["score"], z["ok"]
    ci = {c: i for i, c in enumerate(z["conditions"])}
    ros, wins = list(z["readouts"]), list(z["windows"])
    facts = z["e1_qid"]
    uf = np.unique(facts)
    rows = {u: np.flatnonzero(facts == u) for u in uf}
    rng = np.random.default_rng(a.seed)
    boots = [np.concatenate([rows[u] for u in rng.choice(uf, len(uf))]) for _ in range(a.n_boot)]
    n0 = ci["none"]

    def gap(r, w, ix):
        s0, ok0 = S[n0, ix, r, w], OK[n0, ix]
        return (wvalue(S[ci[a.a], ix, r, w], OK[ci[a.a], ix], s0, ok0)
                - wvalue(S[ci[a.b], ix, r, w], OK[ci[a.b], ix], s0, ok0))

    lines = [f"# {a.a} - {a.b}: {a.run}", "", f"SD units; point [95% bootstrap over first-hop facts, {a.n_boot}]; "
             f"{S.shape[1]} questions. Accuracy {a.a} {OK[ci[a.a]].mean():.3f}, {a.b} {OK[ci[a.b]].mean():.3f}", "",
             "| readout | " + " | ".join(wins) + " |", "|---" * (len(wins) + 1) + "|"]
    for ro in a.readouts:
        r = ros.index(ro)
        cells = []
        for w in range(len(wins)):
            bs = [gap(r, w, ix) for ix in boots]
            cells.append("%+.2f [%+.2f, %+.2f]" % (gap(r, w, np.arange(S.shape[1])), *np.nanpercentile(bs, [2.5, 97.5])))
        lines.append(f"| {ro} | " + " | ".join(cells) + " |")
    print("\n".join(lines))
    if a.out:
        Path(a.out).write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
