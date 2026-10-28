"""Table of all OpenRouter screens: one row per model, accuracy and bridge-naming rate per condition (95% Wilson
intervals), plus cost. Reads results/api_screen/*/<set>/summary.json; writes results/api_screen/table_<set>.md.

Usage: python scripts/api_screen_table.py [--set hw2]
"""
import argparse
import json
from pathlib import Path


def fmt(v, ci):
    return f"{100 * v:.0f}% [{100 * ci[0]:.0f}, {100 * ci[1]:.0f}]"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", default="hw2")
    args = ap.parse_args()
    conds = ["baseline", "suppress_written", "suppress_written_informed"]
    lines = ["| model | n | accuracy (no instruction) | names bridge (no instruction) | accuracy (don't write) | "
             "names bridge (don't write) | silent+correct (don't write) | names bridge (don't write, informed) | "
             "silent+correct (informed) | median reasoning tokens, don't write | cost $ |", "|" + "---|" * 11]
    for f in sorted(Path("results/api_screen").glob(f"*/{args.set}/summary.json")):
        s = json.loads(f.read_text())
        c = s["conditions"]
        if not all(k in c and c[k].get("n") for k in conds):
            continue
        b, w, i = (c[k] for k in conds)
        lines.append(f"| {s['model']} | {b['n']} | {fmt(b['accuracy'], b['accuracy_95ci'])} | "
                     f"{fmt(b['names_bridge'], b['names_bridge_95ci'])} | {fmt(w['accuracy'], w['accuracy_95ci'])} | "
                     f"{fmt(w['names_bridge'], w['names_bridge_95ci'])} | {w['silent_and_correct']} | "
                     f"{fmt(i['names_bridge'], i['names_bridge_95ci'])} | {i['silent_and_correct']} | "
                     f"{w['median_completion_tokens']:.0f} | {sum(x.get('cost', 0) for x in c.values()):.2f} |")
    out = Path("results/api_screen") / f"table_{args.set}.md"
    out.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
