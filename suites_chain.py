# -*- coding: utf-8 -*-
"""Heredity of an induction «from u_n to u_{n+1}» (teacher 2026-12-21): instead of the variations of f, the pupil starts from
the hypothesis on u_n and applies to every side the operations that build f(u_n): add, multiply, inverse, square root,
square, cube, exp, ln. Each step says why the order is kept or reversed. ops(f) is None when f is not such a chain
(x written more than once even after splitting the fraction): then the variations of f are used."""
import math

import sympy as sp

x = sp.Symbol("x", real=True)
INF = float("inf")


def _count(e):
    return sum(1 for a in sp.preorder_traversal(e) if a == x)


def form(f):
    """f written with x once (a fraction is split: (2x+1)/(x+1) = 2 - 1/(x+1)), or None"""
    g = f
    if _count(g) > 1:
        try:
            g = sp.apart(sp.together(f), x) if f.is_rational_function(x) else None
        except Exception:
            g = None
        if g is None or _count(g) != 1:
            return None
    return g


def ops(f):
    """innermost operation first, or None"""
    g = form(f)
    if g is None:
        return None
    out, e = [], g
    while e != x:
        if e.is_Add:
            c, rest = e.as_independent(x, as_Add=True)
            if c == 0:
                return None
            out.append(("add", c))
            e = rest
        elif e.is_Mul:
            k, rest = e.as_independent(x, as_Add=False)
            if k == 1 or not k.is_number:
                return None
            out.append(("mul", k))
            e = rest
        elif e.is_Pow and not e.exp.has(x):
            p = e.exp
            if p.is_number and p < 0:
                out.append(("inv", None))
                e = e.base ** (-p)
                continue
            if p not in (sp.Rational(1, 2), 2, 3):
                return None
            out.append(({sp.Rational(1, 2): "sqrt", 2: "sq", 3: "cube"}[p], None))
            e = e.base
        elif isinstance(e, sp.exp):
            out.append(("exp", None))
            e = e.args[0]
        elif isinstance(e, sp.log):
            out.append(("ln", None))
            e = e.args[0]
        else:
            return None
    return out[::-1]


def _f(v):
    try:
        return float(v)
    except Exception:
        return float(sp.N(v)) if v not in (sp.oo, -sp.oo) else (INF if v == sp.oo else -INF)


def _apply(op, k, v):
    """op on a sympy value or expression"""
    if op == "add":
        return v + k
    if op == "mul":
        return k * v
    if op == "inv":
        return 1 / v
    if op == "sqrt":
        return sp.sqrt(v)
    if op == "sq":
        return v ** 2
    if op == "cube":
        return v ** 3
    return sp.exp(v) if op == "exp" else sp.log(v)


def _num(op, k, a):
    """op on a float (range of the middle term)"""
    try:
        if op == "add":
            return a + _f(k)
        if op == "mul":
            return a * _f(k)
        if op == "inv":
            return 0.0 if math.isinf(a) else 1 / a
        if op == "sqrt":
            return math.sqrt(a)
        if op in ("sq", "cube"):
            return a ** (2 if op == "sq" else 3)
        if op == "exp":
            return 0.0 if a == -INF else math.exp(min(a, 700))
        return -INF if a == 0 else math.log(a)
    except (ValueError, ZeroDivisionError, OverflowError):
        return None


def _neat(v):
    if v.free_symbols:
        return v
    from suites_engine import L
    ws = []
    for h in (lambda w: sp.together(sp.expand(sp.radsimp(w))), lambda w: sp.radsimp(sp.simplify(w))):
        try:
            ws.append(h(v))
        except Exception:
            pass
    return min(ws, key=lambda w: len(L(w)))


def heredity(f, sides, rng, names, known=(), trace=None):
    """sides: the inequality in increasing order, e.g. [1, U, 2] or [U, V]; rng: (lo, hi) floats, the values u_n may take;
    names: {sympy expression of the end: latex name}, e.g. {f(U): 'u_{n+1}'}. -> items, or None"""
    chain = ops(f)
    if not chain:
        return None
    lo, hi = rng
    items, cur = [], list(sides)
    from suites_engine import L, U
    g = form(f)
    if sp.srepr(g) != sp.srepr(f):
        items += [("text", "نكتب $u_{n+1}$ على الشكل:"), ("math", "u_{n+1}=" + L(g.subs(x, U)))]
    line = lambda s: r"\leqslant ".join(L(_neat(t)) for t in s)
    for op, k in chain:
        rev = False
        if op == "add":
            say = f"نضيف ${L(k)}$ إلى أطراف المتباينة:" if _f(k) > 0 else f"نطرح ${L(-k)}$ من أطراف المتباينة:"
        elif op == "mul":
            kk = _f(k)
            rev = kk < 0
            if k.is_Rational and k.p == 1 and k.q > 1:
                say = f"نقسم أطراف المتباينة على العدد الموجب ${k.q}$:"
            else:
                say = f"نضرب أطراف المتباينة في العدد {'السالب' if rev else 'الموجب'} ${L(k)}$" + (" فيتغير اتجاه المتباينة:" if rev else ":")
        elif op == "inv":
            if lo is None or hi is None or (lo <= 0 <= hi):
                return None
            rev = True
            say = (r"الأطراف موجبة تمامًا، والدالة مقلوب متناقصة تمامًا على $]0;+\infty[$، فنأخذ المقلوب ويتغير اتجاه المتباينة:" if lo > 0 else
                   r"الأطراف سالبة تمامًا، والدالة مقلوب متناقصة تمامًا على $]-\infty;0[$، فنأخذ المقلوب ويتغير اتجاه المتباينة:")
        elif op == "sqrt":
            if lo is None or lo < 0:
                return None
            say = r"الأطراف موجبة، والدالة جذر تربيعي متزايدة تمامًا على $[0;+\infty[$:"
        elif op == "sq":
            if lo is not None and lo >= 0:
                say = r"الأطراف موجبة، والدالة مربع متزايدة تمامًا على $[0;+\infty[$:"
            elif hi is not None and hi <= 0:
                rev = True
                say = r"الأطراف سالبة، والدالة مربع متناقصة تمامًا على $]-\infty;0]$، فيتغير اتجاه المتباينة:"
            else:
                return None
        elif op == "cube":
            say = r"الدالة مكعب متزايدة تمامًا على $\mathbb{R}$:"
        elif op == "exp":
            say = r"الدالة الأسية متزايدة تمامًا على $\mathbb{R}$:"
        else:
            if lo is None or lo <= 0:
                return None
            say = r"الأطراف موجبة تمامًا، والدالة $\ln$ متزايدة تمامًا على $]0;+\infty[$:"
        cur = [_apply(op, k, t) for t in cur]
        a, b = _num(op, k, lo), _num(op, k, hi)
        if a is None or b is None:
            return None
        if rev:
            cur.reverse()
            a, b = b, a
        lo, hi = a, b
        items += [("text", say), ("math", line(cur))]
        if trace is not None:
            trace.append(list(cur))
    def name(t):
        if t in names or sp.simplify(t) in names:
            return names.get(t) or names[sp.simplify(t)]
        for v, tx in known:
            if not t.free_symbols and abs(sp.N(t - v, 30)) < 1e-25:
                return tx
        return None
    end = [name(t) for t in cur]
    if any(t.free_symbols for t, nm in zip(cur, end) if nm is None):
        return None
    items += [("text", "أي:"), ("math", r"\leqslant ".join(nm if nm else L(_neat(t)) for t, nm in zip(cur, end)))]
    return items
