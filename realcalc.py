# -*- coding: utf-8 -*-
"""Real functions of the secondary school where SymPy alone goes wrong (found 2026-12-31 by typing what pupils type):
the limit of 2^x at -oo (SymPy 1.14 says +oo), the derivative of |ln x| (a formula with delta), x/ln x "defined" at 0."""
import mpmath
import sympy as sp


def diff(e, x):
    """derivative with (|u|)' = u'.u/|u|"""
    e = sp.sympify(e)
    if not e.has(sp.Abs):
        return sp.diff(e, x)
    outer = {}

    def walk(t):
        if t.func == sp.Abs:
            return outer.setdefault(t, sp.Dummy("A", nonnegative=True))
        return t.func(*[walk(a) for a in t.args]) if t.args and t.has(sp.Abs) else t
    g = walk(e)
    r = sp.diff(g, x)
    for a, s in outer.items():
        u = a.args[0]
        r += sp.diff(g, s) * diff(u, x) * u / a
    return r.subs({s: a for a, s in outer.items()})


def defined_at(e, x, v):
    """is e(v) really computable, step by step?  0/ln 0 is not 0"""
    try:
        for t in sp.preorder_traversal(e):
            if not t.has(x):
                continue
            if t.func == sp.log and not sp.N(t.args[0].subs(x, v)) > 0:
                return False
            if t.is_Pow:
                b = sp.N(t.base.subs(x, v))
                k = t.exp
                if k.is_number and (k.is_negative and abs(b) < 1e-12 or k.is_Rational and k.q % 2 == 0 and b < -1e-12):
                    return False
                if t.exp.has(x) and not defined_at(t.exp, x, v):
                    return False
            if t.func == sp.tan and abs(sp.N(sp.cos(t.args[0].subs(x, v)))) < 1e-12:
                return False
        return True
    except (TypeError, ValueError):
        return False


def _sample(e, x, v, side):
    """values of e nearer and nearer to v, with many digits; None when they cannot be computed"""
    f = sp.lambdify(x, e, "mpmath")
    out = []
    with mpmath.workdps(60):
        w = None if v in (sp.oo, -sp.oo) else mpmath.mpf(str(sp.N(v, 60)))
        for k in ((2, 3, 4, 5) if w is None else (4, 8, 12, 16)):
            t = (mpmath.mpf(10) ** k + mpmath.mpf(1) / 7) * (1 if v == sp.oo else -1) if w is None else w + side * mpmath.mpf(10) ** -k
            y = f(t)
            if abs(mpmath.im(y)) > 1e-30:
                return None
            out.append(mpmath.re(y))
    return out if all(mpmath.isfinite(q) for q in out) else None


def limit(e, x, v, side="+"):
    """limit of SymPy, with a^x written e^(x ln a), then compared with the values of the function; None when they disagree"""
    e = sp.sympify(e).replace(lambda t: t.is_Pow and t.base.is_number and t.base.is_positive and t.base != sp.E and t.exp.has(x),
                              lambda t: sp.exp(t.exp * sp.log(t.base)))
    r = sp.limit(e, x, v) if v in (sp.oo, -sp.oo) else sp.limit(e, x, v, dir=side)
    if e.has(sp.sin, sp.cos, sp.tan) or not (r.is_number or r in (sp.oo, -sp.oo)):
        return r
    try:
        s = _sample(e, x, v, 1 if side == "+" else -1)
        if s is None:
            return r
        if r in (sp.oo, -sp.oo):
            ok = (s[-1] > 0) == (r == sp.oo) and abs(s[-1]) > abs(s[0])
        else:
            L = mpmath.mpf(str(sp.N(r, 60)))
            ok = abs(s[-1] - L) < 1e-9 or abs(s[-1] - L) < abs(s[0] - L)
    except Exception:
        return r
    return r if ok else None
