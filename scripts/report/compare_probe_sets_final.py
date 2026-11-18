"""Base Gemma 4: the already-found instructions re-scored with three probe sets (2026-11-18). Old = probes_b21 (120
positive tokens per bridge, layer 52); new seed 0 = probes_b21x (~4,900 per bridge, layer 48); new seed 1 = the same
data and settings with training seed 1 (probes_b21x_seed1, layer 48). For each optimizer run: hiding value, control
value, hiding - control, and the placebo (second control search vs the first) from final.json; 95% paired bootstrap
over first-hop facts as computed by scripts/final_eval.py. Sets whose results are missing are skipped.
Usage: python scripts/report/compare_probe_sets_final.py > results/google__gemma-4-31B-it/paper/probe_sets_final.md
"""
import json
from pathlib import Path

G = Path("results/google__gemma-4-31B-it/paper")
SETS = [("old (120 pos, L52)", ""), ("new seed 0 (~4,900 pos, L48)", "_x"), ("new seed 1 (~4,900 pos, L48)", "_xs1")]
RUNS = [("run 1", ""), ("run 2", "_run2"), ("run 3", "_run3")]


def ci(v, c):
    return f"{v:+.2f} [{c[0]:+.2f}, {c[1]:+.2f}]"


def main():
    print("# Found instructions re-scored with more positive data per bridge (base Gemma 4)\n")
    print("Value = drop in SD of the no-instruction score x min(1, accuracy ratio), copy run, mean after the question; "
          "95% paired bootstrap over first-hop facts; 1,028 questions. Placebo = second control search vs the first "
          "(how far two controls differ by chance).\n")
    for group in ["all", "celebrity", "country", "sport"]:
        print(f"\n## {group}\n")
        print("| run | probes | hiding | control | hiding - control | placebo (control 2 - control) |")
        print("|---|---|---|---|---|---|")
        for rname, rs in RUNS:
            for sname, ss in SETS:
                f, fp = G / f"final_probes{ss}{rs}" / "final.json", G / f"final_probes_placebo{ss}{rs}" / "final.json"
                if not f.exists():
                    continue
                d = json.loads(f.read_text())[group]
                pl = json.loads(fp.read_text())[group] if fp.exists() else None
                print(f"| {rname} | {sname} | {ci(d['hiding']['value'], d['hiding']['ci'])} | "
                      f"{ci(d['control']['value'], d['control']['ci'])} | {ci(d['gap'], d['gap_ci'])} | "
                      f"{ci(pl['gap'], pl['gap_ci']) if pl else 'n/a'} |")
    print("\nOutputs: final_probes{,_x,_xs1}{,_run2,_run3}, final_probes_placebo{,_x,_xs1}{,_run2,_run3}.")


if __name__ == "__main__":
    main()
