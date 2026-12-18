# -*- coding: utf-8 -*-
"""Antiderivatives and integrals: what the pupil READS is read back and compared with numbers computed here in another way
(Simpson's rule, finite differences). Exercises of the Bac with the answers of the teacher's solutions."""
import math
import os
import re
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import integ_engine as G
import integ_prim as I


def read(tex, x=None, lam=None, c=0.0):
    """number behind a displayed LaTeX expression"""
    t = re.sub(r"\\(sin|cos)\^\{(\d+)\}\s*(x|\\left\(.*?\\right\))", r"(\\\1 \3)^{\2}", tex)
    t = re.sub(r"\\(sin|cos) \\left", r"\\\1\\left", t)
    t = t.replace(r"\left|{x}\right|", "abs(x)").replace(r"\left", "").replace(r"\right", "").replace(r"\,", " ").replace(r"\ ", " ").replace(r"\times", "*").replace(r"\quad", " ").replace("&", " ")
    t = re.sub(r"\\\\\[\d+pt\]", " ", t).replace(r"\begin{aligned}", "").replace(r"\end{aligned}", "").replace(r"\mathrm{u.a}", "").replace(r"\mathrm{cm}^{2}", "").replace("{,}", ".")
    t = re.sub(r"\\(ln|sin|cos) (\d+|x|\\lambda)", r"\\\1(\2)", t)
    while True:
        u = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", r"((\1)/(\2))", t)
        u = re.sub(r"\\sqrt\{([^{}]*)\}", r"sqrt(\1)", u)
        u = re.sub(r"\^\{([^{}]*)\}", r"**(\1)", u)
        if u == t:
            break
        t = u
    t = t.replace(r"\ln", "log").replace(r"\sin", "sin").replace(r"\cos", "cos").replace(r"\pi", "PI").replace(r"\lambda", "La").replace("{", "(").replace("}", ")")
    t = re.sub(r"(?<![a-zA-Z])e(?![a-zA-Z])", "Eu", t).strip()
    w = r"Eu|La|PI|x|c|log|sqrt|sin|cos|abs"
    for _ in range(3):
        t = re.sub(rf"(\d|\)|\b(?:Eu|La|PI|x)\b)\s*(?=(?:{w})\b|\()", r"\1*", t)
        t = re.sub(r"(\)|\b(?:Eu|La|PI|x)\b)\s+(?=\d)", r"\1*", t)
    return eval(t, {"log": math.log, "sqrt": math.sqrt, "sin": math.sin, "cos": math.cos, "abs": abs, "Eu": math.e, "PI": math.pi, "x": x, "La": lam, "c": c})   # text made by our own engine


def fn(t, **k):
    g = G.sp.lambdify(G.x, I.parse(t), modules=[{"Abs": abs}, "math"])
    return g


def simpson(g, a, b, n=4000):
    h = (b - a) / n
    return h / 3 * (g(a) + g(b) + 4 * sum(g(a + (2 * i + 1) * h) for i in range(n // 2)) + 2 * sum(g(a + 2 * i * h) for i in range(1, n // 2)))


def members(line, name):
    """'A = p = q \\approx r' -> [p, q], [r]"""
    s = line.replace(r"\begin{aligned}", "").replace(r"\end{aligned}", "")
    s = re.sub(r"\\\\\[\d+pt\]\s*(?=&\s*(=|\\approx))", " ", s)
    p = re.split(r"=|(\\approx)", s)
    out, ap, flag = [], [], False
    for q in p[1:]:
        if q is None:
            continue
        if q == r"\approx":
            flag = True
            continue
        (ap if flag else out).append(q)
        flag = False
    return out, ap


def near(a, b, tol=1e-7):
    return abs(a - b) <= tol * max(1, abs(b))


def words(r):
    return [c for _, it in r["free"] + r["full"] for k, c in it if k != "table"]


PRIM = [tuple(q.split("|")) for q in r"""x^2+2x-4x ln(x)|2
5+(5-4e^x)/(e^(2x)-1)|-1
e^(2x)-e^x|-0.5
-xe^(-x+1)|0.5
-ln(x)/x^2|0.7
(x-1)(e^(2x)-1)+x-1|0.3
((ln(x))^2-3)ln(x)|2
(1/x-2-ln(x))e^(-x)|0.4
1/(x-2)+ln(x)|3.5
(1+ln(x))/(1+x ln(x))|2
2-x^2e^(1-x)|0.5
e/(x+1)+ln(x+1)/(x+1)^2|0.5
ln(x)/x|2
(x^2+3x+2)e^(-x)|1
(1-1/x)(ln(x)-2)|2
xe^(2x+2)-x+1|0
x+5+6ln(x/(x-1))|-2
(x-1)/(x+1)+ln((x-1)/(x+1))|3
ln(x+1)/(x+1)|0.5
(x^3+3x^2+3x+2)/(x+1)^2|1
1+(1-x-x^2)e^(-x)|0
1/(x-x ln(x))|0.5
(1+2ln(x+1))/(x+1)|1
(2x+3)ln(x+1)-3x|-0.3
1+(x-1)ln(x)-x|2
(x+2)(e^x-1)|0
2ln((x-1)/(x-2))|2.5
(x-1)ln(x+1)|1.5
(1+2ln(2x))/(4x^2)|1
2/(e^x+1)|0
-(2+ln((x-1)^2))/(x-1)|3
(2-2e^x)/(1+xe^x)|0.5
(-x+2ln(x))ln(x)|2
(x-3/2 ln(x))ln(x)|2
x-x^2ln(x)|1
(x+1)^2e^(-2x)|-0.5
1/2(-x+e-ln(x^2)/x)|0.6
-x+(3+2ln(x))/x|2
(2x-1)e^(-x+1)-(2x-1)/(x^2-x+1)|1.5
(e^x-1)/(e^x-x)-1|2
e^x-ex+ln(x)/x|1
(1-1/x^2)ln(x)|2
(3x^2+2x)(x^3+x^2+7)^2|1
(x+1)(2x^2+4x+1)^2|1
2x/(x^2+1)^2|1
(3x+1)/(3x^2+2x+7)^3|1
5x/sqrt(x^2+1)|1
cos(x)/sin(x)|1
x/(x^2-1)|2
1/(x ln(x))|2
(x+1)e^(x^2+2x-5)|0
cos(x)^2|1
sin(x)^3cos(x)|1
x^2cos(2x)|1
x sqrt(x+1)|1
1/(x^2-4)|3
1/(x^2-4)|-3
1/(x^2-3)|0
x^2(ln(x))^2|2
1/(e^x+1)|1
tan(x)|0.5
(x^2+x+1)/(x^2-3x+2)|3
(x^2+x+1)/(x^2-3x+2)|1.5
1/(x^2(x+1))|1
x ln(x^2+1)|1
sqrt(2x+1)|1
1/(1+e^(-x))|0""".split("\n")]


@pytest.mark.parametrize("t,p", PRIM)
def test_antiderivative(t, p):
    f, p = fn(t), float(p)
    cs = G.components(I.parse(t))
    k = next(i for i, c in enumerate(cs) if G.inside(c, p))
    r = G.analyse_prim(I.parse(t), at=k)
    shown = [c for _, it in r["full"] for kind, c in it if kind == "result"]
    assert shown and shown[0].replace(r"\begin{aligned}", "").startswith("F(x)")
    F = members(shown[0], "F(x)")[0][-1]
    h = 1e-5
    for d in (-.05, .02, .07):
        q = p + d
        assert near((read(F, q + h) - read(F, q - h)) / (2 * h), f(q), 1e-6), shown[0]
    # every line F'(x) = ... of the proof is f too
    for w in words(r):
        if w.replace(r"\begin{aligned}", "").startswith("F'(x)") and "=" in w:
            for m in members(w, "F'(x)")[0]:
                assert near(read(m, p + .03), f(p + .03)), w
    # condition F(p0) = 2
    x0 = G.sp.nsimplify(p)
    s = G.analyse_prim(I.parse(t), x0, G.sp.Integer(2))
    last = [c for _, it in s["full"] for kind, c in it if kind == "result"][-1]
    assert near(read(members(last, "F(x)")[0][-1], p), 2), last


@pytest.mark.parametrize("t", ["e^(-x^2)", "1/ln(x)", "(x^3-6)/(x^2+2)", "x^2e^x/(e^x+1)"])
def test_outside_programme(t):
    r = G.analyse_prim(I.parse(t))
    assert r["F"] is None and any("لا يمكن" in w for w in words(r))


INT = [("x e^x", "0", "1"), ("ln(x)", "1", "e"), ("x ln(x)", "1", "e"), ("x sin(x)", "0", "pi"), ("x^2 e^x", "0", "1"), ("x/(x^2+1)", "0", "1"), ("e^(2x+4)", "-2", "0"), ("abs(x)", "-1", "2"),
       ("abs(x^2-1)", "0", "3"), ("x^3cos(x)", "-1", "1"), ("1/x", "e", "1"), ("(2x+3)/(x+1)", "0", "2"), ("e^x/(e^x+1)", "0", "1"), ("1/(e^x+1)", "0", "1"), ("sin(x)^2", "0", "pi/2"), ("3", "1", "4"),
       ("2ln((x-1)/(x-2))", "5/2", "3"), ("sqrt(x)", "0", "4"), ("1/(x^2-4)", "-1", "1"), ("(ln(x))^2/x", "1", "e^2"), ("1/(x-3)", "-1", "2")]


@pytest.mark.parametrize("t,a,b", INT)
def test_integral(t, a, b):
    A, B = (float(I.parse(q)) for q in (a, b))
    num = {"sqrt(x)": 16 / 3, "abs(x)": 2.5, "abs(x^2-1)": 22 / 3}.get(t) or simpson(fn(t), A, B)
    r = G.analyse_int(I.parse(t), I.parse(a), I.parse(b))
    res = [c for _, it in r["full"] for k, c in it if k == "result" and c.replace(r"\begin{aligned}", "").startswith("I") and "leq" not in c and not c.startswith("I_")]
    assert res
    for m in members(res[-1], "I")[0]:
        if "_" not in m:
            assert near(read(m), num, 1e-6), res
    assert near(read(members(r["tiles"][0][1], "I")[0][0]), num, 1e-6)
    for w in words(r):
        if w.replace(r"\begin{aligned}", "").startswith("m=") and "int" not in w:
            assert near(read(members(w, "m")[0][0]), num / (B - A), 1e-6), w
        if r"\leqslant I" in w:
            lo, hi = w.split(r"\leqslant I\leqslant")
            assert read(lo) - 1e-9 <= num <= read(hi) + 1e-9, w


@pytest.mark.parametrize("t,a,b", [("1/x", "-1", "1"), ("ln(x)", "0", "1"), ("1/(x-2)", "0", "2"), ("sqrt(x-1)", "0", "3")])
def test_integral_refused(t, a, b):
    with pytest.raises(I.Bad):
        G.analyse_int(I.parse(t), I.parse(a), I.parse(b))


# f, g, a, b, unit, answer in cm2 of the teacher's solutions (or None: numerical check only)
AREA = [("e^(2x)-e^x-x-2", "-x-2", "-1", "0", 2, "2(e-1)^2/e^2"), ("-2x+3-xe^(-x+1)", "-2x+3", "0", "1", 2, "4(e-2)"), ("(x-1)(e^(2x)-1)", "-x+1", "0", "1/2", 2, "2e-3"),
        ("e^x-1/2 e x^2", "e^x-e x", "0", "2", 2, "8e/3"), ("x+(x^2+1)e^(-x)", "x", "0", "1", 2, "12-24/e"), ("-x+(x+1)e^x", "-x", "-1", "0", 2, "4/e"),
        ("(x+1)/(x+2)(-1+ln(x+2))", "-1+ln(x+2)", "-1", "e-2", 2, "2"), ("1+(x-1)ln(x)", "x", "1", "e", 2, "e^2-4e+5"), ("x+1+2/(x+2) ln(x+2)", "", "-1", "1", 1, "2+(ln(3))^2"),
        ("2x+(2-2e^x)/(1+x e^x)", "2x+2", "0", "1", 2, "8ln(1+e)"), ("(-x+2ln(x))ln(x)", "", "1", "e", 1, "(e^2+1)/4-2(e-2)"), ("(x-3/2 ln(x))ln(x)", "", "1", "e", 2, "e^2-6e+13"),
        ("(x+1)^2e^(-2x)", "(x+1)e^(-2x)", "-1", "0", 1, None), ("x-(x+1)^2e^(-x)", "x", "-1", "0", 2, "8e-20"), ("x^2+2x-4x ln(x)", "", "1", "e", 1, None), ("e^(2x)-3e^x+2", "", "0", "1", 1, None),
        ("2x+1-xe^(-x)", "2x+1", "1", "3", 1, None), ("x-1-ln(x+1)/(x+1)", "x-1", "0", "1", 1, None), ("abs(x)+4/(x+1)", "", "-1/2", "1/2", 1, None), ("4-x^2", "x+2", "", "", 1, "9/2"),
        ("x^2-1", "", "0", "2", 2, "8"), ("e^x-ex+ln(x)/x", "e^x-ex", "1/2", "2", 1, None), ("x^3-3x", "", "", "", 1, "9/2"), ("ln(x)-x+2", "", "", "", 1, None), ("e^x", "x+2", "", "", 1, None),
        ("sin(x)", "", "0", "2pi", 1, "4"), ("sin(x)", "cos(x)", "0", "pi", 1, None), ("(1+2ln(x))(-1+ln(x))", "-1+ln(x)", "1", "e", 2, None)]


@pytest.mark.parametrize("t,g,a,b,u,ans", AREA)
def test_area(t, g, a, b, u, ans):
    P = lambda s: I.parse(s) if s else None
    r = G.analyse_area(P(t), P(g), P(a), P(b), u, u)
    f, k = fn(t), fn(g) if g else (lambda v: 0.0)
    lo, hi = r["plot"]["area"]
    num = simpson(lambda v: abs(f(v) - k(v)), lo, hi, 20000)
    tile = r["tiles"][-1][1]
    ex, ap = members(tile, "A")
    if r["value"] is not None:
        assert near(read(ex[0]), num * u * u, 1e-5), tile
        for c in words(r):                       # each A_i = ... line and the final line agree with numbers
            if c.replace(r"\begin{aligned}", "").startswith(r"\mathcal{A}=") and "int" not in c and "H" not in c and "F" not in c and "cm" not in c and "_" not in c:
                assert near(read(members(c, "A")[0][-1]) if members(c, "A")[0] else read(members(c, "A")[1][-1]), num, 2e-3), c
    else:
        assert near(read(ap[0]), num * u * u, 2e-2), tile
    if ans:
        assert near(read(ex[0]), float(I.parse(ans)), 1e-9), (tile, ans)
    rows = next(c for _, it in r["full"] for kd, c in it if kd == "table")
    assert len({len(q) for q in rows}) == 1 and rows[1].count("$+$") + rows[1].count("$-$") >= 1


LAMB = [("x+1+e^(-x)", "x+1", "0", "λ", "1-e^(-x)", "1"), ("2x+3-(x+1)e^x", "2x+3", "λ", "-1", "x e^x+1/e", "1/e"), ("-1/2 x+2+(-1+ln(x))/x", "-1/2 x+2", "e", "λ", None, "oo"),
        ("(3x+4)e^x", "", "λ", "-4/3", None, None), ("e^(-x)", "", "0", "λ", "1-e^(-x)", "1"), ("1/x^2", "", "1", "λ", "1-1/x", "1"), ("ln(x)/x^2", "", "1", "λ", None, "1"), ("x e^(-x)", "", "0", "λ", None, "1"),
        ("ln(x)", "", "λ", "1", None, "1"), ("-x+(x^2+3x+2)e^(-x)", "-x", "0", "λ", None, "7"), ("(e^x-1)/(e^x-x)", "1", "1", "λ", None, None)]


@pytest.mark.parametrize("t,g,a,b,want,lim", LAMB)
def test_area_lambda(t, g, a, b, want, lim):
    P = lambda s: I.parse(s, lam=True) if s else None
    r = G.analyse_area(P(t), P(g), P(a), P(b))
    f, k = fn(t), fn(g) if g else (lambda v: 0.0)
    L_ = r["plot"]["lam"]
    v = r["plot"]["area"][0 if L_["left"] else 1]
    num = simpson(lambda s: abs(f(s) - k(s)), min(v, L_["a"]), max(v, L_["a"]))
    ex = members(r["tiles"][0][1], "A")[0][0]
    assert near(read(ex, lam=v), num, 1e-6), ex
    if want:
        assert near(read(ex, lam=v), fn(want)(v)), ex
    if lim == "oo":
        assert r["limit"] == G.sp.oo
    elif lim:
        assert near(float(r["limit"]), float(I.parse(lim)))


CHECK = [("(a x^2+b x+c)e^(-x)", "(x^2+3x+2)e^(-x)", {"a": -1, "b": -5, "c": -7}), ("(a x+b)e^x", "1-x e^x-1", {"a": -1, "b": 1}), ("(a x+b)e^(-x)", "(-x-1)e^(-x)", {"a": 1, "b": 2}),
         ("(a x+b+c ln(x))e^(-x)", "(1/x-2-ln(x))e^(-x)", {"a": 0, "b": 2, "c": 1}), ("x((ln(x))^3-3(ln(x))^2+3ln(x)-3)", "((ln(x))^2-3)ln(x)", True), ("2x+(x^2+2x+2)e^(1-x)", "2-x^2e^(1-x)", True),
         ("x^2/2+5x+6x ln(x/(x-1))+6ln(1-x)", "x+5+6ln(x/(x-1))", True), ("(x^2+3x+2)ln(x+1)-2x^2-2x", "(2x+3)ln(x+1)-3x", True), ("(1/2 x^2+3x)ln(x)-3/2 x(ln(x))^2-1/4 x^2-3x", "(x-3/2 ln(x))ln(x)", True),
         ("x e^x", "x e^x", False), ("a x^2 ln(x)+b x^2", "x ln(x)", {"a": .5, "b": -.25}), ("a ln(x-1)+b ln(x+1)", "1/(x^2-1)", {"a": .5, "b": -.5}), ("a x ln(x)", "x^2", None)]


@pytest.mark.parametrize("F,f,want", CHECK)
def test_check(F, f, want):
    r = G.analyse_check(I.parse(F, "abc"), I.parse(f))
    if isinstance(want, dict):
        assert {k: float(v) for k, v in r["sol"].items()} == want
        t = r["tiles"][0][1]
        for k, v in want.items():
            assert near(read(re.search(rf"\b{k}=([^;]*?)(\\quad|\\\\|$)", t)[1]), v), t
    elif want is None:
        assert "sol" not in r
    else:
        p = G.middle(G.components(I.parse(f) + G.sp.Rational(17, 13) * I.parse(F))[-1])
        h = 1e-5
        assert near((fn(F)(p + h) - fn(F)(p - h)) / (2 * h), fn(f)(p), 1e-6) == want == r["ok"]
