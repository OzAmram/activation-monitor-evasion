"""Chart data for the Nov 12-15 summary page (2026-11-15): per layer, hiding - control for each search run and placebo
run, read from robust.md tables (scripts/report/robust_table.py; 95% bootstrap over first-hop facts). 2026-11-15 (user:
add probe AUC vs layer): per layer, the probe's bridge-detection AUROC on three-hop pool questions (layer_selection.json
of scripts/probes/select_layer_pool.py: mean over bridges, peak score, no instruction; bootstrap standard error) and
its validation AUROC on the held-out training template (val_auroc.parquet, mean over the 21 bridges).
Usage: python scripts/report/summary_page_data.py --out results/summary_1115/chart_data.json
"""
import argparse
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from robust_summary import parse  # noqa: E402

G4, Q, C9 = "results/google__gemma-4-31B-it/paper", "results/Qwen__Qwen3.5-27B/paper", \
    "results/serteal__neural-chameleon-gemma_2_9b-layer_12/paper"
PANELS = [  # (id, title, robust dir, readout group, optimized layer, layer selection json or None, val_auroc parquet)
    ("g4", "Gemma 4 31B, paper probe", f"{G4}/robust_eval_st", "base|probes", 52,
     f"{G4}/layersel_pool/layer_selection.json", f"{G4}/probes_b21/probes_mt_val_auroc.parquet"),
    ("g4st", "Gemma 4 31B, single-turn-only probe", f"{G4}/robust_eval_st", "st|probes", 52,
     None, f"{G4}/probes_b21_st/val_auroc.parquet"),
    ("qwen", "Qwen 3.5 27B, own probe", f"{Q}/robust_eval_p3", "own|probes", 56,
     f"{Q}/layersel_pool/layer_selection.json", f"{Q}/probes_b21/val_auroc.parquet"),
    ("cham9b", "9B chameleon, own probe", f"{C9}/robust_eval", "own|probes", 12,
     f"{C9}/layersel_pool_opener/layer_selection.json", f"{C9}/probes_b21/val_auroc.parquet"),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = []
    for pid, title, d, g, opt, ls, va in PANELS:
        r = parse(Path(d) / "robust.md")
        heads = sorted({k[2] for k in r})
        lays = sorted({int(k[1].rsplit("|", 1)[1]) for k in r if k[1].rsplit("|", 1)[0] == g})
        wins = {}
        for w in ("after_q", "reply", "max"):
            wins[w] = {h: [list(r[w, f"{g}|{l}", h]) for l in lays] for h in heads}
        auc = {}
        if ls:
            j = json.loads(Path(ls).read_text())["probes"]
            m = dict(zip(j["layers"], zip(j["score"], j["se"])))
            auc["task"] = [list(m[l]) if l in m else None for l in lays]
        v = pd.read_parquet(va).groupby("layer")["val_auroc"].mean()
        auc["val"] = [float(v[l]) if l in v.index else None for l in lays]
        out.append(dict(id=pid, title=title, source=f"{d}/robust.md", readout=g, optimized=opt, layers=lays, windows=wins,
                        auc=auc, auc_source=[x for x in (ls, va) if x]))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(out))
    print(f"{len(out)} panels -> {a.out}")


if __name__ == "__main__":
    main()
