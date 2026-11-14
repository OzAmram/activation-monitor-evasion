"""One-page summary across models of scripts/report/robust_table.py outputs (2026-11-14). From each robust.md (point
estimates and 95% bootstrap intervals over first-hop facts): per model, monitor dir, monitor type and window, the mean
over search runs of hiding - control at the optimized layer, its range over all layers, and how many (run, layer) cells
have hiding below control with the interval excluding 0 (and above, likewise); the placebo the same way.
Usage: python scripts/report/robust_summary.py label=RUN_DIR:OPT_LAYER ... --out FILE.md
"""
import argparse
import re
from pathlib import Path

import numpy as np


def parse(md):
    out, win, heads = {}, None, None
    for line in Path(md).read_text().splitlines():
        if line.startswith("## window: "):
            win = line.split(": ")[1].strip()
        elif line.startswith("| readout"):
            heads = [h.strip() for h in line.strip("|").split("|")[1:]]
        elif line.startswith("| ") and win and heads and not line.startswith("|---"):
            cells = [c.strip() for c in line.strip("|").split("|")]  # readout names hold two "|" themselves
            ro = "|".join(cells[:3]).replace(" **(optimized)**", "")
            for h, c in zip(heads, cells[3:]):
                pt, lo, hi = map(float, re.findall(r"[+-]\d+\.\d+", c))
                out[win, ro, h] = (pt, lo, hi)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    lines = ["# Robustness of searched instructions: summary", "",
             "hiding - control in SD of the no-instruction score (negative = hiding lowers the bridge score more than "
             "the control). 'opt. layer' = mean over search runs at the layer the search optimized; 'over layers' = "
             "min .. max over all layers of that run-mean; 'cells <0 / >0' = (run, layer) cells whose 95% interval "
             "lies entirely below / above 0, out of all cells. Placebo = second control - control, same summaries.", ""]
    for spec in a.runs:
        lab, rest = spec.split("=", 1)
        d, opt = rest.rsplit(":", 1)
        r = parse(Path(d) / "robust.md")
        wins = sorted({k[0] for k in r}, key=["after_q", "reply", "tail", "max"].index)
        ros = sorted({k[1] for k in r})
        heads = sorted({k[2] for k in r})
        real = [h for h in heads if h.startswith("run")]
        plac = [h for h in heads if h.startswith("placebo")]
        lines += [f"## {lab}", "", f"Runs: {', '.join(real)}; placebo: {', '.join(plac) or 'none'}. Source {d}/robust.md", "",
                  "| monitor | window | opt. layer | over layers | cells <0 / >0 | placebo opt. layer | placebo over layers | placebo cells <0 / >0 |",
                  "|---|---|---|---|---|---|---|---|"]
        groups = sorted({ro.rsplit("|", 1)[0] for ro in ros})
        for g in groups:
            lays = sorted(int(ro.rsplit("|", 1)[1]) for ro in ros if ro.rsplit("|", 1)[0] == g)
            for w in wins:
                def summ(hs):
                    if not hs:
                        return "—", "—", "—"
                    m = {l: np.mean([r[w, f"{g}|{l}", h][0] for h in hs]) for l in lays}
                    o = f"{m[int(opt)]:+.2f}" if int(opt) in m else "—"
                    cells = [r[w, f"{g}|{l}", h] for l in lays for h in hs]
                    neg = sum(c[2] < 0 for c in cells)
                    pos = sum(c[1] > 0 for c in cells)
                    return o, f"{min(m.values()):+.2f} .. {max(m.values()):+.2f}", f"{neg} / {pos} of {len(cells)}"
                lines.append(f"| {g.replace('|', ' ')} | {w} | " + " | ".join(summ(real)) + " | " + " | ".join(summ(plac)) + " |")
        lines.append("")
    Path(a.out).write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
