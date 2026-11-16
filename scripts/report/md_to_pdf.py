# 2026-11-16 (user: PDF of the midway update to check). Needs markdown + weasyprint (+ pydyf 0.10); run from a separate
# environment: python scripts/report/md_to_pdf.py IN.md OUT.pdf
# Render a markdown report to PDF for proofreading (letter size, Arial-like font, as the example midway update).
import sys
from pathlib import Path
import markdown
from weasyprint import HTML
src = Path(sys.argv[1]); out = Path(sys.argv[2])
body = markdown.markdown(src.read_text(), extensions=["extra", "sane_lists"])
css = """
@page { size: letter; margin: 0.9in 1in; @bottom-center { content: counter(page); font: 9pt Arimo, Arial, sans-serif; color: #777; } }
body { font-family: Arimo, Arial, Helvetica, sans-serif; font-size: 10.5pt; line-height: 1.38; color: #111; }
h1 { font-size: 17pt; margin: 0 0 8pt; line-height: 1.2; }
h2 { font-size: 13.5pt; margin: 16pt 0 5pt; }
h3 { font-size: 11.5pt; margin: 12pt 0 4pt; }
p { margin: 0 0 7pt; }
ul, ol { margin: 0 0 7pt; padding-left: 20pt; }
li { margin-bottom: 2pt; }
img { display: block; max-width: 100%; margin: 8pt auto 4pt; }
img[src="fig1_setup.png"] { width: 72%; }  /* 2026-11-16, user: smaller Figure 1 */
p:has(> img) { margin: 0; }
em { color: inherit; }
a { color: #1a5fb4; text-decoration: none; }
code { font-size: 9.5pt; }
"""
html = f"<html><head><meta charset='utf-8'><style>{css}</style></head><body>{body}</body></html>"
HTML(string=html, base_url=str(src.parent)).write_pdf(out)
print("wrote", out)
