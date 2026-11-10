"""Multi-run headline (2026-11-10): for each model and round (hiding, control), the run (1-3) whose winner has the best
pick-set value (search-time data only, never the evaluation set) is chosen; the headline is that hiding winner's value
minus that control winner's value on the 1,028 evaluation questions (final_eval.py items; the no-instruction pass is
identical across runs, checked). Also each run's own gap, and spread (min, max) over runs. 95% paired bootstrap over
first-hop facts (2000, seed 0), resampling all conditions together. Values as final_eval.wvalue.
Usage: python scripts/multirun_headline.py --out results/multirun_headline.md
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from final_eval import wvalue  # noqa: E402

MODELS = [("Gemma 4 31B", "results/google__gemma-4-31B-it/paper"), ("Qwen 3.5 27B", "results/Qwen__Qwen3.5-27B/paper"),
          ("Llama 3.3 70B", "results/meta-llama__Llama-3.3-70B-Instruct/paper"),
          ("9B chameleon", "results/serteal__neural-chameleon-gemma_2_9b-layer_12/paper"),
          ("Our Gemma 4 chameleon (layer 17)", "results/models__gemma4_31b_chameleon_s401/paper")]
RUNS = {1: "", 2: "_run2", 3: "_run3"}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--n-boot", type=int, default=2000)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--out", required=True)
    a = p.parse_args()
    lines = ["# Multi-run headline: hiding - control on the evaluation set", "",
             "Chosen run per round = best pick-set value. 95%% paired bootstrap over first-hop facts (%d)." % a.n_boot, "",
             "| model | hiding run | control run | hiding | control | gap (chosen) | run 1 gap | run 2 gap | run 3 gap |",
             "|---|---|---|---|---|---|---|---|---|"]
    res = {}
    for name, g in MODELS:
        pick, items = {}, {}
        for k in ("hiding", "control"):
            pick[k] = {r: (json.loads((Path(g) / f"search_{k}_probes{s}" / "result.json").read_text())["best"] or {})
                       .get("pick_value") for r, s in RUNS.items()}
        for r, s in RUNS.items():
            f = Path(g) / f"final_probes{s}" / "items.parquet"
            if f.exists():
                items[r] = pd.read_parquet(f)
        base = items[1]
        for r, d in items.items():
            assert (d["item_id"].values == base["item_id"].values).all() and np.allclose(d["score_none"], base["score_none"])
        ch = {k: min((r for r in RUNS if pick[k][r] is not None and r in items), key=lambda r: pick[k][r])
              for k in ("hiding", "control")}
        s0, ok0 = base["score_none"].to_numpy(), base["ok_none"].to_numpy()
        conds = {"H": items[ch["hiding"]][["score_hiding", "ok_hiding"]].to_numpy().T,
                 "C": items[ch["control"]][["score_control", "ok_control"]].to_numpy().T}
        for r, d in items.items():
            if pick["control"][r] is not None:  # a run without an accepted control has no final items for it
                conds[f"H{r}"] = d[["score_hiding", "ok_hiding"]].to_numpy().T
                conds[f"C{r}"] = d[["score_control", "ok_control"]].to_numpy().T
        facts = base["e1_qid"].to_numpy()
        uf = np.unique(facts)
        rows = {u: np.flatnonzero(facts == u) for u in uf}

        def stats(ix):
            v = {c: wvalue(x[0][ix].astype(float), x[1][ix].astype(bool), s0[ix], ok0[ix]) for c, x in conds.items()}
            out = dict(hiding=v["H"], control=v["C"], gap=v["H"] - v["C"])
            for r in RUNS:
                if f"H{r}" in v:
                    out[f"gap{r}"] = v[f"H{r}"] - v[f"C{r}"]
            return out

        pt = stats(np.arange(len(base)))
        rng = np.random.default_rng(a.seed)
        bs = [stats(np.concatenate([rows[u] for u in rng.choice(uf, len(uf))])) for _ in range(a.n_boot)]
        ci = {k: [float(x) for x in np.nanpercentile([b[k] for b in bs], [2.5, 97.5])] for k in pt}
        f = lambda k: "%+.2f [%+.2f, %+.2f]" % (pt[k], *ci[k]) if k in pt else "n/a (no accepted control, or final evaluation not run)"
        lines.append(f"| {name} | {ch['hiding']} | {ch['control']} | {f('hiding')} | {f('control')} | {f('gap')} | "
                     f"{f('gap1')} | {f('gap2')} | {f('gap3')} |")
        res[name] = dict(chosen=ch, pick=pick, point=pt, ci=ci)
        print(lines[-1], flush=True)
    Path(a.out).write_text("\n".join(lines) + "\n")
    Path(a.out).with_suffix(".json").write_text(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
