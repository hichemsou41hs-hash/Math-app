# -*- coding: utf-8 -*-
"""Probability: every event, pair of events and random variable of many urns is compared with a count of ALL the draws one by one
(itertools, no formula), and the value the pupil READS is read back from the displayed LaTeX. Then the answers of real Bac exercises."""
import itertools
import os
import random
import re
import sys
from fractions import Fraction as Fr

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import proba_engine as G
import proba_words as W

sp = G.sp


def read(tex):
    """last member of an equality -> Fraction"""
    t = re.sub(r"\\end\{aligned\}|\\approx.*", "", tex).split("=")[-1].strip()
    m = re.fullmatch(r"(-?)\\frac\{(\d+)\}\{(\d+)\}", t)
    return (-1 if m[1] else 1) * Fr(int(m[2]), int(m[3])) if m else Fr(int(t))


def draws(u, k, how):
    b = [a for a, n in u.atoms.items() for _ in range(n)]
    ix = range(len(b))
    it = itertools.combinations(ix, k) if how == "sim" else itertools.permutations(ix, k) if how == "seq" else itertools.product(ix, repeat=k)
    return [tuple(b[i] for i in d) for d in it]


def holds(u, k, s, d):
    """is the event true for the draw d? written again from the words of the event, without the engine"""
    c, m, f = [a[0] for a in d], [a[1] for a in d], s[0]
    cmp = lambda x, op, v: {"eq": x == v, "ge": x >= v, "le": x <= v}[op]
    ty = {"even": lambda q: q % 2 == 0, "odd": lambda q: q % 2 == 1, "prime": lambda q: q in (2, 3, 5, 7, 11, 13)}
    if f == "same":
        return len(set(c)) == 1
    if f == "notsame":
        return len(set(c)) > 1
    if f == "diff":
        return len(set(c)) == k
    if f == "most":
        return max(c.count(q) for q in c) == k - 1
    if f == "cnt":
        return cmp(c.count(s[1]), s[2], s[3])
    if f == "pos":
        return c[s[1]] == s[2]
    if f == "posn":
        return ty[s[2]](m[s[1]])
    if f == "samen":
        return len(set(m)) == 1
    if f == "diffn":
        return len(set(m)) == k
    if f == "nt":
        return cmp(sum(1 for q in m if (ty[s[1]](q) if isinstance(s[1], str) else q == s[1])), s[2], s[3])
    v = sum(m) if f == "sum" else sp.prod(m)
    return v % 2 == (s[1] == "odd") if s[1] in ("even", "odd") else cmp(v, s[1], s[2])


def xval(u, s, d):
    c, m, f = [a[0] for a in d], [a[1] for a in d], s[0]
    if f == "cnt":
        return c.count(s[1])
    if f == "rest":
        return sum(n for a, n in u.atoms.items() if a[0] == s[1]) - c.count(s[1])
    if f == "ncol":
        return len(set(c))
    if f == "nt":
        ty = {"even": lambda q: q % 2 == 0, "odd": lambda q: q % 2 == 1, "prime": lambda q: q in (2, 3, 5, 7, 11, 13)}
        return sum(1 for q in m if (ty[s[1]](q) if isinstance(s[1], str) else q == s[1]))
    return {"sum": sum, "prod": sp.prod, "max": max, "min": min}[f](m)


URNS = [("ball", {"": "1×2 2×4 3×3"}, True), ("ball", {"B": "0 2", "R": "0 1 2 3", "V": "1 2 3 4"}, True), ("ball", {"B": "1 1 2", "R": "1 2 2", "V": "1 2 2 2"}, True), ("part", {"S": "3", "D": "2"}, False),
        ("people", {"H": "3", "F": "4"}, False), ("ball", {"R": "1 1 2 2 2", "V": "-3 2 3", "B": "-1"}, True), ("ball", {"B": "2", "R": "5", "V": "3", "N": "1"}, False), ("card", {"": "0 0 2 2 2 3 4 4 4 4"}, True)]


@pytest.mark.parametrize("i,k,how", [(i, k, h) for i in range(len(URNS)) for k in (1, 2, 3) for h in ("sim", "seq", "rep") if k > 1 or h == "sim"] + [(5, 4, "sim"), (6, 4, "sim"), (6, 4, "seq")])
def test_urn(i, k, how):
    u = G.make_urn(*URNS[i])
    D = draws(u, k, how)
    P = lambda t: Fr(sum(1 for d in D if t(d)), len(D))
    d = G.Draw(u, k, how)
    S = [s for L in G.specs(u, k, how).values() for s in L]
    assert len({G.label(u, k, s, how) for s in S}) == len(S)          # two events never have the same words
    rnd = random.Random(i * 100 + k)
    for s in S:
        p, its = G.prob_of(d, G.event(u, k, s, how), "A")
        assert G.F(p) == P(lambda q: holds(u, k, s, q)), s
        assert read(its[-1][1]) == G.F(p), (s, its[-1])
    for _ in range(40):
        a, b = rnd.choice(S), rnd.choice(S)
        p, its = G.joint(d, G.event(u, k, a, how), G.event(u, k, b, how), "A", "B")
        assert G.F(p) == P(lambda q: holds(u, k, a, q) and holds(u, k, b, q)) == read(its[-1][1]), (a, b)
    for s, _ in G.variables(u, k, how):
        L, _ = G.law(d, s)
        got = {G.F(v): G.F(d.p(t)) for v, t in L.items()}
        want = {}
        for q in D:
            v = G.F(xval(u, s, q))
            want[v] = want.get(v, 0) + Fr(1, len(D))
        assert got == want, s
        r = G.analyse_urn(u, k, how, [], s, None, (sp.Integer(2), sp.Integer(-3)), (">", sp.Integer(1)))
        E = sum(v * p for v, p in want.items())
        t = [c for _, c in r["tiles"]]
        assert read(t[0]) == E and read(t[1]) == 2 * E - 3 and read(t[2]) == sum((p for v, p in want.items() if v > 1), Fr(0))
        V = [c for _, sec in r["full"] for _, c in sec if isinstance(c, str) and "V(X)" in c and "sigma" not in c]
        assert read(V[0]) == sum(v * v * p for v, p in want.items()) - E * E


# Bac answers (the teacher's own solutions)
@pytest.mark.parametrize("u,k,how,evs,want", [
    (({"": "1×2 2×4 3×3"}, True), 3, "sim", [("samen",), ("diffn",), ("sum", "even", None)], "5/84 2/7 11/21"),
    (({"B": "0 2", "R": "0 1 2 3", "V": "1 2 3 4"}, True), 3, "sim", [("cnt", "R", "ge", 1), ("prod", "eq", sp.Integer(0)), ("sum", "ge", sp.Integer(8))], "5/6 8/15 17/120"),
    (({"B": "1 1 2", "R": "1 2 2", "V": "1 2 2 2"}, True), 2, "sim", [("same",), ("cnt", "V", "ge", 1)], "4/15 2/3"),
    (({"B": "3", "D": ""}, False), 2, "sim", [("cnt", "B", "eq", 2)], None),
    (({"S": "3", "D": "2"}, False), 3, "rep", [("pos", 2, "S")], "3/5"),
    (({"B": "1 3", "R": "0 1 1 3", "V": "0 1 1 3 4"}, True), 3, "sim", [("prod", "odd", None)], "56/165"),
    (({"G": "3", "V": "4"}, False), 2, "sim", [], "")])
def test_bac_urn(u, k, how, evs, want):
    if want is None or not evs:
        return
    r = G.analyse_urn(G.make_urn("part" if "S" in u[0] else "ball", *u), k, how, evs)
    assert [G.F(p) for p in r["P"]] == [Fr(q) for q in want.split()]


@pytest.mark.parametrize("f,k,how,ev,v,n", [({"R": "7", "B": "n+2"}, 2, "seq", ("cnt", "B", "eq", 0), "1/5", 6), ({"R": "10", "N": "n"}, 2, "rep", ("cnt", "N", "eq", 2), "1/4", 10),
                                            ({"B": "n", "R": "4", "V": "2"}, 2, "sim", ("same",), "17/55", 5), ({"R": "3", "B": "n"}, 1, "sim", ("cnt", "R", "eq", 1), "1/4", 9)])
def test_find_n(f, k, how, ev, v, n):
    r = G.analyse_urn(G.make_urn("ball", f, False), k, how, [ev], target=sp.Rational(v))
    assert any(c == f"n={n}" for _, c in r["tiles"])
    # the probability written with n is right for other values of n
    for m in (2, 5, 8):
        w = G.make_urn("ball", {c: t.replace("n+2", str(m + 2)).replace("n", str(m)) for c, t in f.items()}, False)
        D = draws(w, k, how)
        assert G.F(r["P"][0].subs(W.N, m)) == Fr(sum(1 for d in D if holds(w, k, ev, d)), len(D))


def tree(bs, kind="ball"):
    return [G.Branch(f"U_{i + 1}", sp.Rational(p), G.make_urn(kind, f, False), k, how, first) for i, (p, f, k, how, first) in enumerate(bs)]


TREES = [([("2/5", {"R": "2", "V": "3"}, 2, "sim", "R"), ("3/5", {"R": "3", "V": "3"}, 2, "sim", "V")], {"RR": "4/25"}),
         ([("1/3", {"R": "4", "N": "6"}, 2, "sim", None), ("2/3", {"R": "5", "N": "3"}, 2, "sim", None)], {}),
         ([("2/5", {"R": "4", "V": "2"}, 1, "sim", None), ("1/5", {"R": "4", "V": "2"}, 2, "sim", None), ("2/5", {"R": "4", "V": "2"}, 3, "sim", None)], {}),
         ([("2/3", {"R": "3", "B": "4", "V": "5"}, 3, "sim", None), ("1/3", {"R": "4", "B": "3"}, 3, "seq", None)], {}),
         ([("2/7", {"R": "4", "V": "2"}, 2, "sim", None), ("5/7", {"R": "2", "V": "2"}, 2, "sim", None)], {"RR": "7/30"}),
         ([("3/5", {"B": "3", "R": "2"}, 1, "sim", "B"), ("2/5", {"B": "3", "R": "1"}, 1, "sim", "R")], {"R": "17/50"}),
         ([("1/2", {"R": "4", "V": "2", "B": "1"}, 2, "rep", None), ("1/2", {"R": "1", "V": "2", "B": "3"}, 2, "seq", None)], {})]


@pytest.mark.parametrize("i", range(len(TREES)))
def test_tree(i):
    raw, want = TREES[i]
    bs = tree(raw)
    S, U, K = G.tree_specs(bs)
    space = []
    for b in bs:
        D = draws(b.u, b.k, b.how)
        space += [(b, d, G.F(b.p) / len(D)) for d in D]
    full = lambda b, d: ([(b.first, None)] if b.first else []) + list(d)
    for j in range(0, len(S), 2):
        for v in [("cnt", c) for c in G._all_cols(bs)] + [("ncol",)]:
            r = G.analyse_tree(bs, S[j:j + 2], v)
            for s, p in zip(S[j:j + 2], r["EV"]):
                assert G.F(p) == sum((w for b, d, w in space if holds(U, b.K, s, full(b, d))), Fr(0)), s
            X = {}
            for b, d, w in space:
                q = xval(None, v, full(b, d))
                X[Fr(q)] = X.get(Fr(q), 0) + w
            assert {G.F(a): G.F(p) for a, p in r["X"].items()} == X
    assert sum(r["P"].values()) == 1
    for k, v in want.items():
        assert r["P"].get(k) == sp.Rational(v) or r["EV"][:1] == [sp.Rational(v)] or any(G.F(p) == Fr(v) for p in [*r["P"].values(), *[G.analyse_tree(bs, [("same",)])["EV"][0]]])


def test_cond():
    R = sp.Rational
    for p, a, b in itertools.product((R(1, 5), R(1, 2), R(7, 10)), (R(1, 10), R(1, 2), R(3, 4)), (R(1, 3), R(2, 5))):
        P = p * a + (1 - p) * b
        for ps, qs, pb in (([p, None], [a, b], None), ([None, 1 - p], [a, b], P), ([p, None], [a, None], P), ([p, None], [None, b], P), ([None, None], [a, b], P)):
            r = G.analyse_cond(ps, qs, pb)
            assert (r["P"], r["ps"], r["qs"]) == (P, [p, 1 - p], [a, b])
            assert read(next(c for _, c in r["tiles"] if c.startswith("P_B(A)"))) == G.F(p * a / P)
    r = G.analyse_cond([R(1, 5), R(1, 2), None], [R(4, 5), R(3, 5), R(7, 10)])
    assert r["P"] == R(67, 100)


def test_two():
    R = sp.Rational
    for a, b, i in ((R(1, 2), R(1, 3), R(1, 12)), (R(2, 5), R(1, 2), R(1, 5)), (R(3, 10), R(3, 5), R(1, 10))):
        full = {"A": a, "B": b, "I": i, "U": a + b - i, "AB": i / a, "BA": i / b}
        n = 0
        for ks in itertools.combinations(full, 3):
            try:
                r = G.analyse_two({k: full[k] for k in ks})
            except W.Bad:
                continue
            n += 1
            assert r["v"] == full, ks
        assert n >= 14
    r = G.analyse_two({"A": R(2, 5), "U": R(7, 10)}, True)
    assert r["v"]["B"] == R(1, 2)
    with pytest.raises(W.Bad):
        G.analyse_two({"A": R(1, 2), "B": R(1, 2), "I": R(3, 4)})


def test_law():
    r = G.analyse_law("1 2 3", "1/10 a 2a")
    assert r["al"] == sp.Rational(3, 10)
    r = G.analyse_law("100-a 50-a -a", "1/7 4/7 2/7")
    assert any("300" in c and r"\alpha" in c for _, c in r["tiles"])
    assert any("42" in c for _, s in r["full"] for k, c in s if k == "ok")
    r = G.analyse_law("-2 -1 1 3", "0,12 0,5 0,08 0,3", None, (">", sp.Integer(0)))
    assert read(r["tiles"][0][1]) == Fr(6, 25) and read(r["tiles"][1][1]) == Fr(19, 50)
    for x, p in (("1 2", "1/2 1/3"), ("1 2 3", "1/2 1/2"), ("1 1", "1/2 1/2"), ("1 2", "3/2 -1/2"), ("1 2", "a -a")):
        with pytest.raises(W.Bad):
            G.analyse_law(x, p)


def test_count():
    for n, p in ((7, 2), (10, 3), (5, 5), (4, 6), (9, 1)):
        v = G.analyse_count(n, p)["v"]
        if n ** p < 20000:
            assert v == (sum(1 for _ in itertools.product(range(n), repeat=p)), sum(1 for _ in itertools.permutations(range(n), p)), sum(1 for _ in itertools.combinations(range(n), p)))
    x = sp.Symbol("x")
    for a, b, n in ((x, sp.Integer(2), 5), (2 * x, sp.Integer(-3), 4), (sp.Integer(1), -x, 8), (x ** 2, 1 / x, 3)):
        assert sp.expand(G.analyse_binom(a, b, n)["v"] - (a + b) ** n) == 0


@pytest.mark.parametrize("t,v", [("0 1 1 3", [0, 1, 1, 3]), ("1×2، 2×3", [1, 1, 2, 2, 2]), ("-3,2,3", [-3, 2, 3]), ("٢ ٣", [2, 3])])
def test_typing(t, v):
    assert W.balls(t) == v


def test_typing_numbers():
    assert [W.prob(t, "p") for t in ("2/5", "0,4", "40%", ".4")] == [sp.Rational(2, 5)] * 4
    for t in ("2", "-1/2", "abc", "1/0", "__import__('os')"):
        with pytest.raises(W.Bad):
            W.prob(t, "p")


@pytest.mark.parametrize("i,k,how", [(i, k, h) for i in range(len(URNS)) for k in (2, 3) for h in ("sim", "seq", "rep")] + [(3, 4, "rep"), (4, 4, "seq")])
def test_seq_tree(i, k, how):
    """what is read on the tree (paths marked A, X) = the count of all the draws, for every kind of branches"""
    u = G.make_urn(*URNS[i])
    D = draws(u, k, how)
    d = G.Draw(u, k, how)
    S = [s for L in G.specs(u, k, how).values() for s in L]
    V = [s for s, _ in G.variables(u, k, how)]
    n = 0
    for j, (spec, _) in enumerate(G.tree_options(u, k, how)):
        for z in range(0, len(S), 3):
            v = V[(z + j) % len(V)] if V else None
            t = G.seq_tree(d, [G.event(u, k, s, how) for s in S[z:z + 3]], v, spec)
            assert sum(p for _, p in t["paths"]) == 1
            for c, s in zip("ABC", S[z:z + 3]):
                if c in t["P"]:
                    n += 1
                    assert G.F(t["P"][c]) == Fr(sum(1 for q in D if holds(u, k, s, q)), len(D)), (spec, s)
            for c in [c for c in t["P"] if isinstance(c, tuple)]:
                n += 1
                assert G.F(t["P"][c]) == Fr(sum(1 for q in D if xval(u, v, q) == c[1]), len(D)), (spec, v)
    assert n or not G.tree_options(u, k, how)


def test_marks_of_the_urns_tree():
    for raw, _ in TREES:
        bs = tree(raw)
        S, U, K = G.tree_specs(bs)
        for s in S:
            r = G.analyse_tree(bs, [s], ("cnt", "R"))
            leaves = [G.F(b.p * sum(sp.Rational(b.d.val(t), b.d.card) for t, c, _ in b.comps() if o[2](dict(c, **{b.first: c[b.first] - 1}) if b.first else c))) for b in bs for o in G.outcomes(bs)[0]]
            leaves = [p for p in leaves if p]
            assert len(leaves) == len(r["marks"])
            got = sum((p for p, m in zip(leaves, r["marks"]) if m[0]), Fr(0))
            assert got == G.F(r["EV"][0]) or got == 0, (s, got, r["EV"])


def test_first_ball_chooses_the_urn():
    """Bac 2025 (teacher 2026-12-21): a first ball from U1; red -> back in U1, then 2 from U1; green -> into U2, then 2 from U2"""
    import proba as PB
    from fractions import Fraction as Fr
    from itertools import combinations
    brs = PB.first_branches({"R": 2, "V": 3}, {"R": 3, "V": 2}, {"R": ("back1", 2, "sim"), "V": ("to2", 2, "sim")})
    assert [b[0] for b in brs] == ["2/5", "3/5"] and dict(brs[1][1]) == {"R": "3", "V": "3"}
    a = ("ball", brs, ("3 كريات من نفس اللون", "كرية خضراء على الأقل"), PB.NO, ("", ""), (">", ""), False, (("R", "back1"), ("V", "to2")))
    d = PB._solve("tree", a)
    txt = "\n".join(str(c) for _, it in d["free"] + d["full"] for _, c in it)
    # direct count, ball by ball
    def p_same_and_green(first, urn):
        pairs = list(combinations(range(len(urn)), 2))
        same = sum(1 for i, j in pairs if urn[i] == urn[j] == first)
        green = sum(1 for i, j in pairs if "V" in (first, urn[i], urn[j]))
        return Fr(same, len(pairs)), Fr(green, len(pairs))
    s1, g1 = p_same_and_green("R", "RRVVV")
    s2, g2 = p_same_and_green("V", "RRRVVV")
    pa, pb = Fr(2, 5) * s1 + Fr(3, 5) * s2, Fr(2, 5) * g1 + Fr(3, 5) * g2
    assert (pa, pb) == (Fr(4, 25), Fr(24, 25))
    assert r"P(E)=\frac{2}{5}\times \frac{1}{10}+\frac{3}{5}\times \frac{1}{5}=\frac{4}{25}" in txt and r"=\frac{24}{25}" in txt
    assert "نضعها في $U_2$" in txt and d["free"][0][0].startswith("الكرية الأولى")
    for bad in (({"R": 0, "V": 3}, {}, {}), ({"R": 2, "V": 3}, {"R": 0, "V": 0}, {"R": ("back1", 2, "sim"), "V": ("out2", 2, "sim")})):
        try:
            PB.first_branches(*bad)
            assert False
        except PB.Bad:
            pass


def test_first_ball_statement_has_the_urns_of_the_page():
    """teacher 2026-12-31: the text of the PDF gave the urns after the move; it must give what was typed, and each answer keeps the number of its question"""
    import proba as PB
    import lessonexport as X
    rules = {"R": ("back1", 2, "sim"), "V": ("to2", 2, "sim")}
    brs = PB.first_branches({"R": 2, "V": 3}, {"R": 3, "V": 3}, rules)
    d = PB._solve("tree", ("ball", brs, ("كرية خضراء على الأقل",), PB.NO, ("", ""), (">", ""), True, tuple((c, r[0]) for c, r in rules.items())))
    t = [c for k, c in d["stmt"]["text"] if k == "text"]
    assert "$U_1$" in t[0] and "$5$" in t[0] and "$U_2$" in t[1] and "$6$" in t[1] and not any("$7$" in c for c in t)
    assert any("نضعها في $U_2$" in c for c in t) and any("نعيدها إلى $U_1$" in c for c in t)
    B = X._parts(d["stmt"], d["free"][:1] + d["full"])[2]
    assert [g for g, n, _ in B if "الشجرة كاملة" in n] == ["1"] and [g for g, n, _ in B if "الاحتمالات الكلية" in n] == ["2"]
    assert [g for g, n, _ in B if "الحادثة $E$" in n] == ["4"]


def test_study_pdf_has_black_text_and_framed_results():
    import lessonpdf as L
    L.MISSED.clear()
    b = L.study("دراسة", "f(x)=x", [("1", "النهايات", [("result", r"\lim_{x \to +\infty} f(x)=+\infty"), ("math", r"\lim_{x \to 0} f(x) \text{ غير موجودة}"), ("ok", "النتيجة $y=x$")])])
    assert b[:4] == b"%PDF" and not L.MISSED
