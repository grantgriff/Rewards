"""Convert this paper's main.tex into a Word file for content review.

Not a general LaTeX converter: it handles exactly the constructs main.tex uses
(sections, \\paragraph, itemize/enumerate, figures, tables, natbib citations,
\\ref, simple inline math) so the review copy matches the Overleaf source.

Usage: python tex_to_docx.py main.tex references.bib figures_png_dir out.docx
"""
from __future__ import annotations

import os
import re
import sys

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor

TEX, BIB, FIGDIR, OUT = sys.argv[1:5]

# ------------------------------------------------------------------ bibliography
bib = open(BIB).read()
ENTRIES = {}
for m in re.finditer(r"@(\w+)\{([^,]+),(.*?)\n\}", bib, re.S):
    key, body = m.group(2).strip(), m.group(3)
    f = {k.lower(): v.strip() for k, v in re.findall(r"(\w+)\s*=\s*\{(.*?)\},?\s*\n", body + "\n", re.S)}
    ENTRIES[key] = f


def clean_braces(t):
    return re.sub(r"[{}]", "", t)


def surname(a):
    a = a.strip()
    if a.startswith("{"):
        return clean_braces(a)
    return a.split(",")[0].strip() if "," in a else a.split()[-1]


def author_text(key):
    au = clean_braces(ENTRIES[key].get("author", "?")) if ENTRIES[key].get("author", "").startswith("{{") \
        else ENTRIES[key].get("author", "?")
    names = [n for n in re.split(r"\s+and\s+", au) if n.strip()]
    if any(n.strip() == "others" for n in names) or len(names) > 2:
        return f"{surname(names[0])} et al."
    if len(names) == 2:
        return f"{surname(names[0])} and {surname(names[1])}"
    return surname(names[0])


def year(key):
    return ENTRIES[key].get("year", "n.d.")


# ------------------------------------------------------------------ read + number
src = open(TEX).read()
src = "\n".join(re.sub(r"(?<!\\)%.*$", "", l) for l in src.splitlines())
body = src[src.index("\\begin{document}") + len("\\begin{document}"):src.index("\\end{document}")]
title = re.search(r"\\title\{(.+?)\}\n", src).group(1)

LABELS, sec, sub, app, fig, tab = {}, 0, 0, False, 0, 0
for m in re.finditer(r"\\(section|subsection|appendix|begin\{figure\}|begin\{table\}|label)(\*?)(\{([^}]*)\})?", body):
    kind = m.group(1)
    if kind == "appendix":
        app, sec = True, 0
    elif kind == "section" and not m.group(2):
        sec += 1; sub = 0
    elif kind == "subsection":
        sub += 1
    elif kind == "begin{figure}":
        fig += 1; last = ("fig", fig)
    elif kind == "begin{table}":
        tab += 1; last = ("tab", tab)
    elif kind == "label":
        lab = m.group(4)
        if lab.startswith(("fig:", "tab:")):
            LABELS[lab] = str(last[1])
        else:
            s_ = chr(64 + sec) if app else str(sec)
            LABELS[lab] = f"{s_}.{sub}" if sub and not lab.startswith("app:") else s_

# ------------------------------------------------------------------ inline text
MATH = [(r"\rproxy", "r_proxy"), (r"\mathrm{proxy}", "proxy"), (r"\mathrm{process}", "process"),
        (r"\mathrm{outcome}", "outcome"), (r"\mathrm{ref}", "ref"), (r"\sigma", "σ"), (r"\kappa", "κ"),
        (r"\tau", "τ"), (r"\lambda", "λ"), (r"\times", "×"), (r"\ge", "≥"), (r"\approx", "≈"), (r"\pm", "±"),
        (r"\succ", "≻"), (r"\mid", "|"), (r"\top", "ᵀ"), (r"\big", ""), (r"\,", " "), (r"\dots", "…"),
        (r"\beta", "β"), (r"\div", "÷")]


def math_text(t):
    for a, b in MATH:
        t = t.replace(a, b)
    t = re.sub(r"\\mathbf\{([^}]*)\}", r"\1", t)
    t = re.sub(r"\^\{([^}]*)\}", r"^\1", t)
    t = re.sub(r"_\{([^}]*)\}", r"_\1", t)
    return t.replace("{", "").replace("}", "")


def cite(cmd, keys):
    ks = [k.strip() for k in keys.split(",")]
    if cmd == "citeauthor":
        return " and ".join(author_text(k) for k in ks)
    if cmd == "citet":
        return "; ".join(f"{author_text(k)} ({year(k)})" for k in ks)
    return "(" + "; ".join(f"{author_text(k)}, {year(k)}" for k in ks) + ")"


def plain(t):
    t = re.sub(r"\\cite(p|t|author)(\[[^\]]*\])?\{([^}]*)\}", lambda m: cite("cite" + m.group(1), m.group(3)), t)
    t = re.sub(r"\\ref\{([^}]*)\}", lambda m: LABELS.get(m.group(1), "??"), t)
    t = re.sub(r"\$([^$]*)\$", lambda m: math_text(m.group(1)), t)
    reps = [("~", " "), ("\\%", "%"), ("\\$", "$"), ("\\&", "&"), ("---", "—"), ("--", "–"), ("``", "“"),
            ("''", "”"), ("\\,", " "), ("\\ ", " "), ("\\\\", "\n"), ("\\quad", "    "), ("\\newline", "\n")]
    for a, b in reps:
        t = t.replace(a, b)
    t = re.sub(r"\\(small|footnotesize|centering|noindent)\b", "", t)
    t = re.sub(r"\\setlength\{[^}]*\}\{[^}]*\}", "", t)
    t = re.sub(r"\[\d+pt\]", "", t)
    return t


def runs(par, t, size=None, base_bold=False, base_ital=False):
    """Add text with \\textbf / \\emph / \\texttt to a paragraph as styled runs."""
    t = plain(t)
    pos = 0
    pat = re.compile(r"\\(textbf|emph|texttt|textit)\{")
    while True:
        m = pat.search(t, pos)
        if not m:
            _add(par, t[pos:], base_bold, base_ital, size)
            return
        _add(par, t[pos:m.start()], base_bold, base_ital, size)
        depth, j = 1, m.end()
        while depth and j < len(t):
            depth += {"{": 1, "}": -1}.get(t[j], 0); j += 1
        inner = t[m.end():j - 1]
        kind = m.group(1)
        runs(par, inner, size, base_bold or kind == "textbf", base_ital or kind in ("emph", "textit"))
        pos = j


def _add(par, text, bold, ital, size):
    text = re.sub(r"\\[a-zA-Z]+\*?", "", text).replace("{", "").replace("}", "")
    text = re.sub(r"[ \t]+", " ", text)
    if not text:
        return
    r = par.add_run(text)
    r.bold, r.italic = bold or None, ital or None
    if size:
        r.font.size = Pt(size)


# ------------------------------------------------------------------ document
doc = Document()
st = doc.styles["Normal"]
st.font.name, st.font.size = "Times New Roman", Pt(11)
note = doc.add_paragraph()
r = note.add_run("REVIEW COPY for content edits. Generated from overleaf/main.tex; the Overleaf source is the "
                 "version to submit. Copy any edits back into main.tex (or tell Claude which to apply).")
r.italic, r.font.size, r.font.color.rgb = True, Pt(9), RGBColor(0x99, 0x33, 0x00)
h = doc.add_heading(level=0); runs(h, title)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run("Grant Griffith · Stanford University · grgriff@stanford.edu").italic = True

blocks = re.split(r"(\\begin\{(?:abstract|figure|table|itemize|enumerate|ack)\}.*?\\end\{(?:abstract|figure|table|itemize|enumerate|ack)\})",
                  body, flags=re.S)
in_app, appn, secn, subn = False, 0, 0, 0


def heading(txt, level, number):
    hh = doc.add_heading(level=level)
    runs(hh, f"{number}  {txt}" if number else txt)


for blk in blocks:
    if not blk.strip():
        continue
    env = re.match(r"\\begin\{(\w+)\}", blk.strip())
    if env and env.group(1) == "abstract":
        heading("Abstract", 1, "")
        inner = re.sub(r"\\(begin|end)\{abstract\}", "", blk).strip()
        runs(doc.add_paragraph(), inner)
        continue
    if env and env.group(1) == "ack":
        heading("Acknowledgments", 1, "")
        runs(doc.add_paragraph(), re.sub(r"\\(begin|end)\{ack\}", "", blk).strip())
        continue
    if env and env.group(1) == "figure":
        img = re.search(r"\\includegraphics(?:\[([^\]]*)\])?\{([^}]+)\}", blk)
        cap = re.search(r"\\caption\{(.*)\}\s*\\label", blk, re.S)
        lab = re.search(r"\\label\{([^}]+)\}", blk).group(1)
        png = os.path.join(FIGDIR, img.group(2).replace(".pdf", ".png"))
        width = 6.3 * (0.72 if img.group(1) and "0.72" in img.group(1) else 1.0)
        doc.add_picture(png, width=Inches(width))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        cp = doc.add_paragraph()
        cp.add_run(f"Figure {LABELS[lab]}. ").bold = True
        runs(cp, cap.group(1).strip(), size=9.5)
        continue
    if env and env.group(1) == "table":
        cap = re.search(r"\\caption\{(.*?)\}\s*\n\s*\\label", blk, re.S)
        lab = re.search(r"\\label\{([^}]+)\}", blk).group(1)
        cp = doc.add_paragraph()
        cp.add_run(f"Table {LABELS[lab]}. ").bold = True
        runs(cp, cap.group(1).strip(), size=9.5)
        tb = re.search(r"\\begin\{tabularx?\}(?:\{[^}]*\})?\{[^\n]*\}(.*?)\\end\{tabularx?\}", blk, re.S).group(1)
        tb = re.sub(r"\\(toprule|midrule|bottomrule)", "", tb)
        rows = [r_.strip() for r_ in re.split(r"\\\\(?!\[)", tb) if r_.strip()]
        cells = [[c.strip() for c in re.split(r"(?<!\\)&", r_)] for r_ in rows]
        ncol = max(len(c) for c in cells)
        t = doc.add_table(rows=0, cols=ncol)
        t.style = "Light Grid Accent 1"
        for i, row in enumerate(cells):
            rc = t.add_row().cells
            for j, c in enumerate(row):
                par = rc[j].paragraphs[0]
                runs(par, c, size=8.5, base_bold=(i == 0))
        foot = re.search(r"\{\\footnotesize (.*?)\}\s*\n\s*\\end\{table\}", blk, re.S)
        if foot:
            runs(doc.add_paragraph(), foot.group(1), size=8.5, base_ital=True)
        doc.add_paragraph()
        continue
    if env and env.group(1) in ("itemize", "enumerate"):
        items = re.split(r"\\item\s*", re.sub(r"\\(begin|end)\{(itemize|enumerate)\}(\[[^\]]*\])?", "", blk))
        for k, it in enumerate([i for i in items if i.strip()], 1):
            style = "List Bullet" if env.group(1) == "itemize" else "List Number"
            if env.group(1) == "enumerate" and "label=\\textbf{H" in blk:
                par = doc.add_paragraph(); par.add_run(f"H{k}  ").bold = True
            else:
                par = doc.add_paragraph(style=style)
            runs(par, it.strip())
        continue
    # running text: headings, paragraphs
    blk = blk.replace("\\maketitle", "").replace("\\newpage", "")
    blk = re.sub(r"\\bibliographystyle\{[^}]*\}", "", blk)
    if "\\bibliography{" in blk:
        blk = blk.replace(blk[blk.index("\\bibliography{"):blk.index("}", blk.index("\\bibliography{")) + 1], "\n\n@@REFS@@\n\n")
    for para in re.split(r"\n\s*\n", blk):
        para = para.strip()
        if not para:
            continue
        if para == "@@REFS@@":
            heading("References", 1, "")
            cited = []
            for m in re.finditer(r"\\cite\w*(?:\[[^\]]*\])?\{([^}]*)\}", body):
                for k in m.group(1).split(","):
                    if k.strip() not in cited:
                        cited.append(k.strip())
            for k in sorted(cited, key=lambda k: author_text(k)):
                e = ENTRIES[k]
                venue = e.get("journal") or e.get("booktitle") or e.get("howpublished") or ""
                rp = doc.add_paragraph()
                runs(rp, f"{clean_braces(e.get('author', ''))}. {clean_braces(e.get('title', ''))}. "
                         f"{clean_braces(venue)}, {e.get('year', '')}.", size=9.5)
            continue
        if para.startswith("\\appendix"):
            in_app = True; secn = 0
            para = para[len("\\appendix"):].strip()
            if not para:
                continue
        m = re.match(r"\\(section|subsection)\*?\{(.+?)\}\s*(\\label\{[^}]*\})?\s*(.*)$", para, re.S)
        while m:
            if m.group(1) == "section":
                secn += 1; subn = 0
                heading(m.group(2), 1, (chr(64 + secn) if in_app else str(secn)))
            else:
                subn += 1
                heading(m.group(2), 2, f"{secn}.{subn}")
            para = m.group(4).strip()
            m = re.match(r"\\(section|subsection)\*?\{(.+?)\}\s*(\\label\{[^}]*\})?\s*(.*)$", para, re.S)
        if not para:
            continue
        par = doc.add_paragraph()
        pm = re.match(r"\\paragraph\{(.+?)\}\s*(.*)$", para, re.S)
        if pm:
            runs(par, pm.group(1), base_bold=True)
            par.add_run(" ")
            para = pm.group(2)
        runs(par, para.replace("\n", " "))

doc.save(OUT)
print("wrote", OUT)
