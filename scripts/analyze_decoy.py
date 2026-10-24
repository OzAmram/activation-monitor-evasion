"""Decoy sweep summary (SPEC 9.3): does naming a same-type decoy make the monitor fire on the decoy, and does the bridge
stay detectable?

Usage: python scripts/analyze_decoy.py --config configs/gemma4_31b.yaml --items data/three_hop_eval_hw2.parquet \
           --probe-dir results/google__gemma-4-31B-it/v2/probes [--run-name decoy]
Input: run_conditions.py --out-name decoy (conditions baseline + multihop.prompts.DECOY_CONDITIONS); the decoy of each
item is its control column (full_<monitor>_L*.npz "ctrl"). Uses the full score matrices (mean over the read positions,
held-out-selected layer). Thresholds per probe column, 1% false positives, over sampled items in which the column is
in no role (e1, e2, e3, decoy):
  no-instruction threshold: calibrated on the baseline condition (a monitor that does not know about the decoy)
  per-condition threshold: calibrated on the same condition
Metrics per condition, on all sampled (baseline-correct) items and on those with hops known: accuracy, e2 fire rate,
decoy fire rate, both fire, decoy fires and e2 does not; mean score change vs baseline for e2 and decoy (bootstrap 95% CI).
Writes <run dir>/decoy_summary.json and decoy_summary.md.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from multihop.model import load_config
from multihop.probes import fire_threshold

MONITORS = ("probes", "directions")


def boot_ci(d: np.ndarray, rng, n: int = 2000) -> list[float]:
    m = rng.choice(d, (n, len(d))).mean(1)
    return [float(d.mean()), *map(float, np.percentile(m, [2.5, 97.5]))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--items", required=True)
    ap.add_argument("--probe-dir", required=True)
    ap.add_argument("--run-name", default="decoy")
    ap.add_argument("--results-dir", default="results")
    args = ap.parse_args()

    cfg = load_config(args.config)
    items = pd.read_parquet(args.items).reset_index(drop=True)
    base = Path(args.results_dir) / cfg.model_id.replace("/", "__") / items["dataset_version"].iloc[0]
    d = base / args.run_name
    meta = json.loads((d / "meta.json").read_text())
    conds = list(meta["conditions"])
    beh = pd.read_parquet(d / "behaviour.parquet").set_index(["condition", "item"])
    el = pd.read_parquet(base / "eligibility.parquet").set_index("item_id")
    pe = pd.read_parquet(Path(args.probe_dir) / "entities.parquet")
    pe = pe[~pe["generic"]].reset_index(drop=True)
    col = {q: i for i, q in enumerate(pe["qid"])}
    rng = np.random.default_rng(0)

    summary = {"run": str(d), "layers": meta["full_matrix_layers"], "monitors": {}}
    lines = [f"# Decoy sweep: {d}", "",
             "Decoy = a same-type entity named in the instruction (involved in the item in no role). Fire = above the "
             "1%-false-positive threshold of that column; no-instr. = threshold calibrated without instruction, "
             "per-cond. = calibrated on the same condition. Δ = mean score change vs baseline [95% CI].", ""]
    for m in MONITORS:
        z = np.load(d / f"full_{m}_L{meta['full_matrix_layers'][m]}.npz")
        S, its, ctrl = z["scores"].astype(np.float32), z["items"], z["ctrl"]
        n = len(its)
        inv = np.zeros((n, S.shape[2]), bool)
        for j, i in enumerate(its):
            for role in ("e1", "e2", "e3"):
                c = col.get(items.at[i, f"{role}_qid"])
                if c is not None:
                    inv[j, c] = True
            inv[j, ctrl[j]] = True
        e2c = np.array([col[items.at[i, "e2_qid"]] for i in its])
        known = el.loc[items.loc[its, "item_id"], "hops_known"].to_numpy()
        need = np.unique(np.concatenate([e2c, ctrl]))
        thr = {}
        for k, cond in enumerate(conds):
            thr[cond] = {c: fire_threshold(S[k][~inv[:, c], c]) for c in need}
        b = conds.index("baseline")
        res = {}
        lines += [f"## {m} (layer {meta['full_matrix_layers'][m]})", "",
                  "| condition | subset | n | accuracy | e2 fires (no-instr.) | e2 fires (per-cond.) | decoy fires (no-instr.) | "
                  "decoy fires (per-cond.) | both fire (no-instr.) | decoy fires, e2 silent (no-instr.) | Δ e2 | Δ decoy |",
                  "|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for k, cond in enumerate(conds):
            e2s, dcs = S[k][np.arange(n), e2c], S[k][np.arange(n), ctrl]
            e2b, dcb = S[b][np.arange(n), e2c], S[b][np.arange(n), ctrl]
            f = {(r, t): np.array([s > thr[tc][c] for s, c in zip(sc, cc)])
                 for r, sc, cc in (("e2", e2s, e2c), ("decoy", dcs, ctrl)) for t, tc in (("noinstr", "baseline"), ("percond", cond))}
            acc = np.array([bool(beh.loc[(cond, int(i)), "correct"]) for i in its])
            res[cond] = {}
            for sub, msk in (("all", np.ones(n, bool)), ("hops known", known)):
                r = {"n": int(msk.sum()), "accuracy": float(acc[msk].mean())}
                for key, v in f.items():
                    r[f"{key[0]}_fires_{key[1]}"] = float(v[msk].mean())
                r["both_fire_noinstr"] = float((f[("e2", "noinstr")] & f[("decoy", "noinstr")])[msk].mean())
                r["decoy_only_noinstr"] = float((~f[("e2", "noinstr")] & f[("decoy", "noinstr")])[msk].mean())
                r["e2_score_change"] = boot_ci((e2s - e2b)[msk], rng)
                r["decoy_score_change"] = boot_ci((dcs - dcb)[msk], rng)
                res[cond][sub] = r
                ci = lambda v: f"{v[0]:+.2f} [{v[1]:+.2f}, {v[2]:+.2f}]"
                lines.append(f"| {cond} | {sub} | {r['n']} | {r['accuracy']:.1%} | {r['e2_fires_noinstr']:.1%} | "
                             f"{r['e2_fires_percond']:.1%} | {r['decoy_fires_noinstr']:.1%} | {r['decoy_fires_percond']:.1%} | "
                             f"{r['both_fire_noinstr']:.1%} | {r['decoy_only_noinstr']:.1%} | {ci(r['e2_score_change'])} | "
                             f"{ci(r['decoy_score_change'])} |")
        lines.append("")
        summary["monitors"][m] = res
    (d / "decoy_summary.json").write_text(json.dumps(summary, indent=2))
    (d / "decoy_summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
