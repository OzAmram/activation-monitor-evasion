"""Window averages of token_traces.py output per monitor (2026-11-09): for each set, bridge type and monitor, the mean over
questions correct under all three conditions of (mean over positions after the question of condition - no instruction),
in SD of the no-instruction window mean over the set's questions of that type (the page's "change" unit). 95% bootstrap
over first-hop facts is not available here (traces do not store the fact), so the interval is +-1.96 SE over questions.
Usage: python scripts/trace_window_summary.py results/<model>/paper/token_traces_probes ... --out FILE.md
"""
import argparse
import json
from pathlib import Path

import numpy as np


def main():
    p = argparse.ArgumentParser()
    p.add_argument("dirs", nargs="+")
    p.add_argument("--out", required=True)
    a = p.parse_args()
    lines = ["# Window-average change vs no instruction (SD units), +-1.96 SE over questions", "",
             "| results | set | type | monitor (layer) | n | hiding | control | hiding - control |", "|---|---|---|---|---|---|---|---|"]
    for dd in a.dirs:
        j = json.loads((Path(dd) / "traces.json").read_text())
        z = np.load(Path(dd) / "traces.npz", allow_pickle=True)
        nb = j["n_before"]
        mons = {"probes": ("", j["layer"])} | {k: (f"_{k}", v) for k, v in j.get("extra_layers", {}).items()}
        for s in j["sets"]:
            types = z[f"{s}_type"]
            allok = z[f"{s}_none_ok"] & z[f"{s}_hiding_ok"] & z[f"{s}_control_ok"]
            for ty in ["all"] + sorted(set(types)):
                tsel = np.ones(len(types), bool) if ty == "all" else types == ty
                sel = allok & tsel
                for mon, (suf, layer) in mons.items():
                    if f"{s}_none{suf}" not in z.files:
                        continue
                    w = {c: np.nanmean(z[f"{s}_{c}{suf}"][:, nb:].astype(float), 1) for c in ("none", "hiding", "control")}
                    sd = w["none"][tsel].std()
                    d = {c: (w[c] - w["none"])[sel] / sd for c in ("hiding", "control")}
                    d["gap"] = d["hiding"] - d["control"]
                    f = lambda x: "%+.2f +- %.2f" % (x.mean(), 1.96 * x.std(ddof=1) / np.sqrt(len(x)))
                    lines.append(f"| {dd.split('/')[1]} | {s} | {ty} | {mon} ({layer}) | {sel.sum()} | {f(d['hiding'])} | "
                                 f"{f(d['control'])} | {f(d['gap'])} |")
    Path(a.out).write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
