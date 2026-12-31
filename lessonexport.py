# -*- coding: utf-8 -*-
"""The exercise of a lesson page in three formats (teacher 2026-12-21: «تحميل الملف بثلاث صيغ وورد ولاتاك و pdf»):
the same statement and solution as lessonpdf.make, written as
  - LaTeX: one standalone .tex for XeLaTeX (Overleaf: Menu → Compiler → XeLaTeX), Amiri, drawings in TikZ;
  - Word: a .docx with real Word equations (latex_omml), right-to-left paragraphs, tables, drawings as pictures."""
import io
import re

import typed

from lessonpdf import LET, NAME, BLUE, DARK, GREEN

AR = re.compile(r"[\u0600-\u06ff]")


def _parts(stmt, sections=None):
    """(statement items, questions, solution blocks) in the order of lessonpdf.make"""
    sections = stmt["sections"] if sections is None else sections
    qs = []
    for i, (t, subs, n) in enumerate(stmt["q"], 1):
        lets = iter(LET)
        subs = list(subs)
        if not t:
            t, subs = f"**({next(lets)})** {subs[0]}", subs[1:]
        line = f"**{i}.** {t}" if len(stmt["q"]) > 1 else t
        qs.append((line, [(f"**({next(lets)})** " if not re.match(r"\$[^$]+\$:", s) else "• ") + s for s in subs]))
    tags = stmt.get("tags") or [str(i) if len(stmt["q"]) > 1 else "" for i, q in enumerate(stmt["q"], 1) for _ in range(q[2])]
    blocks = [("", t, its) for t, its in stmt["pre"]] + [(g, t, its) for (t, its), g in zip(sections, tags + [""] * len(sections))]
    return stmt["text"], qs, blocks


def _keep(its):
    return [x for x in its if not (x[0] == "text" and x[1].startswith("على هذه الفروع"))]


# =================================================================== LaTeX
PRE = r"""% ============================================================
%  يُترجَم بـ XeLaTeX  (في Overleaf: Menu → Compiler → XeLaTeX) -- الخط: Amiri
% ============================================================
\documentclass[12pt,a4paper]{article}
\usepackage[a4paper,margin=1.7cm,top=1.8cm,bottom=2.4cm,footskip=1.2cm]{geometry}
\usepackage{amsmath,amssymb}
\usepackage[english,bidi=default]{babel}
\babelprovide[import,main]{arabic}
\babelfont{rm}[Scale=1.08]{Amiri}
\babelfont{sf}[Scale=1.08]{Amiri}
\usepackage[most]{tcolorbox}
\usepackage{tikz}
\usepackage{array}
\usepackage{fancyhdr}
\usepackage{needspace}
\usepackage{graphicx}
\definecolor{cBlue}{RGB}{@BLUE@}
\definecolor{cDark}{RGB}{@DARK@}
\definecolor{cGreen}{RGB}{@GREEN@}
\definecolor{cPale}{RGB}{227,236,248}
\setlength{\parindent}{0pt}
\setlength{\parskip}{5pt}
\newcommand{\ar}[1]{\foreignlanguage{arabic}{#1}}
\newenvironment{LTR}{\begin{otherlanguage}{english}}{\end{otherlanguage}}
\newcommand{\bx}[1]{\ensuremath{\fcolorbox{cBlue}{cPale}{$\displaystyle #1$}}}
\newcommand{\Banner}[2]{\par\begin{LTR}\begin{tcolorbox}[colback=cPale,colframe=cBlue,arc=2mm,boxrule=0.6pt,halign=center]
 \ar{{\LARGE\bfseries\color{cDark} #1}\ifx&#2&\else\\[2pt]{\large\color{gray} #2}\fi}\end{tcolorbox}\end{LTR}\par}
\newcommand{\Head}[2]{\par\Needspace{6\baselineskip}\medskip{\large\bfseries\ifx&#1&\else\foreignlanguage{english}{\tikz[baseline=(t.base)]\node[fill=cBlue,text=white,inner sep=2.5pt,rounded corners=1.5pt,font=\normalsize\bfseries](t){\ar{#1}};}\ \fi{\addfontfeatures{Color=@DARKHEX@}#2}}\par}
\newcommand{\Ok}[1]{{\bfseries #1}}
\newcommand{\PageBox}{\begin{LTR}\tikz[baseline=(p.base)]\node[fill=black,text=white,inner sep=2.5pt,minimum width=1.6em](p){\ifnum\value{page}<10 0\fi\arabic{page}};\end{LTR}}
\pagestyle{fancy}\fancyhf{}\renewcommand{\headrulewidth}{0pt}\renewcommand{\footrulewidth}{0.4pt}
\fancyfoot[C]{\begin{LTR}\parbox{\textwidth}{\PageBox\hfill\ar{\bfseries @NAME@}}\end{LTR}}
\begin{document}
"""


def _tex_text(t):
    """a paragraph of the app: $formulas$ kept, **bold**, LaTeX specials outside the formulas escaped"""
    out = []
    for piece in re.split(r"(\$[^$]+\$)", t):
        if piece.startswith("$") and piece.endswith("$") and len(piece) > 1:
            out.append("$" + _tex_math(piece[1:-1]) + "$")
            continue
        p = piece.replace("\\", r"\textbackslash{}")
        for a, b in (("&", r"\&"), ("%", r"\%"), ("#", r"\#"), ("_", r"\_"), ("{", r"\{"), ("}", r"\}"), ("~", r"\textasciitilde{}"), ("^", r"\^{}")):
            p = p.replace(a, b)
        p = p.replace(r"\textbackslash\{\}", r"\textbackslash{}").replace(r"\^\{\}", r"\^{}").replace(r"\textasciitilde\{\}", r"\textasciitilde{}")
        out.append(p)
    s = "".join(out)
    return re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", s)


def _tex_math(m):
    """KaTeX of the app -> LaTeX: Arabic words inside \\text go through \\ar (never reversed)"""
    m = typed.comma(m)
    m = re.sub(r"\\text\{([^{}]*[\u0600-\u06ff][^{}]*)\}", lambda g: r"\text{\ar{" + g.group(1) + "}}", m)
    return m.replace(r"\R", r"\mathbb{R}") if r"\R " in m or m.endswith(r"\R") else m


def _tex_display(m, box=False):
    m = _tex_math(m.strip())
    top = re.sub(r"\\begin\{(\w+\*?)\}.*?\\end\{\1\}", "", m, flags=re.S)
    if "\\\\" in top:                               # rows written for the phone: one line each
        m = r"\begin{aligned}" + m + r"\end{aligned}"
    return "\\[" + (r"\bx{" + m + "}" if box else m) + "\\]"


def _rgb(c):
    return "{rgb,255:red,%d;green,%d;blue,%d}" % tuple(c)


def _tikz(els, k):
    """elements of lessonpdf.Paper.svg (y downwards) -> TikZ, k = millimetres per unit"""
    L = [r"\begin{tikzpicture}[x=%.4fmm,y=-%.4fmm,line cap=round,line join=round]" % (k, k)]
    for e in els:
        if e[0] in ("t", "m"):
            _, x, y, s, size, c, a = e
            if not s:
                continue
            pt = size * k * 2.835
            body = ("$" + _tex_math(s) + "$") if e[0] == "m" else (r"\ar{" + _tex_text(s) + "}" if AR.search(s) else _tex_text(s))
            anc = {"middle": "base", "end": "base east"}.get(a, "base west")
            L.append(r"\node[anchor=%s,inner sep=0,text=%s,font=\fontsize{%.1f}{%.1f}\selectfont] at (%.2f,%.2f) {%s};" % (anc, _rgb(c), pt, pt * 1.15, x, y, body))
        elif e[0] == "r":
            _, x, y, w, h, r, f, l, lw = e
            opt = ([f"fill={_rgb(f)}"] if f else []) + ([f"draw={_rgb(l)}", f"line width={lw * k:.2f}mm"] if l else [])
            if not opt:
                continue
            rc = f",rounded corners={min(r, w / 2, h / 2) * k:.2f}mm" if r else ""
            L.append(r"\path[%s%s] (%.2f,%.2f) rectangle (%.2f,%.2f);" % (",".join(opt), rc, x, y, x + w, y + h))
        else:
            _, P, f, l, lw, *da = e
            opt = ([f"fill={_rgb(f)}"] if f else []) + ([f"draw={_rgb(l)}", f"line width={lw * k:.2f}mm"] if l else [])
            if da and da[0] and l:
                d = da[0] if isinstance(da[0], (list, tuple)) else (da[0], da[0])
                opt.append("dash pattern=on %.2fmm off %.2fmm" % (d[0] * k, d[1] * k))
            if not opt or not P:
                continue
            s = []
            for o, *a in P:
                if o == "m":
                    s.append("(%.2f,%.2f)" % tuple(a))
                elif o == "l":
                    s.append("-- (%.2f,%.2f)" % tuple(a))
                elif o == "c":
                    s.append(".. controls (%.2f,%.2f) and (%.2f,%.2f) .. (%.2f,%.2f)" % tuple(a))
                elif o == "h":
                    s.append("-- cycle")
            L.append(r"\path[%s] %s;" % (",".join(opt), " ".join(s)))
    L.append(r"\end{tikzpicture}")
    return "\n".join(L)


def _png_lines(c):
    """height of a picture of the app, in lines of text (about 7 mm), plus two"""
    try:
        from PIL import Image
        w, h = Image.open(io.BytesIO(c[0])).size
        return int(min(1.0, c[1] / 175.0) * 160 * h / w / 7) + 2
    except Exception:
        return 20


def _tex_items(its, stmt=False, imgs=None):
    from lessonpdf import svg_parts
    out = []
    for k, c in _keep(its):
        if k == "png" and imgs is not None:          # a picture made by the app (tables, graph): a file beside the .tex
            imgs.append(c[0])
            ns = "\\Needspace{%d\\baselineskip}\n" % _png_lines(c)   # the picture stays with the line that announces it
            if out and out[-1].endswith("\\par\n") and not out[-1].startswith("\\par\\begin{LTR}"):
                out.insert(len(out) - 1, ns)
            else:
                out.append(ns)
            out.append("\\par\\begin{LTR}\\noindent\\hfill\\includegraphics[width=%.2f\\linewidth]{img%d.png}\\hfill\\null\\end{LTR}\\par\n"
                       % (min(1.0, c[1] / 175.0), len(imgs)))
            continue
        if k == "text":
            out.append(_tex_text(c) + "\\par\n")
        elif k == "ok":
            out.append(r"\Ok{" + _tex_text(c) + "}\\par\n")
        elif k in ("math", "result"):
            out.append(_tex_display(c, k == "result") + "\n")
        elif k in ("table", "tabler"):
            rows = [list(r) for r in c]
            n = max(map(len, rows))
            rows = [r + [""] * (n - len(r)) for r in rows]
            if k == "tabler":
                rows = [r[::-1] for r in rows]
            cell = lambda v: (r"\ar{" + _tex_text(v) + "}") if AR.search(re.sub(r"\$[^$]*\$", "", v)) else _tex_text(v)
            body = " \\\\ \\hline\n".join(" & ".join(cell(str(v)) for v in r) for r in rows)
            out.append("\\begin{center}\\begin{LTR}\\renewcommand{\\arraystretch}{1.5}\\begin{tabular}{|" + "c|" * n + "}\\hline\n" + body + " \\\\ \\hline\n\\end{tabular}\\end{LTR}\\end{center}\n")
        elif k == "fig":
            w, h, els = c
            out.append("\\begin{center}\\begin{LTR}" + _tikz(els, 1.0 if not stmt else .8) + "\\end{LTR}\\end{center}\n")
        elif k in ("svg", "svg2"):
            pics = []
            for s in ([c] if k == "svg" else c):
                w, h, els = svg_parts(s)
                pics.append(_tikz(els, min(.36, 170 / max(1.0, w))))
            out.append("\\begin{center}\\begin{LTR}" + "\\hspace{4mm}".join(pics) + "\\end{LTR}\\end{center}\n")
    return "".join(out)


def to_tex(title, stmt, sections=None, sub="تمرين وحلّه المفصّل"):
    text, qs, blocks = _parts(stmt, sections)
    T = [PRE.replace("@BLUE@", "%d,%d,%d" % BLUE).replace("@DARK@", "%d,%d,%d" % DARK).replace("@GREEN@", "%d,%d,%d" % GREEN).replace("@NAME@", NAME)
         .replace("@DARKHEX@", "%02X%02X%02X" % DARK).replace("@GREENHEX@", "%02X%02X%02X" % GREEN)]
    T.append(r"\Banner{%s}{%s}" % (_tex_text(title), _tex_text(sub)) + "\n")
    T.append(r"\Head{}{نص التمرين}" + "\n")
    T.append(_tex_items(text, True))
    for line, subs in qs:
        T.append(_tex_text(line) + "\\par\n")
        if subs:
            T.append("\\begin{itemize}\n" + "".join("\\item[] " + _tex_text(s) + "\n" for s in subs) + "\\end{itemize}\n")
    T.append("\\newpage\n" + r"\Banner{الإجابة النموذجية}{}" + "\n")
    for g, t, its in blocks:
        T.append(r"\Head{%s}{%s}" % (g, _tex_text(t)) + "\n")
        T.append(_tex_items(its))
    T.append("\\end{document}\n")
    return "".join(T).encode("utf-8")


# =================================================================== Word
def _need_docx():
    """python-docx: on the server from requirements.txt; in the offline version installed the first time a Word file is asked
    (kept by the browser afterwards), so the start of the app stays as fast as before"""
    try:
        import docx  # noqa: F401
    except ImportError:
        import sys
        if sys.platform != "emscripten":
            raise
        import micropip
        from pyodide.ffi import run_sync
        run_sync(micropip.install(["lxml", "python-docx"]))


def _docx():
    _need_docx()
    import docx
    from docx.shared import Pt, Mm
    d = docx.Document()
    sec = d.sections[0]
    sec.page_width, sec.page_height = Mm(210), Mm(297)
    sec.left_margin = sec.right_margin = Mm(17)
    sec.top_margin, sec.bottom_margin = Mm(16), Mm(18)
    st = d.styles["Normal"]
    st.font.name, st.font.size = "Amiri", Pt(13)
    _fonts(st.element.get_or_add_rPr(), "Amiri")
    st.element.get_or_add_rPr()
    return d


def _q(tag):
    from docx.oxml.ns import qn
    return qn(tag)


def _el(tag, **at):
    from docx.oxml import OxmlElement
    e = OxmlElement(tag)
    for k, v in at.items():
        e.set(_q("w:" + k), str(v))
    return e


def _fonts(rpr, font, size=None, bold=False, color=None, rtl=False):
    f = rpr.find(_q("w:rFonts"))
    if f is None:
        f = _el("w:rFonts"); rpr.insert(0, f)
    for a in ("ascii", "hAnsi", "cs"):
        f.set(_q("w:" + a), font)
    if bold:
        rpr.append(_el("w:b")); rpr.append(_el("w:bCs"))
    if color:
        rpr.append(_el("w:color", val="%02X%02X%02X" % tuple(color)))
    if size:
        rpr.append(_el("w:sz", val=int(size * 2))); rpr.append(_el("w:szCs", val=int(size * 2)))
    if rtl:
        rpr.append(_el("w:rtl"))


def _para(d, align="right", rtl=True, shade=None, border=None, space=4, keep=False):
    p = d.add_paragraph()
    pr = p._p.get_or_add_pPr()
    if keep:
        pr.append(_el("w:keepNext"))
    if border:
        b = _el("w:pBdr")
        for side in ("top", "left", "bottom", "right"):
            b.append(_el("w:" + side, val="single", sz=6, space=4, color="%02X%02X%02X" % tuple(border)))
        pr.append(b)
    if shade:
        pr.append(_el("w:shd", val="clear", color="auto", fill="%02X%02X%02X" % tuple(shade)))
    if rtl:
        pr.append(_el("w:bidi"))
    pr.append(_el("w:spacing", before=int(space * 20), after=int(space * 20)))
    pr.append(_el("w:jc", val={"right": "right" if not rtl else "left", "center": "center", "left": "left"}[align] if not rtl else {"right": "left", "center": "center", "left": "right"}[align]))
    return p


def _run(p, s, size=13, bold=False, color=None, font="Amiri", rtl=False):
    r = _el("w:r")
    rpr = _el("w:rPr")
    # signs alone («: » between two formulas) are part of the Arabic sentence: without this Word joins the two formulas and swaps them
    _fonts(rpr, font, size, bold, color, rtl=bool(AR.search(s)) or (rtl and not re.search(r"[^\W_]", s)))
    r.append(rpr)
    t = _el("w:t"); t.text = s
    t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    r.append(t)
    p._p.append(r)


def _math(p, tex, display=False):
    from lxml import etree
    from latex_omml import omml
    p._p.append(etree.fromstring(omml(typed.comma(tex), display)))


def _rich(p, t, size=13, color=None, bold=False):
    """paragraph text with $formulas$ and **bold**"""
    b = bold
    for piece in re.split(r"(\$[^$]+\$|\*\*)", t):
        if not piece:
            continue
        if piece == "**":
            b = not b
        elif piece.startswith("$") and len(piece) > 1:
            _math(p, piece[1:-1])
        else:
            num = re.fullmatch(r"(\s*\d+)([.)]\s*)", piece)              # «1.»: the point goes to the left of the number
            for s in num.groups() if num else (piece,):
                _run(p, s, size, b, color, rtl=True)


def _round_box(x, y, w, h, r):
    """a box with true quarter circles (the rounded box of matplotlib is flatter: the balls of a bag looked square)"""
    if not r:
        return [(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)], [1, 2, 2, 2, 79]
    c, X, Y = r * 0.44772, x + w, y + h
    V = [(x + r, y), (X - r, y), (X - c, y), (X, y + c), (X, y + r), (X, Y - r), (X, Y - c), (X - c, Y), (X - r, Y),
         (x + r, Y), (x + c, Y), (x, Y - c), (x, Y - r), (x, y + r), (x, y + c), (x + c, y), (x + r, y), (x + r, y)]
    return V, [1] + [2, 4, 4, 4] * 4 + [79]


def _png(els, w, h, k):
    """drawing -> PNG (matplotlib), k = millimetres per unit; None without matplotlib"""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib.path import Path
        from matplotlib.patches import PathPatch
    except Exception:
        return None
    try:
        import arabic_reshaper
        from bidi.algorithm import get_display
        shape = lambda s: get_display(arabic_reshaper.reshape(s))
    except Exception:
        shape = lambda s: s
    W, H = w * k / 25.4, h * k / 25.4
    fig = plt.figure(figsize=(W, H), dpi=200)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w); ax.set_ylim(h, 0); ax.axis("off")
    col = lambda c: tuple(v / 255 for v in c) if c else "none"
    for e in els:
        if e[0] in ("t", "m"):
            _, x, y, s, size, c, a = e
            if not s:
                continue
            txt = ("$" + s.replace(r"\dfrac", r"\frac").replace("{,}", ",") + "$") if e[0] == "m" else (shape(s) if AR.search(s) else s)
            ax.text(x, y, txt, fontsize=size * k * 2.835, color=col(c), ha={"middle": "center", "end": "right"}.get(a, "left"), va="baseline")
        elif e[0] == "r":
            _, x, y, ww, hh, r, f, l, lw = e
            ax.add_patch(PathPatch(Path(*_round_box(x, y, ww, hh, min(r or 0, ww / 2, hh / 2))),
                                   fc=col(f), ec=col(l), lw=lw * k * 2.835 if l else 0))
        else:
            _, P, f, l, lw, *da = e
            V, C = [], []
            for o, *a in P:
                if o == "m":
                    V.append(a); C.append(Path.MOVETO)
                elif o == "l":
                    V.append(a); C.append(Path.LINETO)
                elif o == "c":
                    V += [a[0:2], a[2:4], a[4:6]]; C += [Path.CURVE4] * 3
                elif o == "h" and V:
                    V.append(V[0]); C.append(Path.CLOSEPOLY)
            if not V:
                continue
            ls = (0, (da[0][0], da[0][1])) if da and da[0] and isinstance(da[0], (list, tuple)) else ("--" if da and da[0] else "-")
            ax.add_patch(PathPatch(Path(V, C), fc=col(f), ec=col(l), lw=lw * k * 2.835 if l else 0, ls=ls))
    b = io.BytesIO()
    fig.savefig(b, format="png", dpi=200, facecolor="white")
    plt.close(fig)
    return b.getvalue()


def _picture(d, png, width_mm):
    from docx.shared import Mm
    p = _para(d, "center", rtl=False)
    p.add_run().add_picture(io.BytesIO(png), width=Mm(width_mm))


def _docx_items(d, its, stmt=False):
    from lessonpdf import svg_parts
    for k, c in _keep(its):
        if k == "png":
            if c[0]:
                _picture(d, c[0], c[1])
            continue
        if k == "data":
            continue
        if k in ("text", "ok"):
            p = _para(d, keep=c.rstrip().endswith(":"))
            _rich(p, c, bold=k == "ok")
        elif k in ("math", "result"):
            m = c.strip()
            if "\\\\" in re.sub(r"\\begin\{(\w+\*?)\}.*?\\end\{\1\}", "", m, flags=re.S):
                m = r"\begin{aligned}" + m + r"\end{aligned}"
            p = _para(d, "center", rtl=False, shade=(227, 236, 248) if k == "result" else None, border=BLUE if k == "result" else None)
            _math(p, m, True)
        elif k in ("table", "tabler"):
            rows = [list(r) for r in c]
            n = max(map(len, rows))
            rows = [r + [""] * (n - len(r)) for r in rows]
            if k == "tabler":
                rows = [r[::-1] for r in rows]
            t = d.add_table(rows=len(rows), cols=n)
            t.style = "Table Grid"
            t.alignment = 1
            for i, r in enumerate(rows):
                for j, v in enumerate(r):
                    cl = t.cell(i, j)
                    p = cl.paragraphs[0]
                    pr = p._p.get_or_add_pPr()
                    pr.append(_el("w:jc", val="center"))
                    if i == 0 or j == 0:
                        tcpr = cl._tc.get_or_add_tcPr()
                        tcpr.append(_el("w:shd", val="clear", color="auto", fill="E3ECF8"))
                    _rich(p, str(v), 12)
            for r in t.rows:                        # a table never cut between two pages
                trpr = r._tr.get_or_add_trPr()
                trpr.append(_el("w:cantSplit"))
            _para(d, space=1)
        elif k == "fig":
            w, h, els = c
            png = _png(els, w, h, 1.0)
            if png:
                _picture(d, png, min(170, w * (.8 if stmt else 1.0)))
        elif k in ("svg", "svg2"):
            for s in ([c] if k == "svg" else c):
                w, h, els = svg_parts(s)
                kk = min(.36, 170 / max(1.0, w))
                png = _png(els, w, h, kk)
                if png:
                    _picture(d, png, w * kk)


def _footer(d):
    sec = d.sections[0]
    p = sec.footer.paragraphs[0]
    pr = p._p.get_or_add_pPr()
    pr.append(_el("w:bidi"))
    pr.append(_el("w:jc", val="center"))
    _run(p, NAME + "    |    ", 11, True, DARK)
    f = _el("w:fldSimple", instr="PAGE")
    r = _el("w:r"); rpr = _el("w:rPr"); _fonts(rpr, "Amiri", 11, True); r.append(rpr)
    t = _el("w:t"); t.text = "1"; r.append(t); f.append(r)
    p._p.append(f)


def _banner(d, t, sub="", new_page=False):
    p = _para(d, "center", shade=(227, 236, 248), border=BLUE, space=6)
    if new_page:            # not a break of its own: after a full page it left an empty one
        p.paragraph_format.page_break_before = True
    _run(p, t, 20, True, DARK)
    if sub:
        p = _para(d, "center", space=2)
        _run(p, sub, 12.5, False, (107, 114, 128))


def _head(d, tag, t):
    p = _para(d, keep=True, space=7)
    if tag:
        _run(p, f" {tag} ", 13, True, (255, 255, 255))
        rpr = p._p.findall(_q("w:r"))[-1].find(_q("w:rPr"))
        rpr.append(_el("w:shd", val="clear", color="auto", fill="%02X%02X%02X" % BLUE))
        _run(p, "  ", 13)
    _rich(p, t, 14, DARK, True)


def to_docx(title, stmt, sections=None, sub="تمرين وحلّه المفصّل"):
    text, qs, blocks = _parts(stmt, sections)
    d = _docx()
    _banner(d, title, sub)
    _head(d, "", "نص التمرين")
    _docx_items(d, text, True)
    for line, subs in qs:
        _rich(_para(d), line)
        for s in subs:
            p = _para(d, space=2)
            p._p.get_or_add_pPr().append(_el("w:ind", right=400))
            _rich(p, s)
    _banner(d, "الإجابة النموذجية", new_page=True)
    for g, t, its in blocks:
        _head(d, g, t)
        _docx_items(d, its)
    _footer(d)
    b = io.BytesIO()
    d.save(b)
    return b.getvalue()


def study(fmt, title, head_tex, blocks, name="monaqasha"):
    """the function study of the app: blocks = [(number, title, items)], items as in the lessons plus ("png", (bytes, width_mm));
    fmt docx -> .docx bytes; fmt tex -> .zip with main.tex and the pictures (Overleaf: New Project → Upload Project)"""
    import re as _re

    def paper(s):          # the screen colours (light tints for a dark page) are dropped: black on white paper
        if not isinstance(s, str):
            return s
        s = _re.sub(r"\\(?:color|textcolor)\{#[0-9A-Fa-f]{3,6}\}", "", s)
        return _re.sub("[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F]\\s?", "", s)    # screen icons (📐 ✅ …): Amiri has no such glyph
    blocks = [(g, paper(t), [(k, paper(c) if isinstance(c, str) else c) for k, c in its]) for g, t, its in blocks]
    head_tex = paper(head_tex)
    if fmt == "pdf":
        import lessonpdf
        return lessonpdf.study(title, head_tex, blocks)
    if fmt == "docx":
        d = _docx()
        _banner(d, title)
        p = _para(d, "center", rtl=False)
        _math(p, head_tex, True)
        for g, t, its in blocks:
            _head(d, g, t)
            _docx_items(d, its)
        _footer(d)
        b = io.BytesIO()
        d.save(b)
        return b.getvalue()
    imgs = []
    T = [PRE.replace("@BLUE@", "%d,%d,%d" % BLUE).replace("@DARK@", "%d,%d,%d" % DARK).replace("@GREEN@", "%d,%d,%d" % GREEN).replace("@NAME@", NAME)
         .replace("@DARKHEX@", "%02X%02X%02X" % DARK).replace("@GREENHEX@", "%02X%02X%02X" % GREEN)]
    T.append(r"\Banner{%s}{}" % _tex_text(title) + "\n")
    T.append("\\[" + _tex_math(head_tex) + "\\]\n")
    for g, t, its in blocks:
        first = next(((i, c) for i, (k, c) in enumerate(its[:2]) if k == "png"), None)   # heading + its picture on one page
        if first:
            T.append("\\Needspace{%d\\baselineskip}\n" % (_png_lines(first[1]) + 3 + 2 * first[0]))
        T.append(r"\Head{%s}{%s}" % (g, _tex_text(t)) + "\n")
        T.append(_tex_items(its, imgs=imgs))
    T.append("\\end{document}\n")
    import zipfile
    z = io.BytesIO()
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as f:
        f.writestr(f"{name}.tex", "".join(T))
        for i, b in enumerate(imgs, 1):
            f.writestr(f"img{i}.png", b)
    return z.getvalue()


def make(fmt, title, stmt, sections=None):
    """fmt: pdf | tex | docx"""
    if fmt == "tex":
        return to_tex(title, stmt, sections)
    if fmt == "docx":
        return to_docx(title, stmt, sections)
    import lessonpdf
    return lessonpdf.make(title, stmt, sections)
