"""Old (120 positives per bridge) vs extra-positives (~4,900) probes for one model (2026-11-19; base Gemma 4 has its own,
more detailed scripts). Reads only saved results:
  layer selection: <paper>/<old layersel>/layer_selection.json vs <paper>/layersel_pool_x/layer_selection.json (probes)
  found instructions re-scored: <searches>/final_probes{,_x}{,_run2,_run3}/final.json and final_probes_placebo{,_x}...
  pooled searches: hiding outcomes vs control (+ second control) outcomes per probe set, permutation p
Usage: python scripts/report/compare_model_probes.py --paper results/<model>/paper [--searches <dir>] [--old-layersel layersel_pool]
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from pooled_search_compare import outcomes, perm_p  # noqa: E402


def fv(v):  # None = the instruction broke the accuracy rule on these questions
    return "rejected (accuracy)" if v is None else f"{v:+.2f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--paper", required=True)
    ap.add_argument("--searches", default=None, help="folder with the search and final_probes* results (default: --paper)")
    ap.add_argument("--old-layersel", default="layersel_pool")
    a = ap.parse_args()
    P = Path(a.paper); S = Path(a.searches or a.paper)
    print(f"# Old vs extra-positives probes: {P}\n")
    o = json.loads((P / a.old_layersel / "layer_selection.json").read_text())["probes"]
    n = json.loads((P / "layersel_pool_x" / "layer_selection.json").read_text())["probes"]
    print(f"## Layer selection (selected: old L{o['selected_layer']}, new L{n['selected_layer']})\n")
    print("| layer | old | new |\n|---|---|---|")
    for i, L in enumerate(n["layers"]):
        j = o["layers"].index(L) if L in o["layers"] else None
        print(f"| {L} | {'' if j is None else f'{o['score'][j]:.3f} ± {o['se'][j]:.3f}'} | {n['score'][i]:.3f} ± {n['se'][i]:.3f} |")
    print("\n## Found instructions re-scored (all questions; hiding - control and placebo with 95% bootstrap over first-hop facts)\n")
    print("| run | probes | layer | hiding | control | hiding - control | placebo |\n|---|---|---|---|---|---|---|")
    for run, rs in [(1, ""), (2, "_run2"), (3, "_run3")]:
        for name, ss in [("old", ""), ("new", "_x")]:
            f = S / f"final_probes{ss}{rs}" / "final.json"
            if not f.exists():
                continue
            d = json.loads(f.read_text()); g = d["all"]
            fp = S / f"final_probes_placebo{ss}{rs}" / "final.json"
            pl = json.loads(fp.read_text())["all"] if fp.exists() else None
            ci = lambda v, c: f"{v:+.2f} [{c[0]:+.2f}, {c[1]:+.2f}]"
            print(f"| {run} | {name} | {d['layer']} | {fv(g['hiding']['value'])} | {fv(g['control']['value'])} | "
                  f"{ci(g['gap'], g['gap_ci'])} | {ci(pl['gap'], pl['gap_ci']) if pl else '–'} |")
    print("\n## Searches as samples (hiding outcomes vs control and second-control outcomes)\n")
    print("| probes | bridges | hiding | control | mean hiding - mean control | in control SDs | best hiding | best control | permutation p | dropped (accuracy rule) |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for name, ss in [("old", ""), ("new", "_x")]:
        for grp in ("all", "country", "celebrity", "sport"):
            h, c, dropped = outcomes(S, ss, ["", "_run2", "_run3"], grp)
            if len(h) == 0 or len(c) < 2:
                continue
            sd = c.std(ddof=1); diff = h.mean() - c.mean()
            print(f"| {name} | {grp} | {', '.join(f'{x:+.2f}' for x in h)} | {', '.join(f'{x:+.2f}' for x in c)} | {diff:+.2f} | "
                  f"{diff / sd:+.1f} | {h.min():+.2f} | {c.min():+.2f} | {perm_p(h, c):.3f} | {dropped} |")


if __name__ == "__main__":
    main()
