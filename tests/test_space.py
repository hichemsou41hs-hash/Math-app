# -*- coding: utf-8 -*-
"""Space geometry: every equality READ on the screen is evaluated again (mpmath, 30 digits), and every conclusion (plane through the points, projection,
distance, volume, meeting point, set of points, sphere) is compared with a direct numerical test (floats, cross products, random points) that does not use
the formulas of the engine. Then the writing, as in test_arith."""
import math
import os
import random
import re
import sys

import mpmath as mp
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))
import space as P  # noqa: E402
import space_engine as E  # noqa: E402
import space_pos as Q  # noqa: E402
import space_set as S  # noqa: E402
from arith_num import Bad  # noqa: E402
from cplx_num import R  # noqa: E402
from space_num import flt  # noqa: E402
import test_arith as TA  # noqa: E402
import test_cplx as TC  # noqa: E402

mp.mp.dps = 30
TOL = 1e-9
# the reader of test_cplx with «;» between coordinates; set only while a space solution is read
# (a module-level change would also change test_cplx in the same pytest run)
TK = re.compile(r"\\[a-zA-Z]+|\\[{}|;,]|\d+(?:\{,\}\d+)?|[A-Za-z]'?|[-+*/^(){}|\[\]=_';]")
SKIP = re.compile(r"\\(neq|approx|in\b|mathbb|begin|bigg|Big|perp|parallel)|[<>]")


def _equalities(d, env):
    old = TC.TK, TC.SKIP
    TC.TK, TC.SKIP = TK, SKIP
    try:
        return TC.equalities(d, env)
    finally:
        TC.TK, TC.SKIP = old


SUBST = re.compile(r"^[-+\d(){}^ ]*$")
CUT = re.compile(r"(\\\\(?:\[\d+pt\])?|&|=|\$|\\(?:begin|end)\{\w+\})")


def _subst(c):
    """a point put in an equation (2-1+0+d=0, |2(1)+0-3|) may show +0: the other writings may not"""
    if not isinstance(c, str):
        return c
    c = re.sub(r"\\left\|.*?\\right\|", lambda m: m[0].replace("+0", "+(0)"), c)
    f = lambda q: re.sub(r"\+0(?=[+=-]|$)", "+(0)", q) if SUBST.match(re.sub(r"\\(frac|times)|\+d\b", "", q)) else q
    return "".join(q if CUT.fullmatch(q) else f(q) for q in CUT.split(c))


def style(d, name=""):
    e = dict(d, free=[(t, [(k, _subst(c)) for k, c in its]) for t, its in d["free"]], full=[(t, [(k, _subst(c)) for k, c in its]) for t, its in d["full"]])
    TA.style(e, name, 12)


def equalities(d):
    """a false equality is allowed only where the section says it is impossible"""
    for t, its in d["full"]:
        ok = any(k in ("ok", "text") and re.search("مستحيل|تناقض|غير محققة", c) for k, c in its)
        its = [(k, re.sub(r"\\quad\((\d|i|j)\)", "", c) if isinstance(c, str) else c) for k, c in its]
        try:
            _equalities({"full": [(t, its)], "free": []}, {})
        except AssertionError:
            if not ok:
                raise
    _equalities({"full": [], "free": d["free"]}, {})


# ------------------------------------------------------------------ floats
def f3(v):
    return tuple(float(c) for c in v)


def dotf(a, b):
    return sum(x * y for x, y in zip(a, b))


def subf(a, b):
    return tuple(x - y for x, y in zip(a, b))


def crossf(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def nrm(a):
    return math.sqrt(dotf(a, a))


def onp(Pl, M):
    """M on the plane a x + b y + c z + d = 0"""
    a = f3(Pl)
    return abs(dotf(a[:3], M) + a[3]) <= TOL * max(1, nrm(a))


def dpl(Pl, M):
    a = f3(Pl)
    return abs(dotf(a[:3], M) + a[3]) / nrm(a[:3])


def dline(A, u, M):
    return nrm(crossf(subf(M, A), u)) / nrm(u)


def close(a, b):
    return abs(float(a) - float(b)) <= 1e-7 * max(1, abs(float(b)))


def same_pt(a, b):
    return all(close(x, y) for x, y in zip(a, b))


def rp(r, m=4):
    return tuple(r.randint(-m, m) for _ in range(3))


def txt(p):
    return ";".join(map(str, p))


def ptxt(Pl):
    a, b, c, d = Pl
    s = "".join(f"{'+' if k >= 0 else '-'}{abs(k)}{q}" for k, q in zip((a, b, c), "xyz") if k)
    return (s.lstrip("+") or "0") + (f"{'+' if d >= 0 else '-'}{abs(d)}" if d else "") + "=0"


def ltxt(A, u):
    return ";".join(f"{a}{'+' if k >= 0 else '-'}{abs(k)}t" if k else str(a) for a, k in zip(A, u))


def rplane(r):
    n = (0, 0, 0)
    while n == (0, 0, 0):
        n = rp(r, 3)
    return n + (r.randint(-6, 6),)


def full(d):
    style(d)
    equalities(d)
    return d


# ================================================================== points and planes
@pytest.mark.parametrize("i", range(60))
def test_triangle(i):
    r = random.Random(i)
    A, B, C = rp(r), rp(r), rp(r)
    try:
        d = full(P._solve("tri", (txt(A), txt(B), txt(C))))
    except Bad:
        assert len({A, B, C}) < 3 or nrm(crossf(subf(B, A), subf(C, A))) == 0 or max(map(abs, A + B + C)) > 50
        return
    n = crossf(subf(B, A), subf(C, A))
    if not nrm(n):
        assert d["kind"] == "line"
        return
    assert all(onp(d["P"], X) for X in (A, B, C))
    assert close(d["S"], nrm(n) / 2), (d["S"], nrm(n) / 2)
    assert same_pt(d["G"], [(a + b + c) / 3 for a, b, c in zip(A, B, C)])
    assert onp(d["Q"], A) and abs(abs(dotf(f3(d["Q"][:3]), subf(C, B))) - nrm(f3(d["Q"][:3])) * nrm(subf(C, B))) < 1e-7


@pytest.mark.parametrize("i", range(60))
def test_tetrahedron(i):
    r = random.Random(100 + i)
    A, B, C, D = rp(r), rp(r), rp(r), rp(r)
    try:
        d = full(P._solve("tetra", (txt(A), txt(B), txt(C), txt(D))))
    except Bad:
        return
    if d.get("flat"):
        AB, AC = subf(B, A), subf(C, A)
        assert same_pt(subf(D, A), [float(d["x"]) * p + float(d["y"]) * q for p, q in zip(AB, AC)])
        return
    vol = abs(dotf(crossf(subf(B, A), subf(C, A)), subf(D, A))) / 6
    assert close(d["vol"], vol)
    assert onp(d["P"], f3(d["H"])) and close(d["h"], dpl(d["P"], D))
    assert nrm(crossf(subf(D, f3(d["H"])), f3(d["P"][:3]))) < 1e-7


@pytest.mark.parametrize("i", range(40))
def test_two_points(i):
    r = random.Random(200 + i)
    A, B, C = rp(r), rp(r), rp(r)
    if A == B or C in (A, B):
        return
    d = full(P._solve("two", (txt(A), txt(B), txt(C))))
    assert nrm(crossf(f3(d["u"]), subf(B, A))) < 1e-9
    assert close(d["dist"], dline(A, subf(B, A), C))
    H = f3(d["H"])
    assert dline(A, subf(B, A), H) < 1e-7 and abs(dotf(subf(C, H), subf(B, A))) < 1e-7
    if "P" in d:
        assert all(onp(d["P"], X) for X in (A, B, C))


@pytest.mark.parametrize("i", range(40))
def test_plane_param_to_cartesian(i):
    r = random.Random(300 + i)
    A, u, v = rp(r), rp(r, 3), rp(r, 3)
    if not nrm(crossf(u, v)):
        return
    t = ";".join(f"{a}{'+' if p >= 0 else '-'}{abs(p)}t{'+' if q >= 0 else '-'}{abs(q)}s" for a, p, q in zip(A, u, v)).replace("+0t", "").replace("-0t", "").replace("+0s", "").replace("-0s", "")
    d = full(P._solve("pcart", (t,)))
    assert all(onp(d["P"], X) for X in (A, tuple(a + b for a, b in zip(A, u)), tuple(a + b for a, b in zip(A, v))))


@pytest.mark.parametrize("i", range(40))
def test_cartesian_to_param(i):
    Pl = rplane(random.Random(400 + i))
    d = full(P._solve("pparam", (ptxt(Pl),)))
    A, u, v = f3(d["A"]), f3(d["u"]), f3(d["v"])
    assert onp(Pl, A) and abs(dotf(Pl[:3], u)) < 1e-9 and abs(dotf(Pl[:3], v)) < 1e-9 and nrm(crossf(u, v)) > 0
    assert close(d["d"], dpl(Pl, (0, 0, 0)))


@pytest.mark.parametrize("i", range(40))
def test_line_as_two_planes(i):
    r = random.Random(500 + i)
    A, u = rp(r), rp(r, 3)
    if u == (0, 0, 0):
        return
    d = full(P._solve("lsys", (ltxt(A, u),)))
    for Pl in d["Q"]:
        assert onp(Pl, A) and onp(Pl, tuple(a + b for a, b in zip(A, u)))
    assert nrm(crossf(f3(d["Q"][0][:3]), f3(d["Q"][1][:3]))) > 0


# ================================================================== relative positions
@pytest.mark.parametrize("i", range(60))
def test_line_and_plane(i):
    r = random.Random(600 + i)
    A, u, Pl = rp(r), rp(r, 3), rplane(r)
    if u == (0, 0, 0):
        return
    if i % 3 == 0:                      # parallel on purpose
        u = crossf(Pl[:3], rp(r, 2)) or u
        if u == (0, 0, 0):
            return
    d = full(P._solve("lp", (ltxt(A, u), ptxt(Pl))))
    k = dotf(Pl[:3], u)
    if k:
        assert d["kind"] == "cut" and onp(Pl, f3(d["I"])) and dline(A, u, f3(d["I"])) < 1e-7
    else:
        assert d["kind"] == ("in" if onp(Pl, A) else "par")
        if d["kind"] == "par":
            assert close(d["d"], dpl(Pl, A))


@pytest.mark.parametrize("i", range(60))
def test_two_lines(i):
    r = random.Random(700 + i)
    A, u, B, v = rp(r), rp(r, 3), rp(r), rp(r, 3)
    if i % 4 == 1:
        v = tuple(-2 * c for c in u)
    if i % 4 == 2:                      # secant on purpose
        B = tuple(a + 2 * c - w for a, c, w in zip(A, u, v))
    if u == (0, 0, 0) or v == (0, 0, 0):
        return
    lt = lambda X, w: ltxt(X, w)
    d = full(P._solve("ll", (lt(A, u), lt(B, v))))
    n = crossf(u, v)
    if not nrm(n):
        assert d["kind"] == ("same" if dline(A, u, B) < 1e-9 else "par")
        if d["kind"] == "par":
            assert close(d["d"], dline(A, u, B))
    elif abs(dotf(n, subf(B, A))) > 1e-9:
        assert d["kind"] == "skew" and close(d["d"], abs(dotf(n, subf(B, A))) / nrm(n))
    else:
        I = f3(d["I"])
        assert d["kind"] == "cut" and dline(A, u, I) < 1e-7 and dline(B, v, I) < 1e-7 and d["perp"] == (dotf(u, v) == 0)
        assert onp(d["P"], A) and onp(d["P"], B) and onp(d["P"], I)


@pytest.mark.parametrize("i", range(60))
def test_two_planes(i):
    r = random.Random(800 + i)
    P1, P2, A = rplane(r), rplane(r), rp(r)
    if i % 5 == 0:
        P2 = tuple(2 * c for c in P1[:3]) + (r.randint(-5, 5),)
    d = full(P._solve("pp", (ptxt(P1), ptxt(P2), txt(A))))
    n = crossf(P1[:3], P2[:3])
    if not nrm(n):
        assert d["kind"] in ("same", "par")
        return
    B, u = f3(d["A"]), f3(d["u"])
    assert d["kind"] == "cut" and nrm(crossf(u, n)) < 1e-9
    for t in (0, 1, -2):
        M = tuple(b + t * c for b, c in zip(B, u))
        assert onp(P1, M) and onp(P2, M)
    assert d["perp"] == (dotf(P1[:3], P2[:3]) == 0)
    assert close(d["dA"], dline(B, u, A))


@pytest.mark.parametrize("i", range(60))
def test_three_planes(i):
    r = random.Random(900 + i)
    L = [rplane(r) for _ in range(3)]
    d = full(P._solve("ppp", tuple(ptxt(p) for p in L)))
    det = dotf(L[0][:3], crossf(L[1][:3], L[2][:3]))
    if abs(det) > 1e-9:
        assert d["kind"] == "point" and all(onp(p, f3(d["I"])) for p in L)
    else:
        assert d["kind"] in ("line", "none", "plane")


# ================================================================== distances
@pytest.mark.parametrize("i", range(50))
def test_point_and_plane(i):
    r = random.Random(1000 + i)
    A, Pl = rp(r), rplane(r)
    d = full(P._solve("ptp", (txt(A), ptxt(Pl))))
    assert close(d["d"], dpl(Pl, A))
    H = f3(d["H"])
    assert onp(Pl, H) and nrm(crossf(subf(A, H), Pl[:3])) < 1e-7
    if d["d"]:
        assert same_pt(d["A2"], [2 * h - a for h, a in zip(H, A)])


@pytest.mark.parametrize("i", range(50))
def test_point_and_line(i):
    r = random.Random(1100 + i)
    A, B, u = rp(r), rp(r), rp(r, 3)
    if u == (0, 0, 0):
        return
    d = full(P._solve("ptl", (txt(A), ltxt(B, u))))
    assert close(d["dist"], dline(B, u, A))
    H = f3(d["H"])
    assert dline(B, u, H) < 1e-7 and abs(dotf(subf(A, H), u)) < 1e-7


# ================================================================== sets of points
def sample(r, kind, d, n=6):
    """random points of the set found by the engine"""
    out = []
    for _ in range(n):
        if kind == "plane":
            Pl = f3(d["P"])
            M = tuple(r.uniform(-5, 5) for _ in range(3))
            k = (dotf(Pl[:3], M) + Pl[3]) / dotf(Pl[:3], Pl[:3])
            out.append(tuple(m - k * c for m, c in zip(M, Pl[:3])))
        elif kind == "sphere":
            v = tuple(r.gauss(0, 1) for _ in range(3))
            k = float(d["r"] if "r" in d and d["r"] is not None else mp.sqrt(float(d["r2"]))) / nrm(v)
            out.append(tuple(c + k * w for c, w in zip(f3(d["C"]), v)))
        elif kind == "point":
            out.append(f3(d["C"]))
    return out


@pytest.mark.parametrize("i", range(40))
def test_mediator(i):
    r = random.Random(1200 + i)
    A, B = rp(r), rp(r)
    if A == B:
        return
    d = full(P._solve("med", (txt(A), txt(B))))
    for M in sample(r, "plane", d):
        assert close(nrm(subf(A, M)), nrm(subf(B, M)))
    assert onp(d["P"], tuple((a + b) / 2 for a, b in zip(A, B)))


@pytest.mark.parametrize("i", range(40))
def test_dot_k(i):
    r = random.Random(1300 + i)
    A, B, k = rp(r), rp(r), r.randint(-8, 8)
    if A == B:
        return
    d = full(P._solve("dia", (txt(A), txt(B), str(k))))
    m = nrm(subf(A, B)) ** 2 / 4 + k
    assert d["kind"] == ("sphere" if m > 1e-9 else "point" if abs(m) < 1e-9 else "empty")
    for M in sample(r, d["kind"], d):
        assert close(dotf(subf(A, M), subf(B, M)), k)


def rel(kind, P_, w, w2, k, M):
    a = [sum(c * (p[j] - M[j]) for c, p in zip(w, P_)) for j in range(3)]
    if kind == "k":
        return nrm(a) - k
    b = [sum(c * (p[j] - M[j]) for c, p in zip(w2, P_)) for j in range(3)]
    return nrm(a) - nrm(b) if kind == "eq" else dotf(a, b)


@pytest.mark.parametrize("i", range(90))
def test_barycentre(i):
    r = random.Random(1400 + i)
    n = 2 + i % 2
    P_ = [rp(r) for _ in range(n)]
    if len(set(P_)) < n:
        return
    kind = "k eq dot".split()[i % 3]
    w, w2 = [r.randint(-3, 3) for _ in range(n)], [r.randint(-3, 3) for _ in range(n)]
    if not any(w) or not any(w2):
        return
    k = r.randint(0, 9)
    z = tuple(txt(p) for p in P_) + ("",) * (3 - n) + (str(k) if kind == "k" else "",)
    d = full(P._solve("bary", (z, kind, tuple(map(str, w)) + ("",) * (3 - n), tuple(map(str, w2)) + ("",) * (3 - n))))
    K = d.get("kind")
    for M in sample(r, K, d):
        assert abs(rel(kind, P_, w, w2, k, M)) < 1e-6, (K, M)
    probe = [tuple(r.uniform(-6, 6) for _ in range(3)) for _ in range(5)]
    if K == "all":
        assert all(abs(rel(kind, P_, w, w2, k, M)) < 1e-6 for M in probe)
    if K == "empty":
        assert all(abs(rel(kind, P_, w, w2, k, M)) > 1e-9 for M in probe)


@pytest.mark.parametrize("i", range(40))
def test_equal_distances(i):
    r = random.Random(1500 + i)
    P1 = rplane(r)
    P2 = (P1[1], -P1[0], P1[2], r.randint(-5, 5)) if i % 2 else rplane(r)
    if not nrm(P2[:3]):
        return
    if not math.isqrt(int(dotf(P1[:3], P1[:3]) * dotf(P2[:3], P2[:3]))) ** 2 == int(dotf(P1[:3], P1[:3]) * dotf(P2[:3], P2[:3])):
        with pytest.raises(Bad):
            P._solve("eqd", (ptxt(P1), ptxt(P2), ""))
        return
    d = full(P._solve("eqd", (ptxt(P1), ptxt(P2), "")))
    for Pl in d["planes"]:
        dd = {"P": Pl}
        for M in sample(r, "plane", dd):
            assert close(dpl(P1, M), dpl(P2, M))


@pytest.mark.parametrize("i", range(40))
def test_sphere(i):
    r = random.Random(1600 + i)
    C, rr, Pl = rp(r), r.randint(1, 5), rplane(r)
    e = [-2 * c for c in C] + [dotf(C, C) - rr * rr]
    t = "x^2+y^2+z^2" + "".join(f"{'+' if c >= 0 else '-'}{abs(c)}{q}" for c, q in zip(e[:3], "xyz") if c) + (f"{'+' if e[3] >= 0 else '-'}{abs(e[3])}" if e[3] else "") + "=0"
    d = full(P._solve("sph", (t, ptxt(Pl))))
    assert same_pt(d["C"], C) and close(d["r"], rr)
    dist = dpl(Pl, C)
    if dist > rr + 1e-9:
        assert "H" not in d
    else:
        H = f3(d["H"])
        assert onp(Pl, H) and close(dist, d["d"])
        if d.get("rr"):
            assert close(d["rr"], math.sqrt(rr * rr - dist * dist))


# ================================================================== the Bac data
def test_bac_values():
    pt = lambda s: tuple(R(int(c)) for c in s.split(";"))
    d = E.analyse_tetra(pt("1;0;2"), pt("0;2;1"), pt("2;1;3"), pt("2;3;4"))
    assert d["vol"] == R(1) / R(2)
    d = Q.analyse_ppp(*[tuple(map(R, p)) for p in ((1, 1, -1, -2), (1, 2, -3, 1), (2, 1, -1, -1))])
    assert tuple(d["I"]) == tuple(map(R, (-1, 9, 6)))
    d = S.analyse_med(pt("2;1;-1"), pt("1;-1;3"))
    assert [float(c) / float(d["P"][0]) for c in d["P"]] == [1, 2, -4, 2.5]


# ================================================================== the page: examples, wrong entries, PDF
ALL = [(s, j) for s in P.EX for j in range(len(P.EX[s]))]


def args_of(sub, e):
    """arguments of solve() for an example, as the page builds them"""
    z = tuple(e["z"]) + ("",) * (4 - len(e["z"]))
    if sub == "bary":
        return (z, e["kind"], (e["w0"], e["w1"], e["w2"]), (e["v0"], e["v1"], e["v2"]))
    return z[:len(P.LBL[sub])]


@pytest.mark.parametrize("s,j", ALL)
def test_examples(s, j):
    e = P.EX[s][j][1]
    d = P._solve(s, args_of(s, e))
    style(d, (s, j))
    equalities(d)
    assert any(k == "svg" for _, its in d["free"] for k, _ in its)
    for t in e["z"]:
        assert P.shown(t) is not None


@pytest.mark.parametrize("s,a", [("tri", ("1;2;3", "1;2;3", "0;0;1")), ("tri", ("1;2", "0;1;1", "2;0;1")), ("tri", ("", "1;1;1", "2;2;2")), ("tetra", ("a;1;2", "0;1;1", "1;1;1", "2;1;0")),
                                 ("pparam", ("0x+0y+0z+1=0",)), ("pparam", ("x^2+y=0",)), ("lsys", ("1;2;3",)), ("lp", ("1+t;2;3", "")), ("med", ("1;1;1", "1;1;1")),
                                 ("sph", ("x^2+2y^2+z^2-1=0", "")), ("sph", ("x^2+y^2+z^2+xy=0", "")), ("eqd", ("x+y+z=0", "x+y=1", "2")), ("eqd", ("x=0", "y=0", "-1")),
                                 ("bary", (("1;0;0", "0;1;0", "", "-2"), "k", ("1", "1", ""), ("", "", ""))), ("bary", (("1;0;0", "1;0;0", "", "2"), "k", ("1", "1", ""), ("", "", "")))])
def test_refused(s, a):
    with pytest.raises(Bad):
        P._plain(s, a)


@pytest.mark.parametrize("s,j", ALL)
def test_pdf(s, j):
    try:
        import fpdf
    except ImportError:
        return
    import lessonpdf
    d = P._solve(s, args_of(s, P.EX[s][j][1]))
    n = len(lessonpdf.MISSED)
    b = lessonpdf.make("الهندسة في الفضاء", d["stmt"], P.drawn(s, d))
    assert fpdf and b[:4] == b"%PDF" and lessonpdf.MISSED[n:] == [], (s, j, lessonpdf.MISSED[n:])
