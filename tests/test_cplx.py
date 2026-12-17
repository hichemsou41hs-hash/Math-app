# -*- coding: utf-8 -*-
"""Complex numbers: every equality READ on the screen is evaluated again by a small LaTeX reader (mpmath, 30 digits), and every conclusion (nature of a triangle,
set of points, transformation, values of n) is compared with a direct numerical test that does not use the formulas of the engine. Then the writing, as in test_arith."""
import os
import random
import re
import sys

import mpmath as mp
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))
import cplx as P  # noqa: E402
import cplx_eq as Q  # noqa: E402
import cplx_geo as G  # noqa: E402
import cplx_engine as E  # noqa: E402
import cplx_trans as T  # noqa: E402
from arith_num import Bad  # noqa: E402
from cplx_num import R, Z, ev, parse  # noqa: E402
import test_arith as TA  # noqa: E402

mp.mp.dps = 30


def style(d, name=""):
    """up to 42: written smaller on the screen (lessonui.fit)"""
    TA.style(d, name, 12)


EPS = mp.mpf(10) ** -18


# ================================================================== a reader of the displayed LaTeX
class Unknown(Exception):
    pass


TK = re.compile(r"\\[a-zA-Z]+|\\[{}|;,]|\d+(?:\{,\}\d+)?|z_\{[^{}]*\}|z_[A-Z0-9](?:')?|z'|[A-Za-z]'?|[-+*/^(){}|\[\]=_']")


class Rd:
    def __init__(s, t, env):
        s.k, s.i, s.env = [q for q in TK.findall(t) if q not in (r"\,", r"\;", r"\quad", r"\displaystyle")], 0, env

    def at(s):
        return s.k[s.i] if s.i < len(s.k) else ""

    def take(s, q=None):
        t = s.at()
        if q and t != q:
            raise Unknown(f"{q} {s.k} {s.i}")
        s.i += 1
        return t

    def sum(s):
        v, sg = mp.mpc(0), 1
        if s.at() in ("+", "-"):
            sg = -1 if s.take() == "-" else 1
        v = sg * s.prod()
        while s.at() in ("+", "-"):
            sg = -1 if s.take() == "-" else 1
            v += sg * s.prod()
        return v

    def prod(s):
        v = s.pow()
        while s.at() and s.at() not in ("+", "-", ")", "}", "|", "]", "=", r"\right"):
            if s.at() == r"\times":
                s.take()
                if s.at() == "-":
                    s.take()
                    v = -v
            v *= s.pow()
        return v

    def brace(s):
        if s.at() == "{":
            s.take()
            v = s.sum()
            s.take("}")
            return v
        return s.atom()

    def pow(s):
        v = s.atom()
        while s.at() == "^":
            s.take()
            v = v ** s.brace()
        return v

    def atom(s):
        t = s.take()
        if not t:
            raise Unknown("end")
        if t[0].isdigit():
            return mp.mpc(t.replace("{,}", "."))
        if t == r"\left":
            o = s.take()
            v = s.sum()
            s.take(r"\right")
            s.take()
            return mp.mpc(abs(v)) if o == "|" else v
        if t == "|":
            v = s.sum()
            s.take("|")
            return mp.mpc(abs(v))
        if t in "([":
            v = s.sum()
            s.take(")" if t == "(" else "]")
            return v
        if t == "{":
            v = s.sum()
            s.take("}")
            return v
        if t == r"\frac":
            a = s.brace()
            return a / s.brace()
        if t == r"\sqrt":
            return mp.sqrt(s.brace())
        if t == r"\overline":
            return mp.conj(s.brace())
        if t in (r"\cos", r"\sin"):
            p = 1
            if s.at() == "^":
                s.take()
                p = s.brace()
            return getattr(mp, t[1:])(s.pow()) ** p
        if t == "i":
            return mp.mpc(0, 1)
        if t == "e":
            return mp.mpc(mp.e)
        if t == r"\pi":
            return mp.mpc(mp.pi)
        if t in s.env:
            return s.env[t]
        raise Unknown(t)


def val(t, env=()):
    r = Rd(t, dict(env))
    v = r.sum()
    if r.i != len(r.k):
        raise Unknown(str(r.k[r.i:]))
    return v


def near(a, b, e=EPS):
    return abs(a - b) <= e * max(1, abs(a), abs(b))


def pieces(c):
    """one displayed formula -> independent chains of equalities"""
    if r"\begin{cases}" in c:
        return re.split(r"\\\\", re.sub(r"\\(begin|end)\{cases\}", "", c))
    if r"\begin{aligned}" in c:
        c = re.sub(r"\\\\(?:\[\d+pt\])? *(?=[^& \[][^&]*&)", "\n", c)             # a row with its own left side: another chain
        return [re.sub(r"\\\\(\[\d+pt\])?|&|\\quad|\\(begin|end)\{aligned\}", " ", q) for q in c.split("\n")]
    out = []
    for q in re.split(r"\\\\(?:\[\d+pt\])?", re.sub(r"\\(begin|end)\{gathered\}", "", c)):
        out += re.split(r"\\;;\\;|\\;\\text\{[^}]*\}\\;", q)
    return out


def sides(t):
    """split at the '=' outside the braces"""
    out, d, b = [], 0, 0
    for i, ch in enumerate(t):
        d += {"{": 1, "}": -1}.get(ch, 0)
        if ch == "=" and not d:
            out.append(t[b:i])
            b = i + 1
    return out + [t[b:]]


SKIP = re.compile(r"\\(neq|approx|overrightarrow|circ|in\b|mathbb|arg|vec|lim|begin|bigg|Big)|[<>]|k\\pi|\\theta\}")


def equalities(d, env, count=None):
    """all the equalities of a solution are true numbers (a side with an unknown letter is left out)"""
    n = 0
    for _, its in d["full"] + d["free"]:
        for k, c in its:
            for t in ([c] if k in ("math", "result") else re.findall(r"\$([^$]+)\$", c) if k in ("text", "ok") else []):
                for p in pieces(t):
                    if "=" not in p or SKIP.search(p):
                        continue
                    v = []
                    for q in sides(p):
                        try:
                            v.append((q, val(q, env)))
                        except (Unknown, ZeroDivisionError):
                            pass
                    for (p1, a), (p2, b) in zip(v, v[1:]):
                        n += 1
                        assert near(a, b), (p1, p2, mp.nstr(a, 8), mp.nstr(b, 8), t)
    return n


def C(v):
    """exact number -> mpc, without its own printing"""
    f = lambda r: sum((mp.mpf(q.numerator) / q.denominator * mp.sqrt(d) for d, q in r.t.items()), mp.mpf(0))
    return mp.mpc(f(v.x), f(v.y)) if isinstance(v, Z) else f(v)


def rnum(r, simple=False):
    """a number as a pupil types it"""
    n = lambda m=4: r.randint(1, m)
    s = lambda: r.choice(["", "-"])
    L = [f"{s()}{n()}{r.choice('+-')}{n()}i", f"{s()}{n()}{r.choice('+-')}{n()}i", f"{s()}{n(6)}", f"{s()}{n()}i"]
    if not simple:
        L += [f"{s()}{n(3)}{r.choice('+-')}isqrt(3)", f"{s()}sqrt(3){r.choice('+-')}i", f"{s()}sqrt({r.choice([2, 3])})(1{r.choice('+-')}i)", f"{n()}/{r.choice([2, 3])}{r.choice('+-')}i/2"]
    return r.choice(L)


def N(t):
    return ev(parse(t))


# ================================================================== the numbers of the engine themselves
def py(t):
    """what the pupil typed, evaluated by Python"""
    t = re.sub(r"sqrt\(", "S(", t).replace("sqrt", "S").replace("pi", "PI").replace("^", "**").replace("conj", "K").replace("cos", "CC").replace("sin", "SS").replace("abs", "AA")
    t = re.sub(r"\bi|(?<=[\d)*/(+-])i(?![a-z])", "(J)", t)
    t = re.sub(r"(?<=[\d)])(?=[(A-Zez])|(?<=[)z])(?=[\d])|(?<=z)(?=[(A-Z])", "*", t)
    t = re.sub(r"(?<![\w.])(\d+)(?![\w.])", r"M(\1)", t).replace("**M(", "**int(")
    return eval(t, {"S": mp.sqrt, "PI": mp.pi, "K": mp.conj, "CC": mp.cos, "SS": mp.sin, "AA": abs, "J": mp.mpc(0, 1), "M": mp.mpf, "e": mp.e, "int": int, "z": mp.mpc(0)})


FORMS = ["({a})/({b})", "({a})({b})", "({a})^{n}", "({a})^{n}/({b})", "(({a})/({b}))^{n}", "({a})({b})/({c})", "{a}", "-({a})({b})", "{q}e^(i*pi/{m})", "({a})e^(i*pi/{m})", "{q}(cos(pi/{m})-i*sin(pi/{m}))", "sin(pi/{m})+i*cos(pi/{m})", "1/({a})+({b})"]
NICE = ["1+i", "1-i", "-1+i", "sqrt(3)+i", "sqrt(3)-i", "1+isqrt(3)", "1-isqrt(3)", "-1+isqrt(3)", "-sqrt(3)+i", "2i", "-3", "sqrt(2)+isqrt(2)", "sqrt(6)+isqrt(2)", "-2-2i"]


@pytest.mark.parametrize("i", range(420))
def test_forms(i):
    r = random.Random(i)
    pick = (lambda: r.choice(NICE)) if i % 4 else (lambda: rnum(r))
    t = r.choice(FORMS).replace("{a}", pick()).replace("{b}", pick()).replace("{c}", pick()).replace("{n}", str(r.choice([2, 3, 4, 6, 12, 25, 2026]))).replace("{m}", str(r.choice([3, 4, 5, 6, 8, 12]))).replace("{q}", str(r.randint(2, 5)))
    cond, n = r.choice(["", "re", "pos", "neg", "im"]), r.choice([None, 0, 1, 2, 5, 6, 12, 100, 2027])
    try:
        d = E.analyse_form(parse(t), n, cond)
    except Bad:
        try:
            d = E.analyse_form(parse(t))
            n, cond = None, ""
        except Bad:
            return
    v = py(t)
    style(d, t)
    assert equalities(d, {"z": v}) >= 1
    if d["k"] is not None:
        assert near(mp.expj(mp.pi * d["k"].numerator / d["k"].denominator), v / abs(v))
    txt = [c for tt, its in d["full"] for k, c in its if "متى" in tt]
    if cond:
        u, got = v / abs(v), set()
        if d["n"]:
            got = set(range(d["n"][1], 200, d["n"][0]))
        ok = {"re": lambda w: abs(w.imag) < EPS, "im": lambda w: abs(w.real) < EPS, "pos": lambda w: abs(w - 1) < EPS, "neg": lambda w: abs(w + 1) < EPS}[cond]
        assert got == {q for q in range(200) if ok(u ** q)}, (t, cond, d["n"])
        m = [re.search(r"n=(\d*)k(?:\+(\d+))?\\quad\(k\\in\\mathbb\{N", c) for c in txt]
        m = [x for x in m if x]
        assert not m or (int(m[0][1] or 1), int(m[0][2] or 0)) == d["n"], (t, txt)


@pytest.mark.parametrize("t", ["2((-3/2+isqrt(3)/2)/sqrt(3))^2015-i^1435", "((1+i)/sqrt(2))^2024+((1-i)/sqrt(2))^2024", "((sqrt(2)+isqrt(6))/(2sqrt(2)))^2019+((sqrt(2)-isqrt(6))/(2sqrt(2)))^2019", "(1/2+isqrt(3)/2)^2026-1"])
def test_sum_of_powers(t):
    d = E.analyse_form(parse(t))
    style(d, t)
    assert equalities(d, {"z": py(t)}) > 5


# ================================================================== equations
def solved(d, f, t):
    """the solutions shown are exactly the numbers z with f(z) = 0: f vanishes there, and nowhere else (number of roots)"""
    S = [C(z) for z in d["sols"]]
    assert all(abs(f(z)) < EPS * 10 ** 4 for z in S), t
    assert all(abs(a - b) > 1e-6 for i, a in enumerate(S) for b in S[:i]), t
    shown = [c for tt, its in d["full"] for k, c in its if tt == "مجموعة الحلول" and k == "result"]
    if shown:
        s = re.sub(r"\\begin\{aligned\}|\\end\{aligned\}|\\\\\[5pt\]|&|\\left|\\right|\\bigg|S=", " ", shown[0]).replace(r"\{", "").replace(r"\}", "")
        L = [val(q) for q in re.split(r"\\,;\\,|\\,;", s) if q.strip()]
        assert len(L) == len(S) and all(near(a, b) for a, b in zip(L, S)), (t, shown)
    return S


@pytest.mark.parametrize("i", range(300))
def test_equations(i):
    r = random.Random(1000 + i)
    n = r.choice([1, 2, 2, 2, 3, 3, 4])
    if i % 3 == 0 and n > 1:                                      # conjugate roots: real coefficients
        a = N(rnum(r))
        roots = [a, a.conj()] + [N(str(r.randint(-5, 5))) for _ in range(min(n, 3) - 2)]
    else:
        roots = [N(rnum(r, n > 2 or i % 2)) for _ in range(min(n, 3))]
    lead = N(r.choice(["1", "1", "2", "1+i", "-1"]))
    c = [lead]
    for z in roots:                                               # product of (v - z)
        c = [(c[j] if j < len(c) else Z(0)) - (c[j - 1] * z if j else Z(0)) for j in range(len(c) + 1)]
    v = "conj(z)" if i % 7 == 6 else "z"
    t = "+".join(f"({q.tex()}){v}^{len(c) - 1 - j}".replace("^0", "").replace(v, v if len(c) - 1 - j else "") for j, q in enumerate(c) if q)
    t = re.sub(r"\\frac\{([^{}]*(?:\{[^{}]*\})?[^{}]*)\}\{(\d+)\}", r"((\1)/\2)", t).replace("\\", "").replace("{", "(").replace("}", ")").replace("sqrt(", "sqrt(")
    try:
        d = Q.analyse_eq(parse(t, True))
    except Bad as e:
        assert "بسيط" in str(e) or "متداخلة" in str(e) or "طويلة" in str(e) or "كبيرة" in str(e), (t, e)
        return
    want = [C(z.conj() if v != "z" else z) for z in roots]
    cc = [C(q) for q in c]
    S = solved(d, lambda z: mp.polyval(cc, mp.conj(z) if v != "z" else z), t)
    assert len(S) == len({(round(float(w.real), 6), round(float(w.imag), 6)) for w in want}), t
    style(d, t)
    equalities(d, {})


@pytest.mark.parametrize("t", ["(iz+4)(z^2-4z+16)=0", "(conj(z)-4+i)(z^2-4z+5)=0", "(z-2)/(z-1)=z", "((z+1-i)/(z-i))^2=1", "z+2conj(z)=3-i", "(2+i)z-iconj(z)=1+4i", "z^4-1=0", "z^4+2z^2-3=0", "z^4+4=0", "(z-1+isqrt(3))(z^2-2z+2)=0",
                               "2conj(z)^3+3conj(z)^2-3conj(z)+5=0", "(1+i)z=3-i", "(z-i)/(z+2)=3i", "(z^2+1)(z^2-6z+13)=0", "z^2=-3", "z^2-5z=0", "z^3-8=0", "z^4-5z^3+10z^2-10z+4=0", "iz^2+(1-5i)z-2+6i=0", "(z-8+6i)(z^2-2z+4)=0"])
def test_equations_of_the_bac(t):
    a, b = t.split("=")
    d = Q.analyse_eq(parse(a, True), parse(b, True))
    f = lambda z: py(a.replace("z", "(Y)").replace("Y", "Y")) if False else fz(a, z) - fz(b, z)
    S = solved(d, f, t)
    style(d, t)
    equalities(d, {})
    r = random.Random(5)                                          # no other solution: Newton from many points
    for _ in range(40):
        try:
            z = mp.findroot(lambda x, y: [mp.re(f(mp.mpc(x, y))), mp.im(f(mp.mpc(x, y)))], (r.uniform(-9, 9), r.uniform(-9, 9)), tol=1e-16, maxsteps=40)
        except (ValueError, ZeroDivisionError):
            continue
        w = mp.mpc(z[0], z[1])
        assert min(abs(w - s) for s in S) < 1e-4 or abs(w) > 1e4, (t, w, S)


def fz(t, z):
    """an expression of z as typed, at the point z"""
    k = ev_tree(parse(t, True), z)
    return k


def ev_tree(q, z):
    k = q[0]
    if k == "q":
        return mp.mpc(mp.mpf(q[1].numerator) / q[1].denominator)
    if k in ("i", "pi", "v"):
        return {"i": mp.mpc(0, 1), "pi": mp.mpc(mp.pi), "v": mp.mpc(z)}[k]
    if k == "+":
        return sum((s * ev_tree(u, z) for s, u in q[1]), mp.mpc(0))
    if k == "*":
        v = mp.mpc(1)
        for u in q[1]:
            v *= ev_tree(u, z)
        return v
    if k == "^":
        return ev_tree(q[1], z) ** q[2]
    a = ev_tree(q[1], z)
    return a / ev_tree(q[2], z) if k == "/" else {"s": mp.sqrt, "c": mp.conj, "e": mp.exp, "cos": mp.cos, "sin": mp.sin, "abs": lambda w: mp.mpc(abs(w))}[k](a)


@pytest.mark.parametrize("i", range(60))
def test_square_roots(i):
    r = random.Random(i)
    w = N(rnum(r)) ** 2 if i % 4 else N(rnum(r))
    nd = E.node(w)
    try:
        d = Q.analyse_root(nd)
    except Bad:
        assert i % 4 == 0
        return
    style(d, w.tex())
    equalities(d, {"a": C(w)})
    assert all(near(C(z) ** 2, C(w)) for z in d["sols"])


# ================================================================== triangles, quadrilaterals, barycentre
def zenv(names, L):
    e = {}
    for n, v in zip(names, L):
        e[f"z_{n}"] = e[f"z_{{{n}}}"] = v
    return e


def rot_pts(r):
    """points of a special triangle, else three points"""
    a, b = N(rnum(r, True)), N(rnum(r, True))
    k = r.choice(["1i", "-1i", "2i", "(1+isqrt(3))/2", "(1-isqrt(3))/2", "(1+i)/1", "3", "-1/2+isqrt(3)/2", "any", "any"])
    c = N(rnum(r, True)) if k == "any" else a + (b - a) * N(k)
    L = [a, b, c]
    r.shuffle(L)
    return L


@pytest.mark.parametrize("i", range(260))
def test_triangles(i):
    r = random.Random(i)
    L = rot_pts(r)
    try:
        d = G.analyse_tri(*[E.node(z) for z in L])
    except Bad:
        assert len(set(L)) < 3
        return
    a, b, c = p = [C(z) for z in L]
    style(d, [z.tex() for z in L])
    g, u = (a + b + c) / 3, dict(zenv("ABC", p))
    D4 = a + c - b
    u.update(zenv("GD", [g, D4]))
    if d["kind"] != "line":
        w = C_omega(a, b, c)
        u.update(zenv([r"\Omega"], [w]))
        assert abs(mp.mpc(d["w"]) - w) < 1e-9 and abs(d["r"] - abs(a - w)) < 1e-9
    assert equalities(d, u) > 5
    s = sorted([abs(a - b), abs(b - c), abs(a - c)])
    flat, right = near(s[0] + s[1], s[2]), near(s[0] ** 2 + s[1] ** 2, s[2] ** 2)
    iso, eq = near(s[0], s[1]) or near(s[1], s[2]), near(s[0], s[2])
    assert d["kind"] == ("line" if flat else "eq" if eq else "ri" if iso and right else "iso" if iso else "right" if right else "any"), (p, d["kind"])
    if d["kind"] in ("ri", "right", "iso"):
        v = dict(zip("ABC", p))[d["v"]]
        o = [z for z in p if z != v]
        assert near(abs(v - o[0]), abs(v - o[1])) if d["kind"] != "right" else abs(mp.re((o[0] - v) / (o[1] - v))) < EPS
    if d["kind"] != "line":
        ab_, bc, cosb = abs(a - b), abs(b - c), abs(mp.re((c - b) / (a - b))) < EPS
        assert d["n4"] == ("مربع" if near(ab_, bc) and cosb else "معين" if near(ab_, bc) else "مستطيل" if cosb else "")


def C_omega(a, b, c):
    """centre of the circumscribed circle by determinants"""
    ax, ay, bx, by, cx, cy = a.real, a.imag, b.real, b.imag, c.real, c.imag
    k = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    A, B, D = abs(a) ** 2, abs(b) ** 2, abs(c) ** 2
    return mp.mpc((A * (by - cy) + B * (cy - ay) + D * (ay - by)) / k, (A * (cx - bx) + B * (ax - cx) + D * (bx - ax)) / k)


@pytest.mark.parametrize("i", range(220))
def test_quadrilaterals(i):
    r = random.Random(i)
    a, b, c = rot_pts(r)
    e = a + c - b if i % 3 == 0 else a + (c - b) * r.choice([2, -1, 3]) if i % 3 == 1 else N(rnum(r, True))
    L = [a, b, c, e]
    if i % 2:
        r.shuffle(L)
    try:
        d = G.analyse_quad(*[E.node(z) for z in L])
    except Bad:
        assert len(set(L)) < 4
        return
    p = [C(z) for z in L]
    style(d, [z.tex() for z in L])
    u = zenv("ABCD", p)
    Z4 = dict(zip("ABCD", p))
    A, B, C1, D1 = (Z4[n] for n in d["order"])
    if "مركز" in str([t for t, _ in d["full"]]):
        u.update(zenv("I", [(A + C1) / 2]))
    k = d["kind"]
    lined = [abs(mp.im((z - x) / (y - x))) < EPS for x, y, z in ((p[0], p[1], p[2]), (p[0], p[1], p[3]), (p[0], p[2], p[3]), (p[1], p[2], p[3]))]
    if not any(lined):
        u.update(zenv([r"\Omega"], [C_omega(*p[:3])]))
        if d["cyc"] or "دائرة" in str([t for t, _ in d["full"]]):
            w = C_omega(*p[:3])
            assert d["cyc"] == near(abs(w - p[3]), abs(w - p[0])), p
    equalities(d, u)
    para = near(B - A, C1 - D1)
    orders = [(0, 1, 2, 3), (0, 1, 3, 2), (0, 2, 1, 3)]
    assert (k in ("مربع", "معين", "مستطيل", "متوازي أضلاع") or k == "line") == any(near(p[o[1]] - p[o[0]], p[o[2]] - p[o[3]]) for o in orders) or k == "line", (p, k)
    if k in ("مربع", "معين", "مستطيل", "متوازي أضلاع"):
        eqs, rgt = near(abs(A - B), abs(B - C1)), abs(mp.re((C1 - B) / (A - B))) < EPS
        assert para and k == ("مربع" if eqs and rgt else "معين" if eqs else "مستطيل" if rgt else "متوازي أضلاع"), (p, k)
    trap = any(abs(mp.im((p[o[j]] - p[o[(j + 1) % 4]]) / (p[o[(j + 2) % 4]] - p[o[(j + 3) % 4]]))) < EPS for o in orders for j in (0, 1))
    if k in ("كيفي",):
        assert not trap or any(lined), p
    if "منحرف" in k:
        assert trap


@pytest.mark.parametrize("i", range(120))
def test_barycentre(i):
    r = random.Random(i)
    L = [N(rnum(r)) for _ in range(3)]
    w = [r.randint(-4, 4) for _ in range(3)]
    k = N(r.choice(["2", "5sqrt(2)", "6", "0", "3/2"])).x if i % 3 else None
    try:
        d = G.analyse_bary([E.node(z) for z in L], [R(x) for x in w], k)
    except Bad:
        assert sum(w) == 0
        return
    style(d, (w, k))
    p = [C(z) for z in L]
    g = sum(x * z for x, z in zip(w, p)) / sum(w)
    equalities(d, dict(zenv("ABCG", p + [g])))
    assert abs(mp.mpc(d["G"]) - g) < 1e-9
    if k is not None:
        m = g + d["r"] * mp.expj(1.3)
        assert abs(abs(sum(x * (z - m) for x, z in zip(w, p))) - C(k)) < 1e-9


# ================================================================== sets of points
def samples(d, r):
    """points on the set shown, and points near it that are not in it: (z, inside)"""
    S = d["set"]
    out = [mp.mpc(z) for z in d.get("out", [])]
    k = S[0]
    for _ in range(12):
        t = r.uniform(0.1, 6)
        a = r.uniform(0, 6.283)
        if k == "circ":
            yield S[1] + S[2] * mp.expj(a), True
            yield S[1] + S[2] * mp.expj(a) * 1.2, False
        elif k in ("line", "ray"):
            yield S[1] + S[2] * t, True
            yield S[1] - S[2] * t, k == "line"
            yield S[1] + S[2] * t + S[2] * 0.3j, False
        elif k == "seg":
            yield S[1] + (S[2] - S[1]) * t / 6.2, True
            yield S[1] - (S[2] - S[1]) * t, False
            yield S[2] + (S[2] - S[1]) * t, False
        elif k == "out":
            yield S[1] + (S[2] - S[1]) * t / 6.2, False
            yield S[1] - (S[2] - S[1]) * t, True
            yield S[2] + (S[2] - S[1]) * t, True
        elif k == "half":
            w = mp.expj(a)
            yield S[1] + S[2] * w, mp.re(w * mp.conj(mp.mpc(S[3]))) > 0
        elif k == "point":
            yield mp.mpc(S[1]), True
            yield S[1] + mp.expj(a), False
        elif k in ("all", "none"):
            yield mp.mpc(r.uniform(-5, 5), r.uniform(-5, 5)), k == "all"
    del out


def member(d, f, r, name):
    for z, inside in samples(d, r):
        try:
            assert f(mp.mpc(z)) == inside, (name, d["set"], z, inside)
        except ZeroDivisionError:
            pass


def cart(d, name):
    """the Cartesian equation shown is true on the set"""
    for t, its in d["full"]:
        if "معادل" in t:
            q = [c for k, c in its if k == "result"][-1]
            for z, inside in samples(d, random.Random(3)):
                if inside:
                    z = mp.mpc(z)
                    a, b = (val(s, {"x": mp.mpc(z.real), "y": mp.mpc(z.imag)}) for s in sides(q))
                    assert abs(a - b) < 1e-9, (name, q)


def aff(r, conj=False):
    """an affine expression of z"""
    a = r.choice(["", "", "", "2", "i", "-", "(1+i)"])
    return f"{a}{'conj(z)' if conj else 'z'}{r.choice('+-')}{r.randint(1, 4)}{r.choice(['', '+i', '-2i', '+isqrt(3)', '-3i'])}"


@pytest.mark.parametrize("i", range(260))
def test_sets_modulus(i):
    r = random.Random(i)
    a = f"abs({aff(r, i % 5 == 0)})"
    b = r.choice(["2", "3", "1/2", "sqrt(2)", "0"]) if i % 3 == 0 else r.choice(["", "", "2", "sqrt(2)", "1/2 "]) + f"abs({aff(r, i % 7 == 0)})"
    if i % 11 == 0:
        a, b = f"{a}/({b})" if "abs" in b else a, "1" if "abs" in b else b
    try:
        d = G.analyse_mod(parse(a, True), parse(b, True))
    except Bad as e:
        assert "متداخل" in str(e) or "كبيرة" in str(e) or "أصغر" in str(e), (a, b, e)
        return
    style(d, (a, b))
    if d["set"][0] not in ("none", "all"):
        member(d, lambda z: abs(abs(fz(a, z)) - abs(fz(b, z))) < 1e-9, r, (a, b))
        cart(d, (a, b))


@pytest.mark.parametrize("t", ["zconj(z)=9", "(z-1)(conj(z)-1)=4", "z+conj(z)=3", "z-conj(z)=4i", "zconj(z)-2z-2conj(z)=0", "zconj(z)+iz-iconj(z)=8", "(1+i)z+(1-i)conj(z)=6"])
def test_sets_cartesian(t):
    a, b = t.split("=")
    d = G.analyse_mod(parse(a, True), parse(b, True))
    style(d, t)
    member(d, lambda z: abs(fz(a, z) - fz(b, z)) < 1e-9, random.Random(1), t)


@pytest.mark.parametrize("i", range(300))
def test_sets_argument(i):
    r = random.Random(i)
    t = aff(r, i % 9 == 0) if i % 3 == 0 else f"({aff(r)})/({aff(r, i % 10 == 0)})" if i % 17 else "z/conj(z)"
    k = r.choice(["", "", "re", "im", "pos", "neg"])
    th = P.turn(r.choice(P.ANG)) if i % 3 == 0 else P.turn(r.choice(["0", "pi/2", "-pi/2", "pi", "pi/4"]))
    full = r.random() < .6
    try:
        d = G.analyse_arg(parse(t, True), kind=k) if k else G.analyse_arg(parse(t, True), th, full)
    except Bad as e:
        assert re.search("قوس|غير مدعوم|شهيرة|لا تتعلق|مستقيمين", str(e)), (t, k, th, e)
        return
    style(d, (t, k, th, full))
    q = mp.mpf(th.numerator) / th.denominator * mp.pi

    def f(z):
        w = fz(t, z)
        if k:
            return {"re": abs(w.imag) < 1e-9, "im": abs(w.real) < 1e-9, "pos": abs(w.imag) < 1e-9 and w.real > 0, "neg": abs(w.imag) < 1e-9 and w.real < 0}[k]
        u = w / abs(w) / mp.expj(q)
        return abs(u - 1) < 1e-9 or not full and abs(u + 1) < 1e-9
    member(d, f, r, (t, k, th, full))
    cart(d, t)
    for z in d["out"]:                                            # the excluded points: the number does not exist there, or is 0
        try:
            q = abs(fz(t, mp.mpc(z)))
            assert q > 1e9 or q < 1e-9 and k not in ("re", "im"), (t, k, z)
        except ZeroDivisionError:
            pass


@pytest.mark.parametrize("i", range(60))
def test_sets_parameter(i):
    r = random.Random(i)
    k = ["ang", "R", "R+", "R+*"][i % 4]
    a, w = rnum(r), r.choice(["2", "sqrt(3)", "1/2"]) if i % 4 == 0 else rnum(r)
    d = G.analyse_param(parse(a), parse(w), k)
    style(d, (a, w, k))
    A, W = C(N(a)), C(N(w))
    for _ in range(8):
        t = r.uniform(.1, 5)
        z = A + W * (mp.expj(t) if k == "ang" else t)
        S = d["set"]
        assert abs(abs(z - S[1]) - S[2]) < 1e-9 if k == "ang" else abs(mp.im((z - S[1]) / S[2])) < 1e-9 and mp.re((z - S[1]) / S[2]) > 0
    cart(d, (a, w, k))


# ================================================================== transformations
def told(t, z):
    """image of z by the transformation described in the sentence"""
    f = lambda w: re.search(w + r" (?:النقطة )?\$([^$]+)\$", t)
    c = f("مركزه")
    if "انسحاب" in t:
        return z + val(re.search(r"ذو اللاحقة \$([^$]+)\$", t)[1])
    w = mp.mpc(0) if "المبدأ" in t else val(re.sub(r"^\\Omega(\\left)?\(|(\\right)?\)$", "", c[1]))
    k = val(f("نسبته|ونسبته")[1]) if "نسبته" in t else 1
    th = 0
    m = re.search(r"زاويته \$([^$]+)\$", t)
    if m and m[1] != r"\theta":
        th = val(m[1])
    elif m:
        a, b = (val(x) for x in re.findall(r"\\(?:cos|sin)\\theta=([^$]+)\$", t)[-2:])
        return w + k * (a + mp.mpc(0, 1) * b) * (z - w)
    elif "عمدة العدد" in t:
        raise Unknown("angle")
    return w + k * mp.exp(mp.mpc(0, 1) * th) * (z - w)


def said(d, a, b, name):
    z = mp.mpc("1.7", "-0.6")
    for tt, its in d["full"]:
        for k, c in its:
            if k == "ok" and re.match(r"إذن \$(f|g\\circ f)\$ (تشابه|دوران|تحا|انسحاب)", c) and not ("f$ " in c[:8] and "circ" in str([t for t, _ in d["full"]]) and r"\circ f" not in c):
                try:
                    assert near(told(c, z), a * z + b), (name, c)
                except Unknown:
                    pass


@pytest.mark.parametrize("i", range(300))
def test_transformations(i):
    r = random.Random(i)
    a = r.choice(["1", "-1", "2", "-3", "1/2", "i", "-i", "2i", "1+i", "1+isqrt(3)", "(1+i)/sqrt(2)", "1/2-isqrt(3)/2", "3+4i", "1-2i", rnum(r)])
    b, m = r.choice(["0", rnum(r), rnum(r)]), r.choice([None, rnum(r)])
    try:
        d = T.analyse_trans(parse(a), parse(b), parse(m) if m else None)
    except Bad:
        return
    style(d, (a, b, m))
    A, B = C(N(a)), C(N(b))
    u = {"a": A, "b": B}
    if d["w"] is not None:
        u[r"\omega"] = B / (1 - A)
        assert abs(mp.mpc(d["w"]) - u[r"\omega"]) < 1e-9
    if m:
        u.update(zenv(["A'"], [A * C(N(m)) + B]))
        assert abs(mp.mpc(d["img"]) - A * C(N(m)) - B) < 1e-9
    equalities(d, u)
    said(d, A, B, (a, b))
    if d["kind"] == "s" and "التحليل" in str(d["full"]):
        c = [c for t, its in d["full"] for k, c in its if "التحليل" in t and k == "ok"][0]
        assert "دوران" in c or "الدوران" in c


@pytest.mark.parametrize("i", range(200))
def test_from_elements(i):
    r = random.Random(i)
    k = "srht"[i % 4]
    w, m = r.choice(["0", rnum(r, True)]), rnum(r, True)
    q, th = r.choice(["2", "1/2", "sqrt(2)", "3"]), r.choice([t for t in P.ANG if t != "0"])
    if k == "h":
        q = r.choice([q, "-2", "-1"])
    if k == "t" and w == "0":
        w = "2-i"
    d = T.analyse_elem(k, parse(w), N(q) if k in "sh" else None, P.turn(th) if k in "sr" else None, parse(m))
    style(d, (k, w, q, th))
    W = C(N(w))
    A = mp.mpc(1) if k == "t" else (C(N(q)) if k in "sh" else 1) * (mp.exp(mp.mpc(0, 1) * py(th)) if k in "sr" else 1)
    B = W if k == "t" else W - A * W
    assert near(mp.mpc(d["a"]), A, 1e-12) and near(mp.mpc(d["b"]), B, 1e-12)
    t = [c for k_, c in d["full"][0][1] if k_ == "result"][-1]
    z = mp.mpc("0.3", "1.9")
    assert near(val(sides(pieces(t)[0])[-1], {"z": z}), A * z + B), t
    equalities(d, dict(zenv(["A'"], [A * C(N(m)) + B])))


@pytest.mark.parametrize("i", range(200))
def test_two_points_and_composition(i):
    r = random.Random(i)
    p = [rnum(r, True) for _ in range(4)]
    z = mp.mpc("0.3", "1.9")
    try:
        if i % 3 == 0:
            d = T.analyse_two(*[parse(t) for t in p])
            a, a1, b, b1 = (C(N(t)) for t in p)
            A = (b1 - a1) / (b - a)
            B = a1 - A * a
            u = zenv(["A", "A'", "B", "B'"], (a, a1, b, b1))
            assert near(A * b + B, b1)
        elif i % 3 == 1:
            d = T.analyse_two(parse(p[0]), parse(p[1]), w=parse(p[2]))
            a, a1, w = (C(N(t)) for t in p[:3])
            A = (a1 - w) / (a - w)
            B = w - A * w
            u = zenv(["A", "A'", r"\Omega"], (a, a1, w))
        else:
            d = T.analyse_comp(*[parse(t) for t in p])
            a, b, c, e = (C(N(t)) for t in p)
            A, B, u = c * a, c * b + e, None
    except Bad:
        return
    style(d, p)
    assert near(mp.mpc(d["a"]), A, 1e-12) and near(mp.mpc(d["b"]), B, 1e-12)
    said(d, A, B, p)
    if u is not None:
        u.update({"a": A, "b": B})
        if d["w"] is not None:
            u[r"\omega"] = B / (1 - A)
        equalities(d, u)
    else:
        t = [x for x in d["full"] if "الكتابة المركبة" in x[0]][0]
        q = pieces([c for k, c in t[1] if k == "result"][-1])[0]
        for s in sides(q)[1:]:
            assert near(val(s, {"z": z, "z_1": a * z + b}), A * z + B), (p, s)


# ================================================================== the page: examples, wrong entries, PDF
ALL = [(s, j) for s in P.EX for j in range(len(P.EX[s]))]


def args_of(sub, e):
    """arguments of solve() for an example, as the page builds them"""
    z = tuple(e["z"]) + ("",) * (4 - len(e["z"]))
    g = lambda k, d="": e.get(k, d)
    return {"form": lambda: (z[0], g("N"), g("cond")), "eq": lambda: z[:3], "root": lambda: z[:1], "tri": lambda: z[:3], "bary": lambda: (z, (g("w0"), g("w1"), g("w2"))), "mod": lambda: z[:2],
            "arg": lambda: (z[0], g("th"), g("per")), "nat": lambda: (z[0], g("kind")), "par": lambda: (z[0], z[1], g("pk")), "ab": lambda: z[:3], "elem": lambda: (g("el"), z), "ctr": lambda: z[:3]}.get(sub, lambda: z)()


@pytest.mark.parametrize("s,j", ALL)
def test_examples(s, j):
    e = P.EX[s][j][1]
    d = P._solve(s, args_of(s, e))
    style(d, (s, j))
    for t in e["z"]:
        if t:
            assert P.shown(t, s)


@pytest.mark.parametrize("s,a", [("form", ("1/0", "", "")), ("form", ("", "", "")), ("form", ("1-1", "", "")), ("form", ("z+1", "", "")), ("eq", ("1", "2", "")), ("eq", ("z^2-3z+2", "0", "5i")), ("tri", ("1", "1", "i")), ("tri", ("1", "", "i")),
                                 ("bary", (("1", "i", "2", ""), ("1", "-1", "0"))), ("bary", (("1", "i", "2", "-3"), ("1", "1", "0"))), ("mod", ("abs(z)", "-2")), ("mod", ("abs(z)", "2i")), ("arg", ("3", "pi/2", "2")), ("ab", ("0", "1", "")), ("elem", ("h", ("0", "1", "", ""))),
                                 ("elem", ("r", ("0", "", "", ""))), ("elem", ("s", ("0", "-2", "pi/2", ""))), ("two", ("1", "2", "1", "3")), ("comp", ("1", "0", "2", "1")), ("root", ("0",)), ("form", ("2+*3", "", "")), ("par", ("1", "i", "ang"))])
def test_refused(s, a):
    with pytest.raises(Bad):
        P._plain(s, a)


def test_power_left_out():
    """the argument is not known: the number is studied, the power is not"""
    d = P._plain("form", ("3+4i", "50", "re"))
    assert d["note"] and d["full"] and "50" not in str(d["full"])


@pytest.mark.parametrize("s,j", ALL)
def test_pdf(s, j):
    try:
        import fpdf
    except ImportError:
        return
    import lessonpdf
    d = P._solve(s, args_of(s, P.EX[s][j][1]))
    n = len(lessonpdf.MISSED)
    b = lessonpdf.make("الأعداد المركبة", d["stmt"], P.drawn(s, d))
    assert fpdf and b[:4] == b"%PDF" and lessonpdf.MISSED[n:] == [], (s, j, lessonpdf.MISSED[n:])
