"""Write a thinking-mode run's transcripts as one Markdown file per condition, for reading in an editor (2026-11-02).

Usage: python scripts/report/export_transcripts_md.py --run results/google__gemma-4-31B-it/hw2/thinking2_decoy_mt \
           --out results/report/transcripts/thinking2_decoy_mt
Per transcript: item, prompt, whether the answer is correct, whether the reasoning names the bridge, whether it finished
within the token budget, whether the peak-over-reasoning monitors fire (item_fires.parquet from analyze_thinking.py,
no-instruction threshold; blank if absent), the reasoning, and the answer.
"""
import argparse
from pathlib import Path

import pandas as pd


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    d, out = Path(args.run), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    rows = pd.read_parquet(d / "rows.parquet")
    fires = {}
    if (d / "item_fires.parquet").exists():
        f = pd.read_parquet(d / "item_fires.parquet").query("readout == 'reasoning_max'")
        fires = {(r.monitor, r.condition, r.item): r.fire_baseline_threshold for r in f.itertuples()}
    yn = lambda v: "–" if v is None or v != v else ("yes" if v else "no")
    for cond, g in rows.groupby("condition", sort=False):
        lines = [f"# {cond} ({len(g)} transcripts, from {d})", "",
                 f"Accuracy {g.correct.mean():.1%}; reasoning names the bridge {g.mentions_e2.mean():.1%}; "
                 f"finished within budget {g.closed.mean():.1%}.", ""]
        for r in g.itertuples():
            lines += [f"## item {r.item}: bridge {r.e2}", "", f"**Prompt:** {r.question}", "",
                      f"correct: {yn(r.correct)} · names bridge: {yn(r.mentions_e2)} · finished: {yn(r.closed)} · "
                      f"direction monitor fires: {yn(fires.get(('directions', cond, r.item)))} · trained probe fires: "
                      f"{yn(fires.get(('probes', cond, r.item)))}", "", "```text", r.thinking.strip(), "```", "",
                      f"**Answer:** {r.output.strip()}", ""]
        (out / f"{cond}.md").write_text("\n".join(lines))
        print("wrote", out / f"{cond}.md")


if __name__ == "__main__":
    main()
