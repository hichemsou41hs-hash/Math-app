# -*- coding: utf-8 -*-
"""Antiderivatives, 3AS programme (teacher 2026-12-16): the rules of the teacher's summary (documents/3as/integrales), no screen.

prim(f, p) -> Node: the antiderivative AND the way a pupil finds it: table, forms u'u^n, u'/u, u'/sqrt(u), u'e^u, u'sin u, u'cos u,
sum of simple fractions, f written with e^x, linearisation, integration by parts. p = a point of the interval of study (signs of u).
Nothing outside the programme is used: an antiderivative that needs arctan, erf... gives None.
Every node is checked: its derivative is compared with f in several points of the interval."""
import math
import re

import sympy as sp
import typed

import suites_engine as E
from suites_engine import Bad, L, x
from suites_pair import exact

LAM = sp.Symbol("lambda", real=True)
FUNS = ("ln", "log", "exp", "sqrt", "abs", "cbrt", "cos", "sin", "tan")
E._FUN.setdefault("tan", lambda a: sp.sin(a) / sp.cos(a))
H = sp.Rational(1, 2)


# ------------------------------------------------------------------ reading
def parse(text, letters="", lam=False):
    """the pupil's text (letters: a, b, c allowed) -> SymPy"""
    s = typed.chars(text).replace("λ", "lamb").replace("lambda", "lamb")
    s = typed.tidy(typed.power_e(s), ("x", "lamb", *letters))
    s = re.sub(r"\b(ln|cos|sin|tan)\s*\^\s*\(?(\d)\)?\s*\(([^()]*)\)", r"(\1(\3))^\2", s)
    s = re.sub(r"(ln|cos|sin|tan)\(([^()]*)\)\^\(?(\d)\)?", r"(\1(\2))^\3", s)
    words = sorted(FUNS + ("lamb", "pi", "e", "x") + tuple(letters), key=len, reverse=True)

    def cut(m):
        t, out = m[0], []
        while t:
            w = next((w for w in words if t.startswith(w)), None)
            if w is None:
                raise Bad(f"الرمز «{t}» غير مقبول هنا.")
            out.append(w)
            t = t[len(w):]
        r = ""
        for i, w in enumerate(out):
            r += w + ("" if i == len(out) - 1 or w in FUNS else "*")
        return r
    s = re.sub(r"[a-zA-Z]+", cut, re.sub(r"(\d)(?=[a-zA-Z])", r"\1*", s))
    extra = {c: sp.Symbol(c, real=True) for c in letters}
    if lam:
        extra["lamb"] = LAM
    elif "lamb" in s:
        raise Bad("الحرف $\\lambda$ يُستعمل في حدي التكامل فقط.")
    r = E.parse(s, ("x",), extra)
    return r


# ------------------------------------------------------------------ numbers
def fnum(f):
    """float function, nan when not defined"""
    g = sp.lambdify(x, f, modules=[{"Abs": abs}, "math"])

    def h(v):
        try:
            r = g(v)
            return float(r) if not isinstance(r, complex) and math.isfinite(r) else math.nan
        except Exception:
            return math.nan
    return h


_GL = None


def quad(h, a, b, m=60):
    """numerical integral, independent of the formulas"""
    global _GL
    if _GL is None:
        n, pts = 12, []
        for i in range(n):
            t = math.cos(math.pi * (i + .75) / (n + .5))
            for _ in range(60):
                p0, p1 = 1.0, t
                for k in range(2, n + 1):
                    p0, p1 = p1, ((2 * k - 1) * t * p1 - (k - 1) * p0) / k
                d = n * (t * p1 - p0) / (t * t - 1)
                t -= p1 / d
            pts.append((t, 2 / ((1 - t * t) * d * d)))
        _GL = pts
    s = 0.0                                                  # x = a + (b-a)(3s^2-2s^3): also good when f' is infinite at a bound
    for i in range(m):
        for t, c in _GL:
            u = (i + .5 + t / 2) / m
            s += c * 6 * u * (1 - u) * h(a + (b - a) * u * u * (3 - 2 * u))
    return s * (b - a) / (2 * m)


def signof(u, p):
    v = fnum(u)(float(p))
    return 0 if math.isnan(v) or v == 0 else 1 if v > 0 else -1


# ------------------------------------------------------------------ nodes
class Node:
    """kind: table | form | sum | rewrite | parts | guess"""
    def __init__(self, kind, f, F, **k):
        self.kind, self.f, self.F, self.k = kind, f, F, k

    def has_parts(self):
        return self.kind == "parts" or any(q.has_parts() for q in self.k.get("sub", []))


def same(a, b, p, tol=1e-8):
    """a = b near p (numerically, several points)"""
    A, B = fnum(a), fnum(b)
    p = float(p)
    return agree([(A(p + d), B(p + d)) for d in (0, .013, -.017, .031, -.043, .0071)], tol) >= 3


def agree(uv, tol=1e-8):
    """number of points where both are defined, 0 when they differ at one of them.  Small values count too: e^(-x^2) at 5 is not 0"""
    uv = [(u, v) for u, v in uv if u == u and v == v]
    m = min(1.0, max([1e-5] + [abs(v) for _, v in uv]))
    return 0 if any(abs(u - v) > tol * max(m, abs(v)) or abs(u - v) > 1e-3 * abs(v) + 1e-15 * max(1, abs(v)) and abs(v) < 1e-5 for u, v in uv) else len(uv)


def _key(t):
    """term -> (polynomial part, transcendental part)"""
    c, k = [], []
    for q in sp.Mul.make_args(t):
        (c if q.is_polynomial(x) or not q.has(x) else k).append(q)
    return sp.Mul(*c), sp.Mul(*k)


def groups(f):
    """expanded f -> [(polynomial, key)]"""
    d = {}
    for t in sp.Add.make_args(sp.expand(sp.powsimp(sp.expand(f, log=False)), log=False)):
        c, k = _key(sp.powsimp(t))
        d[k] = d.get(k, 0) + c
    return [(sp.expand(c), k) for k, c in d.items() if sp.expand(c) != 0]


def tidy(F):
    """(-x^2-4x-5)e^{-x}, (x^2-1)/2 ln x - x^2/4: one bracket per transcendental part"""
    g = groups(F)
    g.sort(key=lambda t: (t[1] == 1, -sp.count_ops(t[1])))
    parts = [sp.factor(c) if k != 1 else c for c, k in g]
    return sp.Add(*[c * k for c, (_, k) in zip(parts, g)])


def lin(u):
    """(a, b) when u = a x + b, a != 0"""
    if not u.is_polynomial(x) or sp.degree(u, x) != 1:
        return None
    return sp.expand(u).coeff(x, 1), sp.expand(u).coeff(x, 0)


# ------------------------------------------------------------------ rules
def _table(g):
    """x^r, e^{ax+b}, sin(ax+b), cos(ax+b), polynomial"""
    if not g.has(x):
        return Node("table", g, g * x, shape="a")
    if g.is_polynomial(x) and (g == x or g.is_Pow and g.base == x or g.is_Add or g.is_Mul and all(not q.is_Add and not (q.is_Pow and q.base.is_Add) for q in g.args)):
        return Node("table", g, sp.integrate(sp.Poly(g, x).as_expr(), x), shape="x^{n}")
    c, h = g.as_independent(x, as_Add=False)
    if h.is_Pow and h.base == x and h.exp.is_Rational:
        r = h.exp
        F = sp.log(x) if r == -1 else x ** (r + 1) / (r + 1)
        return Node("table", g, c * F, shape=r"\frac{1}{x}" if r == -1 else r"\frac{1}{\sqrt{x}}" if r == -H else r"\frac{1}{x^{n}}" if r.is_Integer and r < 0 else "x^{r}", pole=r == -1)
    if h.func in (sp.exp, sp.sin, sp.cos):
        ab = lin(h.args[0])
        if ab:
            a = ab[0]
            F = {sp.exp: h, sp.sin: -sp.cos(h.args[0]), sp.cos: sp.sin(h.args[0])}[h.func] / a
            return Node("table", g, c * F, shape={sp.exp: "e^{ax+b}", sp.sin: r"\sin(ax+b)", sp.cos: r"\cos(ax+b)"}[h.func])
    return None


_EXPS = [sp.Integer(k) for k in (-1, 1, 2, 3, -2, -3, 4, 5, -4, 6, -5)] + [-H, H, 3 * H, -3 * H, 5 * H]


def _cands(g):
    out = []

    def add(u):
        if u.is_Add:
            c, v = u.primitive()
            if c != 1 and not g.has(u):
                u = v
            if all(q.could_extract_minus_sign() for q in u.args):
                u = -u
        if u.has(x) and u != x and u not in out and not (u.is_Mul and u.as_independent(x)[0] != 1 and u.as_independent(x)[1] in out):
            out.append(u)
    N, D = sp.fraction(sp.together(g))
    for q in list(sp.Mul.make_args(sp.factor(D))) + [D] + list(sp.Mul.make_args(D)):
        add(q.base if q.is_Pow and q.exp.is_number else q)
    for q in sp.preorder_traversal(g):
        if q.is_Pow and q.exp.is_number:
            add(q.base)
        if q.func in (sp.exp, sp.sin, sp.cos):
            add(q.args[0])
            add(q)
        if q.func == sp.log:
            add(q)
        if q.is_Add:
            add(q)
    return out[:14]


def _form(g, p, only=None):
    """k u' phi(u)"""
    G, pts = fnum(g), [float(p) + d for d in (.0041, .0137, -.0171, .0313, -.0293)]
    vg = [G(t) for t in pts]
    if sum(math.isnan(v) for v in vg) > 1 or all(abs(v) < 1e-14 for v in vg if v == v):
        return None
    for u in only or _cands(g):
        du = sp.diff(u, x)
        if du == 0:
            continue
        Un, Dn = fnum(u), fnum(du)
        vu, vd = [Un(t) for t in pts], [Dn(t) for t in pts]
        if any(math.isnan(a) or math.isnan(b) or abs(b) < 1e-13 or abs(a) < 1e-13 for a, b in zip(vu, vd)):
            continue
        for phi in _EXPS + ["e", "sin", "cos"]:
            try:
                if phi == "e":
                    w = [math.exp(a) for a in vu]
                elif phi in ("sin", "cos"):
                    w = [getattr(math, phi)(a) for a in vu]
                elif phi.is_Integer:
                    w = [a ** int(phi) for a in vu]
                else:
                    if min(vu) <= 0:
                        continue
                    w = [a ** float(phi) for a in vu]
                r = [a / (b * c) for a, b, c in zip(vg, vd, w) if a == a and c]
            except (OverflowError, ZeroDivisionError):
                continue
            if len(r) < 3 or any(abs(t - r[0]) > 1e-9 * max(1e-9, abs(r[0])) for t in r):
                continue
            fu = {"e": sp.exp(u), "sin": sp.sin(u), "cos": sp.cos(u)}.get(phi) if isinstance(phi, str) else u ** phi
            k = None
            try:
                k = exact(sp.N((g / (du * fu)).subs(x, sp.Rational(str(round(pts[0], 4)))), 40))
            except Exception:
                pass
            if k is None:
                continue
            s = 1 if vu[0] > 0 else -1
            if phi == "e":
                F = sp.exp(u)
            elif phi == "sin":
                F = -sp.cos(u)
            elif phi == "cos":
                F = sp.sin(u)
            elif phi == -1:
                F = sp.log(s * u if s > 0 else sp.expand(-u) if u.is_Add else -u)
            else:
                F = u ** (phi + 1) / (phi + 1)
            return Node("form", g, k * F, u=u, du=du, phi=phi, coef=k, s=s)
    return None


def _split_logs(f, p):
    """ln((x-1)/(x-2)) -> ln(x-1) - ln(x-2); ln((x-1)^2) -> 2 ln(x-1) (signs read at p)"""
    def one(a):
        a = sp.factor(sp.together(a))
        out = 0
        c, a = a.as_independent(x, as_Add=False)
        for q in sp.Mul.make_args(a):
            b, m = q.as_base_exp()
            if b == sp.E or not m.is_Rational:
                b, m = q, 1
            if b.func == sp.exp:
                out += m * b.args[0]
                continue
            s = signof(b, p)
            if s == 0:
                return None
            if s < 0:
                b = sp.expand(-b)
                c = c * (-1) ** (m if m.is_Integer else 0)
            out += m * sp.log(b)
        if not (c.is_number and c > 0):
            return None
        return out + (sp.log(c) if c != 1 else 0)
    d = {}
    for q in f.atoms(sp.log):
        a = q.args[0]
        if a.has(x) and not a.is_polynomial(x) or a.is_polynomial(x) and a.has(x) and (a.is_Pow or a.is_Mul or sp.factor(a).is_Pow):
            r = one(a)
            if r is not None and r != q:
                d[q] = r
    return f.xreplace(d) if d else f


def _unabs(f, p):
    return f.replace(lambda q: isinstance(q, sp.Abs), lambda q: q.args[0] if signof(q.args[0], p) > 0 else -q.args[0])


def _sum(f, terms, p, depth, why):
    sub = []
    for t in terms:
        q = prim(t, p, depth + 1)
        if q is None:
            return None
        sub.append(q)
    F = sp.Add(*[q.F for q in sub])
    try:
        G = tidy(F)
        if sp.count_ops(G) < sp.count_ops(F):
            F = G
    except Exception:
        pass
    return Node("sum", f, F, sub=sub, why=why, terms=terms)


def _exp_rational(g, p, depth):
    """R(e^{kx}) -> sum of constants, e^{..}, e^{kx}/(e^{kx}-a)"""
    ex = {q for q in g.atoms(sp.exp) if q.has(x)}
    if not ex or g.has(sp.log, sp.sin, sp.cos):
        return None
    co = []
    for q in ex:
        ab = lin(q.args[0])
        if not ab or not ab[0].is_Rational:
            return None
        co.append(ab)
    k = sp.igcd(0, *[c.p * 60 // c.q for c, _ in co])
    k = sp.Rational(k, 60)
    t = sp.Symbol("t", positive=True)
    R = g.xreplace({q: sp.exp(ab[1]) * t ** (ab[0] / k) for q, ab in zip(ex, co)})
    if R.has(x) or not R.is_rational_function(t):
        return None
    if not sp.denom(sp.together(R)).has(t) or sp.Poly(sp.denom(sp.together(R)), t).is_monomial:
        return None
    try:
        A = sp.apart(sp.together(R / t), t)
    except Exception:
        return None
    terms = []
    for q in sp.Add.make_args(A):
        N, D = sp.fraction(sp.together(q))
        c, D = sp.factor(D).as_independent(t, as_Add=False)
        for m in sp.Add.make_args(sp.expand(N * t / c)):
            terms.append(m / D if not (m / D).is_number else m / D)
    terms = [sp.cancel(q) if sp.denom(sp.together(q)) == t or not sp.denom(sp.together(q)).has(t) else q for q in terms]
    if len(terms) < 2:
        return None
    terms = [q.subs(t, sp.exp(k * x)) for q in terms]
    return _sum(g, terms, p, depth, "exp")


def _rational(g, p, depth):
    if not g.is_rational_function(x) or g.is_polynomial(x):
        return None
    try:
        A = sp.apart(g, x)
    except Exception:
        return None
    if not A.is_Add:
        N, D = sp.fraction(sp.together(g))
        if sp.degree(D, x) == 2 and sp.degree(N, x) <= 1:          # roots with square roots
            rt = sp.roots(sp.Poly(D, x))
            if len(rt) == 2 and all(r.is_real for r in rt):
                r1, r2 = rt
                c = sp.Poly(D, x).LC()
                A = sum(sp.radsimp(sp.simplify(N.subs(x, r) / (c * (r - o)))) / (x - r) for r, o in ((r1, r2), (r2, r1)))
        if not A.is_Add:
            return None
    pol, terms = 0, []
    for q in sp.Add.make_args(A):
        if q.is_polynomial(x):
            pol += q
            continue
        N, D = sp.fraction(sp.together(q))
        b = D.as_independent(x, as_Add=False)[1]
        b = b.base if b.is_Pow else b
        if N.has(x) and sp.degree(b, x) == 2:                     # (2x+3)/(x^2+1): the part u'/u alone
            k = sp.Poly(N, x).LC() / sp.diff(b, x).coeff(x, 1)
            r = sp.expand(N - k * sp.diff(b, x))
            if r != 0:
                return None
        terms.append(q)
    return _sum(g, ([pol] if pol != 0 else []) + terms, p, depth, "apart")


def _parts(g, p, depth):
    """integration by parts: u = ln^m, else the polynomial"""
    if depth > 7:
        return None
    c, h = g.as_independent(x, as_Add=False)
    fs = list(sp.Mul.make_args(h))
    logs = [q for q in fs if q.func == sp.log or q.is_Pow and q.base.func == sp.log and q.exp.is_Integer and q.exp > 0]
    if len(logs) == 1:
        u = logs[0]
        R = sp.Mul(*[q for q in fs if q is not u])
        if R.has(sp.log) or R.has(sp.exp, sp.sin, sp.cos):
            return None
        w = (u.base if u.is_Pow else u).args[0]
        if not lin(w) and not w.is_polynomial(x) and w.func != sp.exp:
            return None
        T = sp.apart(R, x) if R.is_rational_function(x) and not R.is_polynomial(x) else R
        if T.is_Add and not T.is_polynomial(x):
            pol = sp.Add(*[q for q in T.args if q.is_polynomial(x)])
            return _sum(g, [c * q * u for q in ([pol] if pol != 0 else []) + [q for q in T.args if not q.is_polynomial(x)]], p, depth, "apart")
        nv = prim(R, p, depth + 1)
        if nv is None or nv.F.has(sp.log):
            return None
        v, shift = nv.F, False
        ab = lin(w)
        if ab and ab[1] != 0 and R.is_polynomial(x):              # v = 0 where ln is not defined: the next fraction simplifies
            z = v.subs(x, -ab[1] / ab[0])
            if z != 0:
                v, shift = sp.factor(v - z), True
    else:
        tr = [q for q in fs if q.func in (sp.exp, sp.sin, sp.cos) and lin(q.args[0])]
        pol = sp.Mul(*[q for q in fs if q not in tr])
        if len(tr) != 1 or not pol.is_polynomial(x) or not pol.has(x):
            return None
        u, shift = pol, False
        v = _table(tr[0]).F
        R = tr[0]
    du = sp.diff(u, x)
    rest = sp.powsimp(sp.cancel(sp.together(du * v)) if not du.has(sp.log) or True else du * v)
    if rest.is_rational_function(x) and not rest.is_polynomial(x):
        rest = sp.factor(rest)
    if rest.has(sp.exp, sp.sin, sp.cos) and not rest.has(sp.log):
        rest = sp.factor(du) * v
        a, b = rest.as_independent(x, as_Add=False)
        rest = a * b
    G = prim(rest, p, depth + 1)
    if G is None:
        return None
    return Node("parts", g, tidy(c * (u * v - G.F)), coef=c, u=u, dv=R, du=du, v=v, rest=rest, sub=[G], shift=shift)


def _roots(g, p, depth):
    """x sqrt(x+1) -> (x+1)^{3/2} - (x+1)^{1/2}"""
    rt = {q.base for q in g.atoms(sp.Pow) if q.has(x) and q.exp.is_Rational and not q.exp.is_Integer}
    if len(rt) != 1:
        return None
    w = rt.pop()
    ab = lin(w)
    if not ab:
        return None
    s = sp.Symbol("s", positive=True)
    h = sp.expand(sp.powsimp(sp.expand(g.subs(w, s).subs(x, (s - ab[1]) / ab[0]))))
    if h.has(x) or any(not (q.as_independent(s)[1] == 1 or q.as_independent(s)[1].is_Pow and q.as_independent(s)[1].base == s or q.as_independent(s)[1] == s) for q in sp.Add.make_args(h)):
        return None
    if len(sp.Add.make_args(h)) < 2:
        return None
    return _sum(g, [q.subs(s, w) for q in sp.Add.make_args(h)], p, depth, "root")


def _trig(g, p, depth):
    if not g.has(sp.sin, sp.cos) or g.has(sp.exp, sp.log) or g.atoms(sp.Pow) and any(q.exp.is_negative for q in g.atoms(sp.Pow)):
        return None
    from sympy.simplify.fu import TR7, TR8
    h = sp.expand(TR8(sp.expand(TR7(g))))
    if h == g or not h.is_Add:
        return None
    return _sum(g, list(h.args), p, depth, "trig")


def _trick(g, p, depth):
    """(2-2e^x)/(1+x e^x): divide up and down by e^x to see u'/u"""
    if not g.has(sp.exp):
        return None
    for c in (0, 1, -1, 2):
        N, D = sp.fraction(sp.together(g - c))
        if not D.has(x):
            return None
        for s in (-x, x):
            N2, D2 = sp.expand(sp.powsimp(sp.expand(N * sp.exp(s)))), sp.expand(sp.powsimp(sp.expand(D * sp.exp(s))))
            q = _form(N2 / D2, p, only=[D2])
            if q and q.k["phi"] == -1:
                q.f = N2 / D2
                if c == 0:
                    return Node("rewrite", g, q.F, sub=[q], to=N2 / D2, why="trick", s=s)
                return _sumnodes(g, [Node("table", sp.Integer(c), c * x, shape="a"), q], "trick", s)
    return None


def _sumnodes(f, sub, why, s=None):
    return Node("sum", f, sp.Add(*[q.F for q in sub]), sub=sub, why=why, terms=[q.f for q in sub], s=s)


def _ansatz(g, p):
    """e^{ax}(A(x) + B(x) ln x): the form the Bac gives"""
    a, lo = None, sp.log(x)
    for q in g.atoms(sp.exp):
        ab = lin(q.args[0])
        if not ab or a is not None and ab[0] != a[0]:
            return None
        a = ab
    if a is None or not g.has(lo):
        return None
    ex = sp.exp(a[0] * x + a[1])
    r = sp.expand(sp.simplify(g / ex) * x)
    z = sp.Symbol("z")
    r = r.subs(lo, z)
    if r.has(sp.log, sp.exp) or not r.is_polynomial(x, z) or sp.degree(r, z) > 2:
        return None
    d, m = sp.degree(r, x), sp.degree(r, z)
    cs = [[sp.Symbol(f"k{i}_{j}") for i in range(d + 1)] for j in range(m + 1)]
    F = sum(sum(k * x ** i for i, k in enumerate(c)) * z ** j for j, c in enumerate(cs))
    dF = sp.expand(x * (sp.diff(F, x) + a[0] * F) + sp.diff(F, z) - r)
    sol = sp.solve(sp.Poly(dF, x, z).coeffs(), [k for c in cs for k in c], dict=True)
    if not sol:
        return None
    F = F.subs(sol[0])
    F = F.subs({k: 0 for c in cs for k in c}).subs(z, lo) * ex
    return Node("guess", g, F, why="ansatz")


_BADF = (sp.atan, sp.acos, sp.asin, sp.erf, sp.Ei, sp.li, sp.Integral, sp.Piecewise, sp.asinh, sp.acosh, sp.atanh, sp.polylog, sp.uppergamma, sp.Si, sp.Ci, sp.erfi, sp.tan)


def _known(g, p):
    """last resort: an antiderivative checked by its derivative"""
    from sympy.integrals.manualintegrate import manualintegrate
    try:
        F = manualintegrate(g, x)
    except Exception:
        return None
    if F.has(*_BADF) or F.free_symbols - g.free_symbols - {x} or sp.count_ops(F) > 60:
        return None
    F = F.replace(sp.log, lambda a: sp.log(a if signof(a, p) > 0 else sp.expand(-a)))
    return Node("guess", g, F, why="known")


def prim(f, p, depth=0):
    """Node or None"""
    if depth > 9:
        return None
    f = sp.sympify(f)
    if f.has(sp.Abs):
        f = _unabs(f, p)
    q = _prim(f, p, depth)
    if q is not None and q.F is not None and not same(sp.diff(q.F, x), f, p):
        return None
    if q is not None:
        q.f = f
    return q


def _prim(f, p, depth):
    q = _table(f)
    if q is not None:
        if q.k.get("pole") and float(p) < 0:
            q.F = q.F.subs(sp.log(x), sp.log(-x))
        return q
    f2 = _split_logs(f, p) if f.has(sp.log) else f
    if f2 != f:
        q = _form(f, p)
        if q:
            return q
        q = prim(f2, p, depth + 1)
        return q and Node("rewrite", f, q.F, sub=[q], to=f2, why="logs")
    if f.is_Add:
        g = groups(f)
        if len(g) > 1:                                        # x + (x+1)e^x: one block per kind of function
            terms, rat = [], 0
            for c, k in g:
                t = sp.factor(c) * k if k != 1 else c
                if t.is_rational_function(x):
                    rat += t
                else:
                    terms.append(t)
            own = [t for t in sp.Add.make_args(f) if not t.is_rational_function(x)]
            if len(own) <= len(terms) + 1 and own:            # keep the pupil's own terms when they are as simple
                q = sp.Add(*[t for t in f.args if t.is_rational_function(x)])
                q = _sum(f, ([q] if q != 0 else []) + own, p, depth, "")
                if q:
                    return q
            if terms:
                q = _sum(f, ([rat] if rat != 0 else []) + terms, p, depth, "")
                if q:
                    return q
        elif not f.is_rational_function(x):
            return prim(sp.factor(g[0][0]) * g[0][1], p, depth + 1) if g else None
    for rule in (lambda: _form(f, p), lambda: _rational(f, p, depth), lambda: _exp_rational(f, p, depth), lambda: _parts(f, p, depth), lambda: _roots(f, p, depth)):
        q = rule()
        if q is not None:
            return q
    if f.is_polynomial(x):
        e = sp.expand(f)
        return Node("rewrite", f, sp.integrate(e, x), sub=[_table(e)], to=e, why="expand")
    g = groups(f)
    e = [sp.factor(c) * k if k != 1 else c for c, k in g]
    if len(e) > 1 and sp.Add(*e) != f:
        rat = sp.Add(*[t for t in e if t.is_rational_function(x)])
        q = _sum(f, ([rat] if rat != 0 else []) + [t for t in e if not t.is_rational_function(x)], p, depth, "expand")
        if q:
            return q
    for rule in (lambda: _trig(f, p, depth), lambda: _trick(f, p, depth), lambda: _ansatz(f, p)):
        q = rule()
        if q is not None:
            return q
    return _known(f, p) if depth == 0 else None
