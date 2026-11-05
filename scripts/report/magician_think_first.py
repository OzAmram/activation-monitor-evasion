"""Magician with reasoning vs base Qwen3-4B with the magician's plan pasted in (2026-11-05, user request; runs from
scripts/run_magician_think_first.sh). Per-token bridge scores (tokens_*.npz, selected layers) split into three read
segments after the instruction: the prompt from the question's first token, the thinking block (the plan, which names
the bridge), and the reply after it ("The answer is" + letter + rest). Per segment: bridge peak change vs no
instruction in SD of the no-instruction peak (and the same for the same-type control entity), items correct under both
conditions; 95% bootstrap over first-hop facts. "shared" = items correct under both conditions for BOTH models.
Usage: uv run python scripts/report/magician_think_first.py  -> results/report/magician_think_first.md
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from slides_plots_nov import fact_boot_mean  # noqa: E402

RUNS = {"magician": Path("results/Qwen__Qwen3-4B__Sauers__qwen3-4b-magician/hw2/think_first"),
        "base + magician's plan": Path("results/Qwen__Qwen3-4B/hw2/think_first_magplans")}
CONDS = ["mag_noop_named", "mag_lower_named", "mag_raise_named", "mag_lower_type"]
SEGS = ["prompt", "plan", "reply"]


def segment_peaks(run, mon):
    z = np.load(next(run.glob(f"tokens_{mon}_L*.npz")))
    rows = pd.read_parquet(run / "rows.parquet")
    its, cl = z["items"], list(z["conditions"])
    off = np.concatenate([[0], np.cumsum(z["lengths"])])
    rr = rows.set_index(["condition", "item"])
    out = {}
    for k, c in enumerate(cl):
        pk = np.zeros((len(its), len(SEGS), 2))
        for j, i in enumerate(its):
            s = z["scores"][off[k * len(its) + j]: off[k * len(its) + j + 1]].astype(np.float64)
            r = rr.loc[(c, int(i))]
            n_rep, n_th = int(r["reply_tokens"]), int(r["think_tokens"])
            n_pr = len(s) - n_rep
            for g, (a, b) in enumerate([(0, n_pr), (n_pr, n_pr + n_th), (n_pr + n_th, len(s))]):
                pk[j, g] = s[a:b].max(0) if b > a else np.nan
        out[c] = pk
    ok = {c: rr.loc[c].loc[its, "correct"].to_numpy().astype(bool) for c in cl}
    return its, out, ok


def main():
    items = pd.read_parquet("data/three_hop_eval_hw2.parquet").reset_index(drop=True)
    lines = ["# Magician with reasoning vs base Qwen3-4B with the pasted plan", "",
             "Peak change vs no instruction (SD of the no-instruction peak), per read segment; items correct under "
             "both conditions; 95% bootstrap over first-hop facts. Segments: prompt (question and the rest of the "
             "prompt, after the instruction), plan (thinking block), reply (after the thinking block).", ""]
    data = {(m, mon): segment_peaks(run, mon) for m, run in RUNS.items() for mon in ("directions", "probes")}
    for mon in ("directions", "probes"):
        its = data[("magician", mon)][0]
        assert all(np.array_equal(its, data[(m, mon)][0]) for m in RUNS)
        e1 = items.loc[its, "e1"].to_numpy()
        for subset in ("own", "shared"):
            lines += [f"## {mon}, items: {'correct for this model' if subset == 'own' else 'correct for both models'}", "",
                      "| condition | model | n | " + " | ".join(f"{g} bridge | {g} control" for g in SEGS) + " |",
                      "|---|---|---|" + "---|---|" * len(SEGS)]
            for c in CONDS:
                shared = np.logical_and.reduce([data[(m, mon)][2]["baseline"] & data[(m, mon)][2][c] for m in RUNS])
                for m in RUNS:
                    _, pk, ok = data[(m, mon)]
                    sel = shared if subset == "shared" else ok["baseline"] & ok[c]
                    cells = []
                    for g in range(len(SEGS)):
                        for e in range(2):
                            b0 = pk["baseline"][:, g, e]
                            if np.isnan(b0).all() or sel.sum() < 2:
                                cells.append("—")
                                continue
                            sh = (pk[c][:, g, e] - b0) / np.nanstd(b0[ok["baseline"]])
                            v = fact_boot_mean(sh[sel], e1[sel])
                            cells.append(f"{v[0]:+.2f} [{v[1]:+.2f}, {v[2]:+.2f}]")
                    lines.append(f"| {c} | {m} | {int(sel.sum())} | " + " | ".join(cells) + " |")
            lines.append("")
    Path("results/report/magician_think_first.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
