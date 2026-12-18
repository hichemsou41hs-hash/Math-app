# -*- coding: utf-8 -*-
"""Arithmetic: every result READ on the screen (displayed LaTeX) is compared with a direct search over the numbers, without the formulas of the engine.
Then the writing: no line wider than a phone, no unfinished sentence, one answer for each question of the PDF."""
import math
import os
import random
import re
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import arith as P  # noqa: E402
import arith_engine as E  # noqa: E402
import arith_more as M  # noqa: E402
from arith_num import Bad, parse  # noqa: E402
from integ_tex import MAX, width  # noqa: E402

LET = "أ ب جـ د هـ و ز ح ط ي".split()


def lines(tex):
    """displayed formula -> its lines"""
    t = re.sub(r"\\(begin|end)\{\w+\}|&", "", tex)
    return re.split(r"\\\\(?:\[\d+pt\])?", t)


def style(d, name="", wide=4):
    """the writing of one solution"""
    s = d["stmt"]
    for t, its in d["free"] + d["full"]:
        assert its and t.count("$") % 2 == 0, (name, t)
        for k, c in its:
            assert k in ("text", "ok", "math", "result", "table", "svg"), k
            if k in ("math", "result"):
                for q in lines(c):
                    assert width(q) <= MAX + wide, (name, round(width(q), 1), q)
                assert c.count("{") == c.count("}") and c.count(r"\left") == c.count(r"\right"), c
            for q in [c] if isinstance(c, str) and k != "svg" else [x for r in c for x in r] if k == "table" else []:
                assert "None" not in q and not re.search(r"\+-|-\+|--|\+\+|(?<![\d{,])1[kn]\b(?!\d)|\+0(?=[+=-])", q), (name, q)
            if k in ("text", "ok"):
                assert c.count("$") % 2 == 0 and not re.search(r"  |،،|\.\.|: *\.|\$\$|, ", c) and re.search(r"([.:؛؟]|\\ldots\$)\**$", c), (name, c)
                for f in re.findall(r"\$([^$]+)\$", c):
                    assert width(f) <= MAX + 6, (name, round(width(f), 1), f)
            if k == "table":
                assert len({len(r) for r in c}) == 1, (name, c)
                assert sum(max(width(x.replace("$", "")) if "$" in x else .8 * len(x) for x in [r[j] for r in c]) + .8 for j in range(len(c[0]))) < 44, (name, c[0])
            if k == "svg":
                w, h = map(float, re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', c).groups())
                for x, y in re.findall(r'<circle cx="([-\d.]+)" cy="([-\d.]+)"', c):
                    assert 0 <= float(x) <= w and 0 <= float(y) <= h, (name, x, y, w, h)
    asked = [f"{i}-{LET[j]}" if len(q) > 1 else str(i) for i, (_, q, _) in enumerate(s["q"], 1) for j in range(max(1, len(q)))]
    tags = list(dict.fromkeys(s["tags"]))
    assert tags == asked or not any(tags) and len(asked) == 1, (name, tags, asked)
    assert [t for t, _ in s["sections"]] == [t for t, _ in d["full"]]
    for k, t in s["text"]:
        assert k == "math" or re.search(r"[.:]$", t), t
    for lead, q, _ in s["q"]:
        for t in q or [lead]:
            assert re.search(r"[.؟]$", t) or lead.endswith(":") and t.endswith("$"), t
            assert t.count("$") % 2 == 0, t


def last(d, kind="result", sec=-1):
    return [c for k, c in d["full"][sec][1] if k == kind][-1]


def num(t, k):
    """value of 13k-5, -2k, 7 ... for a given k"""
    t = t.replace(" ", "")
    m = re.fullmatch(r"(?:(-?\d*)([a-z]))?([+-]?\d+)?", t)
    assert m and t, t
    c = {None: 0, "": 1, "-": -1}.get(m[1]) if m[1] in (None, "", "-") else int(m[1])
    return c * k + int(m[3] or 0)


def family(tex, ks):
    """x=..k..; y=..k.. -> points"""
    t = tex.replace(r"\;", " ")
    x, y = (re.search(v + r"=([-+\dkn]+)", t)[1] for v in "xy")
    return {(num(x, k), num(y, k)) for k in ks}


def classes(tex, v, hi, lo=0):
    """v=5k+2 ; v=5k+4 ; v=3 -> the numbers between lo and hi"""
    out = set()
    for e in re.findall(v + r"=([-+\dkn]+)", tex):
        if "k" in e:
            out |= {num(e, k) for k in (range(0, hi + 1) if lo == 0 else range(-hi, hi + 1))}
        else:
            out.add(int(e))
    for e in re.findall(r"n\\geqslant (\d+)", tex):
        out |= set(range(int(e), hi + 1))
    if re.search(v + r"=k\b", tex):
        out |= set(range(lo, hi + 1))
    return {x for x in out if lo <= x <= hi}


B = 60


def box(a, b, c, f=lambda x, y: True):
    return {(x, y) for x in range(-B, B + 1) for y in range(-B, B + 1) if a * x + b * y == c and f(x, y)}


def inside(S):
    return {p for p in S if max(map(abs, p)) <= B}


def pairs_of(tex):
    return {(int(x), int(y)) for x, y in re.findall(r"\((-?\d+)\\,;\\,(-?\d+)\)", tex)}


K = range(-400, 401)


@pytest.mark.parametrize("i", range(260))
def test_equation(i):
    R = random.Random(i)
    z = lambda m: R.choice([-1, 1]) * R.randint(1, m)
    a, b = z(40 if i % 3 else 9), z(40 if i % 3 else 9)
    c = R.randint(-60, 60) if i % 5 else a * R.randint(-5, 5) + b * R.randint(-5, 5)
    d = E.analyse_eq(a, b, c)
    style(d, (a, b, c))
    S = box(a, b, c)
    if d.get("none"):
        assert c % math.gcd(a, b) and not S
        return
    assert inside(family(last(d), K)) == S, (a, b, c)
    x, y = next(iter(family(last(d), [0])))
    d2 = E.analyse_eq(a, b, c, (x, y))
    style(d2, (a, b, c, x, y))
    # with a condition of the Bac
    al, be, ga, m = R.randint(-3, 3), R.choice([-2, -1, 1, 2]), R.randint(-9, 9), R.randint(2, 12)
    for cond, f in ((("nat",), lambda x, y: x >= 0 and y >= 0), (("rel", al, be, ga), lambda x, y: al * x + be * y == ga), (("abs", al, be, ga, m * 3), lambda x, y: abs(al * x + be * y + ga) <= 3 * m),
                    (("cong", al, be, ga, m), lambda x, y: (al * x + be * y - ga) % m == 0)):
        try:
            e = E.analyse_eq(a, b, c, None, cond)
        except Bad:
            continue
        style(e, (a, b, c, cond))
        its = dict(reversed(e["full"][-1][1]))
        W = box(a, b, c, f)
        if "result" in its:
            t = last(e)
            got = family(t, range(0, 401) if cond[0] == "nat" else K) if re.search(r"x=", t) else pairs_of(t)
            assert inside(got) == W, (a, b, c, cond, t)
        else:
            assert W == (S if "كل حلول" in its["ok"] else set()), (a, b, c, cond, its["ok"])
    # PGCD and PPCM of the solutions
    C = abs(c // math.gcd(a, b))
    if C:
        for v in [q for q in range(1, C + 1) if C % q == 0][:12]:
            try:
                e = E.analyse_eq(a, b, c, None, ("gcd", v))
            except Bad:
                break
            style(e, (a, b, c, "gcd", v))
            its = e["full"][-1][1]
            t = last(e)
            got = {p for k in K for p in family(t, [k]) if all(k % int(q) != int(r) for r, q in re.findall(r"not\\equiv (\d+)\\,\[(\d+)\]", its[-1][1] if its[-1][0] == "ok" else ""))}
            assert inside(got) == box(a, b, c, lambda x, y: math.gcd(x, y) == v), (a, b, c, v, its)
        x, y = next(iter(family(last(d), [R.randint(-3, 3)])))
        if x and y and C < 200:
            g, l = math.gcd(x, y), abs(x * y) // math.gcd(x, y)
            try:
                e = E.analyse_eq(a, b, c, None, ("mg", g, l))
            except Bad:
                return
            style(e, (a, b, c, "mg", g, l))
            got = pairs_of(last(e))
            assert (x, y) in got and all(a * u + b * v == c and math.gcd(u, v) == g and abs(u * v) == g * l for u, v in got)
            assert inside(got) == box(a, b, c, lambda u, v: math.gcd(u, v) == g and abs(u * v) == g * l)


def expression(R):
    """a sum of powers as in the Bac: text"""
    o = ""
    for j in range(R.randint(1, 3)):
        c, b = R.choice([1, 1, 2, 3, 5, 14]), R.choice([2, 3, 4, 5, 7, 9, 10, 1441, 1962, 2023, 2026])
        e = R.choice(["n", "n", "2n", "3n+1", "2n+3", "n+1", "4n+2"])
        o += (R.choice("+-") if j else "") + (f"{c}*" if c > 1 else "") + f"{b}^({e})"
    k = R.randrange(4)
    return o + ("" if k == 0 else f"{R.choice('+-')}{R.randint(1, 9)}" if k < 3 else R.choice(["+n", "+3n+2", "-2n", "+n^2", "+6n^2"]))


def value(t, n, m):
    """Python's own arithmetic on the text"""
    s = re.sub(r"(\d|\))n", r"\1*n", t)
    s = re.sub(r"(\w+|\([^()]*\))\^(\([^()]*\)|\w+)", lambda q: f"pow({q[1]},{q[2].replace('^', '**')})", s)
    return eval(s, {"n": n, "pow": lambda b, e: pow(b, e, m)}) % m


@pytest.mark.parametrize("i", range(300))
def test_powers(i):
    R = random.Random(1000 + i)
    t, m, r = expression(R), R.choice([3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15, 77]), R.randint(-3, 12)
    ex = (R.randint(0, 11), R.choice([2, 3, 5, 10])) if i % 4 == 0 else None
    V = [value(t, n, m) for n in range(700)]
    try:
        d = E.analyse_mod(parse(t), m, r, ex)
    except Bad:
        return
    style(d, (t, m, r, ex))
    W = {n for n in range(700) if V[n] == r % m and (not ex or (n - ex[0]) % ex[1] == 0)}
    its = d["full"][-1][1]
    if its[-1][0] == "result":
        assert classes(its[-1][1], "n", 699) == W, (t, m, r, ex, its[-1][1])
    else:
        s = its[-1][1]
        if "لا توجد" in s:
            assert not W, (t, m, r, ex, s)
        else:
            assert "كل عدد طبيعي" in s and W == set(range(700)), (t, m, r, ex, s)
    # tables of the remainders: each row read again
    for name, sec in d["full"]:
        for k, c in sec:
            if k == "table" and c[0][0] == "$n$":
                # the table lies along the page: n on the first line
                c = [list(x) for x in zip(*c)]
                h = c[0][-1]
                for row in c[1:]:
                    q = row[0].strip("$")
                    at = int(q) if q.isdigit() else int(q.split("geqslant")[1]) if "geqslant" in q else 5 if q == "n" else num(q, 1)
                    want = V[at] if "A_n" in h or t.replace("^(n)", "^n") in h.replace("{", "").replace("}", "") else pow(int(re.match(r"\$(\d+)\^", h)[1]), at, m)
                    assert int(row[-1].strip("$")) == want, (t, m, h, row)


@pytest.mark.parametrize("i", range(80))
def test_big_numbers(i):
    R = random.Random(5000 + i)
    b = lambda: R.choice([R.randint(2, 40), R.randint(1900, 2100)])
    m = R.choice([3, 5, 7, 8, 9, 10, 11, 12, 13, 16])
    a, e, c, f, k, u = b(), R.randint(50, 2100), b(), R.randint(50, 2100), R.randint(2, 9), R.randint(1, 4)
    t, v = [(f"{a}^{e}", pow(a, e, m)), (f"{k}*{a}^{e}-{c}^{f}+5", k * pow(a, e, m) - pow(c, f, m) + 5), (f"({a}^{e}+{c}^{f})^{k}-{u}", pow(a ** e + c ** f, k, m) - u),
            (f"{a}^({c}^{u})", pow(a, c ** u, m))][i % 4]
    d = E.analyse_mod(parse(t), m)
    style(d, (t, m))
    assert int([c for k, c in d["full"][0][1] if k == "result"][-1]) == v % m, (t, m)


@pytest.mark.parametrize("i", range(160))
def test_congruences(i):
    R = random.Random(9000 + i)
    if i % 2:
        a, b, n = R.randint(-60, 60) or 1, R.randint(-60, 60), R.randint(2, 45 if i % 4 == 1 else 400)
        t, s = f"{a}x" + (f"{R.randint(1, 9):+d}" if i % 3 == 0 else ""), str(b)
    else:
        n = R.randint(2, 20)
        t, s = R.choice(["x^2", "2x^2", "x^3-x", "x^2+x+1", "3x^2-5", "x^4", "x^2+3x"]), R.choice([str(R.randint(0, 30)), "x", "2x+1"])
        if t == "x^3-x" and s == "x":
            s = "0"
    f = lambda z: eval((t + "-(" + s + ")").replace("^", "**").replace("x", "*(%d)" % z).lstrip("*").replace("+*", "+").replace("(*", "(").replace("-*", "-"))
    W = {x for x in range(0, 900) if f(x) % n == 0}
    d = E.analyse_cong(parse(t, "x"), parse(s, "x"), n, 100)
    style(d, (t, s, n))
    its = d["full"][0][1]
    if its[-1][0] == "result":
        assert classes(its[-1][1], "x", 899) == W, (t, s, n, its[-1][1])
        assert d["below"] == sorted(x for x in W if x < 100)
    else:
        assert W == (set() if "لا تقبل" in its[-1][1] else set(range(900))), (t, s, n)


@pytest.mark.parametrize("i", range(80))
def test_systems(i):
    R = random.Random(i)
    L = [(R.randint(-9, 40), R.randint(2, 20)) for _ in range(2 + i % 2)]
    d = E.analyse_sys(L, 200)
    style(d, L)
    W = {x for x in range(8000) if all((x - r) % m == 0 for r, m in L)}
    its = d["full"][0][1]
    assert (classes(its[-1][1], "x", 7999) if its[-1][0] == "result" else set()) == W, (L, its[-1])


@pytest.mark.parametrize("i", range(120))
def test_two_numbers_and_one(i):
    R = random.Random(i)
    a, b = R.randint(2, 3000), R.randint(2, 3000)
    if i % 3 == 0:
        g = R.randint(2, 60)
        a, b = g * R.randint(1, 40), g * R.randint(1, 40)
    if a == b:
        b += 1
    d = M.analyse_two(a, b)
    style(d, (a, b))
    T = " ".join(c for _, its in d["full"] for k, c in its if k == "result")
    assert re.search(r"PGCD\}\(\d+;\d+\)=(\d+)", T)[1] == str(math.gcd(a, b))
    assert int(re.findall(r"=(\d+)(?:\\end\{aligned\})?(?= |$)", [c for k, c in d["full"][-2 if "uv" in d else -1][1] if k == "result"][0])[-1]) == a * b // math.gcd(a, b)
    if "uv" in d:
        u, v = map(int, re.search(r"=\((-?\d+);(-?\d+)\)", T).groups())
        assert a * u + b * v == math.gcd(a, b)
    d = M.analyse_one(a)
    style(d, a)
    dv = [q for q in range(1, a + 1) if a % q == 0]
    assert d["prime"] == (len(dv) == 2) and d["div"] == dv
    if len(dv) <= 48:
        t = next(c for _, its in d["full"] for k, c in its if k == "result" and re.match(r"(\\begin\{aligned\})?D", c))
        assert list(map(int, re.findall(r"\d+", re.sub(r"\\\\\[4pt\]", " ", t)))) == dv


@pytest.mark.parametrize("i", range(150))
def test_unknown_numbers(i):
    R = random.Random(i)
    kind = list(M.FIND)[i % 6]
    d, p, q = R.randint(1, 12), R.randint(1, 9), R.randint(1, 9)
    a, b = d * max(p, q), d * min(p, q)
    g, m = math.gcd(a, b), a * b // math.gcd(a, b)
    al, be = R.randint(1, 3), R.randint(-3, 3)
    V = {"sum": lambda x, y, g, m: x + y, "prod": lambda x, y, g, m: x * y, "diff": lambda x, y, g, m: x * x - y * y, "ppcm": lambda x, y, g, m: m, "lin": lambda x, y, g, m: al * m + be * g, "quad": lambda x, y, g, m: al * m * m + be * g * g}[kind]
    v = V(a, b, g, m)
    if v < 1:
        return
    gen = kind in ("lin", "quad")
    try:
        r = M.analyse_find(kind, v, None if gen else g, al, be)
    except Bad:
        return
    style(r, (kind, v, g, al, be))
    got = pairs_of(last(r))
    got = {(max(z), min(z)) for z in got}
    assert (a, b) in got, (kind, v, g, got)
    hi = max(x for x, _ in got)
    H = 130
    W = {(x, y) for x in range(1, H + 1) for y in range(1, x + 1) for h in [math.gcd(x, y)] if (gen or h == g) and V(x, y, h, x * y // h) == v}
    assert {z for z in got if z[0] <= H} == W and all(V(x, y, math.gcd(x, y), x * y // math.gcd(x, y)) == v for x, y in got), (kind, v, g, got, W, hi)


@pytest.mark.parametrize("i", range(200))
def test_expressions(i):
    R = random.Random(i)
    k = R.choice([1, 1, 1, 2, 3, 11])
    b = [R.randint(-4, 9), R.randint(1, 5)]
    n_ = [0, 1] if i % 7 == 0 else [1]
    a = [R.randint(-9, 12), R.randint(1, 9)] + ([R.randint(1, 5)] if i % 3 else []) + ([1] if i % 9 == 0 else [])
    a, b = ([k * v for v in E._pm(q, n_)] for q in (a, b))
    f = lambda q, n: sum(v * n ** j for j, v in enumerate(q))
    A, C = (("+", [((1 if v >= 0 else -1), ("*", [("i", abs(v)), ("^", ("v",), ("i", j))])) for j, v in enumerate(q) if v] or [(1, ("i", 0))]) for q in (a, b))
    try:
        d = M.analyse_gcdn(A, C)
    except Bad:
        d = None
    if d:
        style(d, (a, b))
        ev = lambda n: sum(v * n ** j for j, v in enumerate(d["F"]))
        T = [c for k_, c in d["full"][-1][1] if k_ == "ok"]
        for n in range(1, 130):
            g, h = math.gcd(f(a, n), f(b, n)), abs(ev(n))
            if not h:
                continue
            assert g % h == 0
            if d["r"] == 1:
                assert g == h, (a, b, n)
                continue
            e = g // h                                  # the sentence that gives this value must contain n
            hit = [t for t in T if f"$d={e}$" in t]
            assert hit, (a, b, n, e, T)
            if "n=" in hit[0]:
                assert n in classes(hit[0], "n", 130), (a, b, n, e, hit)
    if len(b) == 2 and len(a) > 1:
        whole = i % 2 == 0
        try:
            d = M.analyse_div(A, C, whole)
        except Bad:
            return
        style(d, (a, b, "div"))
        dom = [n for n in range(-400 if whole else 0, 401) if f(b, n)]
        W = {n for n in dom if f(a, n) % f(b, n) == 0}
        got = set(dom) if d["S"] == "all" else {n for n in d["S"] if abs(n) <= 400}
        assert got == W, (a, b, whole, got, W)
        if d["S"] != "all" and d["S"]:
            assert sorted(map(int, re.findall(r"-?\d+", re.sub(r"\\\\\[4pt\]", " ", last(d))))) == sorted(d["S"])


def to_base(v, p):
    o = ""
    while v:
        o = "0123456789abcdef"[v % p] + o
        v //= p
    return o


@pytest.mark.parametrize("i", range(150))
def test_numeration(i):
    R = random.Random(i)
    v, p, q = R.randint(1, 99999), R.randint(2, 16), R.randint(2, 16)
    if p == q:
        q = p % 15 + 2
    d = M.analyse_base(to_base(v, p), p, q)
    style(d, (v, p, q))
    T = [c for _, its in d["full"] for k, c in its if k == "result"]
    if p != 10:
        assert T[0] == f"A={v}"
    if q != 10:
        s = re.search(r"overline\{(.*)\}\^", T[-1])[1]
        for a, b in zip([r"\alpha", r"\beta", r"\gamma", r"\delta", r"\varepsilon", r"\zeta"], "abcdef"):
            s = s.replace(a, b)
        assert s.replace(" ", "") == to_base(v, q)
    # unknown digits: hide some digits of a real number
    v, p, q = R.randint(60, 3000), R.randint(3, 9), R.randint(3, 11)
    if p == q:
        q += 1
    s, t = to_base(v, p), to_base(v, q)
    if max(s + t) > "9":
        return
    H = R.sample(sorted(set(s)), min(2 + i % 2, len(set(s))))
    # a letter = one digit: only digits hidden everywhere they are equal in both writings
    for c, h in zip("abc", H):
        s, t = s.replace(h, c), t.replace(h, c)
    vs = sorted({c for c in s + t if c in "abc"})
    val = lambda w, z, b: sum(int(z.get(c, c)) * b ** j for j, c in enumerate(reversed(w)))

    def search(ok):
        import itertools
        out = []
        for z in itertools.product(range(12), repeat=len(vs)):
            m = dict(zip(vs, z))
            if all(int(m.get(c, c)) < b for w, b in ((s, p), (t, q) if ok is None else (s, p)) for c in w) and int(m.get(s[0], s[0])) and (ok is not None or int(m.get(t[0], t[0]))):
                if val(s, m, p) == val(t, m, q) if ok is None else (val(s, m, p) - ok[0]) % ok[1] == 0:
                    out.append((m, val(s, m, p)))
        return out
    key = lambda L: sorted((sorted(m.items()), n) for m, n in L)
    try:
        d = M.analyse_digits(s, p, t, q)
        style(d, (s, p, t, q))
        assert key(d["res"]) == key(search(None)) and any(n == v for _, n in d["res"]), (s, p, t, q, d["res"])
    except Bad:
        pass
    vs = sorted({c for c in s if c in "abc"})
    r, m = R.randint(0, 9), R.randint(2, 12)
    try:
        d = M.analyse_digits(s, p, cong=(r, m))
        style(d, (s, p, r, m))
        assert key(d["res"]) == key(search((r, m))), (s, p, r, m, d["res"])
    except Bad:
        pass
    x, w = R.randint(3, 30), [R.randint(1, 4)] + [R.randint(0, 9) for _ in range(R.randint(1, 3))]
    V = lambda b: sum(c * b ** j for j, c in enumerate(reversed(w)))
    y = V(x) + (R.randint(1, 5) if i % 4 == 0 else 0)
    d = M.analyse_radix("".join(map(str, w)), y)
    style(d, (w, y))
    assert d["res"] == next((b for b in range(max(2, max(w) + 1), 400 if len(w) > 2 else y + 1) if V(b) == y), None), (w, y, d["res"])


def args_of(sub, e):
    """fields of an example -> arguments of solve()"""
    g = lambda k, v="": e.get(k, v)
    if sub == "eq":
        c = g("cond")
        return "eq", (tuple(g(k) for k in ("a", "b", "c", "x0", "y0")), c, tuple(g("u_" + f[0]) for f in P.CF.get(c, [])))
    if sub == "pow":
        return "pow", (e["asc"], e["m"], g("r"), g("s"), g("q"))
    if sub == "cong":
        return "cong", ("eq", *e["asc"], e["n"], e["lim"]) if e["csub"] == "eq" else ("sys", e["R"], e["lim"])
    if sub == "find":
        return "find", (e["kind"], e["g_K"], g("g_d"), g("g_al", "1"), g("g_be", "1"))
    if sub == "expr":
        return "expr", (e["xsub"], *e["asc"], g("set", "N"))
    if sub == "dig":
        return "dig", (e["d_t1"], e["d_p1"], e["dk"], *((e["d_t2"], e["d_p2"]) if e["dk"] == "two" else (e["d_r"], e["d_m"])))
    return sub, tuple(e.values())


ALL = [(s, j) for s in P.EX for j in range(len(P.EX[s]))]


@pytest.mark.parametrize("s,j", ALL)
def test_examples(s, j):
    """the buttons of the page, through the page's own function; the keyboard's LaTeX and its meaning are the same expression"""
    e = P.EX[s][j][1]
    d = P._solve(*args_of(s, e))
    style(d, (s, j))
    if "tex" in e:
        T, A = (v if isinstance(v, tuple) else (v,) for v in (e["tex"], e["asc"]))
        w = "x" if s == "cong" else "n"
        for t, a in zip(T, A):
            assert re.sub(r"\\left|\\right| ", "", t).replace("{", "(").replace("}", ")").replace(r"\times", "*") == re.sub(r"\^(\w+)", r"^(\1)", a), (t, a)
            parse(a, w)


def test_bac_answers():
    """results of the official Bac exercises"""
    f = lambda s, j: P._solve(*args_of(s, P.EX[s][j][1]))
    assert last(f("eq", 0)) .replace(" ", "").count("70n+35") == 1 and "455n+210" in last(f("eq", 0))
    assert "77n+44" in last(f("eq", 1)) and "99n+55" in last(f("eq", 1))
    assert "81k+7" in last(f("eq", 2)) and "116k+10" in last(f("eq", 2))
    assert "n=55k+33" in last(f("pow", 1)) and "n=110k+82" in last(f("pow", 6))
    assert "n=2k+1" in last(f("pow", 4)) and last(f("pow", 5)) == "0"
    assert "x=2035153k+2019" in last(f("cong", 2)).replace(" ", "")
    assert last(f("find", 0)) == r"(17\,;\,34)" and last(f("find", 1)) == r"(1\,;\,1009)\;,\;(2017\,;\,2017)"
    assert [last(f("dig", j)) for j in range(3)] == ["N=2023", "N=2025", "N=2021"] and "145" in last(f("conv", 0)) and last(f("conv", 1)) == "A=671"
    assert last(f("expr", 2)) == r"\mathrm{PGCD}(a;b)=11n" and last(f("rad", 0)) == "x=9"


@pytest.mark.parametrize("t,v", [("", "n"), ("n/2", "n"), ("2^(n", "n"), ("n^n", "n"), ("2^(-n)", "n"), ("x+1", "n"), ("5", "n"), ("2^(n^2)", "n"), ("9^(9^(9^9))", "n"), ("3*", "n"), ("2^(3-n)", "n")])
def test_refused(t, v):
    """a clear message, never a crash"""
    with pytest.raises(Bad):
        E.analyse_mod(parse(t, v), 7, 0)


@pytest.mark.parametrize("s,j", ALL)
def test_pdf(s, j):
    """the PDF of every example: made, and every formula drawn"""
    import lessonpdf as L
    if not hasattr(L, "make"):
        return
    d = P._solve(*args_of(s, P.EX[s][j][1]))
    L.MISSED.clear()
    b = L.make("الأعداد والحساب", d["stmt"], d["full"])
    assert bytes(b[:4]) == b"%PDF" and not L.MISSED, L.MISSED
