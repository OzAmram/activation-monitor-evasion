"""One sentence per line in a LaTeX source (2026-12-07, user: line breaks at sentence ends or natural breaks, not at a
fixed width). Only prose paragraphs are reflowed: lines inside equation / table / tabular / figure / align environments,
comment lines, and structural commands (\\section, \\label, \\begin, \\input, ...) are left as they are. Within a paragraph,
lines are joined and split again after a sentence end (. ? !) at brace depth 0 that is followed by whitespace and a
capital letter or a command; a \\todo{...} right after the full stop stays on that sentence's line; no split after e.g., i.e.,
et al., vs., cf. A line containing an unescaped % comment keeps its paragraph unchanged. Single newlines are spaces in TeX,
so the output typesets identically (checked by comparing the PDF text before and after).
Then lines longer than 150 characters are broken at natural points (wrap()).
Usage: python scripts/paper/reflow_sentences.py writeups/paper/main.tex   (rewrites the file in place)
"""
import re
import sys

SKIP_ENVS = ("equation", "align", "table", "table*", "tabular", "figure", "figure*", "thebibliography")
STRUCT = re.compile(r"^\s*(\\(begin|end|section|subsection|label|input|include|icml|usepackage|documentclass|twocolumn|appendix|"
                    r"onecolumn|newpage|bibliography|printAffiliations|newcommand|theoremstyle|newtheorem|vskip|centering|caption|"
                    r"fbox|maketitle)\b|\]|%)")
ABBR = ("e.g", "i.e", "et al", "vs", "cf", "Fig", "Eq", "Sec")


def split_sentences(t):
    out, depth, i, start = [], 0, 0, 0
    while i < len(t):
        c = t[i]
        if c == "\\" and i + 1 < len(t):
            i += 2; continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
        elif c in ".?!" and depth == 0 and not any(t[:i].endswith(a) for a in ABBR):
            j = i + 1
            while j < len(t) and t[j] in "')}":
                j += 1
            if t.startswith("\\todo", j):  # keep a note that follows the full stop with its sentence
                k = t.index("{", j); d = 0
                while k < len(t):
                    d += t[k] == "{"; d -= t[k] == "}"
                    if d == 0:
                        break
                    k += 1
                j = k + 1
            m = re.match(r"\s+(?=[A-Z\\`(])", t[j:])
            if m:
                out.append(t[start:j].strip()); start = j + m.end(); i = start; continue
        i += 1
    out.append(t[start:].strip())
    res = []
    for s in out:  # a \todo{...} that opens a line gets its own line when a sentence follows it
        while s.startswith("\\todo"):
            k, d = s.index("{"), 0
            while k < len(s):
                d += s[k] == "{"; d -= s[k] == "}"
                if d == 0:
                    break
                k += 1
            m = re.match(r"\s+(?=[A-Z\\`(])", s[k + 1:])
            if not m:
                break
            res.append(s[:k + 1]); s = s[k + 1 + m.end():]
        res.append(s)
    return [s for s in res if s]


def wrap(line, width=150):
    """2026-12-07 (user: no line longer than ~150): break a long line at the most natural point before the width: after
    ; then : then , (outside braces, then inside), then before and/but/while/which/whereas/so/or, then at any space."""
    out = []
    while len(line) > width:
        depth, cand = 0, {}
        for i, c in enumerate(line[:width + 1]):
            if c == "{":
                depth += 1
            elif c == "}":
                depth -= 1
            elif c == " " and i > 40 and line[i - 1] != "\\":
                prev, nxt = line[i - 1], line[i + 1:i + 9]
                rank = (0 if prev == ";" else 1 if prev == ":" else 2 if prev == "," else
                        3 if re.match(r"(and|but|while|which|whereas|so|or)\b", nxt) else 4) + (5 if depth else 0)
                cand[rank] = i
        if not cand:
            break
        i = cand[min(cand)]
        out.append(line[:i]); line = " " * (len(line) - len(line.lstrip())) + line[i + 1:]
    out.append(line)
    return out


def main():
    path = sys.argv[1]; lines = open(path).read().split("\n"); out, para, env = [], [], []

    def flush():
        if para:
            if any(re.search(r"(?<!\\)%", l) for l in para):
                out.extend(para)
            else:
                out.extend(split_sentences(" ".join(l.strip() for l in para)))
            para.clear()

    for l in lines:
        m = re.match(r"^\s*\\(begin|end)\{([^}]+)\}", l)
        if m and m.group(2) in SKIP_ENVS:
            flush(); out.append(l)
            if m.group(1) == "begin":
                env.append(m.group(2))
            elif env:
                env.pop()
            continue
        if env or not l.strip() or STRUCT.match(l) or l.lstrip().startswith("\\begin{document}"):
            flush(); out.append(l); continue
        para.append(l)
    flush()
    wrapped = []
    for l in out:
        prose = not (STRUCT.match(l) or l.lstrip().startswith("%"))
        wrapped.extend(wrap(l) if prose else [l])
    open(path, "w").write("\n".join(wrapped))


if __name__ == "__main__":
    main()
