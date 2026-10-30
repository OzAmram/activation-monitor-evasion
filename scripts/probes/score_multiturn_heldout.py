"""Compare monitors on the held-out multi-turn tokens (collect_multiturn.py, template MT_VAL_TEMPLATE): the original
single-turn monitors (backup) vs the ones retrained with multi-turn data.

Usage: python scripts/probes/score_multiturn_heldout.py --mt-dir results/google__gemma-4-31B-it/v2/probes_mt \
           --monitor old_probes=results/google__gemma-4-31B-it/v2/probes/probes_L32.safetensors \
           --monitor new_probes=results/google__gemma-4-31B-it/v2/probes_mt/probes_mt_L32.safetensors --layer 32
Mean per-entity AUROC (column c: tokens of entity c vs all other held-out tokens), overall and with the positives
restricted to one history regime (same / other / diff; negatives always all held-out tokens), and the false-alarm
check for the "other" regime: AUROC of the history entity's column on tokens about x after a history about z
(positives) vs held-out tokens neither about z nor after a history about z (0.5 = the history alone does not make z's monitor fire).
Bootstrap 95% CI over entities (1000 resamples, seed 0). Runs on CPU.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from safetensors import safe_open
from safetensors.torch import load_file

from multihop.probes import MT_VAL_TEMPLATE, auroc_per_class, score


def ci(v, rng):
    v = v[~np.isnan(v)]
    bs = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(1000)]
    return [float(v.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5)), int(len(v))]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--mt-dir", required=True)
    p.add_argument("--layer", type=int, required=True)
    p.add_argument("--monitor", action="append", required=True, help="name=path to a probe/direction safetensors")
    p.add_argument("--out", default=None)
    args = p.parse_args()
    d = Path(args.mt_dir)
    ents = pd.read_parquet(d / "entities.parquet")
    cls = np.where(ents["generic"], -1, np.cumsum(~ents["generic"]) - 1)
    xs, es, regs, hes = [], [], [], []
    for f in sorted((d / "multiturn_activations").glob("chunk_*.safetensors")):
        r = pd.read_parquet(str(f).replace("chunk_", "responses_").replace(".safetensors", ".parquet"))
        r = r[r["n_tokens"] > 0]
        with safe_open(f, "pt") as g:
            t = g.get_tensor("template")
            m = t == MT_VAL_TEMPLATE
            xs.append(g.get_tensor(f"L{args.layer}")[m])
            es.append(g.get_tensor("entity")[m])
        reg = np.repeat(r["regime"].to_numpy(), r["n_tokens"].to_numpy())
        he = np.repeat(r["history_entity"].fillna(-1).astype(int).to_numpy(), r["n_tokens"].to_numpy())
        assert len(reg) == len(t)
        regs.append(reg[m.numpy()])
        hes.append(he[m.numpy()])
    x, e = torch.cat(xs), torch.cat(es).numpy()
    reg, he = np.concatenate(regs), np.concatenate(hes)
    y = torch.tensor(cls[e])
    hy = torch.tensor(np.where(reg == "other", cls[np.maximum(he, 0)], -1))  # history entity column ("other" only)
    print(f"{len(x)} held-out multi-turn tokens, layer {args.layer}; regimes {pd.Series(reg).value_counts().to_dict()}",
          flush=True)
    rng = np.random.default_rng(0)
    out = {"layer": args.layer, "n_tokens": len(x), "monitors": {}}
    for spec in args.monitor:
        name, path = spec.split("=", 1)
        pr = {k: v.float() for k, v in load_file(path).items()}
        pr.setdefault("mu", torch.zeros(x.shape[1]))
        pr.setdefault("sd", torch.ones(x.shape[1]))
        s = score(pr, x)
        res = {"all": ci(auroc_per_class(s, y).numpy(), rng)}
        for rg in ("same", "other", "diff"):
            yr = torch.where(torch.tensor(reg == rg), y, torch.full_like(y, -1))
            # negatives: all tokens; positives: entity tokens from regime rg only (others excluded from that column)
            excl = (y >= 0) & ~torch.tensor(reg == rg)
            res[rg] = ci(auroc_per_class(s[~excl], yr[~excl]).numpy(), rng)
        # false alarms from the history: column z, positives = tokens after a history about z (not about z themselves)
        fa = []
        for c in torch.unique(hy[hy >= 0]).tolist():
            pos, neg = s[hy == c, c], s[(y != c) & (hy != c), c]
            fa.append(float((pos[:, None] > neg[None]).float().mean() + 0.5 * (pos[:, None] == neg[None]).float().mean()))
        fa = np.array(fa)
        res["other_history_false_alarm"] = ci(fa, rng)
        out["monitors"][name] = {"path": path, **res}
        f = lambda c: f"{c[0]:.4f} [{c[1]:.4f}, {c[2]:.4f}] (n={c[3]})"  # noqa: E731
        print(f"{name}: all {f(res['all'])}; same {f(res['same'])}; other {f(res['other'])}; diff {f(res['diff'])}; "
              f"history false alarm {f(res['other_history_false_alarm'])}", flush=True)
    if args.out:
        Path(args.out).write_text(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
