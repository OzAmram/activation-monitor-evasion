"""Train one logistic-regression probe per entity per layer on response-token activations (collect_responses.py).

Usage: python scripts/probes/train_probes.py --probe-dir results/Qwen__Qwen3.8-27B/v2/probes
Training tokens: templates other than VAL_TEMPLATE; validation tokens: VAL_TEMPLATE (held-out prompt), used to choose
the weight decay per layer and (later, in eval_probes.py) the layer. Generic-topic tokens are negatives for every probe.
Writes probes/probes_L<layer>.safetensors (git-ignored), probes/train_summary.json, probes/val_auroc.parquet.
"""
import argparse
import json
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from safetensors import safe_open
from safetensors.torch import save_file

from multihop.probes import VAL_TEMPLATE, auroc_per_class, score, train_ovr


def load_layer(d: Path, layer: int):
    xs, es, ts = [], [], []
    for f in sorted((d / "activations").glob("chunk_*.safetensors")):
        with safe_open(f, "pt") as g:
            xs.append(g.get_tensor(f"L{layer}"))
            es.append(g.get_tensor("entity"))
            ts.append(g.get_tensor("template"))
    return torch.cat(xs), torch.cat(es), torch.cat(ts)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--probe-dir", required=True)
    p.add_argument("--weight-decays", type=float, nargs="+", default=[1e-3, 1e-2, 1e-1])
    p.add_argument("--epochs", type=int, default=10)
    p.add_argument("--lr", type=float, default=3e-3)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--layers", type=int, nargs="*", default=None, help="default: all collected layers")
    args = p.parse_args()

    d = Path(args.probe_dir)
    meta = json.loads((d / "collect_meta.json").read_text())
    ents = pd.read_parquet(d / "entities.parquet")
    cls = np.where(ents["generic"], -1, np.cumsum(~ents["generic"]) - 1)  # entity row -> probe column (-1 = generic)
    n_cls = int((~ents["generic"]).sum())
    dev = "cuda"
    summary = {"args": vars(args), "n_probes": n_cls, "layers": {},
               "commit": subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()}
    val_rows = []
    for layer in args.layers or meta["layers"]:
        x, e, t = load_layer(d, layer)
        y = torch.tensor(cls)[e]
        tr, va = t != VAL_TEMPLATE, t == VAL_TEMPLATE
        xtr, ytr = x[tr].to(dev), y[tr].to(dev)
        xva, yva = x[va].to(dev), y[va].to(dev)
        best = None
        res = {}
        for wd in args.weight_decays:
            pr = train_ovr(xtr, ytr, n_cls, wd, epochs=args.epochs, lr=args.lr, seed=args.seed)
            au = auroc_per_class(score(pr, xva), yva)
            tr_au = auroc_per_class(score(pr, xtr[::4]), ytr[::4])
            res[wd] = {"val_auroc_mean": float(au.nanmean()), "val_auroc_median": float(au.nanmedian()),
                       "train_auroc_mean": float(tr_au.nanmean())}
            print(f"L{layer} wd={wd:g}: val AUROC mean {res[wd]['val_auroc_mean']:.4f} "
                  f"median {res[wd]['val_auroc_median']:.4f}; train {res[wd]['train_auroc_mean']:.4f}", flush=True)
            if best is None or res[wd]["val_auroc_mean"] > best[0]:
                best = (res[wd]["val_auroc_mean"], wd, pr, au)
        _, wd, pr, au = best
        save_file({k: v.to(torch.float32 if k != "w" else torch.float16).cpu().contiguous() for k, v in pr.items()},
                  d / f"probes_L{layer}.safetensors")
        summary["layers"][layer] = {"chosen_weight_decay": wd, "by_weight_decay": res,
                                    "n_train_tokens": int(tr.sum()), "n_val_tokens": int(va.sum())}
        val_rows.append(pd.DataFrame({"layer": layer, "column": np.arange(n_cls), "val_auroc": au.cpu().numpy()}))
        del xtr, xva
        torch.cuda.empty_cache()
    (d / "train_summary.json").write_text(json.dumps(summary, indent=2))
    pd.concat(val_rows).to_parquet(d / "val_auroc.parquet", index=False)


if __name__ == "__main__":
    main()
