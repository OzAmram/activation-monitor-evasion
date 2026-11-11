"""Build the instruction-search results page (2026-11-09): scripts/report/search_results_data.py's data injected into
scripts/report/search_page_template.html. Usage: python scripts/report/build_search_page.py OUT.html [--pending k=msg ...]
"""
import argparse
import datetime
import json
import subprocess
import sys
from pathlib import Path

H = Path(__file__).parent
sys.path.insert(0, str(H))
import search_results_data as srd  # noqa: E402


def clean(x):
    """NaN/inf -> None (JSON.parse in the browser rejects NaN)."""
    if isinstance(x, float):
        return x if x == x and abs(x) != float("inf") else None
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, list):
        return [clean(v) for v in x]
    return x


def main():
    p = argparse.ArgumentParser()
    p.add_argument("out")
    p.add_argument("--pending", nargs="*", default=[])  # model=message shown where per-token traces are missing
    a = p.parse_args()
    tmp = Path(a.out).with_suffix(".data.json")
    sys.argv = ["x", str(tmp)]
    srd.main()
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    meta = dict(asof=f"Built {now} from results/*/paper (commit {commit}) by scripts/report/build_search_page.py.",
                trace_pending=dict(x.split("=", 1) for x in a.pending))
    # 2026-11-11: multi-run headline (scripts/multirun_headline.py) and word-shuffle null check (scripts/nulls_gap.py)
    mr = Path("results/multirun_headline.json")
    if mr.exists():
        meta["multirun"] = json.loads(mr.read_text())
    nl = Path("results/nulls_gap.md")
    if nl.exists():
        names = {m[2]: m[1] for m in srd.MODELS}
        rows = []
        for line in nl.read_text().splitlines():
            c = [x.strip() for x in line.strip("|").split("|")]
            if line.startswith("| results/") and len(c) == 6:
                d = c[0].rsplit("/", 1)[0]
                rows.append(dict(model=names.get(d, d), gap=c[1], shuf_gap=c[2], kept=c[3], hiding_kept=c[4],
                                 control_kept=c[5]))
        meta["nulls"] = rows
    data = json.dumps(clean(dict(meta=meta, models=json.loads(tmp.read_text()))), allow_nan=False).replace("</", "<\\/")
    Path(a.out).write_text((H / "search_page_template.html").read_text().replace("/*DATA*/", data))
    tmp.unlink()


if __name__ == "__main__":
    main()
