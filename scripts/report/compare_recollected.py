"""Regenerated monitor training data vs the stored data (2026-11-12, base monitors at layers 17 and 30): per chunk, the
fraction of single-turn responses with identical text, and the relative difference of the layer-16 activations
(|new - old| / |old|, rows matched by position). Identical text should give near-zero differences.
Usage: python scripts/report/compare_recollected.py --new DIR --old DIR [--subdir activations] [--out FILE.md]
"""
import argparse
from pathlib import Path

import pandas as pd
import torch
from safetensors import safe_open


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--new", required=True)
    p.add_argument("--old", required=True)
    p.add_argument("--subdir", default="activations")
    p.add_argument("--layer", default="L16")
    p.add_argument("--out", default=None)
    a = p.parse_args()
    lines = [f"# {a.new} vs {a.old} ({a.subdir}, {a.layer})", "",
             "| chunk | rows new / old | same entity labels | rel. diff median | rel. diff max |", "|---|---|---|---|---|"]
    for f in sorted((Path(a.new) / a.subdir).glob("chunk_*.safetensors")):
        g = Path(a.old) / a.subdir / f.name
        with safe_open(f, "pt") as fn, safe_open(g, "pt") as fo:
            xn, xo = fn.get_tensor(a.layer).float(), fo.get_tensor(a.layer).float()
            en, eo = fn.get_tensor("entity"), fo.get_tensor("entity")
        n = min(len(xn), len(xo))
        same = (en[:n] == eo[:n]).float().mean().item()
        rd = ((xn[:n] - xo[:n]).norm(dim=1) / xo[:n].norm(dim=1).clamp_min(1e-6))
        lines.append(f"| {f.stem} | {len(xn)} / {len(xo)} | {same:.3f} | {rd.median():.4f} | {rd.max():.4f} |")
        print(lines[-1], flush=True)
    rn, ro = Path(a.new) / "responses.parquet", Path(a.old) / "responses.parquet"
    if a.subdir == "activations" and rn.exists() and ro.exists():
        dn, do = pd.read_parquet(rn), pd.read_parquet(ro)
        m = dn.merge(do, on=["entity", "template"], suffixes=("_new", "_old"))
        lines += ["", f"Single-turn responses: {len(dn)} new, {len(do)} old, {len(m)} matched on (entity, template); "
                  f"identical text {(m.response_new == m.response_old).mean():.3f}"]
        print(lines[-1])
    if a.out:
        Path(a.out).write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
