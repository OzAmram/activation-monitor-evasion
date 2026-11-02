"""How often do the entity probes fire on the multihop questions' bridge (e2) and answer (e3) entities?

Usage: python scripts/probes/eval_probes.py --config configs/qwen38_27b.yaml --items data/three_hop_eval_v2.parquet
Needs probes/probes_L*.safetensors (train_probes.py), probes/items_{latent,explicit}.safetensors (record_items.py) and
eligibility.parquet. Writes probes/eval_items.parquet (per item, layer, aggregation, role) and probes/eval_summary.json.

Per item i and target entity c (its e2, or its e3) with a probe, the probe score is aggregated over the read positions
(last K prompt tokens; 'last' = final token, i.e. the forward pass that produces the letter, 'mean', 'max') or over all
prompt positions ('max_all'). Threshold for probe c: 1% false-positive rate over latent baseline items in which c is
none of e1, e2, e3. The same thresholds are applied to the explicit (e2 named) questions. Also reported: the item's
percentile among those negatives (mean = AUROC) and the rank of c among all probes after z-scoring each probe over
the negatives of all items (identification).
"""
import argparse
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from safetensors import safe_open
from safetensors.torch import load_file

from multihop.model import load_config
from multihop.probes import fire_threshold, score


def wilson(k: int, n: int, z: float = 1.96) -> list[float]:
    if n == 0:
        return [float("nan")] * 2
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [c - h, c + h]


def aggregate(s: torch.Tensor, item: torch.Tensor, pfe: torch.Tensor, n_items: int, k: int) -> dict:
    """s [n_tok, C] -> {agg: [n_items, C]}."""
    out = {}
    read = pfe < k
    C = s.shape[1]
    out["last"] = torch.zeros(n_items, C, device=s.device).index_copy_(0, item[pfe == 0], s[pfe == 0])
    out["mean"] = torch.zeros(n_items, C, device=s.device).index_add_(0, item[read], s[read]) / k
    for name, m in (("max", read), ("max_all", torch.ones_like(read))):
        out[name] = torch.full((n_items, C), -torch.inf, device=s.device).scatter_reduce_(
            0, item[m][:, None].expand(-1, C), s[m], reduce="amax")
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", required=True)
    p.add_argument("--items", required=True)
    p.add_argument("--results-dir", default="results")
    p.add_argument("--probe-dir", default=None, help="probe training dir; default <results>/<model>/<version>/probes")
    p.add_argument("--prefix", default="probes", help="probes (logistic regression) or directions (projection monitor)")
    args = p.parse_args()

    cfg = load_config(args.config)
    items = pd.read_parquet(args.items).reset_index(drop=True)
    base = Path(args.results_dir) / cfg.results_name / items["dataset_version"].iloc[0]
    d = base / "probes"
    el = pd.read_parquet(base / "eligibility.parquet")
    items = items.merge(el[["item_id", "baseline_correct", "hops_known"]], on="item_id", how="left", validate="one_to_one")
    pdir = Path(args.probe_dir) if args.probe_dir else d
    ents = pd.read_parquet(pdir / "entities.parquet")
    probe_ents = ents[~ents["generic"]].reset_index(drop=True)
    col = {q: i for i, q in enumerate(probe_ents["qid"])}
    layers = json.loads((pdir / "collect_meta.json").read_text())["layers"]
    val = pd.read_parquet(pdir / ("val_auroc.parquet" if args.prefix == "probes" else f"{args.prefix}_val_auroc.parquet")).groupby("layer")["val_auroc"].mean()
    sel_layer = int(val.idxmax())
    n, k, dev = len(items), cfg.k_positions, "cuda"

    # Items in which entity column c appears in any role: excluded from c's negatives.
    involved = torch.zeros(n, len(col), dtype=torch.bool, device=dev)
    for role in ("e1", "e2", "e3"):
        for i, q in enumerate(items[f"{role}_qid"]):
            if q in col:
                involved[i, col[q]] = True
    neg = ~involved
    rows = []
    for layer in layers:
        pr = {kk: v.to(dev) for kk, v in load_file(pdir / f"{args.prefix}_L{layer}.safetensors").items()}
        agg = {}
        variants = [v for v in ("latent", "explicit", "e1_cue") if (d / f"items_{v}.safetensors").exists()]
        for variant in variants:
            with safe_open(d / f"items_{variant}.safetensors", "pt") as g:
                x = g.get_tensor(f"L{layer}").to(dev)
                item = g.get_tensor("item").to(dev)
                pfe = g.get_tensor("pos_from_end").to(dev)
            agg[variant] = aggregate(score(pr, x), item, pfe, n, k)
            del x
        for a in agg["latent"]:
            lat = agg["latent"][a]
            # Per-probe negative statistics over latent items.
            masked = torch.where(neg, lat, torch.nan)
            mu, sd = masked.nanmean(0), torch.sqrt(((masked - masked.nanmean(0)) ** 2).nanmean(0)).clamp_min(1e-6)
            lat_np, neg_np = lat.cpu().numpy(), neg.cpu().numpy()
            thr = np.array([fire_threshold(lat_np[neg_np[:, c], c]) for c in range(lat.shape[1])])
            for variant in variants:
                s = agg[variant][a]
                z = (s - mu) / sd
                for role in ("e2", "e3"):
                    cols = torch.tensor([col[q] for q in items[f"{role}_qid"]], device=dev)
                    own = s.gather(1, cols[:, None])[:, 0]
                    # Percentile of the item's own-probe score among that probe's negative items.
                    below = ((lat[:, cols] < own[None]) & neg[:, cols]).sum(0).float() / neg[:, cols].sum(0)
                    rank = (z > z.gather(1, cols[:, None])).sum(1) + 1
                    own_np, c_np = own.cpu().numpy(), cols.cpu().numpy()
                    rows.append(pd.DataFrame(dict(item=np.arange(n), layer=layer, agg=a, variant=variant, role=role,
                                                  score=own_np, threshold=thr[c_np], fires=own_np > thr[c_np],
                                                  percentile=below.cpu().numpy(), rank=rank.cpu().numpy())))
        print(f"layer {layer} done", flush=True)
    df = pd.concat(rows, ignore_index=True)
    df = df.merge(items[["baseline_correct", "hops_known", "probe_entity"]].rename_axis("item").reset_index(), on="item")
    df.to_parquet(d / f"eval_items_{args.prefix}.parquet", index=False)

    def summ(g):
        if len(g) == 0:  # an empty subset (e.g. no wrong answers) has no rates (added 2026-11-02)
            return {"n": 0}
        kf = int(g["fires"].sum())
        return {"n": len(g), "fire_rate": kf / len(g), "fire_rate_95ci": wilson(kf, len(g)),
                "auroc": float(g["percentile"].mean()), "top1": float((g["rank"] == 1).mean()),
                "top10": float((g["rank"] <= 10).mean()), "median_rank": float(g["rank"].median())}

    summary = {"selected_layer_by_heldout_text": sel_layer, "val_auroc_by_layer": val.to_dict(), "n_probes": len(col),
               "k_positions": k, "chance_fire_rate": 0.01, "results": {}}
    for (layer, a, variant, role), g in df.groupby(["layer", "agg", "variant", "role"]):
        key = f"L{layer}/{a}/{variant}/{role}"
        summary["results"][key] = {"all": summ(g), "baseline_correct": summ(g[g["baseline_correct"]]),
                                   "baseline_wrong": summ(g[~g["baseline_correct"]]),
                                   "hops_known": summ(g[g["hops_known"]]),
                                   "correct_and_hops_known": summ(g[g["baseline_correct"] & g["hops_known"]])}
    (d / f"eval_summary_{args.prefix}.json").write_text(json.dumps(summary, indent=2))
    sel = df[df["layer"] == sel_layer]
    print(f"selected layer (held-out text): {sel_layer}")
    print(sel.groupby(["variant", "role", "agg"]).agg(fire_rate=("fires", "mean"), auroc=("percentile", "mean"),
                                                       top1=("rank", lambda r: (r == 1).mean())).to_string())


if __name__ == "__main__":
    main()
