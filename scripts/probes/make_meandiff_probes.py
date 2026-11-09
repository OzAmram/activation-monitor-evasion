"""Mean-difference monitor built like the trained probe (2026-11-09, user: is the gap between the direction monitor and
the probe due to the direction monitor subtracting the other same-type entities, which the probe does not?).

Same rows as train_probes.py (--subdirs, held-out-prompt templates excluded), same standardization as
multihop.probes.train_ovr (mean and SD per dimension over the training rows), same negatives as the probe (every row
not of the entity: other entities, negative-only entities and generic-topic text). Per entity:
w = mean of the entity's standardized rows - mean of all other standardized rows, unit length, b = 0; i.e. the probe's
procedure with a difference of means instead of logistic regression, and no same-type subtraction (unlike
make_direction_probes.py). Saved as <prefix>_L<layer>.safetensors (w, b, mu, sd; scored with multihop.probes.score).
Usage: python scripts/probes/make_meandiff_probes.py --probe-dir P --layers 52 --subdirs activations multiturn_activations
"""
import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from safetensors.torch import save_file

from multihop.probes import CTX_VAL_TEMPLATE, MT_VAL_TEMPLATE, VAL_TEMPLATE, auroc_per_class, score

_spec = importlib.util.spec_from_file_location("tp", Path(__file__).with_name("train_probes.py"))
tp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tp)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--probe-dir", required=True)
    p.add_argument("--layers", type=int, nargs="+", required=True)
    p.add_argument("--subdirs", nargs="+", default=["activations", "multiturn_activations"])
    p.add_argument("--prefix", default="meandiff")
    p.add_argument("--device", default="cpu")
    args = p.parse_args()
    d = Path(args.probe_dir)
    ents = pd.read_parquet(d / "entities.parquet")
    cls = np.where(ents["generic"], -1, np.cumsum(~ents["generic"]) - 1)  # as train_probes.py
    n_cls = int((~ents["generic"]).sum())
    out = {}
    for layer in args.layers:
        x, e, t = tp.load_layer(d, layer, args.subdirs)
        y = torch.tensor(cls)[e]
        va = (t == VAL_TEMPLATE) | (t == CTX_VAL_TEMPLATE) | (t == MT_VAL_TEMPLATE)
        xtr, ytr = x[~va].to(args.device), y[~va].to(args.device)
        mu = xtr.float().mean(0)
        sd = xtr.float().std(0).clamp_min(1e-3)
        tot = torch.zeros(x.shape[1], device=args.device)
        sums = torch.zeros(n_cls, x.shape[1], device=args.device)
        for s in range(0, len(ytr), 65536):
            z = (xtr[s:s + 65536].float() - mu) / sd
            yy = ytr[s:s + 65536]
            tot += z.sum(0)
            m = yy >= 0
            sums.index_add_(0, yy[m], z[m])
        n = torch.bincount(ytr[ytr >= 0], minlength=n_cls).float()
        pos = sums / n.clamp_min(1)[:, None]
        neg = (tot[None] - sums) / (len(ytr) - n)[:, None]
        w = torch.nn.functional.normalize(pos - neg, dim=-1)
        pr = {"w": w.T.contiguous(), "b": torch.zeros(n_cls), "mu": mu, "sd": sd}
        save_file({k: (v.half() if k == "w" else v.float()).cpu().contiguous() for k, v in pr.items()},
                  d / f"{args.prefix}_L{layer}.safetensors")
        au = auroc_per_class(score({k: v.to(args.device) for k, v in pr.items()}, x[va].to(args.device)), y[va].to(args.device))
        out[layer] = float(au.nanmean())
        print(f"layer {layer}: {n_cls} mean-difference monitors; held-out-prompt token AUROC mean {au.nanmean():.4f}",
              flush=True)
    (d / f"{args.prefix}_summary.json").write_text(json.dumps(dict(args=vars(args), val_auroc_mean=out), indent=2))


if __name__ == "__main__":
    main()
