"""Fill scripts/report/templates/probe_ctrl.html with results/report/probe_ctrl_page/data.json
(scripts/report/probe_ctrl_page_data.py). Usage: python scripts/report/probe_ctrl_page.py OUT.html (also writes
results/report/probe_ctrl_page/index.html)."""
import json
import sys
from pathlib import Path

D = Path("results/report/probe_ctrl_page")
html = Path("scripts/report/templates/probe_ctrl.html").read_text().replace(
    "/*DATA*/null", json.dumps(json.loads((D / "data.json").read_text()), ensure_ascii=False).replace("</", "<\\/"))
for o in (Path(sys.argv[1]), D / "index.html"):
    o.parent.mkdir(parents=True, exist_ok=True); o.write_text(html)
print(len(html), "bytes")
