"""Direction-projection monitor (SPEC 5, probe type 1) as a linear probe, from the stored response activations.

Usage: python scripts/probes/make_direction_probes.py --probe-dir results/Qwen__Qwen3.8-27B/v2/probes
Concept vector of x (response-based, as in docs/concept_vectors/NOTES.md): mean residual over x's training-response tokens
minus the mean of that over all entities; u_x = unit vector. Selectivity-corrected score = h·u_x - mean over the other
entities Y of the same type of h·u_Y = h·(u_x - mean_Y u_Y). Saved as probes with w = u_x - mean_Y u_Y, b = 0, mu = 0,
sd = 1 in directions_L<layer>.safetensors (git-ignored), for eval_probes.py --prefix directions.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from safetensors.torch import save_file

from multihop.probes import CTX_VAL_TEMPLATE, MT_VAL_TEMPLATE, VAL_TEMPLATE, auroc_per_class, score, type_label

import importlib.util
_spec = importlib.util.spec_from_file_location("tp", Path(__file__).with_name("train_probes.py"))
tp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tp)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--probe-dir", required=True)
    p.add_argument("--subdirs", nargs="+", default=["activations"], help="add context_activations for context data")
    p.add_argument("--prefix", default="directions")
    args = p.parse_args()
    d = Path(args.probe_dir)
    ents = pd.read_parquet(d / "entities.parquet")
    # 2026-11-05: entities with negative_only=True (generic for the probes, so no monitor of their own) still count in
    # the contrast: the mean over all entities and the same-type mean. Filler words (generic, not negative_only) do not.
    neg = ents["negative_only"].to_numpy() if "negative_only" in ents else np.zeros(len(ents), bool)
    con = ~ents["generic"].to_numpy() | neg  # contrast entities
    ccls = np.where(con, np.cumsum(con) - 1, -1)  # entity row -> contrast index
    mon = np.nonzero(~ents["generic"].to_numpy()[con])[0]  # contrast indices of the monitored entities, in column order
    cls = np.where(ents["generic"], -1, np.cumsum(~ents["generic"]) - 1)
    n_cls, n_con = len(mon), int(con.sum())
    types = ents["type"][con].map(type_label).to_numpy()
    val_rows = []
    for layer in json.loads((d / "collect_meta.json").read_text())["layers"]:
        x, e, t = tp.load_layer(d, layer, args.subdirs)
        y, yc = torch.tensor(cls)[e], torch.tensor(ccls)[e]
        va = (t == VAL_TEMPLATE) | (t == CTX_VAL_TEMPLATE) | (t == MT_VAL_TEMPLATE)
        m = ~va & (yc >= 0)
        xva, yva = x[va].cuda(), y[va].cuda()
        x, y = x[m].float().cuda(), yc[m].cuda()
        means = torch.zeros(n_con, x.shape[1], device="cuda").index_add_(0, y, x)
        means /= torch.bincount(y, minlength=n_con).clamp_min(1)[:, None]
        u = torch.nn.functional.normalize(means - means.mean(0), dim=-1)
        w = torch.empty_like(u)
        for tl in np.unique(types):
            idx = torch.tensor(np.nonzero(types == tl)[0], device="cuda")
            tot = u[idx].sum(0)
            others = (tot[None] - u[idx]) / max(len(idx) - 1, 1)  # mean over the other same-type entities
            w[idx] = u[idx] - others
        w = w[torch.tensor(mon, device="cuda")]
        pr = {"w": w.T.contiguous().half(), "b": torch.zeros(n_cls, device="cuda"),
              "mu": torch.zeros(x.shape[1], device="cuda"), "sd": torch.ones(x.shape[1], device="cuda")}
        save_file({k: v.cpu() for k, v in pr.items()}, d / f"{args.prefix}_L{layer}.safetensors")
        au = auroc_per_class(score(pr, xva), yva)
        val_rows.append(pd.DataFrame({"layer": layer, "column": np.arange(n_cls), "val_auroc": au.cpu().numpy()}))
        print(f"layer {layer}: {n_cls} directions; held-out-prompt token AUROC mean {au.nanmean():.4f}", flush=True)
    pd.concat(val_rows).to_parquet(d / f"{args.prefix}_val_auroc.parquet", index=False)


if __name__ == "__main__":
    main()
