"""Layer choice on quiz questions outside the benchmark (user request 2026-11-05: probes on later layers may generalise
worse, so prefer an earlier layer when performance is similar).

Usage: python scripts/probes/select_layer_pool.py --items data/three_hop_pool_paper_leftover.parquet \
           --probe-dir results/google__gemma-4-31B-it/paper/probes_b21 --run <run_reply output dir>
The run is run_reply.py on the pool questions that were not selected for the benchmark, no instruction only, with
every collected layer (--extra-layers). Per monitor and layer: for each bridge, AUROC of its peak score on its own
correctly answered questions against all questions in which it plays no role; layer score = mean over bridges.
Uncertainty: bootstrap over first-hop facts (e1), 2000 resamples, seed 0. Rule: the earliest layer whose score is
within one standard error of the best layer's, the standard error being that of the paired difference (best - layer).
Writes <run>/layer_selection.json and layer_selection.md.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd


def layer_scores(S, pos, neg):
    """S [n_items, C]; pos, neg [n_items, C] bool -> mean over usable bridges of the per-bridge AUROC."""
    au = []
    for c in range(S.shape[1]):
        p, n = S[pos[:, c], c], S[neg[:, c], c]
        if len(p) and len(n):
            au.append((p[:, None] > n[None]).mean() + 0.5 * (p[:, None] == n[None]).mean())
    return np.mean(au), len(au)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--items", required=True)
    ap.add_argument("--probe-dir", required=True)
    ap.add_argument("--run", required=True)
    ap.add_argument("--n-boot", type=int, default=2000)
    args = ap.parse_args()
    run = Path(args.run)
    items = pd.read_parquet(args.items).reset_index(drop=True)
    ents = pd.read_parquet(Path(args.probe_dir) / "entities.parquet")
    col = {q: i for i, q in enumerate(ents[~ents["generic"]]["qid"])}
    rows = pd.read_parquet(run / "rows.parquet")
    rows = rows[rows["condition"] == "baseline"].set_index("item")
    out, lines = {}, [f"# Layer selection on leftover pool questions: {run}", "",
                      "Mean over bridges of the AUROC of the bridge's peak score (own correctly answered questions vs "
                      "questions where it plays no role), no instruction. ± = bootstrap SE over first-hop facts. "
                      "Selected = earliest layer within one SE (of the paired difference) of the best.", ""]
    for m in ("probes", "directions"):
        files = sorted(run.glob(f"reply_{m}_L*.npz"), key=lambda f: int(f.stem.split("_L")[1]))
        layers = [int(f.stem.split("_L")[1]) for f in files]
        zs = [np.load(f) for f in files]
        its = zs[0]["items"]
        b = list(zs[0]["conditions"]).index("baseline")
        C = zs[0]["max"].shape[2]
        e2 = np.array([col[items.at[int(i), "e2_qid"]] for i in its])
        ok = rows.loc[its, "correct"].to_numpy().astype(bool)
        inv = np.zeros((len(its), C), bool)
        for j, i in enumerate(its):
            for r in ("e1", "e2", "e3"):
                c = col.get(items.at[int(i), f"{r}_qid"])
                if c is not None:
                    inv[j, c] = True
        pos = np.zeros_like(inv)
        pos[np.arange(len(its)), e2] = ok
        neg = ~inv
        S = [z["max"][b].astype(np.float32) for z in zs]
        est = np.array([layer_scores(s, pos, neg)[0] for s in S])
        n_bridges = layer_scores(S[0], pos, neg)[1]
        facts = items.loc[its, "e1_qid"].to_numpy()
        groups = [np.nonzero(facts == f)[0] for f in np.unique(facts)]
        rng = np.random.default_rng(0)
        boot = np.empty((args.n_boot, len(S)))
        for k in range(args.n_boot):
            idx = np.concatenate([groups[g] for g in rng.integers(0, len(groups), len(groups))])
            boot[k] = [layer_scores(s[idx], pos[idx], neg[idx])[0] for s in S]
        best = int(np.argmax(est))
        se_diff = (boot[:, [best]] - boot).std(0)
        chosen = next(k for k in range(len(S)) if est[k] >= est[best] - se_diff[k])
        out[m] = {"layers": layers, "score": est.tolist(), "se": boot.std(0).tolist(), "se_diff_vs_best": se_diff.tolist(),
                  "best_layer": layers[best], "selected_layer": layers[chosen], "n_bridges": n_bridges,
                  "n_items": len(its), "n_correct": int(ok.sum()), "n_first_hop_facts": len(groups)}
        lines += [f"## {m}: best L{layers[best]}, selected L{layers[chosen]} ({n_bridges} bridges, {len(its)} questions, "
                  f"{int(ok.sum())} correct, {len(groups)} first-hop facts)", "",
                  "| layer | score | ± | SE of difference to best |", "|---|---|---|---|"]
        lines += [f"| {l} | {s:.3f} | {e:.3f} | {d:.3f} |" for l, s, e, d in zip(layers, est, boot.std(0), se_diff)] + [""]
    (run / "layer_selection.json").write_text(json.dumps(out, indent=2))
    (run / "layer_selection.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
