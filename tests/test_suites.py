"""Sequences: every statement of the solution against the terms computed one by one."""
import re
import os
import random
import sys

import pytest
import sympy as sp

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import suites_engine as S  # noqa: E402


def text(r):
    return "\n".join(c for _, it in r["free"] + r["full"] for _, c in it)


def floats(f, u0, N=3000, s=0):
    h = sp.lambdify((S.x, S.n), f, "math")
    u, out = float(u0), [float(u0)]
    for k in range(s, N + s):
        try:
            u = h(u, k)
        except (ValueError, ZeroDivisionError, OverflowError):
            break
        if isinstance(u, complex) or abs(u) > 1e30:
            break
        out.append(u)
    return out


def check_rec(f, u0, s=0):
    """us[0] is the first term u_s"""
    r = S.analyse_rec(f, u0, s)
    us = floats(f, u0, s=s)
    t = text(r)
    lim = r["limit"]
    if lim is not None and lim.is_finite:
        assert abs(us[-1] - float(lim)) < 0.02 * max(1, abs(float(lim))), (f, u0, lim, us[-1])
    elif lim is not None:
        assert (us[-1] > us[2]) == (lim == sp.oo) and abs(us[-1]) > abs(us[2]), (f, u0, lim)
    st = r.get("study") or {}
    if st.get("kind"):
        p = st["p"]
        assert all(st["lo"] - 1e-9 <= u <= st["hi"] + 1e-9 for u in us[p:]), (f, u0, st)
        d = [b - a for a, b in zip(us[p:p + 40], us[p + 1:p + 41])]
        if st["kind"] == "inc":
            assert all(v * st["s"] >= -1e-9 * max(1, abs(us[p])) * (1 if abs(v) < 1 else 0) for v in d if abs(v) < 1e15), (f, u0)
        else:
            assert d[0] * d[1] <= 0
    if r["expr"] is not None:
        for k in range(8):
            assert abs(float(r["expr"].subs(S.n, k + s)) - us[k]) < 1e-6 * max(1, abs(us[k]))
    if r["sum"] is not None:
        for k in range(8):
            assert abs(float(r["sum"].subs(S.n, k + s)) - sum(us[:k + 1])) < 1e-6 * max(1, abs(sum(us[:k + 1])))
    assert "nan" not in t and "zoo" not in t
    if s:
        assert not any(w in t for w in ("u_0", "v_0", "u_{0}", "v_{0}", "n+1$)", "P(0)")), (f, t)
    return r


BAC = [("(4-x)/(2+x)", "0", 1), ("4/5 x+1", "0", 5), ("3x-2n+3", "0", sp.oo), ("(2x+2)/(x+3)", "0", 1), ("2/3x-4/3", "1", -4),
       ("sqrt(2x+3)", "1", 3), ("2sqrt(x)", "e^2", 4), ("6-24/(5+x)", "0", 3), ("x-ln(x-1)", "e+1", 2), ("4x/(x+2)", "1", 2),
       ("(11x+4)/(-4x+1)", "-3/2", -2), ("1/2(x+5/x)", "5", sp.sqrt(5)), ("(3x-1)/(x+1)", "2", 1), ("3+sqrt(x-3)", "3+e^2", 4),
       ("-1/2x+3", "0", 2), ("2x+1", "1", sp.oo), ("x+3", "2", sp.oo), ("x-4", "2", -sp.oo), ("x^2", "1/2", 0), ("x^2+1", "0", sp.oo),
       ("x/(2x+1)", "1", 0), ("x e^(-x)", "1", 0), ("x-x^2", "1/2", 0), ("e^x-1", "1", sp.oo), ("ln(x)+1", "2", 1),
       ("3x/(1+2x)", "1/2", 1), ("u_n/2+1", "5", 2), ("1/3 u_n + n - 2", "1", sp.oo), ("x+2n+1", "0", sp.oo), ("3x", "-2", -sp.oo)]


@pytest.mark.parametrize("f,u0,lim", BAC)
def test_bac(f, u0, lim):
    r = S.analyse_rec(S.parse(f, ("x", "n")), S.parse(u0, ()))
    assert sp.simplify(r["limit"] - lim) == 0 if sp.sympify(lim).is_finite else r["limit"] == lim
    if (f, u0) not in (("(3x-1)/(x+1)", "2"), ("x e^(-x)", "1"), ("x-x^2", "1/2"), ("ln(x)+1", "2"), ("x^2+1", "0"), ("e^x-1", "1")):
        check_rec(S.parse(f, ("x", "n")), S.parse(u0, ()))


def test_random_affine():
    R = random.Random(1)
    for _ in range(60):
        a = sp.Rational(R.randint(-9, 9), R.randint(1, 6))
        if a == 0:
            continue
        check_rec(a * S.x + R.randint(-6, 6), sp.Integer(R.randint(-5, 5)))


def test_random_affine_n():
    R = random.Random(2)
    for _ in range(25):
        a = sp.Rational(R.choice([1, 1, 2, 3, 5]), R.choice([1, 2, 3, 4]))
        check_rec(a * S.x + R.choice([-3, -2, -1, 1, 2, 4]) * S.n + R.randint(-4, 4), sp.Integer(R.randint(-3, 5)))


def test_random_homographic():
    R, done = random.Random(3), 0
    while done < 60:
        a, b, c, d = (R.randint(-6, 6) for _ in range(4))
        if c == 0 or a * d - b * c == 0:
            continue
        u0 = sp.Integer(R.randint(-4, 5))
        try:
            check_rec((a * S.x + b) / (c * S.x + d), u0)
        except S.Bad:
            pass
        done += 1


FROM1 = ("(4-x)/(2+x)", "4/5 x+1", "3x-2n+3", "(2x+2)/(x+3)", "2sqrt(x)", "6-24/(5+x)", "4x/(x+2)", "(3x-1)/(x+1)", "-1/2x+3", "2x+1", "x+3", "3x", "x-4", "1/3 x + n - 2", "x+2n+1",
         "x+n", "x/(2x+1)", "x/e", "x/2", "-2x+1", "sqrt(2x+3)")


@pytest.mark.parametrize("f", FROM1)
def test_first_term_u1(f):
    for u1 in (1, 2, 3):
        r = check_rec(S.parse(f, ("x", "n")), sp.Integer(u1), 1)
        assert r["free"][0][1][0][1].startswith("u_{1}")


def test_first_term_u1_random():
    R = random.Random(4)
    for _ in range(40):
        a = sp.Rational(R.choice([-5, -2, -1, 1, 1, 2, 3, 5]), R.choice([1, 2, 3, 4]))
        check_rec(a * S.x + (R.choice([-3, -1, 2, 4]) * S.n if a > 0 and R.random() < .5 else 0) + R.randint(-4, 4), sp.Integer(R.randint(-3, 5)), 1)


EXP = [("n^2-4n", 1, 2, sp.oo), ("3*(1/2)^n+2", -1, 0, 2), ("(2n+1)/(n+1)", 1, 0, 2), ("3^n/(n+1)", 1, 0, sp.oo), ("n e^(-n)", -1, 1, 0),
       ("ln(n)/n", -1, 3, 0), ("5-2n", -1, 0, -sp.oo), ("2^n-3n", 1, 2, sp.oo), ("(-1)^n", 0, None, None), ("(-1/2)^n", 0, None, 0),
       ("e^(2-n)", -1, 0, 0), ("sqrt(n+1)-sqrt(n)", -1, 0, 0), ("n/(n^2+4)", -1, 2, 0), ("1/(n-2)", -1, 3, 0), ("n^2/2^n", -1, 3, 0),
       ("sqrt(n^2+n)-n", 1, 0, sp.Rational(1, 2)), ("ln(n+1)-ln(n)", -1, 1, 0), ("(1-n^2)/(2n^2+1)", -1, 0, sp.Rational(-1, 2))]


@pytest.mark.parametrize("g,mono,rank,lim", EXP)
def test_explicit(g, mono, rank, lim):
    r = S.analyse_exp(S.parse(g, ("n",)))
    assert r["mono"] == mono
    if mono:
        assert r["rank"] == rank
    assert r["limit"] == lim
    if r.get("sum") is not None:
        e = S.parse(g, ("n",))
        assert abs(float(r["sum"].subs(S.n, 6)) - sum(float(e.subs(S.n, k)) for k in range(7))) < 1e-9


def test_known():
    Q = sp.Integer
    r = S.analyse_known("a", 3, Q(7), 7, Q(19))
    assert r["cases"][0][0] == 3 and r["terms"][0] == -2
    r = S.analyse_known("g", 2, Q(12), 4, Q(48))
    assert sorted(c[0] for c in r["cases"]) == [-2, 2]
    r = S.analyse_known("g", 1, Q(6), 4, Q(-48))
    assert [c[0] for c in r["cases"]] == [-2]
    for k, e, s in r["cases"]:
        assert sum(e.subs(S.n, i) for i in range(6)) == sp.simplify(s.subs(S.n, 5))
    for kind, up, ra in (("a", 5, 3), ("a", 5, -2), ("g", 3, sp.Rational(1, 2)), ("g", -3, 2), ("g", 3, -2), ("g", 4, 1)):
        for p in (1, 3):
            r = S.analyse_known(kind, p, Q(up), ratio=sp.sympify(ra), s=1)
            _, e, s = r["cases"][0]
            assert e.subs(S.n, p) == up and r["terms"][0] == e.subs(S.n, 1) and "u_0" not in text(r) and "u_{0}" not in text(r)
            assert sum(e.subs(S.n, i) for i in range(1, 6)) == sp.simplify(s.subs(S.n, 5))
    with pytest.raises(S.Bad):
        S.analyse_known("a", 0, Q(6), ratio=Q(2), s=1)
    with pytest.raises(S.Bad):
        S.analyse_known("g", 1, Q(6), 3, Q(-6))


@pytest.mark.parametrize("bad", ["", "__import__('os')", "x.y", "9^9^9", "2^(9999999999)", "foo(x)", "x" * 300, "lambda x", "x^x", "1/0", "(x"])
def test_unsafe(bad):
    with pytest.raises(S.Bad):
        S.parse(bad, ("x", "n"))


def test_heredity_from_un():
    """induction «from u_n to u_{n+1}» (teacher 2026-12-21): every line of the chain is true for the computed terms"""
    import suites_chain as C
    seen = 0
    for f, u0, lim in BAC + [("sqrt(2x+3)", "0", 3), ("3-4/(x+2)", "0", 2), ("exp(x-1)", "0", 1), ("(4x-1)/(x+2)", "3", 1)]:
        g = S.parse(f, ("x", "n"))
        if g.has(S.n):
            continue
        r = S.analyse_rec(g, S.parse(u0, ()), how="u")
        st = r.get("study")
        if not st or C.ops(g) is None:
            continue
        ts = [float(t) for t in r["terms"][:12]]
        lo, hi = st["lo"], st["hi"]
        mono = [] if st["kind"] != "inc" else [[S.U, S.W] if st["s"] > 0 else [S.W, S.U]]
        for sides in [[lo, S.U, hi]] + mono:
            if any(v in (float("inf"), -float("inf")) for v in sides if not isinstance(v, sp.Symbol)):
                sides = [v for v in sides if isinstance(v, sp.Symbol) or abs(v) != float("inf")]
            tr = []
            if C.heredity(g, [sp.nsimplify(v) if not isinstance(v, sp.Symbol) else v for v in sides], (lo, hi), {}, trace=tr) is None and not tr:
                continue
            seen += 1
            for k in range(st["p"], len(ts) - 2):
                for line in tr:
                    vals = [float(sp.N(e.subs({S.U: ts[k], S.W: ts[k + 1]}))) for e in line]
                    assert all(a <= b + 1e-9 for a, b in zip(vals, vals[1:])), (f, line, vals)
        assert "حل المعادلة $f(x)=x$" in text(r) or not r["fixes"]
    assert seen >= 6


@pytest.mark.parametrize("f, u0", [("4x/(x+2)", "1"), ("4x/(x+2)", "4"), ("1/(x+1)", "1"), ("sqrt(2x+3)", "1"), ("3/4x+1", "1"), ("6/(x+1)", "1")])
def test_the_two_ways_of_the_induction(f, u0):
    """teacher 2026-12-26: the pupil builds u_{n+1} from u_n, or uses the variations of f; the same property is proved, each line is true"""
    g = S.parse(f, ("x", "n"))
    proofs = {}
    for how in "uf":
        r = S.analyse_rec(g, S.parse(u0, ()), how=how)
        assert r["study"]["build"] and r["study"]["way"] == how
        proofs[how] = next(its for t, its in r["full"] if t.startswith("البرهان بالتراجع"))
    ts = [float(t) for t in r["terms"][:12]]
    p, up = r["study"]["p"], r["study"]["kind"] == "inc"
    assert proofs["u"][1] == proofs["f"][1] and proofs["u"][-1][1] == proofs["f"][-1][1]
    w = "\n".join(c for _, c in proofs["f"])
    assert ("متزايدة تمامًا على $I$" if up else "متناقصة تمامًا على $I$") in w and "ننطلق من" not in w and "f(u_{n})" in w
    assert "ننطلق من" in "\n".join(c for _, c in proofs["u"])

    def val(t):
        return S.parse(re.sub(r"\\sqrt\{(\w+)\}", r"sqrt(\1)", re.sub(r"\\frac\{(\d+)\}\{(\d+)\}", r"(\1/\2)", t)), ())

    def num(t, k):
        """one side of a displayed line, for the rank k"""
        if "u_{n}" in t and "f" not in t:
            return ts[k]
        if "u_{" in t:
            return ts[k + 1]
        im = re.fullmatch(r"f\\left\((.*)\\right\)", t)
        return float(sp.N(g.subs(S.x, val(im[1])) if im else val(t)))
    lines = [c for k, c in proofs["f"] if k == "math"]
    assert len(lines) == 5
    for c in lines:
        for k in range(p, len(ts) - 1):
            v = [num(t.strip(), k) for t in c.split(r"\leqslant")]
            assert all(a <= b + 1e-9 for a, b in zip(v, v[1:])), (f, c, v)
