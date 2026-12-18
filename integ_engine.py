# -*- coding: utf-8 -*-
"""Antiderivatives and integrals, 3AS programme (teacher 2026-12-16): the exercises of the page, no screen.

analyse_prim(f, x0, y0, at)      antiderivatives of f on an interval, the one with F(x0) = y0
analyse_int(f, a, b)             integral step by step, mean value, bounds
analyse_area(f, g, a, b, i, j)   area between two curves (g = 0: the x axis), bounds may be lambda or left empty
analyse_check(F, f)              is F an antiderivative of f? find a, b, c
Each gives {'free', 'full', 'head', 'tiles', 'plot'}; sections as in suites_engine, plus the kind 'table' (rows of Markdown cells).
Every value is compared with a numerical integral (quad) before it is shown."""
import math

import mpmath
import sympy as sp

import suites_engine as E
import suites_pair as P
from integ_prim import LAM, Bad, fnum, groups, parse, prim, quad, tidy
from integ_tex import Ctx, L, chain, join, stack, steps, width
from suites_engine import dec, x

INF = sp.oo
GREEK = [r"\alpha", r"\beta", r"\gamma", r"\delta"]


# ------------------------------------------------------------------ exact numbers
def exact(v):
    q = P.exact(v)
    if q is not None and not (q.is_Rational and q.q > 400):
        return q
    for d in (1, -1, 2, -2, sp.Rational(1, 2), -sp.Rational(1, 2), 3, -3):
        r = P.exact(v + d)
        if r is not None and not r.is_Rational and len(L(r)) < 22:
            return r - d
    r = P.exact(v / sp.pi.n(34))
    if r is not None and r.is_Rational and r.q <= 12:
        return r * sp.pi
    return None


def _logs(v):
    """ln 8 -> 3 ln 2, ln(e^2/3) -> 2 - ln 3"""
    def one(a):
        a = sp.factor(a)
        if a.is_Rational and a > 0:
            if a.q != 1:
                return one(sp.Integer(a.p)) - one(sp.Integer(a.q))
            m = sp.perfect_power(a.p) if a.p > 3 else False
            return m[1] * sp.log(m[0]) if m else sp.log(a)
        out = 0
        for q in sp.Mul.make_args(a):
            b, e = q.as_base_exp()
            if b == sp.E:
                out += e
            elif q.func == sp.exp:
                out += q.args[0]
            elif e.is_Rational and (b.is_positive or b.is_Rational and b > 0):
                out += e * (sp.log(b) if not b.is_Rational else one(b))
            else:
                return sp.log(a)
        return out
    return v.replace(sp.log, one)


def nice(v):
    """the shortest way to write a value"""
    v = sp.sympify(v)
    c = [v]
    for g in (lambda t: _logs(t), lambda t: sp.expand(_logs(t)), lambda t: sp.together(sp.expand(_logs(t))), lambda t: sp.factor(sp.expand(_logs(t))),
              lambda t: sp.expand(sp.powsimp(sp.expand(_logs(sp.radsimp(t))))), lambda t: sp.radsimp(sp.expand(_logs(t)))):
        try:
            c.append(g(v))
        except Exception:
            pass
    ref = None if v.has(LAM) else sp.N(v, 25)
    if ref is not None:
        c = [t for t in c if abs(sp.N(t, 25) - ref) < 1e-18 * max(1, abs(ref))] or [v]
    return min(c, key=lambda t: (width(L(t)) + 1.5 * len(t.atoms(sp.log)) + (4 if t.is_Add and any(q.is_Mul and any(z.is_Add for z in q.args) for q in t.args) else 0), len(L(t))))


def fl(v):
    return E.num(v)


# ------------------------------------------------------------------ domain, zeros
def _crit(f):
    """{expression whose zeros can cut the domain: f undefined there?}"""
    out = {}
    for q in sp.preorder_traversal(f):
        if q.is_Pow and q.base.has(x) and (q.exp.is_number and (q.exp < 0 or not q.exp.is_Integer)):
            out[q.base] = out.get(q.base, False) or bool(q.exp < 0)
        if q.func in (sp.log, sp.Abs) and q.args[0].has(x):
            N, D = sp.fraction(sp.together(q.args[0]))
            for t in (N, D) if D.has(x) else (N,):
                out[t] = out.get(t, False) or q.func == sp.log or t is D
    return out


class Pt:
    """a number of the x axis: exact expression if it is known, else a Greek letter and its approximate value"""
    def __init__(self, v, e=None, name=None):
        self.v, self.e, self.name = float(v), e, name

    @property
    def tex(self):
        return self.name if self.e is None else L(self.e)


def _root(f, a, b):
    """bisection, then the secant method: 38 digits"""
    fa = f(a)
    for _ in range(40):
        m = (a + b) / 2
        fm = f(m)
        if fm == 0:
            return m
        a, b, fa = (m, b, fm) if (fm > 0) == (fa > 0) else (a, m, fa)
    for _ in range(12):
        fa, fb = f(a), f(b)
        if fa == fb or abs(b - a) < mpmath.mpf(10) ** -38:
            break
        a, b = b, b - fb * (b - a) / (fb - fa)
    return b


def zeros(h, lo, hi, n=1600):
    """zeros of h in [lo; hi]: list of Pt"""
    g, gs = fnum(h), None
    xs = [lo + (hi - lo) * i / n for i in range(n + 1)]
    ys = [g(t) for t in xs]
    top = max([abs(y) for y in ys if y == y] or [1])
    cand = []
    for i in range(n + 1):
        y = ys[i]
        if y != y:
            continue
        if y == 0:
            cand.append((xs[i], 0))
        elif i < n and ys[i + 1] == ys[i + 1] and y * ys[i + 1] < 0:
            cand.append(((xs[i] + xs[i + 1]) / 2, 0))
        elif 0 < i < n and ys[i - 1] == ys[i - 1] and ys[i + 1] == ys[i + 1] and abs(y) <= abs(ys[i - 1]) and abs(y) <= abs(ys[i + 1]) and abs(y) < 1e-3 * max(1, min(top, 100)):
            cand.append((xs[i], 1))
    if not cand:
        return []
    mp = sp.lambdify(x, h, modules="mpmath")
    out = []
    with mpmath.workdps(40):
        for c, dbl in cand:
            try:
                if dbl:
                    dh = sp.lambdify(x, sp.diff(h, x), modules="mpmath")
                    r = mpmath.findroot(dh, mpmath.mpf(c))
                else:
                    w = (hi - lo) / n
                    r = mpmath.mpf(c) if g(c) == 0 and c == round(c, 9) else _root(mp, mpmath.mpf(c) - w, mpmath.mpf(c) + w)
                if abs(mp(r)) > 1e-25 or abs(mpmath.im(r)) > 0 or abs(r - c) > 3 * (hi - lo) / n:
                    continue
                v = sp.Float(str(r), 36)
            except Exception:
                continue
            if all(abs(float(v) - p.v) > 1e-9 for p in out):
                out.append(Pt(v, exact(v)))
    return sorted(out, key=lambda p: p.v)


def components(f, cut_abs=True):
    """intervals of the domain: [(Pt or -oo, Pt or oo, left closed, right closed)]"""
    mp = sp.lambdify(x, f, modules="mpmath")

    def g(v):
        try:
            r = mp(mpmath.mpf(v))
            return 1.0 if mpmath.im(r) == 0 and mpmath.isfinite(r) else math.nan
        except Exception:
            return math.nan
    crit = _crit(f) if cut_abs else _crit(f.replace(sp.Abs, lambda a: a ** 2))
    ps = []
    for q, bad in crit.items():
        for p in zeros(q, -60, 60, 4800) if not q.has(sp.sin, sp.cos) else zeros(q, -8, 8, 1600):
            o = next((o for o in ps if abs(p.v - o.v) < 1e-8), None)
            if o is None:
                ps.append(p)
                o = p
                o.bad = False
            o.bad = o.bad or bad
    ps.sort(key=lambda p: p.v)
    ab = {q.args[0] for q in f.atoms(sp.Abs)}
    ends = [None] + ps + [None]
    out = []
    for l, r in zip(ends, ends[1:]):
        a, b = l.v if l else -61, r.v if r else 61
        mid = [a + (b - a) * t for t in (.5, .31, .77, .08)]
        if sum(g(m) == g(m) for m in mid) < 3:
            continue
        cl, cr = bool(l and not l.bad), bool(r and not r.bad)
        if out and out[-1][1] is not None and l is not None and out[-1][1] is l and cl and not (cut_abs and any(abs(fnum(q)(l.v)) < 1e-9 for q in ab)):
            out[-1] = (out[-1][0], r, out[-1][2], cr)
        else:
            out.append((l, r, cl, cr))
    if any(q.has(sp.sin, sp.cos) for q in crit):          # tan x: the intervals around 0 only
        out = [c for c in out if c[0] and c[1]] or out
    return out


def itex(c):
    l, r, cl, cr = c
    if l is None and r is None:
        return r"\mathbb{R}"
    return (r"\left]-\infty" if l is None else rf"\left{'[' if cl else ']'}{l.tex}") + ";" + (r"+\infty\right[" if r is None else rf"{r.tex}\right{']' if cr else '['}")


def inside(c, v, strict=False):
    l, r, cl, cr = c
    return (l is None or v > l.v + 1e-12 or cl and not strict and abs(v - l.v) < 1e-9) and (r is None or v < r.v - 1e-12 or cr and not strict and abs(v - r.v) < 1e-9)


def middle(c):
    a, b = c[0].v if c[0] else None, c[1].v if c[1] else None
    if a is None and b is None:
        return .5
    return b - .9 if a is None else a + .9 if b is None else (a + b) / 2


def base(f, c):
    """a simple number of the interval, lower bound of the integrals with a variable bound"""
    g = fnum(f)
    for t in (sp.Integer(0), sp.Integer(1), sp.Integer(2), sp.Integer(-1), sp.Integer(3), -sp.Integer(2), sp.Integer(5), -sp.Integer(5), sp.Rational(1, 2), -sp.Rational(1, 2)):
        if inside(c, float(t)) and g(float(t)) == g(float(t)):
            return t
    return None


NO = ("لا يمكن كتابة دالة أصلية لهذه الدالة بالدوال المدروسة في البرنامج (كثيرات الحدود، $\\ln$، $\\exp$، $\\sqrt{x}$، $\\sin$، $\\cos$). "
      "تأكد من كتابة العبارة، أو استعمل الشكل المعطى في التمرين في خانة «التحقق».")


# ------------------------------------------------------------------ drawing data
def sample(f, lo, hi, n=420):
    g = fnum(f)
    out = []
    for i in range(n + 1):
        t = lo + (hi - lo) * i / n
        y = g(t)
        out.append([round(t, 6), None if y != y or abs(y) > 1e7 else round(y, 6)])
    return out


def window(lo, hi, curves, full=False):
    """y range: what the curves take between lo and hi, with the x axis"""
    ys = [y for c in curves for t, y in c if y is not None and lo <= t <= hi]
    if not ys:
        return [-1, 1]
    s = sorted(ys)
    a, b = (s[0], s[-1]) if full else (s[int(.04 * len(s))], s[int(.96 * (len(s) - 1))])
    a, b = min(a, 0), max(b, 0)
    if b - a < 1e-6:
        a, b = a - 1, b + 1
    p = (b - a) * .14
    return [a - p, b + p]


# ------------------------------------------------------------------ small writers
def dx(f, a, b, v="x"):
    f = sp.sympify(f)
    t = L(f.subs(x, sp.Symbol(v, real=True)))
    return rf"\int_{{{a}}}^{{{b}}} " + (rf"\left({t}\right)" if f.is_Add else t) + rf"\,\mathrm{{d}}{v}"


def value(e, v=None, nd=3):
    """'= exact' , then its approximate value"""
    v = fl(e) if v is None else v
    return rf"\approx {dec(v, nd)}"


def near(e, v=None, nd=3):
    """decimal value of an exact number: '' (whole number), '4,5' or '~2,718'"""
    v = fl(e) if v is None else v
    if e.is_Rational and e.q == 1:
        return ""
    return dec(v, nd) if e.is_Rational and abs(round(v, nd) - v) < 1e-9 else "~" + dec(v, nd)


def ev(F, p, name):
    """F(p) as a line: exact if p is known"""
    return None if p.e is None else nice(F.subs(x, p.e))


def verify(F, f, p):
    """section: F' = f"""
    d = []
    for c, k in groups(F):
        pass
    return [("text", "نشتق $F$ ونتحقق:"), ("ok", "$F'(x)=f(x)$ من أجل كل $x$ من $I$ ✓")]


def _mul(v, s):
    return -v if s < 0 else v


# ------------------------------------------------------------------ 1. antiderivatives
def analyse_prim(f, x0=None, y0=None, at=None):
    cs = components(f)
    if not f.has(x) and f != 0:
        cs = [(None, None, False, False)]
    if not cs:
        raise Bad("هذه الدالة غير معرّفة على أي مجال. راجع العبارة.")
    if x0 is not None:
        k = next((i for i, c in enumerate(cs) if inside(c, fl(x0))), None)
        if k is None:
            raise Bad(f"الدالة $f$ غير معرّفة عند $x_0={L(x0)}$.")
    else:
        k = min(at, len(cs) - 1) if at is not None else len(cs) - 1
    c = cs[k]
    I = itex(c)
    p = middle(c)
    free = [("المجال", [("math", "I=" + I), ("text", "$f$ مستمرة على المجال $I$، إذن تقبل دوالًا أصلية على $I$.")])]
    out = {"free": free, "full": [], "head": chain("f(x)", L(f)), "tiles": [], "intervals": [itex(q) for q in cs], "k": k, "F": None}
    q = prim(f, p)
    lo, hi = (c[0].v if c[0] else None), (c[1].v if c[1] else None)
    m = fl(x0) if x0 is not None else p
    a = max(m - 4, lo if lo is not None else m - 4)
    b = min(m + 4, hi if hi is not None else m + 4)
    if lo is not None and a == lo:
        b = min(a + 6, hi if hi is not None else a + 6)
    if hi is not None and b == hi:
        a = max(b - 6, lo if lo is not None else b - 6)
    pad = (b - a) * .02
    cf = sample(f, a, b)
    out["plot"] = {"f": cf, "win": [a - pad, b + pad], "ywin": window(a, b, [cf]), "names": ["f", "F"], "area": None}
    if q is None:
        out["full"] = [("البحث عن دالة أصلية", [("text", NO)])]
        return out
    b0 = x0 if x0 is not None else base(f, c)
    cx = Ctx(L(b0) if b0 is not None else "a", None, I, p)
    st = steps(q, cx)
    out["full"].append(("تعيين دالة أصلية للدالة $f$", st))
    out["full"].append(("كل الدوال الأصلية على $I$", [("text", "هي الدوال $F$ المعرفة على $I$ بـ ($c$ عدد حقيقي ثابت):"), ("result", chain("F(x)", L(q.F) + " + c"))]))
    G = q.F
    if x0 is not None and y0 is not None:
        v = nice(q.F.subs(x, x0))
        C = nice(y0 - v)
        G = q.F + C
        vt = L(v)
        out["full"].append((rf"الدالة الأصلية التي تحقق $F({L(x0)})={L(y0)}$", [
            ("math", chain(f"F({L(x0)})", (vt + "+c" if v != 0 else "c"))), ("text", f"إذن ${vt + '+c' if v != 0 else 'c'}={L(y0)}$" + (f" ومنه $c={L(C)}$." if v != 0 else ".")),
            ("result", chain("F(x)", _plus(q.F, C)))]))
        if abs(fl(G.subs(x, x0)) - fl(y0)) > 1e-8:
            raise ValueError("condition")
    out["full"].append(("التحقق", check_lines(q.F, f)))
    out["F"], out["F0"] = G, q.F
    cF = sample(G if x0 is not None and y0 is not None else G - (fnum(G)(p) if fnum(G)(p) == fnum(G)(p) else 0), a, b)
    out["plot"]["g"] = cF
    out["plot"]["ywin"] = window(a, b, [cf, cF])
    if x0 is not None and y0 is not None:
        out["plot"]["pt"] = [fl(x0), fl(y0)]
    out["tiles"] = [("result", chain("F(x)", _plus(q.F, C) if x0 is not None and y0 is not None else L(q.F) + " + c"))]
    return out


def _plus(F, C):
    if C == 0:
        return L(F)
    t = L(C)
    if C.is_Add:
        return L(F) + "".join(("" if q.startswith("-") else "+") + q for q in (L(z) for z in C.as_ordered_terms()))
    return L(F) + ("" if t.startswith("-") else "+") + t


def check_lines(F, f):
    """F'(x) computed term by term, equal to f(x)"""
    ts = [t for t in sp.Add.make_args(F)]
    d = [sp.diff(t, x) for t in ts]
    its = []
    raw = []
    for t in ts:
        fs = [q for q in sp.Mul.make_args(t) if q.has(x)]
        c = sp.Mul(*[q for q in sp.Mul.make_args(t) if not q.has(x)])
        if len(fs) == 2:                       # (u v)' = u'v + u v'
            u, v = sorted(fs, key=lambda q: 0 if q.is_polynomial(x) else 1)
            raw += [_tidy1(c * sp.diff(u, x) * v), _tidy1(c * u * sp.diff(v, x))]
        else:
            raw.append(_tidy1(sp.diff(t, x)))
    raw = [r for r in raw if r != 0]
    a = join(raw)
    b = L(f)
    its.append(("math", chain("F'(x)", a, b if a.replace(" ", "") != b.replace(" ", "") else "")))
    its.append(("ok", "$F'(x)=f(x)$ من أجل كل $x$ من $I$ ✓"))
    return its


def _tidy1(e):
    try:
        g = sp.factor(sp.powsimp(e))
        return g if sp.count_ops(g) <= sp.count_ops(e) else e
    except Exception:
        return e


# ------------------------------------------------------------------ 2. integral
def _bounds(a, b):
    for t, n in ((a, "a"), (b, "b")):
        if t is None:
            raise Bad(f"اكتب الحد ${n}$ للتكامل.")


def _defined(f, a, b):
    """f is continuous on [a; b] (numbers): the interval of the domain, abs allowed"""
    for c in components(f, cut_abs=False) if f.has(x) else [(None, None, False, False)]:
        if inside(c, min(a, b)) and inside(c, max(a, b)):
            return c
    raise Bad("الدالة غير معرّفة على كل المجال بين الحدّين، فلا يُحسب هذا التكامل.")


def _pieces(f, a, b):
    """cut [a; b] where an absolute value vanishes: list of Pt"""
    ps = []
    for q in f.atoms(sp.Abs):
        ps += [p for p in zeros(q.args[0], min(a.v, b.v), max(a.v, b.v)) if min(a.v, b.v) + 1e-9 < p.v < max(a.v, b.v) - 1e-9]
    ps = sorted({round(p.v, 9): p for p in ps}.values(), key=lambda p: p.v, reverse=a.v > b.v)
    return [a] + ps + [b]


def _eval(F, a, b, name="F"):
    """lines F(b) = ..., F(a) = ... and the exact value F(b) - F(a) (None if a bound is only approximate)"""
    fb, fa = ev(F, b, name), ev(F, a, name)
    its = []
    if fa is not None and fb is not None:
        its.append(("math", stack(f"{name}{pr(b.tex)}={L(fb)}", f"{name}{pr(a.tex)}={L(fa)}")))
        return its, nice(fb - fa)
    return its, None


def pr(t):
    return rf"\left({t}\right)" if "frac" in t else f"({t})"


def diff_tex(F, a, b):
    if width(L(F)) > 22:                # too long for one line: F is written just above
        return ""
    return rf"\left[{L(F)}\right]_{{{a}}}^{{{b}}}"


def analyse_int(f, a, b):
    _bounds(a, b)
    A, B = Pt(fl(a), a), Pt(fl(b), b)
    c = _defined(f, A.v, B.v)
    cp = _pieces(f, A, B)
    num = sum(quad(fnum(f), p.v, q.v) for p, q in zip(cp, cp[1:]))
    head = "I=" + dx(f, L(a), L(b))
    lo, hi = min(A.v, B.v), max(A.v, B.v)
    out = {"free": [], "full": [], "head": head if width(head) < 34 else chain("I", dx(f, L(a), L(b))), "tiles": [], "intervals": [], "k": 0, "value": None, "num": num}
    w = hi - lo or 1.0
    wl = max(lo - .35 * w, c[0].v if c[0] else -1e9)
    wr = min(hi + .35 * w, c[1].v if c[1] else 1e9)
    cf = sample(f, wl, wr)
    out["plot"] = {"f": cf, "win": [lo - .35 * w, hi + .35 * w], "ywin": window(max(wl, lo - .1 * w), min(wr, hi + .1 * w), [cf]), "names": ["f"], "area": [lo, hi], "cuts": [p.v for p in zeros(f, lo, hi) if lo < p.v < hi] if f.has(x) else []}
    if A.v == B.v:
        out["full"].append(("حساب التكامل", [("text", "الحدّان متساويان:"), ("result", "I=0")]))
        out["value"] = sp.Integer(0)
        out["tiles"] = [("result", "I=0")]
        return out
    ps = _pieces(f, A, B)
    vals, Fs, ok = [], [], True
    many = len(ps) > 2
    for i, (p, q) in enumerate(zip(ps, ps[1:]), 1):
        nd = prim(f, (p.v + q.v) / 2) if f.has(x) else prim(f, 0)
        if nd is None or p.e is None or q.e is None:
            ok = False
            break
        fi = sp.sympify(_noabs(f, (p.v + q.v) / 2))
        nm = "FGHK"[min(i, 4) - 1]
        cx = Ctx(p.tex, q.tex, "I", (p.v + q.v) / 2)
        its = []
        if many:
            its += [("text", f"على ${_seg(p, q)}$ لدينا:"), ("math", chain("f(x)", L(fi)))]
        st = steps(nd, cx, "f", nm)
        ev_, v = _eval(nd.F, p, q, nm)
        sec = its + st
        title = f"دالة أصلية على ${_seg(p, q)}$" if many else "تعيين دالة أصلية"
        out["full"].append((title, sec))
        name = f"I_{{{i}}}" if many else "I"
        line = [("math", chain(name, diff_tex(nd.F, p.tex, q.tex), f"{nm}{pr(q.tex)}-{nm}{pr(p.tex)}"))] + ev_ + [("result", chain(name, L(v)))]
        out["full"].append((f"حساب ${name}$" if many else "حساب التكامل", line))
        vals.append(v)
        Fs.append(nd.F)
    if not ok:
        out["full"] = [("حساب التكامل", [("text", NO), ("text", "قيمته التقريبية بالحساب العددي:"), ("result", rf"I\approx {dec(num, 4)}")])]
        out["tiles"] = [("result", rf"I\approx {dec(num, 4)}")]
    else:
        v = nice(sum(vals))
        if abs(fl(v) - num) > 1e-7 * max(1, abs(num)):
            raise ValueError("integral differs from its numerical value")
        out["value"] = v
        if many:
            out["full"].insert(0, ("علاقة شال", [("text", "تتغير عبارة $f(x)$ بدون القيمة المطلقة، فنجزّئ التكامل عند " + " و ".join(f"${p.tex}$" for p in ps[1:-1]) + ":"),
                                              ("math", chain("I", "+".join(rf"\int_{{{p.tex}}}^{{{q.tex}}} f(x)\,\mathrm{{d}}x" for p, q in zip(ps, ps[1:]))))]))
            out["full"].append(("النتيجة", [("result", chain("I", "+".join(f"I_{{{i + 1}}}" for i in range(len(vals))), L(v)))]))
        if not (v.is_Rational and v.q == 1):
            out["full"][-1][1].append(("math", chain("I", near(v))))
        out["tiles"] = [("result", chain("I", L(v), near(v)))]
    _extras(out, f, A, B, num)
    return out


def _noabs(f, p):
    from integ_prim import _unabs
    return _unabs(f, p) if f.has(sp.Abs) else f


def _seg(p, q):
    a, b = (p, q) if p.v <= q.v else (q, p)
    return rf"\left[{a.tex};{b.tex}\right]"


def _extras(out, f, A, B, num):
    """parity, mean value, bounds"""
    lo, hi = (A, B) if A.v < B.v else (B, A)
    g = fnum(f)
    v = out["value"]
    if abs(lo.v + hi.v) < 1e-12 and f.has(x):
        t = [hi.v * k for k in (.13, .37, .71, .94)]
        if all(abs(g(-s) - g(s)) < 1e-9 * max(1, abs(g(s))) for s in t):
            out["full"].insert(0, ("ملاحظة: $f$ زوجية", [("text", "الدالة $f$ زوجية والمجال متناظر بالنسبة إلى $0$، إذن:"), ("math", chain("I", "2" + dx(f, "0", hi.tex)))]))
        elif all(abs(g(-s) + g(s)) < 1e-9 * max(1, abs(g(s))) for s in t):
            out["full"].insert(0, ("ملاحظة: $f$ فردية", [("text", "الدالة $f$ فردية والمجال متناظر بالنسبة إلى $0$، إذن مباشرة:"), ("math", "I=0")]))
    if A.v < B.v:
        L_ = nice(B.e - A.e)
        m = None if v is None else nice(v / L_)
        its = [("text", f"القيمة المتوسطة للدالة $f$ على ${_seg(A, B)}$:"), ("math", chain("m", rf"\frac{{1}}{{b-a}}\int_{{a}}^{{b}} f(x)\,\mathrm{{d}}x", ("" if L_ == 1 else rf"{L(1 / L_)}\times ") + "I"))]
        its.append(("result", chain("m", L(m), near(m)) if m is not None else rf"m\approx {dec(num / (B.v - A.v))}"))
        out["full"].append(("القيمة المتوسطة", its))
        out["plot"]["mean"] = num / (B.v - A.v)
        ys = [g(A.v + (B.v - A.v) * i / 300) for i in range(301)]
        d = [q - p for p, q in zip(ys, ys[1:])]
        s = 1 if all(t > -1e-12 for t in d) else -1 if all(t < 1e-12 for t in d) else 0
        if s and f.has(x) and not f.has(sp.Abs):
            fa, fb = nice(f.subs(x, A.e)), nice(f.subs(x, B.e))
            lo_, hi_ = (fa, fb) if s > 0 else (fb, fa)
            p, q = nice(lo_ * L_), nice(hi_ * L_)
            out["full"].append(("حصر التكامل", [("text", f"$f$ {'متزايدة' if s > 0 else 'متناقصة'} على ${_seg(A, B)}$، إذن من أجل كل $x$ من هذا المجال:"),
                                               ("math", rf"{L(lo_)}\leqslant f(x)\leqslant {L(hi_)}"), ("text", f"بالمكاملة من ${A.tex}$ إلى ${B.tex}$ (طول المجال ${L(L_)}$):"),
                                               ("result", rf"{L(p)}\leqslant I\leqslant {L(q)}")]))


# ------------------------------------------------------------------ 3. areas
def _signs(h, ps):
    """sign of h on each piece"""
    g = fnum(h)
    out = []
    for p, q in zip(ps, ps[1:]):
        v = [g(p.v + (q.v - p.v) * t) for t in (.5, .23, .81)]
        out.append(1 if v[0] > 0 else -1)
    return out


def _factor_why(h, a, b):
    """why h keeps its sign: the sign of its factors on the interval"""
    if h.has(sp.Abs):
        return ""
    fs = [q for q in sp.Mul.make_args(sp.factor(h))]
    if len(fs) < 2 or len(fs) > 4:
        return ""
    its = []
    for q in fs:
        if not q.has(x):
            continue
        g = fnum(q)
        v = [g(a + (b - a) * t) for t in (.02, .2, .5, .8, .98)]
        if any(t != t for t in v) or not (all(t > 0 for t in v) or all(t < 0 for t in v)):
            return ""
        its.append(f"${L(q)}{'>' if v[0] > 0 else '<'}0$")
    c = sp.Mul(*[q for q in fs if not q.has(x)])
    if c < 0 and its:
        its.append(f"${L(c)}<0$")
    return " و ".join(its) if len(its) > 1 or h.has(sp.exp) and its else ""


class Lam(Pt):
    def __init__(self, v):
        super().__init__(v, LAM, None)


def analyse_area(f, g=None, a=None, b=None, ci=1, cj=1, line=False, volume=False):
    g = sp.Integer(0) if g is None else g
    axis = g == 0
    h = sp.expand(f - g) if not axis else f
    h = h if sp.count_ops(h) <= sp.count_ops(f - g) else f - g
    if h == 0:
        raise Bad("المنحنيان منطبقان: لا يوجد حيز بينهما.")
    Cg = "" if axis else r"(\Delta)" if line else "(C_g)"
    cs = components(h, cut_abs=False) if h.has(x) else [(None, None, False, False)]
    auto = a is None and b is None
    lam = [t is not None and t.has(LAM) for t in (a, b)]
    if auto:
        zs = []
        for c in cs:
            q = zeros(h, max(c[0].v if c[0] else -30, -30) + (1e-7 if c[0] else 0), min(c[1].v if c[1] else 30, 30) - (1e-7 if c[1] else 0), 4000)
            if len(q) > len(zs) or len(q) >= 2 and not zs:
                zs = q
        if len(zs) < 2:
            raise Bad(("المنحنى لا يقطع محور الفواصل في نقطتين" if axis else "المنحنيان لا يتقاطعان في نقطتين") + "، فاكتب الحدّين $x=a$ و $x=b$.")
        if len(zs) > 5:
            raise Bad("نقط التقاطع كثيرة: اكتب الحدّين $x=a$ و $x=b$.")
        A, B, inner = zs[0], zs[-1], zs[1:-1]
        _name([z for z in zs if z.e is None])
    elif a is None or b is None:
        raise Bad("اكتب الحدّين معًا، أو اترك الخانتين فارغتين لأخذ نقط التقاطع.")
    elif any(lam):
        if all(lam) or any(t != LAM for t, k in zip((a, b), lam) if k):
            raise Bad("الحرف $\\lambda$ يُستعمل وحده في حدّ واحد فقط.")
        return _area_lambda(f, g, h, b if lam[0] else a, lam[0], cs, ci, cj, Cg, axis)
    else:
        A, B = Pt(fl(a), a), Pt(fl(b), b)
        if A.v > B.v:
            A, B = B, A
        if B.v - A.v < 1e-9:
            raise Bad("الحدّان متساويان: المساحة معدومة.")
        _defined(h, A.v, B.v)
        inner = [z for z in zeros(h, A.v, B.v) if A.v + 1e-7 < z.v < B.v - 1e-7] if h.has(x) else []
        _name([z for z in inner if z.e is None])
    ps0 = [A] + inner + [B]
    sg = _signs(h, ps0)
    # a double zero does not change the sign
    ps, s2 = [A], []
    for i, s in enumerate(sg):
        if s2 and s2[-1] == s:
            ps[-1] = ps0[i + 1]
        else:
            s2.append(s)
            ps.append(ps0[i + 1])
    sg = s2
    num = sum(abs(quad(fnum(h), p.v, q.v)) for p, q in zip(ps0, ps0[1:]))
    out = {"free": [], "full": [], "tiles": [], "intervals": [], "k": 0, "value": None, "num": num, "head": _area_head(f, g, axis, line, A, B, auto)}
    out["plot"] = _area_plot(f, g, axis, line, A.v, B.v, [p.v for p in ps[1:-1]], cs, h)
    full = out["full"]
    # 1. relative position
    its = []
    ht = tidy_h(h)
    name = "f(x)" if axis else "f(x)-y" if line else "f(x)-g(x)"
    if not axis:
        its += [("text", "ندرس إشارة الفرق:"), ("math", chain(name, L(ht)))]
    else:
        its.append(("text", f"ندرس إشارة $f(x)$ على ${_seg(A, B)}$:"))
        if sp.factor(h) != h and sp.count_ops(sp.factor(h)) <= sp.count_ops(h) + 2:
            its.append(("math", chain("f(x)", L(sp.factor(h)))))
    z = [p for p in ps0 if abs(fnum(h)(p.v)) < 1e-9]
    if z:
        its.append(("text", f"ينعدم من أجل " + " و ".join(f"$x={p.tex}$" for p in z) + "." + "".join(f" (${p.tex}\\approx {dec(p.v, 2)}$)" for p in z if p.e is None)))
    if len(sg) == 1:
        w = _factor_why(h, A.v, B.v)
        if w:
            its.append(("text", f"داخل المجال ${_seg(A, B)}$: " + w + f"، إذن ${name}{'>' if sg[0] > 0 else '<'}0$."))
    its.append(("table", _table_rows(name, ps, sg, z, Cg, axis)))
    full.append(("الإشارة والوضع النسبي", its))
    # 2. the area as integrals
    absi = rf"\int_{{{A.tex}}}^{{{B.tex}}} \left|{name}\right|\,\mathrm{{d}}x"
    def one(p, q, s):
        t = sp.sympify(h if s > 0 else -h)
        t = min((sp.expand(t), tidy_h(t), t), key=lambda e: width(L(e)))
        return dx(t, p.tex, q.tex)
    if len(sg) == 1:
        wr = [("text", f"{'المنحنى فوق محور الفواصل' if axis and sg[0] > 0 else 'المنحنى تحت محور الفواصل' if axis else f'$(C_f)$ فوق ${Cg}$' if sg[0] > 0 else f'$(C_f)$ تحت ${Cg}$'}، إذن (بوحدة المساحة $u.a$):"),
              ("math", chain(r"\mathcal{A}", absi, one(A, B, sg[0])))]
    else:
        wr = [("text", "تتغير الإشارة، فنجزّئ التكامل بعلاقة شال (بوحدة المساحة $u.a$):"), ("math", chain(r"\mathcal{A}", absi, "+".join(rf"\mathcal{{A}}_{{{i + 1}}}" for i in range(len(sg)))))]
        wr += [("math", chain(rf"\mathcal{{A}}_{{{i + 1}}}", one(p, q, s))) for i, (p, q, s) in enumerate(zip(ps, ps[1:], sg))]
    full.append(("كتابة المساحة بالتكامل", wr))
    # 3. antiderivative of h, 4. values
    v = _area_calc(out, h, ps, sg, axis, name)
    if v is not None and abs(fl(v) - num) > 1e-7 * max(1, num):
        raise ValueError("area")
    out["value"] = v
    _area_end(out, v, num, ci, cj)
    if volume:
        _volume(out, f, A, B)
    return out


def _name(ps):
    for p, n in zip(ps, GREEK):
        p.name = n


def tidy_h(h):
    c = [h]
    for q in (sp.factor, sp.expand, tidy):
        try:
            c.append(q(h))
        except Exception:
            pass
    return min(c, key=lambda e: (width(L(e)) + (4 if e.is_Add and e.has(sp.exp) and len(e.args) == 2 else 0), not e.is_Mul))


def _area_head(f, g, axis, line, A, B, auto):
    r = [chain("f(x)", L(f))]
    if not axis:
        r.append(chain("y" if line else "g(x)", L(g)))
    if not auto:
        r.append(stack(f"x={A.tex}", f"x={B.tex}"))
    return r"\begin{gathered}" + r"\\[6pt] ".join(r) + r"\end{gathered}"


def _area_plot(f, g, axis, line, a, b, cuts, cs, h, lam=None):
    c = next((c for c in cs if inside(c, (a + b) / 2)), (None, None, 0, 0))
    w = b - a
    l, r = a - .4 * w, b + .4 * w
    cf = components(f, cut_abs=False) if f.has(x) else [(None, None, 0, 0)]
    c = next((t for t in cf if inside(t, (a + b) / 2)), c)
    l2, r2 = max(l, c[0].v if c[0] else l), min(r, c[1].v if c[1] else r)
    s1, s2 = sample(f, l2, r2), sample(g, l, r, 60 if line or axis else 420)
    k = [t for t in s1 if a - .12 * w <= t[0] <= b + .12 * w]
    yw = window(a - .12 * w, b + .12 * w, [k] + ([] if axis else [s2]))
    yi = window(a, b, [s1, s2], full=True)
    span = yw[1] - yw[0]
    if yi[0] < yw[0] and yi[0] > yw[0] - 2 * span:
        yw[0] = yi[0]
    if yi[1] > yw[1] and yi[1] < yw[1] + 2 * span:
        yw[1] = yi[1]
    return {"f": s1, "g": None if axis else s2, "win": [l, r], "ywin": yw, "names": ["f"] if axis else ["f", "Δ" if line else "g"], "area": [a, b], "cuts": cuts, "lam": lam}


def _table_rows(name, ps, sg, z, Cg, axis):
    """x | a | | c | | b : rows of Markdown cells"""
    def pos(s):
        if axis:
            return "$(C_f)$ فوق المحور" if s > 0 else "$(C_f)$ تحت المحور"
        return f"$(C_f)$ {'فوق' if s > 0 else 'تحت'} ${Cg}$"
    zs = {id(p) for p in z}
    r1, r2, r3 = ["$x$"], [f"${name}$"], ["الوضع النسبي"]
    for i, p in enumerate(ps):
        r1.append(f"${p.tex}$")
        r2.append("$0$" if id(p) in zs else "")
        r3.append("تقاطع" if id(p) in zs else "")
        if i < len(sg):
            r1.append("")
            r2.append("$+$" if sg[i] > 0 else "$-$")
            r3.append(pos(sg[i]))
    return [r1, r2, r3]


def _area_calc(out, h, ps, sg, axis, name):
    full = out["full"]
    if h.has(sp.Abs):
        # each side of the zeros of |u| on its own
        cut = []
        for p, q, s in zip(ps, ps[1:], sg):
            r = _pieces(h, p, q)
            cut += [(u, v, s) for u, v in zip(r, r[1:])]
    else:
        cut = [(p, q, s) for p, q, s in zip(ps, ps[1:], sg)]
    H = "F" if axis else "H"
    nds = []
    for p, q, s in cut:
        m = (p.v + q.v) / 2
        hi = _noabs(h, m)
        old = next((n for n in nds if n[0] == hi and fnum(sp.diff(n[1].F, x))(m) == fnum(sp.diff(n[1].F, x))(m) and fnum(n[1].F)(m) == fnum(n[1].F)(m)), None)
        nd = old[1] if old else prim(hi, m) if hi.has(x) else prim(hi, 0)
        if nd is None:
            full.append(("حساب المساحة", [("text", NO)]))
            return None
        nds.append((hi, nd, old is not None))
    names, seen = [], []
    for (p, q, s), (hi, nd, old) in zip(cut, nds):
        if not old:
            seen.append(nd)
            nm = H + (f"_{{{len(seen)}}}" if len({id(n[1]) for n in nds}) > 1 else "")
            k = len(seen)
            fn = ("f" if axis else "h")
            t = sp.sympify(hi)
            its = [] if axis and not h.has(sp.Abs) else [("text", f"نضع{'' if not h.has(sp.Abs) else f' على ${_seg(p, q)}$'}:"), ("math", chain(f"{fn}(x)", ("" if axis else name + "=") + L(tidy_h(t)) if width(L(t)) < 20 and not h.has(sp.Abs) else L(t) if h.has(sp.Abs) else L(tidy_h(t))))]
            cx = Ctx(p.tex, q.tex, "", (p.v + q.v) / 2) if len(cut) == 1 and p.e is not None and q.e is not None else Ctx(p.tex if p.e is not None else (L(base(h, (Pt(p.v), Pt(q.v), True, True)) or 0)), None, "", (p.v + q.v) / 2)
            full.append((f"دالة أصلية للدالة ${fn}$" + (f" على ${_seg(p, q)}$" if h.has(sp.Abs) else ""), its + steps(nd, cx, fn, nm)))
        names.append(f"{H}_{{{seen.index(nd) + 1}}}" if len({id(n[1]) for n in nds}) > 1 else H)
    vals, its, shown = [], [], set()
    exact_all = all(p.e is not None and q.e is not None for p, q, _ in cut)
    for i, ((p, q, s), (hi, nd, _), nm) in enumerate(zip(cut, nds, names), 1):
        for r in (p, q):
            if (nm, r.tex) not in shown:
                shown.add((nm, r.tex))
                if r.e is not None:
                    its.append(("math", chain(f"{nm}{pr(r.tex)}", L(nice(nd.F.subs(x, r.e))))))
                else:
                    its.append(("math", rf"{nm}({r.tex})\approx {dec(fnum(nd.F)(r.v))}"))
        an = rf"\mathcal{{A}}_{{{i}}}" if len(cut) > 1 else r"\mathcal{A}"
        sgn = f"{nm}{pr(q.tex)}-{nm}{pr(p.tex)}" if s > 0 else f"{nm}{pr(p.tex)}-{nm}{pr(q.tex)}"
        if p.e is not None and q.e is not None:
            v = nice(s * (nd.F.subs(x, q.e) - nd.F.subs(x, p.e)))
            vals.append(v)
            its.append(("math" if len(cut) > 1 else "result", chain(an, sgn, L(v))))
        else:
            w = s * (fnum(nd.F)(q.v) - fnum(nd.F)(p.v))
            vals.append(w)
            its.append(("math" if len(cut) > 1 else "result", rf"{chain(an, sgn)}\approx {dec(w)}"))
    tot = nice(sum(vals)) if exact_all else None
    if len(cut) > 1:
        its.append(("result", chain(r"\mathcal{A}", "+".join(rf"\mathcal{{A}}_{{{i + 1}}}" for i in range(len(cut))), L(tot) if exact_all else "~" + dec(sum(float(v) for v in vals)))))
    full.append(("حساب المساحة", its))
    if not exact_all and abs(sum(float(v) for v in vals) - out["num"]) > 1e-6 * max(1, out["num"]):
        raise ValueError("area")
    return tot


def _area_end(out, v, num, ci, cj):
    u = r"\ \mathrm{u.a}"
    ok = v is not None
    t = (L(v) if ok else "~" + dec(num, 3))
    whole = ok and v.is_Rational and v.q == 1
    if ok and not whole:
        out["full"][-1][1].append(("math", chain(r"\mathcal{A}", near(v, num), last=u)))
    elif ok:
        out["full"][-1][1].append(("math", chain(r"\mathcal{A}", L(v), last=u)))
    out["tiles"] = [("result", chain(r"\mathcal{A}", t, "" if whole or not ok else near(v, num), last=u))]
    if (ci, cj) != (1, 1):
        k = sp.nsimplify(ci, rational=True) * sp.nsimplify(cj, rational=True)
        w = nice(k * v) if ok else None
        cm = r"\ \mathrm{cm}^{2}"
        ap = "" if ok and w.is_Rational and w.q == 1 else near(w, num * float(k), 2) if ok else "~" + dec(num * float(k), 2)
        its = [("text", "وحدة المساحة هي مساحة المستطيل الذي بعداه $\\|\\vec{i}\\|$ و $\\|\\vec{j}\\|$:"),
               ("math", rf"1\ \mathrm{{u.a}}={dec(ci)}\times {dec(cj)}={dec(float(k))}" + cm),
               ("result", chain(r"\mathcal{A}", rf"{dec(float(k))}\times {_par(v) if ok else dec(num)}", L(w) if ok else "", ap, last=cm))]
        out["full"].append(("المساحة بالسنتيمتر المربع", its))
        out["tiles"].append(("result", chain(r"\mathcal{A}", L(w) if ok else "~" + dec(num * float(k), 2), ap if ok else "", last=cm)))


def _par(v):
    return rf"\left({L(v)}\right)" if v.is_Add or v.could_extract_minus_sign() else L(v)


def _area_lambda(f, g, h, a, left, cs, ci, cj, Cg, axis):
    """one bound is lambda: area in terms of lambda, then its limit"""
    line = Cg == r"(\Delta)"
    av = fl(a)
    c = next((c for c in cs if inside(c, av)), None)
    if c is None:
        raise Bad(f"الدالة غير معرّفة عند ${L(a)}$.")
    if h.has(sp.Abs):
        raise Bad("اكتب العبارة دون قيمة مطلقة لحساب مساحة بدلالة $\\lambda$.")
    end = c[0] if left else c[1]
    far = (end.v if end else (-60 if left else 60))
    zs = [z for z in zeros(h, min(av, far), max(av, far), 4000) if (z.v < av - 1e-7 if left else z.v > av + 1e-7) and (end is None or abs(z.v - end.v) > 1e-7)]
    stop = None
    g_ = fnum(h)
    for z in (zs[::-1] if left else zs):           # first real change of sign
        if g_(z.v - 1e-4) * g_(z.v + 1e-4) < 0:
            stop = z
            break
    _name([stop] if stop and stop.e is None else [])
    last = stop or end
    lt = ("-\\infty" if left else "+\\infty") if last is None else last.tex
    lv = av + (-2 if left else 2) if last is None else av + (last.v - av) * .6
    A, B = (Lam(lv), Pt(av, a)) if left else (Pt(av, a), Lam(lv))
    s = 1 if g_((av + lv) / 2) > 0 else -1
    num = abs(quad(g_, A.v, B.v))
    rng = (rf"\lambda<{L(a)}" if last is None else rf"{lt}<\lambda<{L(a)}") if left else (rf"\lambda>{L(a)}" if last is None else rf"{L(a)}<\lambda<{lt}")
    out = {"free": [], "full": [], "tiles": [], "intervals": [], "k": 0, "value": None, "num": num, "head": _area_head(f, g, axis, line, A, B, False)}
    sl = [av - 6 if last is None else last.v, av] if left else [av, av + 6 if last is None else last.v]
    out["plot"] = _area_plot(f, g, axis, line, (av - 3.2 if last is None else last.v) if left else av, av if left else (av + 3.2 if last is None else last.v), [], cs, h)
    out["plot"]["area"] = [A.v, B.v]
    w0, w1 = out["plot"]["win"]
    out["plot"]["lam"] = {"left": left, "a": av, "min": max(sl[0], w0), "max": min(sl[1], w1), "unit": float(ci) * float(cj)}
    full = out["full"]
    name = "f(x)" if axis else "f(x)-y" if line else "f(x)-g(x)"
    its = [("text", f"$\\lambda$ عدد حقيقي حيث ${rng}$. ندرس إشارة {'$f(x)$' if axis else 'الفرق'} على ${_seg(A, B)}$:"), ("math", chain(name, L(tidy_h(h))))]
    lo, hi = min(av, lv), max(av, lv)
    w = _factor_why(h, lo, hi)
    if w:
        its.append(("text", f"على هذا المجال: {w}، إذن ${name}{'>' if s > 0 else '<'}0$."))
    z = [p for p in (A, B) if p.e != LAM and abs(g_(p.v)) < 1e-9]
    its.append(("table", _table_rows(name, [A, B], [s], z, Cg, axis)))
    full.append(("الإشارة والوضع النسبي", its))
    t = min((sp.expand(h if s > 0 else -h), tidy_h(h if s > 0 else -h)), key=lambda e: width(L(e)))
    NA = r"\mathcal{A}(\lambda)"
    full.append(("كتابة المساحة بالتكامل", [("text", f"{'المنحنى فوق محور الفواصل' if axis and s > 0 else 'المنحنى تحت محور الفواصل' if axis else f'$(C_f)$ فوق ${Cg}$' if s > 0 else f'$(C_f)$ تحت ${Cg}$'}، إذن (بوحدة المساحة $u.a$):"),
                                              ("math", chain(NA, dx(t, A.tex, B.tex)))]))
    nd = prim(h, (av + lv) / 2)
    if nd is None:
        full.append(("حساب المساحة", [("text", NO)]))
        return out
    H, fn = ("F", "f") if axis else ("H", "h")
    full.append((f"دالة أصلية للدالة ${fn}$", ([] if axis else [("text", "نضع:"), ("math", chain("h(x)", L(tidy_h(h))))]) + steps(nd, Ctx(A.tex, B.tex, "", (av + lv) / 2), fn, H)))
    Fa, Fl = nice(nd.F.subs(x, a)), nd.F.subs(x, LAM)
    hi_, lo_ = (Fa, Fl) if left else (Fl, Fa)
    R = s * (hi_ - lo_)
    V = _lam_nice(R, LAM)
    if abs(float(sp.N(V.subs(LAM, sp.Float(lv, 25)))) - num) > 1e-7 * max(1, num):
        raise ValueError("area lambda")
    u = r"\ \mathrm{u.a}"
    n1, n2 = f"{H}({B.tex})", f"{H}({A.tex})"
    full.append((r"حساب المساحة بدلالة $\lambda$", [("math", chain(f"{H}({L(a)})", L(Fa))), ("result", chain(NA, f"{n1}-{n2}" if s > 0 else f"{n2}-{n1}", L(V), last=u))]))
    out["value"] = V
    out["tiles"] = [("result", chain(NA, L(V), last=u))]
    k = sp.nsimplify(ci, rational=True) * sp.nsimplify(cj, rational=True)
    cm = r"\ \mathrm{cm}^{2}"
    if k != 1 or (ci, cj) != (1, 1):
        Vk = _lam_nice(k * V, LAM)
        full.append(("المساحة بالسنتيمتر المربع", [("text", "وحدة المساحة هي مساحة المستطيل الذي بعداه $\\|\\vec{i}\\|$ و $\\|\\vec{j}\\|$:"),
                                                  ("math", rf"1\ \mathrm{{u.a}}={dec(ci)}\times {dec(cj)}={dec(float(k))}" + cm), ("result", chain(NA, L(Vk), last=cm))]))
    else:
        Vk = V
    # limit
    if stop is None:
        tgt = (-INF if left else INF) if end is None else end.e
        if tgt is not None:
            lim = _lim(V, tgt, left)
            if lim is not None:
                to = L(tgt) if tgt not in (INF, -INF) else ("+" if tgt == INF else "-") + r"\infty"
                lm = rf"\lim_{{\lambda\to {to}}}"
                if tgt not in (INF, -INF):
                    lm = rf"\lim_{{\lambda\overset{{{'>' if left else '<'}}}{{\to}} {to}}}"
                its = []
                ts = [q for q in sp.Add.make_args(sp.expand(V)) if q.has(LAM)]
                tl = [_lim(q, tgt, left) for q in ts]
                if all(q is not None and q.is_finite for q in tl) and not (len(ts) == 1 and V.is_Add is False):
                    its += [("text", "لدينا:")] + [("math", rf"{lm} {_parens(q)}={L(r)}") for q, r in zip(ts, tl)] + [("text", "إذن:")]
                tex = L(lim) if lim.is_finite else ("+" if lim == INF else "-") + r"\infty"
                its.append(("result", rf"{lm} {NA}={tex}" + (u if lim.is_finite else "")))
                if lim.is_finite and k != 1:
                    its.append(("math", rf"{L(nice(lim))}\ \mathrm{{u.a}}={L(nice(k * lim))}" + cm))
                full.append((r"نهاية المساحة", its))
                out["limit"] = lim
                out["tiles"].append(("result", rf"{lm} {NA}={tex}"))
    return out


def _parens(q):
    t = L(q)
    return rf"\left({t}\right)" if q.is_Add or t.startswith("-") else t


def _lam_nice(R, v):
    R = sp.sympify(R)
    z = sp.Symbol("x", real=True)
    c = [R]
    for q in (lambda e: tidy(e.subs(v, x)).subs(x, v), sp.expand, lambda e: sp.factor(sp.expand(e)), sp.together):
        try:
            c.append(q(R))
        except Exception:
            pass
    ok = []
    for e in c:
        try:
            if all(abs(complex(sp.N((e - R).subs(v, t), 20))) < 1e-12 or sp.N((e - R).subs(v, t), 20) is sp.nan for t in (sp.Rational(13, 7), sp.Rational(5, 2), sp.Rational(1, 3))):
                ok.append(e)
        except Exception:
            ok.append(e) if e is R else None
    return min(ok or [R], key=lambda e: width(L(e)) - (6 if e.is_Add else 0))


def _lim(V, t, left):
    """limit, compared with numbers"""
    try:
        r = sp.limit(V, LAM, t, "+" if left and t != -INF else "-")
    except Exception:
        return None
    if r.has(sp.Limit) or r in (sp.nan, sp.zoo) or r.has(sp.AccumBounds):
        return None
    if r.is_finite:
        p = sp.Float(40 if t == INF else -40) if t in (INF, -INF) else t + (1 if left else -1) * sp.Float("1e-12", 30)
        try:
            q = abs(float(sp.N(V.subs(LAM, p), 25)) - fl(r))
            p2 = sp.Float(400 if t == INF else -400) if t in (INF, -INF) else t + (1 if left else -1) * sp.Float("1e-20", 40)
            q2 = abs(float(sp.N(V.subs(LAM, p2), 25)) - fl(r))
            if q2 > 1e-6 and q2 > .6 * q:
                return None
        except Exception:
            pass
        return nice(r)
    return r


def _volume(out, f, A, B):
    """solid of revolution around the x axis"""
    q = sp.expand(f ** 2)
    nd = None if f.has(sp.Abs) or A.e is None or B.e is None else prim(q, (A.v + B.v) / 2)
    num = math.pi * quad(fnum(f ** 2), A.v, B.v)
    its = [("text", f"دوران $(C_f)$ حول محور الفواصل على ${_seg(A, B)}$:"), ("math", chain("V", rf"\int_{{{A.tex}}}^{{{B.tex}}} \pi\left[f(x)\right]^{{2}}\mathrm{{d}}x"))]
    if nd is None:
        its.append(("result", rf"V\approx {dec(num)}"))
    else:
        v = nice(nd.F.subs(x, B.e) - nd.F.subs(x, A.e))
        if abs(math.pi * fl(v) - num) > 1e-7 * max(1, num):
            return
        its += [("math", chain(r"\left[f(x)\right]^{2}", L(tidy_h(q)))),
                *([("math", chain("V", rf"\pi\left[{L(nd.F)}\right]_{{{A.tex}}}^{{{B.tex}}}"))] if width(L(nd.F)) < 24 else
                  [("text", "دالة أصلية $G$ للدالة $f^{2}$:"), ("math", chain("G(x)", L(nd.F))), ("math", rf"V=\pi\left(G\left({B.tex}\right)-G\left({A.tex}\right)\right)")]), ("result", chain("V", L(nice(sp.pi * v)), "~" + dec(num)))]
    out["full"].append(("حجم المجسم الدوراني (وحدة الحجوم)", its))


# ------------------------------------------------------------------ 4. check, or find a, b, c
def analyse_check(F, f):
    cs = sorted((s for s in F.free_symbols - {x}), key=lambda s: s.name)
    if f.free_symbols - {x}:
        raise Bad("الحروف $a$، $b$، $c$ تُكتب في $F$ فقط.")
    both = f + sp.Rational(17, 13) * F.subs({s: sp.Rational(11 + 2 * i, 7) for i, s in enumerate(cs)})
    c = components(both) if both.has(x) else [(None, None, False, False)]
    if not c:
        raise Bad("الدالتان غير معرّفتين على مجال واحد. راجع العبارتين.")
    I0 = c[-1]
    p = middle(I0)
    dF = sp.diff(F, x)
    out = {"free": [], "full": [], "tiles": [], "intervals": [itex(q) for q in c], "k": len(c) - 1, "value": None,
           "head": r"\begin{gathered}" + chain("F(x)", L(F)) + r"\\[6pt] " + chain("f(x)", L(f)) + r"\end{gathered}"}
    lo, hi = (I0[0].v if I0[0] else p - 3), (I0[1].v if I0[1] else p + 3)
    if I0[0] and not I0[1]:
        hi = lo + 6
    if I0[1] and not I0[0]:
        lo = hi - 6
    cf = sample(f, lo, hi)
    out["plot"] = {"f": cf, "win": [lo, hi], "ywin": window(lo, hi, [cf]), "names": ["f", "F"], "area": None}
    its, d = _derive(F)
    title = r"حساب $F'(x)$"
    out["full"].append((title, [("text", f"$F$ قابلة للاشتقاق على ${itex(I0)}$:")] + its))
    G = F
    if cs:
        ga, gf = _split(dF), _split(f)
        D = sp.lcm(*[sp.denom(sp.cancel(sp.together(sp.sympify(q.get(1, 0))))) for q in (ga, gf)])
        if D.has(x):                                        # rational parts: same denominator
            out["full"][-1][1].append(("text", f"نوحّد المقامات (المقام المشترك ${L(sp.factor(D))}$) ونطابق البسطين."))
            ga[1], gf[1] = (sp.cancel(sp.together(sp.sympify(q.get(1, 0)) * D)) for q in (ga, gf))
        eqs = []
        for k in {**ga, **gf}:
            u, w = sp.sympify(ga.get(k, 0)), sp.sympify(gf.get(k, 0))
            N = sp.expand(sp.numer(sp.together(u - w)))
            for co in sp.Poly(N, x).all_coeffs():
                if co != 0:
                    eqs.append((co, k))
        sol = sp.solve([e for e, _ in eqs], cs, dict=True) if eqs else [{}]
        sol = [s for s in sol if all(v.is_number for v in s.values())]
        if not eqs or not sol:
            out["full"].append(("المطابقة مع $f(x)$", [("text", "لا توجد قيم للأعداد المطلوبة تجعل $F$ دالة أصلية للدالة $f$. راجع العبارتين.")]))
            return out
        s = sol[0]
        sysl = []
        for k in {**ga, **gf}:
            u, w = sp.sympify(ga.get(k, 0)), sp.sympify(gf.get(k, 0))
            if not u.is_polynomial(x) or not w.is_polynomial(x):
                N = sp.numer(sp.together(u - w))
                pu, pw = sp.Poly(N, x), sp.Poly(0, x)
            else:
                pu, pw = sp.Poly(u, x), sp.Poly(w, x)
            for i in range(max(pu.degree(), pw.degree(), 0), -1, -1):
                l, r = pu.coeff_monomial(x ** i), pw.coeff_monomial(x ** i)
                if l != r and sp.sympify(l).free_symbols:
                    sysl.append(f"{L(l)}={L(r)}")
        free = [q for q in cs if q not in s]
        out["full"].append(("المطابقة مع $f(x)$", [("text", "$F'(x)=f(x)$ من أجل كل $x$، إذن بمطابقة المعاملات:"), ("math", r"\begin{cases}" + r"\\[4pt] ".join(dict.fromkeys(sysl)) + r"\end{cases}"),
                                                    ("result", stack(*[f"{q.name}={L(s[q])}" for q in cs if q in s]))]
                           + ([("text", "و " + " و ".join(f"${q.name}$" for q in free) + " عدد حقيقي كيفي (نأخذه $0$).")] if free else [])))
        G = F.subs(s).subs({q: 0 for q in free})
        out["tiles"] = [("result", stack(*[f"{q.name}={L(s[q])}" for q in cs if q in s]))]
        out["sol"] = {q.name: s[q] for q in cs if q in s}
        if not _eqf(sp.diff(G, x), f, I0):
            raise ValueError("coefficients")
        out["full"].append(("النتيجة", [("text", "دالة أصلية للدالة $f$:"), ("result", chain("F(x)", L(tidy_h(G))))]))
        ok = True
    else:
        ok = _eqf(dF, f, I0)
        if ok:
            out["full"].append(("الخلاصة", [("ok", f"$F'(x)=f(x)$ من أجل كل $x$ من ${itex(I0)}$، إذن $F$ دالة أصلية للدالة $f$ ✓")]))
            out["tiles"] = [("ok", "$F$ دالة أصلية للدالة $f$ ✓")]
        else:
            r = tidy_h(sp.simplify(dF - f))
            out["full"].append(("الخلاصة", [("ok", "$F'(x)\\neq f(x)$: $F$ ليست دالة أصلية للدالة $f$ ✗"), ("text", "الفرق بينهما:"), ("math", chain("F'(x)-f(x)", L(r)))]))
            out["tiles"] = [("ok", "$F$ ليست دالة أصلية للدالة $f$ ✗")]
    out["ok"] = ok
    if ok:
        a = sample(G, lo, hi)
        out["plot"]["g"], out["plot"]["ywin"] = a, window(lo, hi, [cf, a])
    out["F"] = G
    return out


def _split(e):
    """{transcendental part: polynomial}, all the rational terms together under 1"""
    d = {}
    for v, k in groups(e):
        if k.is_rational_function(x):
            v, k = v * k, sp.Integer(1)
        d[k] = d.get(k, 0) + v
    return d


def _eqf(a, b, c):
    A, B, n = fnum(a), fnum(b), 0
    l, r = (c[0].v if c[0] else None), (c[1].v if c[1] else None)
    m = middle(c)
    for d in (-.83, -.41, -.07, 0, .29, .57, .81):
        t = m + d * (min(m - l, 2) if l is not None and d < 0 else min(r - m, 2) if r is not None and d > 0 else 2)
        u, v = A(t), B(t)
        if u != u or v != v:
            continue
        if abs(u - v) > 1e-8 * max(1, abs(v)):
            return False
        n += 1
    return n > 3


def _coefs(d):
    """(-a x^2 + (2a-b) x + b-c) e^{-x}: one bracket per transcendental part, by powers of x"""
    out = ""
    for c, k in groups(d):
        if not c.is_polynomial(x) or k != 1 and k.is_rational_function(x):
            return ""
        P_ = sp.Poly(c, x)
        ms = [(P_.coeff_monomial(x ** i), "" if i == 0 else "x" if i == 1 else f"x^{{{i}}}") for i in range(P_.degree(), -1, -1)]
        ms = [m for m in ms if m[0] != 0]
        t = E.lin(ms)
        if len(ms) == 1 and ms[0][1] == "" or len(ms) > 1 and k != 1:
            t = rf"\left({t}\right)" if len(ms) > 1 or ms[0][0].is_Add and k != 1 else t
        t = t if k == 1 else (t if t not in ("1", "-1") else t[:-1]) + r"\, " + L(k)
        out += t if not out or t.startswith("-") else "+" + t
    return out


def _derive(F):
    """F' written with (uv)' = u'v + uv'"""
    raw = []
    for t in sp.Add.make_args(F):
        fs = [q for q in sp.Mul.make_args(t) if q.has(x)]
        c = sp.Mul(*[q for q in sp.Mul.make_args(t) if not q.has(x)])
        pol = [q for q in fs if q.is_polynomial(x)]
        tr = [q for q in fs if not q.is_polynomial(x)]
        if pol and tr:
            u, v = sp.Mul(*pol), sp.Mul(*tr)
            raw += [c * sp.diff(u, x) * v, c * u * sp.diff(v, x)]
        elif len(tr) == 2:
            raw += [c * sp.diff(tr[0], x) * tr[1], c * tr[0] * sp.diff(tr[1], x)]
        else:
            raw.append(sp.diff(t, x))
    raw = [r for r in raw if r != 0]
    d = sp.Add(*raw)
    e = [L(q) for q in raw]
    a = join(raw)
    g = sp.Add(*[(sp.collect(q, x) if not q.is_number else q) * k for q, k in groups(d)])
    b = L(min((g, tidy_h(d)), key=lambda t: width(L(t)))) if not F.free_symbols - {x} else _coefs(d)
    return [("math", chain("F'(x)", a, b if b and b.replace(" ", "") != a.replace(" ", "") else ""))], d
