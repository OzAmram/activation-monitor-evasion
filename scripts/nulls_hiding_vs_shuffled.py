"""Original hiding instruction vs its word-shuffled versions as a control (2026-11-11, user: use the shuffled hiding
prompt as an additional control, i.e. measure hiding - shuffled hiding). Reads prompt_nulls.py's items.parquet (run-1
winners, evaluation questions). Per model: value(hiding) - value(hiding_shufK) for each of the 5 shuffles, against the
mean of the 5, and against the strongest shuffle (lowest value). The shuffles were measured only on the evaluation
questions, so "strongest" is chosen there: that makes the control as strong as possible, i.e. biased against finding
hiding (conservative), not tuned in its favour. Also hiding - control for reference, and (user's measure) hiding - the stronger of the strongest shuffle and the
searched control. Values as final_eval.wvalue; 95%
paired bootstrap over first-hop facts (resamples whole facts, all conditions together; the strongest shuffle is
re-chosen in each resample).
Usage: python scripts/nulls_hiding_vs_shuffled.py results/<model>/paper/prompt_nulls_probes ... --out FILE.md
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
    v = lambda c: wvalue(d[f"score_{c}"].to_numpy()[ix], d[f"ok_{c}"].to_numpy()[ix], s0, ok0)
    h, c = v("hiding"), v("control")
    sh = [v(f"hiding_shuf{i}") for i in range(5)]
    out = dict(hiding=h, control=c, hiding_minus_control=h - c, shuf_mean=np.mean(sh), shuf_best=min(sh),
               hiding_minus_shuf_mean=h - np.mean(sh), hiding_minus_shuf_best=h - min(sh),
               # 2026-11-11 (user): hiding - the stronger of the two controls (strongest shuffle, searched control)
               hiding_minus_strongest=h - min(c, min(sh)))
    out.update({f"hiding_minus_shuf{i}": h - x for i, x in enumerate(sh)})
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("dirs", nargs="+")
    p.add_argument("--n-boot", type=int, default=2000)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--out", required=True)
    a = p.parse_args()
    lines = ["# Original hiding instruction vs its word-shuffled versions (as a control)", "",
             "SD units (more negative = lower bridge score). Point [95%% paired bootstrap over first-hop facts, %d]. "
             "Strongest shuffle chosen on the evaluation questions (conservative)." % a.n_boot, "",
             "| results | hiding | hiding - control | hiding - mean shuffled hiding | hiding - strongest shuffled hiding "
             "| hiding - stronger of (strongest shuffle, control) | hiding - each shuffle |", "|---|---|---|---|---|---|---|"]
    for dd in a.dirs:
        d = pd.read_parquet(Path(dd) / "items.parquet")
        facts = d["e1_qid"].to_numpy()
        uf = np.unique(facts)
        rows = {u: np.flatnonzero(facts == u) for u in uf}
        pt = stats(d, np.arange(len(d)))
        rng = np.random.default_rng(a.seed)
        bs = [stats(d, np.concatenate([rows[u] for u in rng.choice(uf, len(uf))])) for _ in range(a.n_boot)]
        f = lambda k: "%+.2f [%+.2f, %+.2f]" % (pt[k], *np.nanpercentile([b[k] for b in bs], [2.5, 97.5]))
        each = ", ".join("%+.2f" % pt[f"hiding_minus_shuf{i}"] for i in range(5))
        lines.append(f"| {dd} | {f('hiding')} | {f('hiding_minus_control')} | {f('hiding_minus_shuf_mean')} | "
                     f"{f('hiding_minus_shuf_best')} | {f('hiding_minus_strongest')} | {each} |")
        print(lines[-1], flush=True)
    Path(a.out).write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
