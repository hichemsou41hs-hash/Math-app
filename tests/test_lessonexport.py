# -*- coding: utf-8 -*-
"""The exercise of a lesson page as LaTeX and Word (teacher 2026-12-21: «تحميل الملف بثلاث صيغ وورد ولاتاك و pdf»):
every example of the six pages is written in both formats, every formula has a Word form, the drawings come too."""
import io
import os
import re
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import latex_omml as LO  # noqa: E402
import lessonexport as X  # noqa: E402


def _jobs():
    import test_textpdf as TT
    import test_arith as TA
    import test_cplx as TC
    import test_space as TS
    import test_lessonpdf as TP
    import proba as PP
    import arith as PA
    import cplx as PC
    import space as PS
    J = [("المتتاليات العددية", lambda q=q: (TT.X._solve(*q)["stmt"], None)) for q in TT.SEQ[::3]]
    J += [("الحساب التكاملي", lambda q=q: (TT.Y._solve(*q)["stmt"], None)) for q in TT.INT[::3]]
    J += [("الأعداد والحساب", lambda s=s, j=j: (lambda d: (d["stmt"], d["full"]))(PA._solve(*TA.args_of(s, PA.EX[s][j][1])))) for s, j in TA.ALL[::4]]
    J += [("الأعداد المركبة", lambda s=s, j=j: (lambda d: (d["stmt"], PC.drawn(s, d)))(PC._solve(s, TC.args_of(s, PC.EX[s][j][1])))) for s, j in TC.ALL[::5]]
    J += [("الهندسة في الفضاء", lambda s=s, j=j: (lambda d: (d["stmt"], PS.drawn(s, d)))(PS._solve(s, TS.args_of(s, PS.EX[s][j][1])))) for s, j in TS.ALL[::5]]
    J += [("الاحتمالات", lambda m=m: (lambda d: (d["stmt"], d["full"]))(PP._solve(m, TP.args(m, PP.EX[m][0][1], True)))) for m in PP.EX]
    return J


def test_every_page_in_latex_and_word():
    import docx
    LO.UNKNOWN.clear()
    n = figs = 0
    for title, get in _jobs():
        stmt, secs = get()
        if not stmt:
            continue
        tex = X.to_tex(title, stmt, secs).decode("utf-8")
        assert tex.count(r"\begin{document}") == 1 and tex.rstrip().endswith(r"\end{document}")
        assert tex.count("$") % 2 == 0 and "None" not in tex
        assert tex.count(r"\begin{tikzpicture}") == tex.count(r"\end{tikzpicture}")
        b = X.to_docx(title, stmt, secs)
        d = docx.Document(io.BytesIO(b))                                   # Word opens it
        assert any("الإجابة النموذجية" in p.text for p in d.paragraphs)
        xml = zipfile.ZipFile(io.BytesIO(b)).read("word/document.xml").decode("utf-8")
        assert "<m:oMath" in xml
        figs += xml.count("<pic:pic")
        n += 1
    assert n >= 30
    assert LO.UNKNOWN == [], sorted(set(LO.UNKNOWN))
    try:
        import matplotlib  # noqa: F401
        assert figs > 0                       # the drawings of the probability trees, curves and 3D figures
    except ImportError:
        pass


def test_omml_of_the_usual_formulas():
    for t in [r"\frac{1}{2}", r"\sqrt{x^2+1}", r"\lim_{\substack{x \to 2 \\ x < 2}} f(x)", r"\int_{0}^{1} e^{x}\,dx", r"\overrightarrow{AB}\cdot\vec{n}=0",
              r"\begin{cases} x+y=2 \\ x-y=0 \end{cases}", r"\left|z\right|=\sqrt{2}", r"\binom{5}{2}", r"\overline{z}", r"x\in\mathbb{R}", r"u_{n+1}=\dfrac{2u_n}{u_n+1}",
              r"\begin{aligned} a &= b \\[5pt] &= c \end{aligned}", r"\text{PGCD}(a;b)=1", r"\sum_{k=0}^{n} q^k", r"f(x) = m \quad \Longleftrightarrow \quad y = m"]:
        LO.UNKNOWN.clear()
        x = LO.omml(t, True)
        assert x.startswith("<m:oMathPara") and LO.UNKNOWN == [], (t, LO.UNKNOWN)
        assert "5pt" not in x
    from lxml import etree
    etree.fromstring(LO.omml(r"\frac{a}{b}+\sqrt[3]{x}"))         # well-formed XML


def test_latex_text_keeps_formulas_and_escapes_the_rest():
    s = X._tex_text("نسبة 20% من **العدد** $x_1 \\& y$ و a_b")
    assert r"20\%" in s and r"\textbf{العدد}" in s and r"$x_1 \& y$" in s and r"a\_b" in s


def test_word_keeps_the_order_of_two_formulas():
    """«من أجل كل عدد طبيعي $n$: $2 <= u_n <= 4$.»: the signs alone are right to left, or Word swaps the formulas (teacher 2026-12-26)"""
    from docx.oxml.ns import qn
    d = X._docx()
    p = X._para(d)
    X._rich(p, r"من أجل كل عدد طبيعي $n$: $2\leqslant u_{n}\leqslant 4$.")
    runs = {r.text: r.find(qn("w:rPr")).find(qn("w:rtl")) is not None for r in p._p.findall(qn("w:r"))}
    assert runs == {"من أجل كل عدد طبيعي ": True, ": ": True, ".": True}
    p = X._para(d)
    X._rich(p, "**1.** Word $x$")                         # digits and Latin words stay left to right, the point after the number does not
    assert [(r.text.strip(), r.find(qn("w:rPr")).find(qn("w:rtl")) is not None) for r in p._p.findall(qn("w:r"))] == [("1", False), (".", True), ("Word", False)]


def test_word_has_no_page_break_of_its_own():
    """a break in its own paragraph after a full first page gave an empty second page (probability exercise, 2026-12-26)"""
    from docx.oxml.ns import qn
    import docx
    b = X.to_docx("الاحتمالات", *next(get for t, get in _jobs() if t == "الاحتمالات")())
    d = docx.Document(io.BytesIO(b))
    assert not [e for e in d.element.body.iter(qn("w:br")) if e.get(qn("w:type")) == "page"]
    assert [p.text for p in d.paragraphs if p.paragraph_format.page_break_before] == ["الإجابة النموذجية"]


def test_a_ball_is_round_in_the_picture():
    import matplotlib.image as mi
    a = mi.imread(io.BytesIO(X._png([("r", 10, 10, 40, 40, 20, (200, 0, 0), None, 0)], 60, 60, 1)))
    k, q = a.shape[0] / 60, 2 ** -.5
    at = lambda f: a[int((30 + 20 * f * q) * k), int((30 + 20 * f * q) * k), 1]
    assert at(.96) < .1 and at(1.04) > .9
