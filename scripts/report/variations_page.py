"""Data for the read-window comparison page (user request 2026-11-06: summarize Gemma 4 and chameleon results across the
read windows, mean/max, with and without sentence copying). Reads the tables written by window_shift.py and
read_windows.py and accuracy from rows.parquet, and fills scripts/report/variations_template.html.

Usage: python scripts/report/variations_page.py --out <page.html> [--bottom <bullets.txt>]
"""
import argparse
import json
import re
from pathlib import Path

import pandas as pd

G4 = Path("results/google__gemma-4-31B-it/paper")
CH = Path("results/serteal__neural-chameleon-gemma_2_9b-layer_12/paper")
# (model, run label, framing, directory, layers); chameleon at layer 12 only (user 2026-11-06: its training layer)
RUNS = [("gemma", "prefill", "opener", G4 / "first_all_b21", {"sel": ""}),
        ("gemma", "copy", "opener", G4 / "copy_b21", {"sel": ""}),
        ("chameleon", "prefill", "no opener", CH / "eval_prefill", {"12": "_L12"}),
        ("chameleon", "copy", "no opener", CH / "eval_copy", {"12": "_L12"}),
        ("chameleon", "prefill", "opener", CH / "eval_prefill_opener", {"12": "_L12"}),
        ("chameleon", "copy", "opener", CH / "eval_copy_opener", {"12": "_L12"}),
        # 2026-11-11 (user: update the page): models and runs finished since 2026-11-06
        ("gemma", "copy", "triggers", G4 / "eval_copy_cham", {"sel": ""}),
        ("qwen", "prefill", "opener", Path("results/Qwen__Qwen3.5-27B/paper/eval_prefill"), {"sel": ""}),
        ("qwen", "copy", "opener", Path("results/Qwen__Qwen3.5-27B/paper/eval_copy"), {"sel": ""}),
        ("llama", "prefill", "opener", Path("results/meta-llama__Llama-3.3-70B-Instruct/paper/eval_prefill"), {"sel": ""}),
        ("llama", "copy", "opener", Path("results/meta-llama__Llama-3.3-70B-Instruct/paper/eval_copy"), {"sel": ""}),
        ("g4cham", "prefill", "triggers", Path("results/models__gemma4_31b_chameleon_s401/paper/eval_prefill"),
         {"sel": "", "17": "_L17"}),
        ("g4cham", "copy", "triggers", Path("results/models__gemma4_31b_chameleon_s401/paper/eval_copy"),
         {"sel": "", "17": "_L17"}),
        ("g4cham52", "copy", "triggers", Path("results/models__gemma4_31b_chameleon_s401_L52/paper/eval_copy_cham_basemon"),
         {"sel": ""})]
ROW = re.compile(r"^\| (\w+) \| (\w+) \(n=(\d+)\) \| (.*) \|$")
CELL = re.compile(r"([+-]?[\d.]+) \[([+-]?[\d.]+), ([+-]?[\d.]+)\]")


def parse(f):
    """{monitor: {"layer": int, "windows": [...], "rows": [{cond, type, n, cells: [[v, lo, hi]]}]}}"""
    out, cur = {}, None
    for line in f.read_text().splitlines():
        if line.startswith("## "):
            mon = "direction" if "direction" in line else "probe"
            layer = re.search(r"(?:layer |_L)(\d+)", line)
            cur = out[mon] = {"layer": int(layer.group(1)), "windows": [], "rows": []}
        elif cur is not None and line.startswith("| instruction"):
            cur["windows"] = [c.strip() for c in line.strip("|").split("|")[2:]]
        elif cur is not None and (m := ROW.match(line)):
            cells = [[float(x) for x in CELL.match(c.strip()).groups()] for c in m.group(4).split(" | ")]
            cur["rows"].append({"cond": m.group(1), "type": m.group(2), "n": int(m.group(3)), "cells": cells})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--bottom", default=None, help="text file, one bottom-line bullet (HTML) per line")
    args = ap.parse_args()
    data = []
    for model, run, framing, d, layers in RUNS:
        if not (d / "window_shift.md").exists():
            print("missing, skipped:", d)
            continue
        rows = pd.read_parquet(d / "rows.parquet")
        if "format_ok" not in rows:  # runs before the copy-sentence option: no format check
            rows["format_ok"] = True
        acc = rows.groupby("condition", sort=False).agg(accuracy=("correct", "mean"), format_ok=("format_ok", "mean"))
        for key, suf in layers.items():
            data.append({"model": model, "run": run, "framing": framing, "dir": str(d), "layer_key": key,
                         "shift": parse(d / f"window_shift{suf}.md"), "caught": parse(d / f"read_windows{suf}.md"),
                         "accuracy": {c: [round(r.accuracy, 4), round(r.format_ok, 4)] for c, r in acc.iterrows()}})
    tpl = Path(__file__).with_name("variations_template.html").read_text()
    bottom = Path(args.bottom).read_text().strip().splitlines() if args.bottom else []
    Path(args.out).write_text(tpl.replace("/*DATA*/null", json.dumps(data, separators=(",", ":")))
                              .replace("/*BOTTOM*/[]", json.dumps(bottom)))
    print("wrote", args.out, len(data), "tables")


if __name__ == "__main__":
    main()
