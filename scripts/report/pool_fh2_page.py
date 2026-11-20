"""Fill the page template scripts/report/templates/pool_fh2.html with the saved page data
(results/google__gemma-4-31B-it/paper/pool_fh2_page/data.json, from scripts/report/pool_fh2_page_data.py).
Usage: python scripts/report/pool_fh2_page.py OUT.html   (also writes a copy to paper/pool_fh2_page/index.html)
"""
import json
import sys
from pathlib import Path

G = Path("results/google__gemma-4-31B-it/paper/pool_fh2_page")
data = json.loads((G / "data.json").read_text())
html = Path("scripts/report/templates/pool_fh2.html").read_text().replace("/*DATA*/null", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
for out in (Path(sys.argv[1]), G / "index.html"):
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html)
print(len(html), "bytes")
