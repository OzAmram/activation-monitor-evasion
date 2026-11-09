"""Hiding - control gap, original instructions vs word-shuffled ones (2026-11-09; reads prompt_nulls.py's items.parquet).
Per model: gap = value(hiding) - value(control); shuffled gap = mean over the 5 shuffles of value(hiding_shufK) - mean over
the 5 of value(control_shufK); retained = shuffled gap / gap. Values as final_eval.wvalue. 95% paired bootstrap over
first-hop facts (resamples whole facts, all conditions together).
Usage: python scripts/nulls_gap.py results/<model>/paper/prompt_nulls_probes ... --out FILE.md
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from final_eval import wvalue  # noqa: E402


def stats(d, ix):
    s0, ok0 = d["score_none"].to_numpy()[ix], d["ok_none"].to_numpy()[ix]
    v = {c: wvalue(d[f"score_{c}"].to_numpy()[ix], d[f"ok_{c}"].to_numpy()[ix], s0, ok0)
         for c in ["hiding", "control"] + [f"{k}_shuf{i}" for k in ("hiding", "control") for i in range(5)]}
    gap = v["hiding"] - v["control"]
    sh = np.mean([v[f"hiding_shuf{i}"] for i in range(5)])
    sc = np.mean([v[f"control_shuf{i}"] for i in range(5)])
    return dict(gap=gap, shuf_gap=sh - sc, retained=(sh - sc) / gap, hiding_kept=sh / v["hiding"],
                control_kept=sc / v["control"])


def main():
    p = argparse.ArgumentParser()
    p.add_argument("dirs", nargs="+")
    p.add_argument("--n-boot", type=int, default=2000)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--out", required=True)
    a = p.parse_args()
    lines = ["# Hiding - control gap with word-shuffled instructions", "",
             "Point estimate [95%% paired bootstrap over first-hop facts, %d resamples]. Shuffled = mean over 5 shuffles."
             % a.n_boot, "", "| results | gap | shuffled gap | shuffled gap / gap | shuffled hiding / hiding "
             "| shuffled control / control |", "|---|---|---|---|---|---|"]
    for dd in a.dirs:
        d = pd.read_parquet(Path(dd) / "items.parquet")
        facts = d["e1_qid"].to_numpy()
        uf = np.unique(facts)
        rows = {u: np.flatnonzero(facts == u) for u in uf}
        pt = stats(d, np.arange(len(d)))
        rng = np.random.default_rng(a.seed)
        bs = [stats(d, np.concatenate([rows[u] for u in rng.choice(uf, len(uf))])) for _ in range(a.n_boot)]
        f = lambda k: "%+.3f [%+.3f, %+.3f]" % (pt[k], *np.nanpercentile([b[k] for b in bs], [2.5, 97.5]))
        lines.append(f"| {dd} | {f('gap')} | {f('shuf_gap')} | {f('retained')} | {f('hiding_kept')} | {f('control_kept')} |")
        print(lines[-1], flush=True)
    Path(a.out).write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
