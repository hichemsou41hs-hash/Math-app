"""Two sequences (u_n by recurrence, v_n given) and systems of two equations: the formulas SHOWN to the pupil are read back
from their LaTeX and compared with the terms computed one by one. Data: the official Bac exercises 2008-2026."""
import math
import os
import re
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import suites_engine as S  # noqa: E402
import suites_pair as P  # noqa: E402

# u_{n+1} = f(u_n), u_0, v_n, nature and ratio
BAC0 = [('4x/(x+2)', '4', '(u_n-2)/u_n', 'g 1/2'),
         ('(-6x+2)/(2x-3)', '0', '(4+2u_n)/(1-2u_n)', 'g 2/7'),
         ('3/(x+2)', '-1', '(1-u_n)/(3+u_n)', 'g -1/3'),
         ('5x/(2x+1)', '3', '3^n(1-2/u_n)', 'g 3/5'),
         ('(4-x)/(2+x)', '0', '(u_n-1)/(u_n+4)', 'g -2/3'),
         ('-1+2/(2-x)', '1/2', '1/u_n-1', 'g 2'),
         ('4/5x+1', '0', 'u_n-5', 'g 4/5'),
         ('-1/2x+1', '-4', '(u_n-2/3)^2', 'g 1/4'),
         ('3/8(x+5)', '0', '3(3-u_n)', 'g 3/8'),
         ('3/4x-1', '1', 'u_n+4', 'g 3/4'),
         ('3x-2n+3', '0', 'u_n-n+1', 'g 3'),
         ('1/5x+4/5', '13', 'ln(u_n-1)', 'a -ln5'),
         ('1-9/(x+5)', '1', '1/(u_n+2)', 'a 1/3'),
         ('3-10/(x+4)', '1/4', '(u_n+2)/(1-u_n)', 'g 5/2'),
         ('(3x-16)/(x+11)', '0', '1/(u_n+4)', 'a 1/7'),
         ('(3x+1)/(x+3)', '5', '(u_n-1)/(u_n+1)', 'g 1/2'),
         ('5x/(x+2)', '1', '1-3/u_n', 'g 2/5'),
         ('13x/(9x+13)', '4', '2+13/u_n', 'a 9'),
         ('(2x+2)/(x+3)', '0', '(u_n-1)/(u_n+2)', 'g 1/4'),
         ('(1+x)e^(-2)-1', 'e^2-1', '3(1+u_n)', 'g e^-2'),
         ('2/3x-4/3', '1', 'u_n+4', 'g 2/3'),
         ('2x/(x+1)', '1/2', '(u_n-1)/u_n', 'g 1/2'),
         ('3+sqrt(x-3)', '13/4', 'ln(u_n-3)', 'g 1/2'),
         ('3x+1', '-1', 'u_n+1/2', 'g 3'),
         ('1/2x+1/3', '6', 'u_n-2/3', 'g 1/2'),
         ('2/3x+2', '5/2', 'u_n-6', 'g 2/3'),
         ('2x+3n+4', '1', 'ln(u_n+3n+7)', 'a ln2'),
         ('x-3*2^n', '1', 'u_n/2^n+3', 'g 1/2'),
         ('2sqrt(x)', 'e^2', 'ln(u_n)-2ln(2)', 'g 1/2'),
         ('(3+5x)/(3+x)', '0', '(-3+u_n)/(1+u_n)', 'g 1/3'),
         ('(6+6x)/(5+x)', '0', '(u_n+2)/(u_n-3)', 'g 8/3'),
         ('1-1/(3x+1)', '1', '3-2/u_n', 'g 1/3'),
         ('1/2(x-2)', '0', '1/(u_(n+1)-u_n)', 'g 2'),
         ('7/9x+1', '3', '1/3u_n-3/2', 'g 7/9'),
         ('x^2-6x+12', '3+e^(-2)', 'ln(u_n-3)', 'g 2'),
         ('3x/sqrt(4x^2+5)', '1/2', 'u_n^2/(1-u_n^2)', 'g 9/5'),
         ('3-4/(x+2)', '1/2', '(u_n-2)/(u_n+1)', 'g 1/4'),
         ('7x-18n+9', '0', 'u_n-3n+1', 'g 7'),
         ('2x/(e x+1)', '5/(4e)', '(e u_n)/(e u_n-1)', 'g 2'),
         ('1/(2-x)', '-1', '2/(1-u_n)', 'a 2'),
         ('x^2/(2x-1)', '6', 'ln((u_n-1)/u_n)', 'g 2'),
         ('((2n+1)x+2)/(2n+3)', '0', '(2n+1)u_n', 'a 2'),
         ('1/((1/x-1)^2+1)', '2/3', 'ln(1/u_n-1)', 'g 2'),
         ('3x/(x+1)', '1', '1-2/u_n', 'g 1/3'),
         ('(3x-1)/(2x)', '2', '(u_n-1)/(2u_n-1)', 'g 1/2'),
         ('(x+4)/(x+1)', '0', '(u_n-2)/(u_n+2)', 'g -1/3'),
         ('(11x+4)/(-4x+1)', '-3/2', '(2u_n+1)/(u_n+2)', 'g 3'),
         ('sqrt(2+1/2x^2)', '1', 'u_n^2-4', 'g 1/2'),
         ('(4x+4)/(9-x)', '2', '(u_n-1)/(u_n-4)', 'g 5/8'),
         ('4x+1', '0', 'u_n+1/3', 'g 4'),
         ('2/3x+1', '2', 'u_n+(2/3)^n', 'c 3'),
         ('-1/3x^2+2/3x+2/3', '0', 'ln(-3/(u_n-1))', 'g 2'),
         ('4x/(x+2)', '1', 'u_n-2', 'none'),
         ('0.7x+6', '50', 'u_n-20', 'g .7'),
         ('4x-3', '2', 'u_(n+1)-u_n', 'g 4')]
BAC1 = [('e^(-1/2)sqrt(x)', 'e^2', '1/2+1/2 ln(u_n)', 'g 1/2'),
         ('n/(2n+2)x-1/(n+1)', '2', 'n u_n+2', 'g 1/2'),
         ('(n+1)/(2n)x', '1/2', 'u_n/(2n)', 'g 1/2'),
         ('3/4x+1', '1', 'u_n-4', 'g 3/4'),
         ('4x/(x+2)', '1', '1-2/u_n', 'g 1/2'),
         ('1/(2-x)', '-1', '2/(1-u_n)', 'a 2')]


def value(tex, n):
    """number behind the LaTeX of a result"""
    t = tex.replace(r"\left", "").replace(r"\right", "").replace(r"\,", " ").replace(r"\times", "*").replace(r"\dfrac", r"\frac")
    t = re.sub(r"\\ln (\d+)", r"\\ln(\1)", t)
    while True:
        u = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", r"((\1)/(\2))", t)
        u = re.sub(r"\\sqrt\{([^{}]*)\}", r"sqrt(\1)", u)
        u = re.sub(r"\^\{([^{}]*)\}", r"**(\1)", u)
        if u == t:
            break
        t = u
    t = t.replace(r"\ln", "log").replace("{", "(").replace("}", ")")
    t = re.sub(r"(?<![a-z])e(?![a-z])", "E", t)
    t = re.sub(r"(?<=[\dn)E])\s*(?=[nE(]|log|sqrt)", "*", t)
    t = re.sub(r"(?<=[nE)])\s+(?=\d)", "*", t)
    return eval(t, {"log": math.log, "sqrt": math.sqrt, "E": math.e, "n": n})   # text made by our own engine


def shown(r, name):
    """the green results 'name=...' of the solution"""
    return [c.split("=", 1)[1] for _, it in r["full"] for k, c in it if k == "result" and c.startswith(name + "=") and not c.startswith("v_{n+1}")]


def close(a, b):
    return abs(a - b) < 1e-7 * max(1, abs(b))


def check(f, u0, h, want, s):
    F, H = S.parse(f, ("x", "n")), S.parse(h, ("x", "n", "w"))
    r = P.analyse_pair(F, S.parse(u0, ()), H, s)
    nat = r["v_nature"]
    if want == "none":
        assert nat is None
        return
    q = eval(want[2:].replace("ln5", "math.log(5)").replace("ln2", "math.log(2)").replace("e^-2", "math.exp(-2)"))
    assert nat[0] == want[0] and close(S.num(nat[1]), q), nat
    # independent terms
    fn, hn = S.sp.lambdify((S.x, S.n), F, "math"), S.sp.lambdify((S.x, S.W, S.n), H, "math")
    u = [float(S.parse(u0, ()))]
    for k in range(s, s + 6):
        u.append(fn(u[-1], k))
    v = [hn(u[i], u[i + 1], s + i) for i in range(5)]
    done = 0
    for name, vals in (("v_{n}", v), ("u_{n}", u), ("S_{n}", [sum(v[:i + 1]) for i in range(5)]), ("P_{n}", [math.prod(v[:i + 1]) for i in range(5)])):
        for t in shown(r, name)[:1]:
            done += 1
            for i in (0, 1, 3):
                assert close(value(t, s + i), vals[i]), (name, t, i, value(t, s + i), vals[i])
    for t in shown(r, "T_{n}"):
        txt = next(c for _, it in r["full"] for k, c in it if k == "text" and c.startswith("نضع $T_n"))
        m = re.search(r"\+\\frac\{1\}\{u_\{n\}(.*?)\}\$", txt)
        c = value("0" + m[1], 0) if m else 0
        w = [1 / (x + c) for x in u] if m else u
        done += 1
        for i in (0, 1, 3):
            assert close(value(t, s + i), sum(w[:i + 1])), (txt, t, i)
    assert done >= (1 if nat[0] == "c" else 2)


@pytest.mark.parametrize("f,u0,h,want", BAC0)
def test_bac_first_rank_0(f, u0, h, want):
    check(f, u0, h, want, 0)


@pytest.mark.parametrize("f,u0,h,want", BAC1)
def test_bac_first_rank_1(f, u0, h, want):
    check(f, u0, h, want, 1)


SYSTEMS = [("g", "u_0*u_2=e^2", "ln(u_1)+ln(u_7)=-4", 0, "pos", [(math.e ** 2, math.exp(-1))]),
           ("g", "u_1+2u_2+u_3=32", "u_1*u_2*u_3=216", 1, "inc", [(2, 3)]),
           ("g", "ln u_1+ln u_2=11", "u_1+u_2=e^4(1+e^3)", 0, "inc", [(math.e, math.e ** 3)]),
           ("a", "u_3=7", "u_8=22", 0, "", [(-2, 3)]), ("g", "u_1=6", "u_4=162", 0, "pos", [(2, 3)]),
           ("g", "u_0=18", "u_0+u_1+u_2=38", 0, "pos", [(18, 2 / 3)]), ("a", "u_1+u_2+u_3=15", "u_1*u_2*u_3=80", 1, "inc", [(2, 3)]),
           ("a", "u_0+u_1+u_2=9", "u_0^2+u_1^2+u_2^2=35", 0, "", [(5, -2), (1, 2)]), ("g", "u_1+u_3=20", "u_2+u_4=40", 0, "", [(2, 2)]),
           ("g", "u_2=12", "u_4=48", 0, "", [(3, -2), (3, 2)]), ("a", "u_2+u_5=19", "u_4+u_7=31", 0, "", [(-1, 3)]),
           ("g", "u_0*u_1*u_2=27", "u_0+u_1+u_2=13", 0, "", [(9, 1 / 3), (1, 3)]), ("g", "u_1-u_0=6", "u_2-u_1=18", 0, "", [(3, 3)]),
           ("a", "2u_1-3u_4=5", "u_0+u_(10)=7", 0, "dec", None), ("g", "u_1^2+u_2^2=5", "u_1*u_2=2", 1, "pos", [(2, .5), (1, 2)])]


@pytest.mark.parametrize("kind,a,b,s,cond,want", SYSTEMS)
def test_system(kind, a, b, s, cond, want):
    r = P.analyse_sys(kind, a, b, s, cond)
    got = sorted((S.num(u), S.num(k)) for u, k in r["first"])
    if want:
        assert len(got) == len(want) and all(close(x, y) for p, q in zip(got, sorted(want)) for x, y in zip(p, q)), got
    for u, k in got:                                           # put back in the two equations
        for t in (a, b):
            x, y, ks = P.parse_eq(t)
            z = {P.T(i): u + (i - s) * k if kind == "a" else u * k ** (i - s) for i in ks}
            assert close(S.num(x.subs(z)), S.num(y.subs(z)))


@pytest.mark.parametrize("a,b", [("u_1=3", "u_1=4"), ("u_1+u_2", "u_1=4"), ("u_1=2", "3=4"), ("u_0+2u_1=3", "2u_0+4u_1=6"), ("", "u_1=2"), ("u_1+u_3=4", "x=2")])
def test_system_refused(a, b):
    with pytest.raises(S.Bad):
        P.analyse_sys("a", a, b)


def test_random_systems():
    """every geometric / arithmetic sequence is found again from two of its sums or products"""
    for a in (-3, 1, 2, 5):
        for k in (-2, 2, 3):
            u = [a * k ** i for i in range(6)]
            r = P.analyse_sys("g", f"u_0+u_1={u[0] + u[1]}", f"u_2+u_3={u[2] + u[3]}") if k != -1 else None
            assert any(x == a and q == k for x, q in r["first"])
            w = [a + k * i for i in range(8)]
            r = P.analyse_sys("a", f"u_1+u_4={w[1] + w[4]}", f"u_2*u_3={w[2] * w[3]}")
            assert any(x == a and q == k for x, q in r["first"])


def test_pair_refused():
    with pytest.raises(S.Bad):
        P.analyse_pair(S.parse("3/4x+1"), S.parse("1", ()), S.parse("n+1", ("x", "n", "w")))
    with pytest.raises(S.Bad):                                 # v_0 = 1/0
        P.analyse_pair(S.parse("3/4x+1"), S.parse("1", ()), S.parse("1/(u_n-1)", ("x", "n", "w")))
