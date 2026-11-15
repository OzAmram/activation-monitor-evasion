"""Chart data for the Nov 12-15 summary page (2026-11-15): per layer, hiding - control for each search run and placebo
run, read from robust.md tables (scripts/report/robust_table.py; 95% bootstrap over first-hop facts).
Usage: python scripts/report/summary_page_data.py --out results/summary_1115/chart_data.json
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from robust_summary import parse  # noqa: E402

PANELS = [  # (id, title, robust dir, readout group, optimized layer)
    ("g4", "Gemma 4 31B, paper probe", "results/google__gemma-4-31B-it/paper/robust_eval_st", "base|probes", 52),
    ("g4st", "Gemma 4 31B, single-turn-only probe", "results/google__gemma-4-31B-it/paper/robust_eval_st", "st|probes", 52),
    ("qwen", "Qwen 3.5 27B, own probe", "results/Qwen__Qwen3.5-27B/paper/robust_eval_p3", "own|probes", 56),
    ("cham9b", "9B chameleon, own probe", "results/serteal__neural-chameleon-gemma_2_9b-layer_12/paper/robust_eval",
     "own|probes", 12),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = []
    for pid, title, d, g, opt in PANELS:
        r = parse(Path(d) / "robust.md")
        heads = sorted({k[2] for k in r})
        lays = sorted({int(k[1].rsplit("|", 1)[1]) for k in r if k[1].rsplit("|", 1)[0] == g})
        wins = {}
        for w in ("after_q", "reply", "max"):
            wins[w] = {h: [list(r[w, f"{g}|{l}", h]) for l in lays] for h in heads}
        out.append(dict(id=pid, title=title, source=f"{d}/robust.md", readout=g, optimized=opt, layers=lays, windows=wins))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(out))
    print(f"{len(out)} panels -> {a.out}")


if __name__ == "__main__":
    main()
