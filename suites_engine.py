# -*- coding: utf-8 -*-
"""Numerical sequences, 3AS programme (teacher 2026-12-16): the maths only, no screen.

analyse_rec(f, u0)  : u_{n+1} = f(u_n)  (f may also contain n: a*u_n + b*n + c)
analyse_exp(g)      : u_n = g(n)
analyse_known(...)  : arithmetic / geometric sequence from two data
Each returns {'free': [...], 'full': [...], 'terms': [...], ...}; a section is (title, [(kind, content)]), kind = text (Arabic,
maths between $), math (LaTeX), result (LaTeX, coloured), ok (Arabic conclusion). The method is the one of the teacher's summary
(documents/3as/suites): fixed points, variations of f, induction, u_{n+1}-u_n, convergence, auxiliary sequence, general term, sum.
Every closed form is compared with the terms computed one by one before it is shown (_same)."""
import math
import re

import sympy as sp

import mathguard
import typed
import suites_chain as _chain
from sympy.printing.latex import LatexPrinter
from sympy.parsing.sympy_parser import implicit_multiplication_application, parse_expr, rationalize, standard_transformations

x, n = sp.Symbol("x", real=True), sp.Symbol("n", integer=True, nonnegative=True)
U = sp.Symbol("u_{n}", real=True)
W = sp.Symbol("u_{n+1}", real=True)            # allowed in v_n = h(u_n, u_{n+1}, n) only
LIM = r"\lim_{n\to+\infty} "
ALL = "من أجل كل عدد طبيعي $n$"


class Bad(ValueError):
    """message for the pupil"""


# ------------------------------------------------------------------ input
_FUN = {"ln": sp.log, "log": sp.log, "exp": sp.exp, "sqrt": sp.sqrt, "abs": sp.Abs, "cbrt": lambda a: sp.Pow(a, sp.Rational(1, 3)),
        "cos": sp.cos, "sin": sp.sin}


def parse(text, names=("x",), extra=None):
    """pupil's text -> SymPy expression; only numbers, the given letters, e, pi and the usual functions
    extra: {letters: symbol} (terms u_0, u_1... of a system)"""
    s = typed.chars(text)
    if "w" in names:
        s = re.sub(r"u_?\s*[({]\s*n\s*\+\s*1\s*[)}]", " w ", s)
    s = re.sub(r"u_?\s*(?:\(\s*n\s*\)|\{\s*n\s*\}|n(?![a-z]))", " x ", s.replace("−", "-").replace("×", "*").replace("÷", "/"))
    if not extra:
        s = typed.tidy(typed.power_e(s), names)
    s = re.sub(r"(?<=\d),(?=\d)", ".", s).replace("^", "**").strip()
    if not s:
        raise Bad("اكتب العبارة أولًا.")
    if len(s) > 160 or not re.fullmatch(r"[0-9a-zA-Z+\-*/().\s]*", s) or re.search(r"\d{8,}|\*\*\s*\(?\s*\d{3,}|\*\*\s*(\w+|\([^()]*\))\s*\*\*", s):
        raise Bad("عبارة غير مقبولة: استعمل أعدادًا عادية والدوال ln و e و √ فقط.")
    s = re.sub(r"(?<![a-zA-Z])(ln|log|exp|sqrt|abs|cbrt|cos|sin)\s*(?=\()", r" \1", s)
    loc = {"e": sp.E, "pi": sp.pi, **_FUN}
    for nm in names:
        loc[nm] = {"x": x, "n": n, "w": W}[nm]
    loc.update(extra or {})
    ws = "|".join(["x", "n", "e", "pi", "w"] + list(extra or {}))
    for w in re.findall(r"[a-zA-Z]+", s):
        if w not in loc:
            raise Bad(f"الرمز «{w}» غير مقبول هنا.")
    s = re.sub(rf"([0-9)]|\b(?:{ws})\b)\s+(?=[0-9a-zA-Z(])", r"\1*", s)
    s = re.sub(r"([0-9)])(?=[a-zA-Z(])", r"\1*", s)
    s = re.sub(rf"\b({ws})\s*(?=\()", r"\1*", s)
    s = re.sub(r"\b(xn|nx)\b", "x*n", s)
    how = standard_transformations + (rationalize, implicit_multiplication_application)
    try:
        mathguard.check(s, loc, None, how)
    except mathguard.TooBig:
        raise Bad("في العبارة عدد أو أس كبير جدًّا.")
    try:
        r = parse_expr(s, local_dict=loc, transformations=how)
        r = sp.sympify(r)
    except Exception:
        shown = re.sub(r"[`<>]", "", str(text or ""))[:60]          # what was read, so a pupil (or the teacher) sees the mistake
        raise Bad("لم أفهم العبارة. راجع الأقواس والعمليات." + (f" قرأتُ: `{shown}`" if shown else ""))
    if r.has(sp.zoo, sp.nan, sp.oo) or r.free_symbols - {x, n, W, *(extra or {}).values()}:
        raise Bad("عبارة غير معرّفة.")
    if any(q.exp.free_symbols and q.base.free_symbols for q in r.atoms(sp.Pow)):
        raise Bad("عبارة من الشكل $a^b$ بمتغير في الأساس والأس معًا: خارج البرنامج.")
    return r


# ------------------------------------------------------------------ writing
class _Tex(LatexPrinter):
    """e - 1 instead of -1 + e, and \\ln 2 instead of \\ln{(2)}"""

    def _as_ordered_terms(self, expr, order=None):
        ts = super()._as_ordered_terms(expr, order=order)
        if len(ts) == 2 and ts[0].could_extract_minus_sign() and not ts[1].could_extract_minus_sign():
            ts = ts[::-1]
        return ts

    def _print_log(self, expr, exp=None):
        a = expr.args[0]
        t = r"\ln " + self._print(a) if (a.is_Integer and a > 0) or (a.is_Symbol and "\\" not in a.name and " " not in a.name) else rf"\ln\left({self._print(a)}\right)"
        return t if exp is None else rf"\left({t}\right)^{{{exp}}}"

    def _trig(self, nm, expr, exp):
        a = expr.args[0]
        t = self._print(a)
        e = "" if exp is None else f"^{{{exp}}}"
        return rf"\{nm}{e} {t}" if a.is_Symbol and "\\" not in a.name else rf"\{nm}{e}\left({t}\right)"

    def _print_sin(self, expr, exp=None):
        return self._trig("sin", expr, exp)

    def _print_cos(self, expr, exp=None):
        return self._trig("cos", expr, exp)


_TEX = _Tex({"ln_notation": True})
_TEX._settings["mul_symbol_latex_numbers"] = r" \times "


def L(e):
    return _TEX.doprint(sp.sympify(e))


def dec(v, nd=3):
    v = float(v) * (1 + 1e-12)          # 0,0625 -> 0,063
    if abs(v) >= 1e6:
        k = int(math.floor(math.log10(abs(v))))
        return (("%.2f" % (v / 10 ** k)).rstrip("0").rstrip(".") + r"\times 10^{%d}" % k).replace(".", "{,}")
    s = ("%.*f" % (nd, v)).rstrip("0").rstrip(".")
    return (s if s not in ("-0", "") else "0").replace(".", "{,}")


def short(e):
    """exact value if it is short, else its decimal value: (latex, is_exact)"""
    try:
        if e.is_Rational:
            return (L(e), True) if max(abs(e.p), e.q) < 10 ** 5 else (dec(e), False)
        if sp.count_ops(e) <= 6 and not e.has(sp.Float):
            return L(e), True
    except Exception:
        pass
    return dec(e), False


def eq(e):
    s, ok = short(e)
    return ("= " if ok else r"\approx ") + s


def lin(parts):
    """[(coef, 'body')] -> 'a body + b body - c', coefficients 1 dropped"""
    out = ""
    for c, body in parts:
        c = sp.sympify(c)
        if c == 0:
            continue
        neg = c.could_extract_minus_sign()
        a = -c if neg else c
        k, lg = a.as_coeff_Mul()
        if body and lg.func == sp.log and not body[0].isdigit():            # n ln 2, not ln 2 n
            out += ("-" if neg else "+" if out else "") + ("" if k == 1 else L(k) + r"\,") + body + r"\," + L(lg)
            continue
        t = L(a) if not body else body if a == 1 else (rf"\left({L(a)}\right)" if a.is_Add else L(a)) + r"\," + body
        if body and a != 1 and a.is_number and (body[0].isdigit() or (body.startswith(r"\left(") and not body.endswith(r"\right)"))):
            t = (rf"\left({L(a)}\right)" if a.is_Add else L(a)) + r"\times " + body
        out += ("-" if neg else "+" if out else "") + t
    return out or "0"


def powl(q, ex="n"):
    q = sp.sympify(q)
    if isinstance(q, sp.exp) and q.exp.is_Integer:       # (e^{-1})^n -> e^{-n}
        k, m = int(q.exp), ex if len(ex) == 1 else f"({ex})"
        return "e^{" + ("-" if k < 0 else "") + (str(abs(k)) if abs(k) != 1 else "") + m + "}"
    return (L(q) if (q.is_Integer and q > 0) or q == sp.E else rf"\left({L(q)}\right)") + "^{" + ex + "}"


def _geo_term(u0, r, p, ix):
    """u_n = u_p q^(n-p); powers of e are joined: e^{2} e^{-n} = e^{2-n} (teacher 2026-12-21)"""
    line = f"u_{{n}}={lin([(u0, powl(r, ix.ex))])}"
    a, k = (sp.log(sp.powsimp(v)) if v.is_positive and sp.powsimp(v).func == sp.exp else None for v in (sp.sympify(u0), sp.sympify(r)))
    if u0 == sp.E:
        a = sp.Integer(1)
    if r == sp.E:
        k = sp.Integer(1)
    if a is None or k is None or not (a.is_Rational and k.is_Rational):
        return [("result", line)]
    return [("math", line), ("result", "u_{n}=e^{" + L(sp.expand(a + k * (n - p))) + "}")]


class Ix:
    """a sequence whose first term is u_s (s = 0 or 1): power n - s, number of terms n + 1 - s"""
    def __init__(self, s=0):
        self.s, self.e, self.c = s, n - s, n + 1 - s
        self.ex, self.cx = ("n", "n+1") if s == 0 else ("n-1", "n")
        self.cnt = r"\left(n+1\right)" if s == 0 else "n"
        self.all = _rank(s)
        self.sum = f"$S_n=u_{s}+u_{s + 1}+\\cdots+u_n$"


def par(e):
    e = sp.sympify(e)
    return rf"\left({L(e)}\right)" if e.is_Add or e.could_extract_minus_sign() else L(e)


def at(f, name="u_{n}"):
    return L(f.subs(x, sp.Symbol(name, real=True)))


def num(e):
    v = complex(sp.N(e, 30))
    if abs(v.imag) > 1e-12 or not math.isfinite(v.real):
        raise ValueError("not real")
    return v.real


def ival(a, b, la=None, lb=None):
    la, lb = la or L(a), lb or L(b)
    return (r"\left]-\infty" if a == -sp.oo else rf"\left[{la}") + ";" + (r"+\infty\right[" if b == sp.oo else rf"{lb}\right]")


# ------------------------------------------------------------------ terms
def terms_rec(f, u0, N=40, s=0):
    """exact as long as it stays short, then 40-digit numbers"""
    out, u, k = [sp.nsimplify(u0) if u0.has(sp.Float) else u0], u0, s
    while len(out) <= N:
        try:
            v = f.subs({x: u, n: k})
            if v.has(sp.zoo, sp.nan, sp.oo):
                break
            if not v.has(sp.Float):
                w = sp.expand(v ** 2) if v.is_Pow or (v.is_Mul and not v.has(sp.exp, sp.log)) else None
                if w is not None and w.is_Rational and w >= 0:          # square roots: quick way
                    v = sp.sqrt(w) * (-1 if num(v) < 0 else 1)
                else:
                    v = sp.simplify(v) if sp.count_ops(v) < 40 else v
                if sp.count_ops(v) > 12 or (v.is_Rational and max(abs(v.p), v.q) > 10 ** 12):
                    v = sp.N(v, 40)
            else:
                v = sp.N(v, 40)
            if abs(num(v)) > 1e60:
                break
        except Exception:
            break
        out.append(v)
        u, k = v, k + 1
    return out


def _same(expr, terms, s=0):
    """closed form against the computed terms (the first one is u_s)"""
    for k, t in enumerate(terms[:9], s):
        a, b = num(expr.subs(n, k)), num(t)
        if abs(a - b) > 1e-8 * max(1.0, abs(b)):
            return False
    return True


# ------------------------------------------------------------------ fixed points
class Fix:
    def __init__(self, e, v, name=None):
        self.e, self.v, self.name = e, v, name

    @property
    def tex(self):
        if self.name:
            return self.name
        a, b = L(self.e), L(sp.together(self.e))                # (1+√5)/2 rather than 1/2 + √5/2
        return b if len(b) < len(a) else a


def _fnum(f):
    g = sp.lambdify(x, f, "math")

    def h(t):
        try:
            v = g(t)
            return float(v) if not isinstance(v, complex) and math.isfinite(v) else math.nan
        except Exception:
            return math.nan
    return h


def fixed_points(f, c=0.0):
    """real solutions of f(x) = x: exact when SymPy finds a short form, else numeric with a Greek name"""
    h = _fnum(f - x)
    exact = []
    try:
        num_ = sp.numer(sp.together(f - x))
        sol = sp.solve(num_, x) if num_.is_polynomial(x) else sp.solve(sp.Eq(f, x), x)
        for s in sol:
            try:
                v = num(s)
            except Exception:
                continue
            if abs(h(v)) < 1e-9 and not s.has(sp.LambertW) and sp.count_ops(s) <= 14:
                exact.append(Fix(sp.radsimp(sp.simplify(s)), v))
    except Exception:
        pass
    pts = [c + 60 * ((i / 6000) ** 3 if i >= 0 else -((-i / 6000) ** 3)) for i in range(-6000, 6001)]
    found, pa, ya = [], None, None
    for t in pts:
        y = h(t)
        if pa is not None and not math.isnan(y) and not math.isnan(ya):
            if y == 0:
                found.append(t)
            elif ya * y < 0:
                a, b, fa = pa, t, ya
                for _ in range(80):
                    m = (a + b) / 2
                    fm = h(m)
                    if math.isnan(fm):
                        break
                    if fa * fm <= 0:
                        b = m
                    else:
                        a, fa = m, fm
                if abs(h((a + b) / 2)) < 1e-7:
                    found.append((a + b) / 2)
        pa, ya = t, y
    greek = [r"\alpha", r"\beta", r"\gamma", r"\delta"]
    for v in found:
        if not any(abs(v - q.v) < 1e-6 * max(1, abs(v)) for q in exact):
            exact.append(Fix(sp.Float(v, 20), v, greek[min(3, sum(1 for q in exact if q.name))]))
    return sorted(exact, key=lambda q: q.v)


def mono(f, a, b):
    """+1 increasing, -1 decreasing, 0 neither, None undefined; b or a may be infinite"""
    h, d = _fnum(f), _fnum(sp.diff(f, x))
    if b == math.inf:
        pts = [a + (10 ** (i / 50) - 1) / 1000 for i in range(0, 401)]
    elif a == -math.inf:
        pts = [b - (10 ** (i / 50) - 1) / 1000 for i in range(0, 401)]
    else:
        pts = [a + (b - a) * i / 1200 for i in range(1201)]
    ys = [h(t) for t in pts]
    if math.inf in (abs(a), abs(b)):        # e^x overflows far away: keep the part that can be computed
        while len(ys) > 120 and math.isnan(ys[-1]):
            ys.pop()
            pts.pop()
    if any(math.isnan(y) for y in ys):
        return None
    ds = [d(t) for t in pts[1:-1]]
    ds = [t for t in ds if not math.isnan(t)]
    tol = 1e-12
    up, down = all(p <= q + tol for p, q in zip(ys, ys[1:])), all(p >= q - tol for p, q in zip(ys, ys[1:]))
    if up and all(t > -tol for t in ds):
        return 1
    if down and all(t < tol for t in ds):
        return -1
    return 0


# ------------------------------------------------------------------ u_{n+1} = f(u_n)
def _affine(f):
    p = sp.Poly(f, x) if f.is_polynomial(x) else None
    return (p.coeff_monomial(x), p.coeff_monomial(1)) if p is not None and p.degree() <= 1 else None


def _homo(f):
    a_, b_ = sp.fraction(sp.cancel(sp.together(f)))
    if not (a_.is_polynomial(x) and b_.is_polynomial(x)):
        return None
    P, Q = sp.Poly(a_, x), sp.Poly(b_, x)
    if P.degree() > 1 or Q.degree() != 1:
        return None
    a, b, c, d = P.coeff_monomial(x), P.coeff_monomial(1), Q.coeff_monomial(x), Q.coeff_monomial(1)
    return (a, b, c, d) if sp.simplify(a * d - b * c) != 0 else None


def _first_terms(ts, p=0, k=5):
    out = [("math", rf"u_{{{p + i}}} {eq(t)}" + ("" if short(t)[1] and (t.is_Integer) or not short(t)[1] else rf" {'=' if t.is_Rational and (t * 1000).is_Integer else chr(92) + 'approx'} {dec(t)}"))
           for i, t in enumerate(ts[:k])]
    return out


def _derivative(f, I, s):
    aff, hom = _affine(f), _homo(f)
    d = sp.factor(sp.simplify(sp.diff(f, x)))
    if hom:
        a, b, c, e = hom
        d = sp.simplify(a * e - b * c) / (c * x + e) ** 2
    sg = ">0" if s > 0 else "<0"
    if not aff and any(abs(_fnum(d)(t)) < 1e-9 for t in (I[0], I[1]) if math.isfinite(t)):
        sg = r"\geqslant 0" if s > 0 else r"\leqslant 0"
    return [("text", f"الدالة $f$ قابلة للاشتقاق على $I={I[2]}$:"), ("math", rf"f'(x)={L(d)}"),
            ("ok", f"من أجل كل $x$ من $I$: $f'(x){sg}$، إذن $f$ {'متزايدة' if s > 0 else 'متناقصة'} تمامًا على $I$.")]


def _sign_of_difference(f, a, b, fix, up):
    """u_{n+1}-u_n as a product whose sign is clear, or None"""
    N, D = sp.fraction(sp.together(f - x))
    if not (N.is_polynomial(x) and D.is_polynomial(x)):
        return None
    N, D = sp.expand(N), sp.expand(D)
    P = sp.Poly(N, x)
    if P.degree() < 1 or P.degree() > 3:
        return None
    if _fnum(D)(a if math.isfinite(a) else b) < 0:
        N, D, P = -N, -D, sp.Poly(-N, x)
    rs = sp.roots(P)
    rs = [(r, m) for r, m in rs.items()]
    if sum(m for _, m in rs) != P.degree() or any(abs(complex(sp.N(r)).imag) > 1e-12 or sp.count_ops(r) > 10 for r, _ in rs):
        return None
    k = P.LC()
    if not D.has(x):
        k, D = k / D, sp.Integer(1)
    fac, why, sign = "", [], 1 if k > 0 else -1
    for r, m in sorted(rs, key=lambda t: num(t[0])):
        r = sp.radsimp(r)
        v = num(r)
        body = L(U - r) if r != 0 else "u_{n}"
        fac += (body if r == 0 else rf"\left({body}\right)") + (f"^{{{m}}}" if m > 1 else "")
        if m % 2 == 0:
            continue
        if v <= a + 1e-12:
            why.append(rf"{body}\geqslant 0")
        elif v >= b - 1e-12:
            why.append(rf"{body}\leqslant 0")
            sign = -sign
        else:
            return None
    if (sign > 0) != up:
        return None
    coef = "" if k == 1 else "-" if k == -1 else L(k)
    top = coef + fac
    if D != 1:
        why.append(f"{L(D.subs(x, U))}>0")
    return (rf"\dfrac{{{top}}}{{{L(sp.factor(D).subs(x, U))}}}" if D != 1 else top), why


def _study(f, ts, fixes):
    """interval, induction, variations and limit when f is monotone along the sequence"""
    for p in range(0, 3):
        if len(ts) < p + 3:
            return None
        up_, u1_ = ts[p], ts[p + 1]
        a0, a1 = num(up_), num(u1_)
        if abs(a0 - a1) < 1e-13:
            return {"const": p}
        s = 1 if a1 > a0 else -1
        ahead = [q for q in fixes if (q.v - a0) * s > 1e-12]
        lim = min(ahead, key=lambda q: abs(q.v - a0)) if ahead else None
        lo, hi = (a0, lim.v if lim else math.inf) if s > 0 else (lim.v if lim else -math.inf, a0)
        if mono(f, lo, hi) == 1:
            return {"p": p, "s": s, "lim": lim, "lo": lo, "hi": hi, "kind": "inc"}
    for p in range(0, 3):
        if len(ts) < p + 4:
            return None
        a0, a1, a2 = num(ts[p]), num(ts[p + 1]), num(ts[p + 2])
        lo, hi = min(a0, a1), max(a0, a1)
        if mono(f, lo, hi) == -1 and lo - 1e-12 <= a2 <= hi + 1e-12:
            return {"p": p, "kind": "dec", "lo": lo, "hi": hi}
    return None


def _rank(p):
    return ALL if p == 0 else rf"من أجل كل عدد طبيعي $n\geqslant {p}$"


def _sec_inc(f, ts, st, s0=0, how="u"):
    i, s, lim = st["p"], st["s"], st["lim"]
    p = i + s0                # rank of the first term used
    up = ts[i]
    tu, _ = short(up)
    u = rf"u_{{{p}}}"
    first = tu if short(up)[1] else u
    tl = lim.tex if lim else None
    I = (st["lo"], st["hi"], ("[" + first + ";" + (tl or r"+\infty") + ("]" if lim else "[")) if s > 0 else
         (("[" + tl if lim else r"]-\infty") + ";" + first + "]"))
    out = [("اتجاه تغير الدالة $f$", _derivative(f, I, 1))]
    le, word = (r"\leqslant", "الأعلى") if s > 0 else (r"\geqslant", "الأسفل")
    u1 = short(ts[i + 1])[0]
    rk = _rank(p)
    # 1) bounds by induction
    if lim:
        prop = rf"{first}\leqslant u_{{n}}\leqslant {tl}" if s > 0 else rf"{tl}\leqslant u_{{n}}\leqslant {first}"
        nxt = prop.replace("u_{n}", "u_{n+1}")
        img = (rf"f\left({first}\right)\leqslant f(u_{{n}})\leqslant f\left({tl}\right)" if s > 0 else
               rf"f\left({tl}\right)\leqslant f(u_{{n}})\leqslant f\left({first}\right)")
        mid = (rf"{u1}\leqslant u_{{n+1}}\leqslant {tl}" if s > 0 else rf"{tl}\leqslant u_{{n+1}}\leqslant {u1}")
        cmp_ = rf"{first}\leqslant {u1}" if s > 0 else rf"{u1}\leqslant {first}"
        reason = rf"لأن $f\left({first}\right)=u_{{{p + 1}}}={u1}$ و $f\left({tl}\right)={tl}$"
    else:
        prop = rf"u_{{n}}{'' if 0 else chr(32)}{r'\geqslant' if s > 0 else r'\leqslant'} {first}"
        nxt = prop.replace("u_{n}", "u_{n+1}")
        o = r"\geqslant" if s > 0 else r"\leqslant"
        img = rf"f(u_{{n}}){o} f\left({first}\right)"
        mid = rf"u_{{n+1}}{o} {u1}"
        cmp_ = rf"{u1}{o} {first}"
        reason = rf"لأن $f\left({first}\right)=u_{{{p + 1}}}={u1}$"
    if not short(ts[i + 1])[1]:
        reason = reason.replace(rf"u_{{{p + 1}}}={u1}", rf"u_{{{p + 1}}}\approx {u1}")
    fu = {sp.simplify(f.subs(x, U)): "u_{n+1}", sp.simplify(f.subs(x, W)): "u_{n+2}"}
    direct = None
    if not (lim and lim.name):
        ends = ([up, U, lim.e] if s > 0 else [lim.e, U, up]) if lim else ([up, U] if s > 0 else [U, up])
        direct = _chain.heredity(f, ends, (st["lo"], st["hi"]), fu, [(lim.e, tl)] if lim else [])
    st["build"] = bool(direct)      # both ways are possible: the pupil chooses (teacher 2026-12-26)
    direct = direct if how == "u" else None
    st["way"] = "u" if direct else "f"
    out.append(("البرهان بالتراجع: " + ("حصر حدود المتتالية" if lim else "المتتالية محدودة من جهة واحدة"), [
        ("text", f"نبرهن بالتراجع أنه {rk}: الخاصية $P(n)$:"), ("math", prop),
        ("text", rf"**التحقق:** من أجل $n={p}$: $u_{{{p}}}{eq(up)}$، والخاصية $P({p})$ محققة."),
        *([("text", "**الوراثة:** نفرض أن $P(n)$ صحيحة، ونبرهن أن $P(n+1)$ صحيحة. ننطلق من:"), ("math", prop), *direct] if direct else
          [("text", "**الوراثة:** نفرض أن $P(n)$ صحيحة، ونبرهن أن $P(n+1)$ صحيحة. لدينا فرضًا:"), ("math", prop),
           ("text", "والدالة $f$ متزايدة تمامًا على $I$ (السؤال السابق)، فهي تحافظ على الترتيب، ومنه:"), ("math", img),
           ("text", f"أي ({reason}):"), ("math", mid)]),
        ("text", rf"وبما أن ${cmp_}$ فإن:"), ("math", nxt),
        ("ok", f"إذن $P(n+1)$ صحيحة، وحسب مبدأ الاستدلال بالتراجع: {rk}، ${prop}$.")]))
    # 2) variations
    word_v = "متزايدة" if s > 0 else "متناقصة"
    if lim and lim.name:
        prod = None
    else:
        prod = _sign_of_difference(f, st["lo"], st["hi"], lim, s > 0)
    if prod:
        items = [("text", "ندرس إشارة الفرق:"), ("math", rf"u_{{n+1}}-u_{{n}}={at(f)}-u_{{n}}"), ("math", rf"u_{{n+1}}-u_{{n}}={prod[0]}")]
        if prod[1]:
            items.append(("text", f"{rk}، حسب السؤال السابق:"))
            items += [("math", w) for w in prod[1]]
        items.append(("ok", rf"إذن $u_{{n+1}}-u_{{n}}{r'\geqslant' if s > 0 else r'\leqslant'} 0$، أي $(u_n)$ {word_v}"
                      + (f" ابتداءً من الرتبة ${p}$." if i else ".")))
    else:
        dm = _chain.heredity(f, [U, W] if s > 0 else [W, U], (st["lo"], st["hi"]), fu) if how == "u" else None
        items = [("text", f"نبرهن بالتراجع أنه {rk}:"), ("math", rf"u_{{n}}{le} u_{{n+1}}"),
                 ("text", rf"**التحقق:** $u_{{{p}}}{eq(ts[i])}$ و $u_{{{p + 1}}}{eq(ts[i + 1])}$، ومنه $u_{{{p}}}{le} u_{{{p + 1}}}$."),
                 *([("text", rf"**الوراثة:** نفرض $u_{{n}}{le} u_{{n+1}}$، ونعلم أن $u_n$ و $u_{{n+1}}$ من المجال $I$. ننطلق من:"),
                    ("math", rf"u_{{n}}{le} u_{{n+1}}"), *dm] if dm else
                   [("text", rf"**الوراثة:** نفرض $u_{{n}}{le} u_{{n+1}}$. الدالة $f$ متزايدة تمامًا على $I$، ومنه $f(u_{{n}}){le} f(u_{{n+1}})$ أي:"),
                    ("math", rf"u_{{n+1}}{le} u_{{n+2}}")]),
                 ("ok", f"إذن $(u_n)$ {word_v}" + (f" ابتداءً من الرتبة ${p}$." if i else "."))]
    out.append(("اتجاه تغير المتتالية", items))
    # 3) convergence
    if lim:
        out.append(("التقارب والنهاية", [
            ("ok", rf"$(u_n)$ {word_v} ومحدودة من {word} بالعدد ${tl}$، إذن فهي متقاربة نحو عدد $\ell$ من $I$."),
            ("text", r"الدالة $f$ مستمرة على $I$، ومنه $\ell$ حل للمعادلة $f(x)=x$ في $I$، والحل الوحيد في $I$ هو $" + tl + "$."),
            ("result", LIM + "u_{n}=" + tl + (rf"\approx {dec(lim.v)}" if lim.name else ""))]))
        st["value"] = lim
    else:
        o = "+" if s > 0 else "-"
        out.append(("النهاية", [
            ("text", rf"نفرض أن $(u_n)$ متقاربة نحو $\ell$. عندئذ $\ell\in I$ و $f(\ell)=\ell$ (لأن $f$ مستمرة)، لكن المعادلة $f(x)=x$ لا تقبل حلًا في $I$، وهذا تناقض."),
            ("ok", f"$(u_n)$ {word_v} وغير متقاربة، إذن:"), ("result", LIM + rf"u_{{n}}={o}\infty")]))
        st["value"] = s * sp.oo
    return out


def _sec_dec(f, ts, st, s0=0, how="u"):
    i = st["p"]
    p = i + s0
    lo, hi = (ts[i], ts[i + 1]) if num(ts[i]) < num(ts[i + 1]) else (ts[i + 1], ts[i])
    a, b = short(lo)[0], short(hi)[0]
    I = (st["lo"], st["hi"], f"[{a};{b}]")
    u2 = short(ts[i + 2])[0]
    first = num(ts[i]) < num(ts[i + 1])      # u_p is the lower end
    img = rf"f\left({b}\right)\leqslant f(u_{{n}})\leqslant f\left({a}\right)"
    mid = rf"{u2}\leqslant u_{{n+1}}\leqslant {b}" if first else rf"{a}\leqslant u_{{n+1}}\leqslant {u2}"
    prop = rf"{a}\leqslant u_{{n}}\leqslant {b}"
    direct = _chain.heredity(f, [lo, U, hi], (st["lo"], st["hi"]), {sp.simplify(f.subs(x, U)): "u_{n+1}"})
    st["build"] = bool(direct)
    direct = direct if how == "u" else None
    st["way"] = "u" if direct else "f"
    if direct:
        direct = direct[:-1] + [direct[-1], ("text", rf"ومنه ${a}\leqslant u_{{n+1}}\leqslant {b}$" + (rf" لأن ${a}\leqslant {u2}$." if first else rf" لأن ${u2}\leqslant {b}$."))]
    return [("اتجاه تغير الدالة $f$", _derivative(f, I, -1)),
            ("البرهان بالتراجع: حصر حدود المتتالية", [
                ("text", f"نبرهن بالتراجع أنه {_rank(p)}: الخاصية $P(n)$:"), ("math", prop),
                ("text", rf"**التحقق:** $u_{{{p}}}{eq(ts[i])}$، والخاصية $P({p})$ محققة."),
                *([("text", "**الوراثة:** نفرض أن $P(n)$ صحيحة. ننطلق من:"), ("math", prop), *direct] if direct else
                  [("text", "**الوراثة:** نفرض أن $P(n)$ صحيحة، ونبرهن أن $P(n+1)$ صحيحة. لدينا فرضًا:"), ("math", prop),
                   ("text", "والدالة $f$ متناقصة تمامًا على $I$ (السؤال السابق)، فهي تعكس الترتيب، ومنه:"), ("math", img),
                   ("text", rf"أي (لأن $f\left({b}\right)={u2 if first else a}$ و $f\left({a}\right)={b if first else u2}$):"), ("math", mid),
                   ("text", rf"وبما أن ${a}\leqslant {u2}$ فإن:" if first else rf"وبما أن ${u2}\leqslant {b}$ فإن:"), ("math", prop.replace("u_{n}", "u_{n+1}"))]),
                ("ok", f"ومنه $P(n+1)$ صحيحة، وحسب مبدأ الاستدلال بالتراجع: {_rank(p)}، ${prop}$.")]),
            ("اتجاه تغير المتتالية", [
                ("text", rf"$u_{{{p}}}{eq(ts[i])}$ ، $u_{{{p + 1}}}{eq(ts[i + 1])}$ ، $u_{{{p + 2}}}{eq(ts[i + 2])}$."),
                ("ok", "الفرق بين حدين متتاليين يغيّر إشارته، إذن $(u_n)$ ليست رتيبة.")])]


# ---- auxiliary sequences
def _limit_geo(q, ex="n"):
    if abs(num(q)) < 1:
        return rf"$-1<{L(q)}<1$، ومنه $\displaystyle {LIM}{powl(q, ex)}=0$"
    return ""


def _sum_geo(v0, q, ix, name="v"):
    """[with letters, with numbers]"""
    return [rf"{name}_{{{ix.s}}}\times\frac{{1-q^{{{ix.cx}}}}}{{1-q}}", rf"{par(v0)}\times\frac{{1-{powl(q, ix.cx)}}}{{1-{par(q)}}}"]


def _aux_affine(a, b, ts, ix):
    """u_{n+1} = a u_n + b"""
    u0 = ts[0]
    out = []
    if a == 0:
        return out, None
    if a == 1:
        if b == 0:
            return out, None
        expr = sp.expand(u0 + b * ix.e)
        S = ix.c * (2 * u0 + b * ix.e) / 2
        out.append(("طبيعة المتتالية وعبارة الحد العام", [
            ("ok", rf"$u_{{n+1}}-u_{{n}}={L(b)}$، إذن $(u_n)$ حسابية أساسها $r={L(b)}$ وحدها الأول $u_{ix.s}={L(u0)}$."),
            ("math", "u_{n}=u_{0}+n\\,r" if ix.s == 0 else "u_{n}=u_{1}+(n-1)\\,r"), ("result", f"u_{{n}}={lin([(b, 'n'), (expr.subs(n, 0), '')])}"),
            ("result", LIM + rf"u_{{n}}={'+' if num(b) > 0 else '-'}\infty")]))
        out.append(("المجموع", [("text", f"{ix.sum} مجموع ${ix.cx}$ حدًا متتابعًا من متتالية حسابية:"),
                                ("math", rf"S_{{n}}=\frac{{{ix.cx}}}{{2}}\left(u_{{{ix.s}}}+u_{{n}}\right)"), ("result", f"S_{{n}}={L(sp.factor(S))}")]))
        return out, (expr, S, sp.oo if num(b) > 0 else -sp.oo)
    al = sp.radsimp(sp.simplify(b / (1 - a)))
    v0 = sp.radsimp(sp.simplify(u0 - al))
    expr = v0 * a ** ix.e + al
    if v0 == 0:
        return [("المتتالية ثابتة", [("ok", f"$u_{ix.s}={L(al)}$ هو حل المعادلة $f(x)=x$، إذن {ix.all}: $u_n={L(al)}$.")])], (expr, al * ix.c, al)
    if b == 0:
        out.append(("طبيعة المتتالية وعبارة الحد العام", [
            ("ok", rf"$u_{{n+1}}={L(a)}\,u_{{n}}$، إذن $(u_n)$ هندسية أساسها $q={L(a)}$ وحدها الأول $u_{ix.s}={L(u0)}$."),
            ("math", rf"u_{{n}}=u_{{{ix.s}}}\times q^{{{ix.ex}}}"), ("result", f"u_{{n}}={lin([(u0, powl(a, ix.ex))])}")]))
    else:
        out.append(("المتتالية المساعدة", [
            ("text", rf"نضع {ix.all}: $v_{{n}}={L(U - al)}$، حيث ${L(al)}$ هو حل المعادلة $f(x)=x$."),
            ("math", rf"v_{{n+1}}={L(sp.Symbol('u_{n+1}', real=True) - al)}={at(a * x + b)}{'-' if num(al) > 0 else '+'}{L(abs(al)) if al.is_Rational else par(abs(al))}"),
            ("math", rf"v_{{n+1}}={at(a * x + sp.simplify(b - al))}={L(a)}\left({L(U - al)}\right)"),
            ("result", rf"v_{{n+1}}={L(a)}\,v_{{n}}"),
            ("ok", rf"إذن $(v_n)$ هندسية أساسها $q={L(a)}$ وحدها الأول $v_{ix.s}={L(sp.Symbol('u_{%d}' % ix.s, real=True) - al)}={L(v0)}$.")]))
        out.append(("عبارة الحد العام", [
            ("math", rf"v_{{n}}=v_{{{ix.s}}}\times q^{{{ix.ex}}}={lin([(v0, powl(a, ix.ex))])}"),
            ("text", rf"ولدينا $u_{{n}}={lin([(1, 'v_{n}'), (al, '')])}$، ومنه:"),
            ("result", f"u_{{n}}={lin([(v0, powl(a, ix.ex)), (al, '')])}")]))
    if abs(num(a)) < 1:
        lim, items = al, [("text", _limit_geo(a, ix.ex) + "، ومنه:"), ("result", LIM + f"u_{{n}}={L(al)}")]
    elif num(a) > 1:
        sg = 1 if num(v0) > 0 else -1
        lim = sg * sp.oo
        items = [("text", rf"${L(a)}>1$، ومنه $\displaystyle {LIM}{powl(a, ix.ex)}=+\infty$، و ${L(v0)}{'>' if sg > 0 else '<'}0$، ومنه:"),
                 ("result", LIM + rf"u_{{n}}={'+' if sg > 0 else '-'}\infty")]
    else:
        lim, items = None, [("ok", rf"$q={L(a)}\leqslant -1$، إذن $(v_n)$ ليس لها نهاية، وبالتالي $(u_n)$ متباعدة وليس لها نهاية.")]
    out.append(("النهاية بدلالة عبارة الحد العام", items))
    # S = v0 (1-a^{n+1})/(1-a) + al (n+1)
    k = sp.radsimp(sp.simplify(v0 / (1 - a)))
    S = k * (1 - a ** ix.c) + al * ix.c
    it = [("text", f"{ix.sum} (عدد الحدود ${ix.cx}$):")]
    if b != 0:
        it.append(("math", "S_{n}=" + lin([(1, rf"\left(v_{{{ix.s}}}+\cdots+v_{{n}}\right)"), (al, ix.cnt)])))
        it += [("math", rf"v_{{{ix.s}}}+\cdots+v_{{n}}=" + t) for t in _sum_geo(v0, a, ix)]
    else:
        it += [("math", "S_{n}=" + t) for t in _sum_geo(u0, a, ix, "u")]
    it.append(("result", "S_{n}=" + bare(lin([geo_sum(k, a, ix.cx), (al, ix.cnt)]))))
    out.append(("المجموع", it))
    return out, (expr, S, lim)


def _aux_homo(co, f, ts, fixes, ix):
    a, b, c, d = co
    u0 = ts[0]
    fx = [q for q in fixes if not q.name]
    disc = sp.simplify((d - a) ** 2 + 4 * b * c)
    UN1 = r"u_{n+1}"
    if disc == 0 and len(fx) == 1:
        al = fx[0].e
        if sp.simplify(u0 - al) == 0:
            return [], None
        r, v0 = sp.simplify(c / (c * al + d)), sp.simplify(1 / (u0 - al))
        vn = sp.expand(v0 + r * ix.e)
        expr = al + 1 / vn
        return [("المتتالية المساعدة", [
            ("text", rf"المعادلة $f(x)=x$ تقبل حلًا مضاعفًا ${L(al)}$. نضع {ix.all}: $v_{{n}}=\dfrac{{1}}{{{L(U - al)}}}$."),
            ("math", rf"{UN1}{'-' if num(al) > 0 else '+'}{L(abs(al))}=\frac{{{L(sp.factor(sp.simplify((c * al + d) * (U - al))))}}}{{{L((c * x + d).subs(x, U))}}}" if al != 0 else
             rf"{UN1}={at(f)}"),
            ("math", rf"v_{{n+1}}=\frac{{{L((c * x + d).subs(x, U))}}}{{{L(sp.factor(sp.simplify((c * al + d) * (U - al))))}}}"),
            ("result", rf"v_{{n+1}}={lin([(1, 'v_{n}'), (r, '')])}"),
            ("ok", rf"إذن $(v_n)$ حسابية أساسها $r={L(r)}$ وحدها الأول $v_{ix.s}=\dfrac{{1}}{{u_{ix.s}{'' if al == 0 else ('-' if num(al) > 0 else '+') + L(abs(al))}}}={L(v0)}$.")]),
            ("عبارة الحد العام والنهاية", [
                ("math", f"v_{{n}}={lin([(r, 'n'), (vn.subs(n, 0), '')])}"), ("text", rf"ولدينا $u_{{n}}={lin([(al, '')]) + '+' if al != 0 else ''}\dfrac{{1}}{{v_{{n}}}}$، ومنه:"),
                ("result", f"u_{{n}}={L(sp.factor(sp.together(expr)))}"),
                ("text", rf"$\displaystyle {LIM}v_{{n}}={'+' if num(r) > 0 else '-'}\infty$، ومنه:"), ("result", LIM + f"u_{{n}}={L(al)}")])], (expr, None, al)
    if len(fx) != 2 or num(disc) <= 0:
        return [], None
    A, B = fx[0].e, fx[1].e
    q = sp.radsimp(sp.simplify((c * B + d) / (c * A + d)))
    if abs(num(q)) > 1:
        A, B, q = B, A, sp.radsimp(sp.simplify(1 / q))
    if any(abs(num(u0 - t)) < 1e-12 for t in (A, B)):
        return [], None
    v0 = sp.radsimp(sp.simplify((u0 - A) / (u0 - B)))
    expr = (A - B * v0 * q ** ix.e) / (1 - v0 * q ** ix.e)
    Dn = (c * x + d).subs(x, U)
    kA, kB = sp.radsimp(sp.simplify((a * d - b * c) / (c * A + d))), sp.radsimp(sp.simplify((a * d - b * c) / (c * B + d)))

    def shift(t):
        return "u_{n+1}" if t == 0 else rf"u_{{n+1}}{'-' if num(t) > 0 else '+'}{L(abs(t))}"
    fa, fb = L(sp.Mul(kA, U - A, evaluate=False)) if kA != 1 else L(U - A), L(sp.Mul(kB, U - B, evaluate=False)) if kB != 1 else L(U - B)
    items = [("text", rf"للمعادلة $f(x)=x$ حلان ${L(A)}$ و ${L(B)}$. نضع {ix.all}:"), ("math", rf"v_{{n}}=\frac{{{L(U - A)}}}{{{L(U - B)}}}"),
             ("text", "نحسب البسط والمقام في الرتبة $n+1$:"),
             ("math", rf"{shift(A)}=\frac{{{fa}}}{{{L(Dn)}}}"), ("math", rf"{shift(B)}=\frac{{{fb}}}{{{L(Dn)}}}"),
             ("text", "بالقسمة طرفًا على طرف:"), ("result", rf"v_{{n+1}}={L(q)}\,v_{{n}}"),
             ("ok", rf"إذن $(v_n)$ هندسية أساسها $q={L(q)}$ وحدها الأول $v_{ix.s}={L(v0)}$.")]
    vt = lin([(v0, powl(q, ix.ex))])
    top, bot = lin([(A, ""), (-B * v0, powl(q, ix.ex))]), lin([(1, ""), (-v0, powl(q, ix.ex))])
    out = [("المتتالية المساعدة", items), ("عبارة الحد العام", [
        ("math", f"v_{{n}}={vt}"),
        ("text", rf"من $v_{{n}}{chr(92) + 'left(' + L(U - B) + chr(92) + 'right)' if B != 0 else chr(92) + ',u_{n}'}={L(U - A)}$ نستخرج $u_n$:"),
        ("math", rf"u_{{n}}=\frac{{{lin([(A, ''), (-B, 'v_{n}')])}}}{{1-v_{{n}}}}"), ("result", rf"u_{{n}}=\frac{{{top}}}{{{bot}}}")])]
    lim = None
    if abs(num(q)) < 1:
        lim = A
        out.append(("النهاية بدلالة عبارة الحد العام", [("text", _limit_geo(q, ix.ex) + "، ومنه:"), ("result", LIM + f"u_{{n}}={L(A)}")]))
    return out, (expr, None, lim)


def _aux_power(f, ts, ix):
    """u_{n+1} - a = k (u_n - a)^p : v_n = ln((u_n - a)/h) is geometric of ratio p"""
    for pw in f.atoms(sp.Pow):
        p, base = pw.exp, pw.base
        if not (p.is_Rational and 0 < p < 1 and base.is_polynomial(x) and sp.degree(base, x) == 1):
            continue
        B = sp.Poly(base, x)
        a = sp.simplify(-B.coeff_monomial(1) / B.coeff_monomial(x))
        t = sp.Symbol("t", positive=True)
        k = sp.simplify((f.subs(x, a + t) - a) / t ** p)
        if k.has(t) or not num(k) > 0 or not num(ts[0] - a) > 0:
            continue
        h = sp.nsimplify(sp.simplify(k ** (1 / (1 - p))))
        v0 = sp.expand_log(sp.log(sp.simplify((ts[0] - a) / h)), force=True)
        v0 = sp.simplify(v0)
        if v0 == 0:
            return [], None
        inside = (U - a) / h
        expr = a + h * sp.exp(v0 * p ** ix.e)
        lim = a + h
        nxt = sp.Symbol("u_{n+1}", real=True)
        return [("المتتالية المساعدة", [
            ("text", rf"{ix.all}: $u_{{n}}>{L(a)}$. نضع $v_{{n}}={L(sp.log(inside))}$."),
            ("math", rf"v_{{n+1}}={L(sp.log((nxt - a) / h))}={L(p)}\,{L(sp.log(inside))}"), ("result", rf"v_{{n+1}}={L(p)}\,v_{{n}}"),
            ("ok", rf"إذن $(v_n)$ هندسية أساسها $q={L(p)}$ وحدها الأول $v_{ix.s}={L(v0)}$.")]),
            ("عبارة الحد العام والنهاية", [
                ("math", f"v_{{n}}={lin([(v0, powl(p, ix.ex))])}"), ("text", rf"ولدينا $u_{{n}}={lin([(h, 'e^{v_{n}}'), (a, '')])}$، ومنه:"),
                ("result", "u_{n}=" + lin([(h, "e^{" + lin([(v0, powl(p, ix.ex))]) + "}"), (a, "")])),
                ("text", _limit_geo(p, ix.ex) + r"، أي $v_n$ تؤول إلى $0$ و $e^{v_n}$ تؤول إلى $1$، ومنه:"), ("result", LIM + f"u_{{n}}={L(sp.simplify(lim))}")])], (expr, None, lim)
    return [], None


def _with_n(f, ts, ix):
    """u_{n+1} = a u_n + b n + c"""
    if not f.is_polynomial(x, n):
        raise Bad("عندما تحتوي العبارة على $n$، اكتبها على الشكل: $a\\,u_n+b\\,n+c$. وإذا أعطاك التمرين متتالية مساعدة $v_n$ فاختر «متتاليتان».")
    P = sp.Poly(sp.expand(f), x, n)
    if any(m not in ((1, 0), (0, 1), (0, 0)) for m in P.monoms()):
        raise Bad("عندما تحتوي العبارة على $n$، اكتبها على الشكل: $a\\,u_n+b\\,n+c$. وإذا أعطاك التمرين متتالية مساعدة $v_n$ فاختر «متتاليتان».")
    a, b, c = P.coeff_monomial(x), P.coeff_monomial(n), P.coeff_monomial(1)
    u0 = ts[0]
    if a == 1:
        expr = sp.expand(u0 + b * n * (n - 1) / 2 + c * ix.e)
        sg = "+" if num(b) > 0 else "-"
        return [("عبارة الحد العام", [
            ("text", f"{ix.all}: $u_{{n+1}}-u_{{n}}={lin([(b, 'n'), (c, '')])}$. نجمع هذه المساواة من ${ix.s}$ إلى $n-1$:"),
            ("math", rf"u_{{n}}-u_{{{ix.s}}}={par(b)}\times\frac{{n(n-1)}}{{2}}{'+' if num(c) > 0 else ''}{lin([(c, ix.ex if ix.s == 0 else '(n-1)')])}" if c != 0 else rf"u_{{n}}-u_{{{ix.s}}}={par(b)}\times\frac{{n(n-1)}}{{2}}"),
            ("result", f"u_{{n}}={L(expr)}"), ("result", LIM + rf"u_{{n}}={sg}\infty")])], (expr, None, sp.oo if sg == "+" else -sp.oo)
    if a == 0:
        raise Bad("اكتب العبارة بدلالة $u_n$.")
    al = sp.simplify(b / (1 - a))
    be = sp.simplify((c - al) / (1 - a))
    v0 = sp.simplify(u0 - be - al * ix.s)
    line = lin([(al, "n"), (be, "")])
    neg = lin([(1, "u_{n}"), (-al, "n"), (-be, "")])
    expr = v0 * a ** ix.e + al * n + be
    out = [("المتتالية المساعدة", [
        ("text", rf"نبحث عن $\alpha$ و $\beta$ بحيث تكون المتتالية $\alpha n+\beta$ محققة للعلاقة نفسها:"),
        ("math", r"\alpha(n+1)+\beta=" + lin([(a, r"\left(\alpha n+\beta\right)"), (b, "n"), (c, "")])),
        ("text", rf"بالمطابقة: $\alpha={L(al)}$ و $\beta={L(be)}$. نضع {ix.all}:"), ("math", f"v_{{n}}={neg}"),
        ("math", rf"v_{{n+1}}=u_{{n+1}}-\left({lin([(al, '(n+1)'), (be, '')])}\right)={lin([(a, 'u_{n}'), (sp.simplify(-a * al), 'n'), (sp.simplify(-a * be), '')])}"),
        ("result", rf"v_{{n+1}}={L(a)}\,v_{{n}}"), ("ok", rf"إذن $(v_n)$ هندسية أساسها $q={L(a)}$ وحدها الأول $v_{ix.s}={L(v0)}$.")])]
    k = sp.simplify(v0 / (1 - a))
    S = k * (1 - a ** ix.c) + al * n * (n + 1) / 2 + be * ix.c
    lim, items = None, []
    if abs(num(a)) < 1 or v0 == 0:
        sg = 1 if num(al) > 0 else -1
        lim = sg * sp.oo
        items = [("text", (_limit_geo(a, ix.ex) + " و " if v0 != 0 else "") + rf"$\displaystyle {LIM}\left({line}\right)={'+' if sg > 0 else '-'}\infty$، ومنه:"),
                 ("result", LIM + rf"u_{{n}}={'+' if sg > 0 else '-'}\infty")]
    elif num(a) > 1:
        sg = 1 if num(v0) > 0 else -1
        lim = sg * sp.oo
        items = [("text", rf"نضع ${powl(a, ix.ex)}$ عاملًا مشتركًا، وبالتزايد المقارن $\displaystyle {LIM}\frac{{n}}{{{powl(a, ix.ex)}}}=0$، و $\displaystyle {LIM}{powl(a, ix.ex)}=+\infty$، ومنه:"),
                 ("result", LIM + rf"u_{{n}}={'+' if sg > 0 else '-'}\infty")]
    out.append(("عبارة الحد العام والنهاية", [("math", f"v_{{n}}={lin([(v0, powl(a, ix.ex))])}"),
                                             ("result", f"u_{{n}}={lin([(v0, powl(a, ix.ex)), (al, 'n'), (be, '')])}")] + items))
    out.append(("المجموع", [
        ("text", f"{ix.sum}:"),
        ("math", "S_{n}=" + lin([(1, rf"\left(v_{{{ix.s}}}+\cdots+v_{{n}}\right)"), (al, r"\left(0+1+\cdots+n\right)" if ix.s == 0 else r"\left(1+2+\cdots+n\right)"), (be, ix.cnt)])),
        ("result", "S_{n}=" + bare(lin([geo_sum(k, a, ix.cx), (al, r"\frac{n(n+1)}{2}"), (be, ix.cnt)])))]))
    return out, (expr, S, lim)


def _partial(ts):
    s, out = sp.Integer(0), []
    for t in ts[:9]:
        s += t
        out.append(s)
    return out


def analyse_rec(f, u0, s=0, aux=True, how="u"):
    """u_{n+1} = f(u_n) with the first term u_s, s = 0 or 1; aux False: v_n is given in the exercise (suites_pair.py)"""
    ix = Ix(s)
    if u0.free_symbols:
        raise Bad(f"الحد الأول $u_{s}$ عدد.")
    if not f.has(x):
        raise Bad("اكتب عبارة $u_{n+1}$ بدلالة $u_n$.")
    try:
        num(u0)
    except Exception:
        raise Bad("الحد الأول غير معرّف.")
    ts = terms_rec(f, u0, s=s)
    if len(ts) < 4:
        big = len(ts) > 1 and abs(num(ts[-1])) > 1e15
        if not big:
            raise Bad(f"الحد $u_{{{len(ts) + s}}}$ غير معرّف: لا يمكن توليد المتتالية بهذا الحد الأول.")
    res = {"f": f, "u0": u0, "start": s, "terms": ts, "free": [("حساب الحدود الأولى", _first_terms(ts, s))], "full": [], "fixes": [], "limit": None, "expr": None, "sum": None}
    if f.has(n):
        secs, tri = _with_n(f, ts, ix) if aux else ([], None)
        res["with_n"] = True
    else:
        res["with_n"] = False
        fixes = res["fixes"] = fixed_points(f, num(u0))
        if fixes:
            it = [("text", "نحل المعادلة $f(x)=x$ (فواصل نقط تقاطع $(C_f)$ مع المستقيم $y=x$):"), ("math", f"{L(f)}=x")]
            it.append(("result", r"\quad;\quad ".join(f"x={q.tex}" + (rf"\approx {dec(q.v)}" if q.name or not q.e.is_Rational else "") for q in fixes)))
            if any(q.name for q in fixes):
                it.append(("text", "لا توجد كتابة بسيطة للحل، لذلك نعطي قيمته المقربة (تُثبَت وحدانيته بمبرهنة القيم المتوسطة)."))
        else:
            it = [("text", "المعادلة $f(x)=x$ لا تقبل حلًا في $\\mathbb{R}$، أي $(C_f)$ لا يقطع المستقيم $y=x$.")]
        res["full"].append(("حل المعادلة $f(x)=x$: تقاطع $(C_f)$ مع المستقيم $y=x$", it))
        st = _study(f, ts, fixes)
        if st and "const" in st:
            p = st["const"]
            res["full"].append(("طبيعة المتتالية", [("ok", f"$u_{{{p + s + 1}}}=u_{{{p + s}}}$، إذن $(u_n)$ ثابتة" + (f" ابتداءً من الرتبة ${p + s}$" if p else "") + f": $u_n={short(ts[p])[0]}$.")]))
            res["limit"] = ts[p]
            return res
        if st and st["kind"] == "inc":
            res["full"] += _sec_inc(f, ts, st, s, how)
            v = st["value"]
            res["limit"] = v.e if isinstance(v, Fix) else v
        elif st:
            res["full"] += _sec_dec(f, ts, st, s, how)
        res["study"] = st
        aff, hom = _affine(f), _homo(f)
        try:
            secs, tri = ([], None) if not aux else _aux_affine(*aff, ts, ix) if aff else _aux_homo(hom, f, ts, fixes, ix) if hom else _aux_power(f, ts, ix)
        except (ValueError, ZeroDivisionError, TypeError):
            secs, tri = [], None
    if tri:
        expr, S, lim = tri
        if not _same(expr, ts, s):
            secs = []
        else:
            res["expr"] = expr
            if S is not None:
                if _same(S, _partial(ts), s):
                    res["sum"] = S
                else:
                    secs = [q for q in secs if q[0] != "المجموع"]
            if res["limit"] is None and lim is not None:
                res["limit"] = lim
    res["full"] += secs
    if not res["with_n"] and not (res.get("study") or {}).get("kind") == "inc" and res["limit"] is None and len(ts) > 30:
        last = [num(t) for t in ts[-4:]]
        if max(last) - min(last) < 1e-6:
            q = min(res["fixes"], key=lambda q: abs(q.v - last[-1]), default=None)
            if q and abs(q.v - last[-1]) < 1e-5:
                res["full"].append(("تخمين النهاية", [
                    ("text", "من التمثيل البياني والحدود المحسوبة نخمّن أن $(u_n)$ متقاربة. إذا كانت متقاربة فنهايتها حل للمعادلة $f(x)=x$ لأن $f$ مستمرة:"),
                    ("result", LIM + f"u_{{n}}={q.tex}" + (rf"\approx {dec(q.v)}" if q.name else ""))]))
                res["limit"] = q.e
    return res


# ------------------------------------------------------------------ u_n = g(n)
def analyse_exp(g):
    if not g.has(n):
        raise Bad("اكتب عبارة $u_n$ بدلالة $n$.")
    vals = []
    for k in range(0, 41):
        try:
            v = g.subs(n, k)
            if v.has(sp.zoo, sp.nan, sp.oo):
                raise ValueError
            num(v)
        except (ValueError, TypeError):
            v = None
        vals.append(v)
    start = max([k for k, v in enumerate(vals) if v is None], default=-1) + 1
    if start > 12:
        raise Bad("العبارة غير معرّفة من أجل الأعداد الطبيعية.")
    ts = [sp.simplify(v) if sp.count_ops(v) < 40 else v for v in vals[start:]]
    p0 = start or 0
    res = {"g": g, "start": p0, "terms": ts, "full": [], "free": [("حساب الحدود الأولى", _first_terms(ts, p0))], "limit": None}
    rk = _rank(p0)
    d = sp.simplify(sp.expand(g.subs(n, n + 1) - g))
    try:
        dn = [num(d.subs(n, k)) for k in range(p0, 160)]
    except Exception:
        dn = [num(d.subs(n, k)) for k in range(p0, 40)]
    fac = sp.factor(d)
    fac = L(fac if sp.count_ops(fac) <= sp.count_ops(d) + 4 else d)
    parts = _split(g)
    if parts and parts[1] is not None:
        fac = lin([(sp.simplify(parts[0] * (parts[1] - 1)), powl(parts[1])), (parts[2], "")])
    nature = None
    if not d.has(n):
        nature = ("a", d)
        res["full"].append(("طبيعة المتتالية", [("math", rf"u_{{n+1}}-u_{{n}}={L(d)}"),
                                               ("ok", f"الفرق ثابت، إذن $(u_n)$ حسابية أساسها $r={L(d)}$ وحدها الأول $u_{{{p0}}}={L(ts[0])}$.")]))
    else:
        try:
            r = sp.simplify(sp.powsimp(g.subs(n, n + 1) / g))
        except Exception:
            r = n
        if not r.has(n):
            nature = ("g", r)
            res["full"].append(("طبيعة المتتالية", [("math", rf"\frac{{u_{{n+1}}}}{{u_{{n}}}}={L(r)}"),
                                                   ("ok", f"النسبة ثابتة، إذن $(u_n)$ هندسية أساسها $q={L(r)}$ وحدها الأول $u_{{{p0}}}={L(ts[0])}$.")]))
    # variations
    sg = [0 if abs(v) < 1e-250 else (1 if v > 0 else -1) for v in dn]
    while len(sg) > 3 and sg[-1] == 0:       # q^n is below the smallest number of the machine far away
        sg.pop()
    last = sg[-1] if sg else 0
    rank = None
    if last:
        i = len(sg) - 1
        while i >= 0 and sg[i] in (last,):
            i -= 1
        rank = i + 1 + p0
    items = [("text", "ندرس إشارة الفرق:"), ("math", rf"u_{{n+1}}-u_{{n}}={fac}")]
    if d == 0:
        items = [("ok", "$(u_n)$ ثابتة.")]
    elif rank is None or rank - p0 > 25:
        items.append(("ok", "إشارة الفرق تتغير، إذن $(u_n)$ ليست رتيبة."))
        last = 0
    else:
        w = "متزايدة تمامًا" if last > 0 else "متناقصة تمامًا"
        o = ">0" if last > 0 else "<0"
        items.append(("ok", f"{_rank(rank)}: $u_{{n+1}}-u_{{n}}{o}$، إذن $(u_n)$ {w}" + (f" ابتداءً من الرتبة ${rank}$." if rank > p0 else ".")))
        if rank is not None and rank - p0 <= 25 and nature is None:
            items = _why_sign(g, d, fac, parts, last, rank, p0) or items
    res["mono"], res["rank"] = last, rank
    res["full"].append(("اتجاه تغير المتتالية", items))
    # limit
    lim, why = _limit_exp(g, ts)
    res["limit"] = lim
    if lim is None:
        if why:
            res["full"].append(("النهاية", [("ok", why)]))
    else:
        res["full"].append(("النهاية", [("text", w) for w in why] + [("result", LIM + "u_{n}=" + L(lim).replace(r"\infty", r"+\infty").replace("-+", "-"))]))
        if lim.is_finite and last and rank == p0:
            a, b = (L(ts[0]), L(lim)) if last > 0 else (L(lim), L(ts[0]))
            res["full"].append(("حصر حدود المتتالية", [("ok", f"$(u_n)$ {'متزايدة' if last > 0 else 'متناقصة'} تمامًا ومتقاربة نحو ${L(lim)}$، إذن {rk}:"),
                                                       ("result", rf"{a}\leqslant u_{{n}}<{b}" if last > 0 else rf"{a}<u_{{n}}\leqslant {b}")]))
    # sum
    sm = _sum_exp(g, p0, ts)
    if sm:
        res["sum"] = sm[0]
        res["full"].append(("المجموع", sm[1]))
    return res


def _split(g):
    """g = A q^n + B n + C -> (A, q, B, C), q None when there is no power; else None"""
    e = sp.expand(sp.powsimp(sp.expand(g)))
    pw = [t for t in sp.Add.make_args(e) if t.has(n) and not t.is_polynomial(n)]
    rest = sp.expand(e - sum(pw, sp.Integer(0)))
    if len(pw) > 1 or not rest.is_polynomial(n) or sp.degree(rest, n) > 1:
        return None
    B, C = rest.coeff(n, 1), rest.coeff(n, 0)
    if not pw:
        return sp.Integer(0), None, B, C
    q = sp.simplify(sp.powsimp(pw[0].subs(n, n + 1) / pw[0]))
    if q.has(n) or q == 1:
        return None
    return sp.simplify(pw[0].subs(n, 0)), q, B, C


def ratio(k):
    """positive denominator: -e^3/(1-e) -> e^3/(e-1)"""
    k = sp.radsimp(sp.simplify(k))
    a, b = sp.fraction(k)
    return -a / sp.expand(-b) if num(b) < 0 else k


def bare(t):
    """(1-q^{n+1}) alone -> without brackets"""
    if not t.startswith(r"\left("):
        return t
    d = 0
    for m in re.finditer(r"\\left\(|\\right\)", t):
        d += 1 if "left" in m[0] else -1
        if d == 0:
            return t[6:m.start()] if m.end() == len(t) else t
    return t


def geo_sum(k, q, ex="n+1"):
    """k (1 - q^{n+1}), written k' (q^{n+1} - 1) when q > 1"""
    return (ratio(-k), rf"\left({powl(q, ex)}-1\right)") if num(q) > 1 else (ratio(k), rf"\left(1-{powl(q, ex)}\right)")


def _why_sign(g, d, fac, parts, last, rank, p0):
    """the reason behind the sign of u_{n+1}-u_n, the way a pupil writes it"""
    o, w = (">", "متزايدة تمامًا") if last > 0 else ("<", "متناقصة تمامًا")
    end = f"إذن $(u_n)$ {w}" + (f" ابتداءً من الرتبة ${rank}$." if rank > p0 else ".")
    head = [("text", "ندرس إشارة الفرق:"), ("math", rf"u_{{n+1}}-u_{{n}}={fac}")]
    if parts and parts[1] is not None and num(parts[1]) > 0:
        A, q, B, _ = parts
        A = sp.simplify(A * (q - 1))
        if B == 0 or sp.sign(A) == sp.sign(B):
            return head + [("ok", rf"${powl(q)}>0$، ومنه {_rank(rank)}: $u_{{n+1}}-u_{{n}}{o}0$، {end}")]
        c = sp.simplify(-B / A)
        o2 = o if num(A) > 0 else ("<" if o == ">" else ">")
        return head + [("text", rf"$u_{{n+1}}-u_{{n}}{o}0$ تكافئ: ${powl(q)}{o2}{L(c)}$."),
                       ("ok", f"وهذا محقق {_rank(rank)} (نتحقق بالحدود الأولى، و ${powl(q)}$ {'متزايدة' if num(q) > 1 else 'متناقصة'})، {end}")]
    N, D = sp.fraction(sp.factor(sp.together(d)))
    if N.is_polynomial(n) and D.is_polynomial(n):
        P = sp.Poly(N, n)
        if P.degree() > 2 or num(D.subs(n, p0 + 50)) < 0:
            return None
        cs = [num(c) for c in P.all_coeffs() if c != 0]
        if rank == p0 and (all(c > 0 for c in cs) or all(c < 0 for c in cs)):
            why = "المقام موجب، وكل معاملات البسط " + ("موجبة" if cs[0] > 0 else "سالبة") if D.has(n) else "كل المعاملات " + ("موجبة" if cs[0] > 0 else "سالبة")
            return head + [("ok", rf"{why}، ومنه {_rank(rank)}: $u_{{n+1}}-u_{{n}}{o}0$، {end}")]
        rt = [t for t in (sp.roots(P) or {}) if abs(complex(sp.N(t)).imag) < 1e-12]
        if not rt:
            return None
        rt = sorted(rt, key=num)
        tx = r"\;,\;".join(L(t) + (rf"\approx {dec(t, 2)}" if not t.is_Rational else "") for t in rt)
        return head + [("text", ("المقام موجب، فإشارة الفرق من إشارة عبارة البسط، " if D.has(n) else "إشارة الفرق من إشارة هذه العبارة، ") + f"وهي تنعدم عند: ${tx}$."),
                       ("ok", rf"{_rank(rank)}: $u_{{n+1}}-u_{{n}}{o}0$، {end}")]
    # other cases: u_n = g(n), the sign of g' on [rank, +oo[
    t = sp.Symbol("x", positive=True)
    gx = g.subs(n, t)
    gp = sp.factor(sp.simplify(sp.diff(gx, t)))
    h = sp.lambdify(t, gp, "math")
    try:
        ok = all(h(rank + (1e-9 if i == 0 and rank == 0 else 0) + i * i / 400) * last > -1e-15 for i in range(0, 240))
    except (ValueError, ZeroDivisionError, OverflowError, TypeError):
        ok = False
    if ok and sp.count_ops(gp) < 40:
        bad = rank == 0 and gp.subs(t, 0).has(sp.zoo, sp.oo, sp.nan)
        I = rf"\left[{rank};+\infty\right["
        sg = r"\geqslant" if last > 0 else r"\leqslant"
        return [("text", f"نضع $u_n=g(n)$ وندرس اتجاه تغير الدالة $g$ على $I={I}$:"), ("math", f"g(x)={L(gx)}"), ("math", f"g'(x)={L(gp)}"),
                ("ok", ("الدالة $g$ مستمرة عند $0$، و" if bad else "") + rf"من أجل كل $x$ من ${']0;+' + chr(92) + 'infty[' if bad else 'I'}$: $g'(x){sg} 0$، إذن $g$ {w} على $I$، ومنه $(u_n)$ {w}" + (f" ابتداءً من الرتبة ${rank}$." if rank > p0 else "."))]
    return None


def _limit_exp(g, ts):
    osc = [q for q in g.atoms(sp.Pow) if q.exp.has(n) and not q.base.has(n) and q.base.is_number and num(q.base) < 0]
    t = sp.Symbol("t", positive=True)
    if osc:
        if all(abs(num(q.base)) < 1 for q in osc):
            g2 = g.subs({q: 0 for q in osc})
            lim = sp.limit(g2.subs(n, t), t, sp.oo)
            return lim, [_limit_geo(q.base) for q in osc]
        return None, "المتتالية تتذبذب ولا تقترب من عدد واحد، إذن ليس لها نهاية."
    try:
        lim = sp.limit(g.subs(n, t), t, sp.oo)
    except Exception:
        return None, None
    if isinstance(lim, sp.AccumBounds) or lim.has(sp.nan, sp.zoo, sp.Limit):
        return None, None
    lim = sp.simplify(lim)
    # numeric control
    far = None
    for k in ((400,) if any(q.exp.has(n) for q in g.atoms(sp.Pow, sp.exp)) else (10 ** 6, 10 ** 4, 400)):
        try:
            far = num(g.subs(n, k))
            break
        except Exception:
            continue
    if far is not None and lim.is_finite and abs(far - num(lim)) > 0.05 * max(1, abs(num(lim))):
        return None, None
    why = []
    N, D = sp.fraction(sp.together(g))
    if N.is_polynomial(n) and D.is_polynomial(n):
        a, b = sp.LT(N, n), sp.LT(D, n)
        why.append(rf"نهاية دالة ناطقة عند $+\infty$ هي نهاية حاصل قسمة الحدين الأعلى درجة: $\displaystyle {LIM}u_n={LIM}\frac{{{L(a)}}}{{{L(b)}}}$."
                   if D.has(n) else rf"نهاية كثير حدود عند $+\infty$ هي نهاية حدّه الأعلى درجة: $\displaystyle {LIM}u_n={LIM}{L(a)}$.")
    else:
        parts = _split(g)
        qs = [] if any(q.base.has(n) and q.exp == sp.Rational(1, 2) for q in g.atoms(sp.Pow)) else [parts[1]] if parts and parts[1] is not None else [q.base for q in g.atoms(sp.Pow) if q.base.is_number and q.base != sp.E and q.exp == n]
        for q in qs:
            if abs(num(q)) < 1:
                why.append(_limit_geo(q) + ".")
            elif num(q) > 1 and (parts is None or parts[2] != 0):
                why.append(rf"${L(q)}>1$، وبالتزايد المقارن: $\displaystyle {LIM}\frac{{n}}{{{powl(q)}}}=0$ و $\displaystyle {LIM}{powl(q)}=+\infty$.")
            elif num(q) > 1:
                why.append(rf"${L(q)}>1$، ومنه $\displaystyle {LIM}{powl(q)}=+\infty$.")
        if not qs:
            why += _conj(g)
        if (g.has(sp.log) or g.has(sp.exp)) and not why:
            why.append("نستعمل نهايات الدالتين الأسية واللوغاريتمية (والتزايد المقارن عند الحاجة).")
    if not why and (g.has(sp.Pow) and any(q.exp.has(n) for q in g.atoms(sp.Pow))):
        why.append("نستعمل التزايد المقارن: $q^n$ (مع $q>1$) تتغلب على كل قوة للعدد $n$.")
    return lim, why


def _conj(g):
    """sqrt(a) - sqrt(b): infinity minus infinity removed with the conjugate"""
    ar = sp.Add.make_args(g)
    if len(ar) < 2 or not any(q.exp == sp.Rational(1, 2) and q.base.has(n) for q in g.atoms(sp.Pow)):
        return []
    rt = [t for t in ar if any(q.exp == sp.Rational(1, 2) and q.base.has(n) for q in t.atoms(sp.Pow))]
    a, b = rt[0], sum((t for t in ar if t is not rt[0]), sp.Integer(0))
    t = sp.Symbol("t", positive=True)
    try:
        la, lb = sp.limit(a.subs(n, t), t, sp.oo), sp.limit(b.subs(n, t), t, sp.oo)
        if {la, lb} != {sp.oo, -sp.oo}:
            return []
    except Exception:
        return []
    top, bot = sp.simplify(sp.expand(a ** 2 - b ** 2)), a - b
    if num(bot.subs(n, 5)) < 0:
        top, bot = -top, -bot
    return [rf"حالة عدم تعيين من الشكل $+\infty-\infty$. نضرب ونقسم على المرافق: $u_n=\dfrac{{{L(top)}}}{{{L(bot)}}}$."]


def _sum_exp(g, p0, ts):
    """g = A q^n + B n + C"""
    parts = _split(g)
    if not parts or p0 != 0:
        return None
    A, q, B, C = parts
    pw = q is not None
    S = (A * (1 - q ** (n + 1)) / (1 - q) if pw else 0) + B * n * (n + 1) / 2 + C * (n + 1)
    if not _same(S, _partial(ts)):
        return None
    it = [("text", "$S_n=u_0+u_1+\\cdots+u_n$ (عدد الحدود $n+1$):")]
    if pw and not (B or C):
        it.append(("math", r"S_{n}=u_{0}\times\frac{1-q^{n+1}}{1-q}"))
    elif not pw:
        it.append(("math", r"S_{n}=\frac{n+1}{2}\left(u_{0}+u_{n}\right)"))
    else:
        it.append(("math", "S_{n}=" + lin([(A, r"\left(1+q+\cdots+q^{n}\right)"), (B, r"\left(0+1+\cdots+n\right)"), (C, r"\left(n+1\right)")]) + rf"\quad (q={L(q)})"))
    if pw:
        k = sp.radsimp(sp.simplify(A / (1 - q)))
        it.append(("result", "S_{n}=" + bare(lin([geo_sum(k, q), (B, r"\frac{n(n+1)}{2}"), (C, r"\left(n+1\right)")]))))
    else:
        it.append(("result", f"S_{{n}}={L(sp.factor(S))}"))
    return S, it


# ------------------------------------------------------------------ arithmetic / geometric from two data
def analyse_known(kind, p, up, q=None, uq=None, ratio=None, s=0):
    """kind 'a' or 'g'; data: u_p and the ratio, or u_p and u_q"""
    ix, out, cases = Ix(s), [], []
    if min(p, p if q is None else q) < s:
        raise Bad("الحد الأول هو $u_1$: اختر رتبة لا تقل عن $1$.")
    if ratio is None:
        if p == q:
            raise Bad("اختر رتبتين مختلفتين.")
        if p > q:
            p, up, q, uq = q, uq, p, up
        k = q - p
        if kind == "a":
            r = sp.simplify((uq - up) / k)
            out = [("حساب الأساس", [("math", rf"u_{{{q}}}=u_{{{p}}}+{k}\,r"), ("math", rf"r=\frac{{u_{{{q}}}-u_{{{p}}}}}{{{k}}}=\frac{{{L(uq)}-{par(up)}}}{{{k}}}"), ("result", f"r={L(r)}")])]
            cases = [r]
        else:
            if up == 0 or uq == 0:
                raise Bad("حدود المتتالية الهندسية هنا غير معدومة.")
            c = sp.simplify(uq / up)
            it = [("math", rf"u_{{{q}}}=u_{{{p}}}\times q^{{{k}}}"), ("math", rf"q^{{{k}}}=\frac{{{L(uq)}}}{{{L(up)}}}={L(c)}")]
            if k % 2 == 0 and num(c) < 0:
                raise Bad(rf"لا توجد متتالية هندسية حقيقية: $q^{{{k}}}={L(c)}$ سالب.")
            root = sp.simplify(sp.root(abs(c), k))
            cases = [root, -root] if k % 2 == 0 else [root if num(c) > 0 else -root]
            it.append(("result", r"\quad\text{,}\quad ".join(f"q={L(t)}" for t in cases)))
            if len(cases) == 2:
                it.append(("text", "يوجد أساسان ممكنان: ندرس كل حالة (غالبًا يعطي التمرين إشارة الحدود لاختيار واحد)."))
            out = [("حساب الأساس", it)]
    else:
        if kind == "g" and ratio == 0:
            raise Bad("أساس المتتالية الهندسية غير معدوم.")
        cases = [ratio]
    res = {"full": [], "free": [], "cases": [], "start": s}
    for r in cases:
        sfx = f" (الحالة $q={L(r)}$)" if len(cases) > 1 else ""
        if kind == "a":
            e = sp.expand(up + (n - p) * r)
            u0 = e.subs(n, s)
            txt = lin([(r, "n"), (e.subs(n, 0), "")])
            S = sp.factor(ix.c * (2 * u0 + r * ix.e) / 2)
            sec = [("عبارة الحد العام", [("math", rf"u_{{n}}=u_{{{p}}}+(n-{p})\,r" if p else r"u_{n}=u_{0}+n\,r"), ("result", f"u_{{n}}={txt}")]),
                   ("اتجاه التغير والنهاية", [("ok", "$r=0$، المتتالية ثابتة.")] if r == 0 else [
                       ("ok", f"$r={L(r)}{'>' if num(r) > 0 else '<'}0$، إذن $(u_n)$ {'متزايدة' if num(r) > 0 else 'متناقصة'} تمامًا."),
                       ("result", LIM + rf"u_{{n}}={'+' if num(r) > 0 else '-'}\infty")]),
                   ("المجموع", [("math", ix.sum.strip("$")), ("math", rf"S_{{n}}=\frac{{{ix.cx}}}{{2}}\left(u_{{{s}}}+u_{{n}}\right)"), ("result", f"S_{{n}}={L(S)}")])]
        else:
            u0 = sp.radsimp(sp.simplify(up / r ** (p - s)))
            e = u0 * r ** ix.e
            S = ix.c * u0 if r == 1 else u0 * (1 - r ** ix.c) / (1 - r)
            var = ("ok", "$q=1$، المتتالية ثابتة.") if r == 1 else ("ok", "$q<0$، الحدود تغيّر إشارتها، إذن $(u_n)$ ليست رتيبة.") if num(r) < 0 else \
                ("ok", f"$u_{s}={L(u0)}{'>' if num(u0) > 0 else '<'}0$ و $q={L(r)}{'>' if num(r) > 1 else '<'}1$، إذن $(u_n)$ "
                       f"{'متزايدة' if (num(r) > 1) == (num(u0) > 0) else 'متناقصة'} تمامًا.")
            if r == 1:
                li = [("result", LIM + f"u_{{n}}={L(u0)}")]
            elif abs(num(r)) < 1:
                li = [("text", _limit_geo(r) + "، ومنه:"), ("result", LIM + "u_{n}=0")]
            elif num(r) > 1:
                li = [("result", LIM + rf"u_{{n}}={'+' if num(u0) > 0 else '-'}\infty")]
            else:
                li = [("ok", r"$q\leqslant -1$، إذن $(u_n)$ ليس لها نهاية.")]
            k = None if r == 1 else sp.radsimp(sp.simplify(u0 / (1 - r)))
            sec = [("عبارة الحد العام", [("math", rf"u_{{n}}=u_{{{p}}}\times q^{{n-{p}}}" if p else r"u_{n}=u_{0}\times q^{n}"), *_geo_term(u0, r, p, ix)]),
                   ("اتجاه التغير والنهاية", [var] + li),
                   ("المجموع", [("math", ix.sum.strip("$")), ("math", rf"S_{{n}}=u_{{{s}}}\times\frac{{1-q^{{{ix.cx}}}}}{{1-q}}" if r != 1 else rf"S_{{n}}={'(n+1)' if s == 0 else 'n'}\,u_{{{s}}}"),
                                ("result", "S_{n}=" + (L(S) if r == 1 else bare(lin([geo_sum(k, r, ix.cx)]))))])]
        res["full"] += [(t + sfx, i) for t, i in sec]
        res["cases"].append((r, e, S))
    ts = [res["cases"][0][1].subs(n, k) for k in range(s, 12 + s)]
    res["terms"] = [sp.simplify(t) for t in ts]
    res["free"] = out + [("حساب الحدود الأولى", _first_terms(res["terms"], s))]
    return res
