# -*- coding: utf-8 -*-
"""Two frequent Bac exercises on sequences (no Streamlit here):
analyse_pair: u_{n+1} = f(u_n) and v_n = h(u_n) is given -> v_n geometric or arithmetic, v_n and u_n in terms of n, limit, sums;
analyse_sys: an arithmetic or geometric sequence given by two equations between its terms.
Every closed form is compared with the terms computed one by one; a section that does not agree is not shown."""
import re

import mpmath
import sympy as sp

import suites_engine as E
from suites_engine import LIM, U, W, Bad, Ix, dec, eq, lin, n, num, par, powl, short, x

V = sp.Symbol("v_{n}", real=True)


# ------------------------------------------------------------------ small tools
def _one(t):
    """\\left(\\left(a\\right)\\right) -> one pair of brackets"""
    k = 0
    while True:
        k = t.find(r"\left(\left(", k)
        if k < 0:
            return t
        d, ends = 0, []
        for m in re.finditer(r"\\left\(|\\right\)", t[k:]):
            d += 1 if "left" in m[0] else -1
            if "right" in m[0] and d in (0, 1):
                ends.append((d, m.start() + k, m.end() + k))
            if d == 0:
                break
        if len(ends) == 2 and ends[0][2] == ends[1][1]:
            t = t[:k] + t[k + 6:ends[0][2]] + t[ends[1][2]:]
        else:
            k += 6


def L(e):
    """LaTeX, with u_n/2^n instead of 2^{-n} u_n"""
    e = sp.sympify(e)
    neg = [q for q in e.atoms(sp.Pow) if q.base.is_number and q.exp.has(n) and not q.exp.has(x, U) and q.exp.could_extract_minus_sign()]
    if neg:
        e = e.xreplace({q: 1 / sp.Symbol(powl(q.base, E.L(-q.exp)), positive=True) for q in neg})
    return _one(E.L(e))


def exact(v, tol=1e-18):
    """a 30-digit number -> the short exact number behind it, or None"""
    v = sp.N(v, 34)
    if abs(v) < 1e-25:
        return sp.Integer(0)

    def rat(t, big=20000):
        q = sp.nsimplify(t, rational=True, tolerance=sp.Float(10) ** -22)
        return q if q.is_Rational and q.q <= big and abs(sp.N(q - t, 34)) <= tol * max(1, abs(t)) else None
    q = rat(v)
    if q is not None:
        return q
    sg = sp.sign(v)
    q = rat(v * v)
    if q is not None:
        return sg * sp.sqrt(q)
    q = rat(sp.log(abs(v)), 60)
    if q is not None:
        return sg * sp.exp(q)
    q = rat(sp.exp(v)) if abs(v) < 25 else None       # ln of a rational
    if q is not None:
        return sp.log(q)
    for k in range(-8, 9):
        q = rat(v * sp.exp(-k), 500)
        if q is not None:
            return q * sp.exp(k)
    return None


def _quiet(f, *a, **k):
    try:
        return f(*a, **k)
    except Exception:
        return None


def _times(t, names):
    """3 2^{n} -> 3 x 2^{n}"""
    for nm in names:
        t = re.sub(r"(?<=[\d}]) +(?=" + re.escape(nm) + ")", lambda m: r" \times ", t)
    return t


def _wrap(h, F):
    """brackets needed around F when it takes the place of u in h?"""
    if F.startswith("-"):
        return True
    if not re.search(r"[+-]", re.sub(r"\{[^{}]*\}", "", re.sub(r"\{[^{}]*\}", "", re.sub(r"\{[^{}]*\}", "", re.sub(r"\{[^{}]*\}", "", F))))):
        return False                                   # one fraction or one product
    for e in sp.preorder_traversal(h):
        if e.is_Pow and e.base in (x, W) and e.exp not in (-1, sp.Rational(1, 2)):
            return True
        if e.is_Mul and any(a in (x, W) for a in e.args) and len([a for a in e.args if not (a.is_Pow and num_neg(a.exp))]) > 1:
            return True
    return False


def num_neg(e):
    return bool(e.is_number and e < 0)


def put(h, t, t2=None, nxt=True):
    """LaTeX of h with the text t in the place of u_n (and n+1 in the place of n)"""
    q = h.subs({x: sp.Symbol(t, real=True), W: sp.Symbol(t2 or "u_{n+2}", real=True)}, simultaneous=True)
    return L(q.subs(n, n + 1) if nxt else q)


def _flip(e, at):
    """(N, D) with D > 0 for the values in use"""
    N, D = sp.fraction(sp.together(e))
    v = _quiet(num, D.subs(at))
    if v is not None and v < 0:
        N, D = sp.expand(-N), sp.expand(-D)
    if D.could_extract_minus_sign() and not D.is_Add:
        N, D = sp.expand(-N), -D
    return N, D


def _frac(N, D):
    return L(N) if D == 1 else rf"\frac{{{L(N)}}}{{{L(D)}}}"


# ------------------------------------------------------------------ v_n = h(u_n): its nature
def _step(f, h):
    """v_{n+1} as a function of u_n and n"""
    f1 = f
    f2 = f.subs(n, n + 1).subs(x, f)
    return h.subs(n, n + 1).subs({W: f2, x: f1}, simultaneous=True)


def _samples(ts, s):
    vs = [num(t) for t in ts[:6]]
    lo, hi = min(vs), max(vs)
    return [(sp.Rational(str(round(lo + (hi - lo) * k, 6))), s + j) for k, j in ((.31, 0), (.5, 1), (.77, 2), (.93, 4))] if hi - lo > 1e-9 else []


def _digits(f, hv, u0, s, k=6):
    """v_s, v_{s+1}... with 60 digits"""
    out, u = [], sp.N(u0, 60)
    for j in range(k):
        v = _quiet(lambda: sp.N(hv.subs({x: u, n: s + j}), 60))
        if v is None or not v.is_number or v.has(sp.I, sp.zoo, sp.nan, sp.oo):
            break
        out.append(v)
        u = sp.N(f.subs({x: u, n: s + j}), 60)
    return out


def _nature(f, h, hv, ts, vs, s):
    """('g', q) or ('a', r) or ('c', value) or None, and True when it is an identity in u_n (a proof, not only the first terms)"""
    v = _digits(f, hv, ts[0], s)
    if len(v) < 4:
        return None, False
    if all(abs(t - v[0]) < 1e-18 * max(1, abs(v[0])) for t in v):
        return ("c", vs[0]), True
    h1 = _step(f, h)
    for kind in ("g", "a"):
        if kind == "g" and any(abs(t) < 1e-25 for t in v):
            continue
        c = [(b / a if kind == "g" else b - a) for a, b in zip(v, v[1:])]
        if any(abs(t - c[0]) > 1e-16 * max(1, abs(c[0])) for t in c):
            continue
        k = _quiet(lambda: sp.simplify(h1 / hv if kind == "g" else h1 - hv))
        if k is None or k.free_symbols or sp.count_ops(k) > 8 or abs(sp.N(k, 30) - c[0]) > 1e-12 * max(1, abs(c[0])):
            k = exact(c[0])
        if k is None:
            return None, False
        k = sp.logcombine(k, force=True) if k.has(sp.log) else sp.radsimp(sp.simplify(k))
        ok, seen = True, 0
        for a, j in _samples(ts, s):
            try:
                A, B = sp.N(h1.subs({x: a, n: j}), 30), sp.N(hv.subs({x: a, n: j}), 30)
                if A.has(sp.I, sp.zoo, sp.nan) or B.has(sp.I, sp.zoo, sp.nan):
                    continue
                seen += 1
                ok = ok and abs(A - (k * B if kind == "g" else k + B)) < 1e-12 * max(1, abs(A))
            except Exception:
                continue
        return (kind, k), ok and seen > 0
    return None, False


def _proof(f, h, hv, kind, k):
    """the lines from v_{n+1} = h(u_{n+1}) to q v_n or v_n + r"""
    F = L(f.subs(x, U))
    if any(q.is_Pow and q.exp == -1 and q.base.has(x, W) for q in sp.preorder_traversal(h)):
        F = F.replace(r"\frac", r"\dfrac")               # a fraction inside a fraction: keep it readable
    t = rf"\left({F}\right)" if _wrap(h, F) else F
    a = put(h, "u_{n+1}")
    if h.has(W):                                # v_n = u_{n+1} - u_n: everything with u_n
        lines = [f"v_{{n}}={L(h.subs(x, U))}={L(sp.factor(sp.simplify(hv.subs(x, U))))}", f"v_{{n+1}}={put(hv, 'u_{n+1}')}"]
        h = hv
        t = rf"\left({F}\right)" if _wrap(h, F) else F
    else:
        lines = [f"v_{{n+1}}={a}"]
    lines.append("=" + put(h, t))
    h1, mid = _step(f, h), None
    if h.has(sp.log):
        # ln(A) -> ln of the simplest form of A
        g = h1.replace(sp.log, lambda q: sp.log(sp.factor(sp.simplify(q))))
        mid = L(g.subs(x, U))
    elif not h1.has(sp.Pow) or all(q.exp.is_Integer for q in h1.atoms(sp.Pow)):
        N, D = sp.fraction(sp.together(h))
        Nf, Df = sp.fraction(sp.together(f))
        if sp.Poly(N, x).degree() <= 1 and sp.Poly(D, x).degree() <= 1:
            b1, b0 = sp.Poly(N, x).coeff_monomial(x), sp.Poly(N, x).coeff_monomial(1)
            d1, d0 = sp.Poly(D, x).coeff_monomial(x), sp.Poly(D, x).coeff_monomial(1)
            N2, D2 = sp.expand(b1 * Nf + b0 * Df), sp.expand(d1 * Nf + d0 * Df)
            if D2.has(x):
                mid = rf"\frac{{{L(N2.subs(x, U))}}}{{{L(D2.subs(x, U))}}}"
            else:
                mid = L(sp.expand(sp.cancel(h1)).subs(x, U))
    if mid is None:
        g = _quiet(lambda: sp.factor(sp.simplify(h1)))
        if g is not None and sp.count_ops(g) < 30:
            mid = L(g.subs(x, U))
    if mid and "=" + mid != lines[-1]:
        lines.append("=" + mid)
    base = L(hv.subs(x, U)) if h is hv or not h.has(W) else L(hv.subs(x, U))
    if kind == "g":
        hh = hv.subs(x, U)
        body = rf"\left({base}\right)" if hh.is_Add or base.startswith("-") else base
        last = "=" + (body if k == 1 else "-" + body if k == -1 else (rf"\left({L(k)}\right)" if k.is_Add or num(k) < 0 else L(k)) + r"\times " + body)
        res = f"v_{{n+1}}={lin([(k, 'v_{n}')])}"
    else:
        last = "=" + lin([(1, base), (k, "")])
        res = f"v_{{n+1}}={lin([(1, 'v_{n}'), (k, '')])}"
    if last not in lines:
        lines.append(last)
    return lines, res


# ------------------------------------------------------------------ u_n from v_n
def _invert(hv, ts, vs, s):
    """u_n = g(v_n, n), the branch that gives the computed terms"""
    sols = _quiet(lambda: sp.solve(sp.Eq(hv, V), x)) or []
    for g in sols:
        ok = True
        for j in range(min(5, len(ts))):
            t = _quiet(lambda: num(g.subs({V: vs[j], n: s + j})))
            if t is None or abs(t - num(ts[j])) > 1e-9 * max(1, abs(num(ts[j]))):
                ok = False
                break
        if ok:
            return sp.simplify(g)
    return None


def _closed(g, kind, k, v0, ix):
    """(u_n as a formula for numbers, its LaTeX)"""
    e = ix.e
    true = g.subs(V, v0 * k ** e if kind == "g" else v0 + k * e)
    if kind == "g":
        bases = {q.base for q in g.atoms(sp.Pow) if q.exp.has(n) and q.base.is_number}
        c = bases.pop() if len(bases) == 1 else sp.Integer(1)
        if c != 1 and k * c == 1:
            c = 1 / c
        qq = sp.radsimp(sp.simplify(k / c))
        Q = sp.Symbol(powl(qq, ix.ex), positive=num(qq) > 0, real=True)
        C = sp.Symbol(powl(c), positive=True)
        t = g.subs(V, v0 * c ** (-ix.s) * (1 if qq == 1 else Q) * C) if c != 1 else g.subs(V, v0 * Q)
        if c != 1:
            t = sp.simplify(t.subs({c ** n: C, c ** -n: 1 / C, (1 / c) ** n: 1 / C}))
            if qq == 1 and num(c) < 1 and t.has(C):          # 4 - 3 x 2^n rather than (1/2)^n below
                C2 = sp.Symbol(powl(1 / c), positive=True)
                t, C, c = sp.expand(sp.simplify(t.subs(C, 1 / C2))), C2, 1 / c
        names = [Q.name, C.name]
        vals = {Q: sp.N(qq ** (5 - ix.s)), C: sp.N(c ** 5), n: 5}
    else:
        r = sp.exp(k)
        t = g.subs(V, v0 + k * e)
        names, vals = [], {n: 5}
        if g.has(sp.exp) and k.has(sp.log):
            T = sp.Symbol("T", positive=True)
            t2 = sp.expand(g.subs(V, sp.log(T)))
            if t2.has(T) and not t2.has(sp.log):
                r = sp.simplify(r)
                Q = sp.Symbol(powl(r, ix.ex), positive=True)
                t = t2.subs(T, sp.simplify(sp.exp(v0)) * Q)
                names, vals = [Q.name], {Q: sp.N(r ** (5 - ix.s)), n: 5}
    if kind == "g" and c == 1 and g.is_Pow and g.exp == sp.Rational(1, 2):
        N, D = _flip(sp.cancel(sp.together(g.base.subs(V, v0 * Q))), vals)
        return true, _times(rf"\sqrt{{{_frac(N, D)}}}", names)
    t = sp.simplify(t) if not t.has(sp.exp) else t
    if kind == "g" and names and not t.has(sp.exp):
        D = sp.denom(sp.together(t))
        if D.free_symbols == {Q} and sp.Poly(D, Q).is_monomial and sp.degree(D, Q) == 1 and num(qq) != 0:    # 2/2^n - 2
            Q2 = sp.Symbol(powl(1 / qq, ix.ex), positive=num(qq) > 0, real=True)
            t = sp.expand(sp.expand(t).subs(Q, 1 / Q2))
            names, vals = names + [Q2.name], {**vals, Q2: 1 / vals[Q]}
    if t.is_Add and not any(q.is_Pow and q.exp == -1 for q in t.atoms(sp.Pow)):
        # sum: the power first, like a pupil
        parts = [(q.as_coeff_Mul()) for q in t.as_ordered_terms()]
        pw = sorted(parts, key=lambda q: 0 if any(a.name in names for a in q[1].free_symbols) else 1 if q[1].has(n) else 2)
        tex = lin([(sp.Mul(*[a for a in sp.Mul.make_args(c * b) if a.is_number]), L(sp.Mul(*[a for a in sp.Mul.make_args(c * b) if not a.is_number])) if b.free_symbols else "") for c, b in pw])
    else:
        N, D = _flip(t, vals)
        tex = _frac(N, D)
    return true, _times(tex, names)


def _sum_v(kind, k, v0, ix):
    """S_n = v_s + ... + v_n: formula, lines"""
    s = ix.s
    if kind == "g" and k != 1:
        S = v0 * (1 - k ** ix.c) / (1 - k)
        it = [("math", "S_{n}=" + t) for t in E._sum_geo(v0, k, ix)]
        it.append(("result", "S_{n}=" + E.bare(lin([E.geo_sum(sp.radsimp(sp.simplify(v0 / (1 - k))), k, ix.cx)]))))
        return S, it
    S = ix.c * (2 * v0 + k * ix.e) / 2
    SS = sp.factor(sp.simplify(S)) if not S.has(sp.log) else S
    tex = L(SS) if not S.has(sp.log) else rf"\frac{{{ix.cx}}}{{2}}\left({lin([(2, L(v0)) if v0.func == sp.log else (2 * v0, ''), (k, ix.ex if ix.s == 0 else '(n-1)')])}\right)"
    return S, [("math", rf"S_{{n}}=\frac{{{ix.cx}}}{{2}}\left(v_{{{s}}}+v_{{n}}\right)"), ("result", f"S_{{n}}={tex}")]


def _partial(vals):
    out, t = [], 0
    for v in vals[:8]:
        t += num(v)
        out.append(t)
    return out


def _agree(e, vals, s):
    for j, v in enumerate(vals):
        t = _quiet(lambda: num(e.subs(n, s + j)))
        if t is None or abs(t - v) > 1e-8 * max(1, abs(v)):
            return False
    return True


def _more_sums(hv, g, kind, k, v0, ix, ts, vs):
    """the sums of the Bac: u_s+...+u_n, 1/(c u + d), the product of the v"""
    out, s, c = [], ix.s, ix.c
    S = v0 * (1 - k ** c) / (1 - k) if kind == "g" else c * (2 * v0 + k * ix.e) / 2
    body = lin([E.geo_sum(sp.radsimp(sp.simplify(v0 / (1 - k))), k, ix.cx)]) if kind == "g" else None

    def affine_sum(al, be, ga, name, left, vals):
        T = al * S + be * c + ga * n * (n + 1) / 2
        if not _agree(T, _partial(vals), s):
            return
        it = [("text", f"نضع $T_n={left}$. لدينا ${name}={lin([(al, 'v_{n}'), (ga, 'n'), (be, '')])}$، ومنه:"),
              ("math", "T_{n}=" + lin([(al, "S_{n}"), (ga, r"\left(0+1+\cdots+n\right)" if s == 0 else r"\left(1+2+\cdots+n\right)"), (be, ix.cnt)]))]
        if kind == "g":
            kk = sp.radsimp(sp.simplify(al * v0 / (1 - k)))
            it.append(("result", "T_{n}=" + lin([E.geo_sum(kk, k, ix.cx), (ga, r"\frac{n(n+1)}{2}"), (be, ix.cnt)])))
        else:
            it.append(("result", f"T_{{n}}={L(sp.factor(sp.simplify(T)))}"))
        out.append(("المجموع $T_n$", it))
    if g is not None and g.is_polynomial(V) and sp.degree(g, V) == 1:
        al, r = g.coeff(V, 1), sp.expand(g - g.coeff(V, 1) * V)
        if not al.has(n) and r.is_polynomial(n) and sp.degree(r, n) <= 1 and not (kind == "a" and not r.has(n)):
            affine_sum(al, r.subs(n, 0), r.coeff(n, 1), "u_n", rf"u_{s}+u_{s + 1}+\cdots+u_n", ts)
    N, D = sp.fraction(sp.together(hv))
    if not hv.has(n, sp.log) and N.is_polynomial(x) and D.is_polynomial(x) and D.has(x) and sp.degree(D, x) == 1 and sp.degree(N, x) <= 1:
        d1, d0, a1, a0 = D.coeff(x, 1), D.subs(x, 0), N.coeff(x, 1), N.subs(x, 0)
        t = sp.simplify(a0 - a1 * d0 / d1)
        # 1/(u + d0/d1) is affine in v
        m = sp.simplify(d0 / d1)
        al, be = sp.simplify(d1 / t), sp.simplify(-a1 / t)
        vals = [_quiet(lambda: 1 / (num(u) + num(m))) for u in ts[:8]]
        if None not in vals and not (al == 1 and be == 0):
            def w(i):
                return rf"\frac{{1}}{{u_{i}" + ("" if m == 0 else ("+" if num(m) > 0 else "-") + L(abs(m))) + "}"
            affine_sum(al, be, 0, w("{n}"), w(s) + "+" + w(s + 1) + r"+\cdots+" + w("{n}"), vals)
    if kind == "g" and k != 1:
        P = v0 ** c * k ** (n * (n + 1) / 2 if s == 0 else n * (n - 1) / 2)
        acc, p = [], 1.0
        for v in vs[:6]:
            p *= num(v)
            acc.append(p)
        if _agree(P, acc, s):
            e2 = r"\frac{n(n+1)}{2}" if s == 0 else r"\frac{n(n-1)}{2}"
            rk = "0+1+\\cdots+n" if s == 0 else "0+1+\\cdots+(n-1)"
            first = "" if v0 == 1 else powl(v0, ix.cx) + r"\times "
            out.append(("الجداء", [("math", rf"P_{{n}}=v_{s}\times v_{s + 1}\times\cdots\times v_{{n}}"), ("math", rf"P_{{n}}=v_{s}^{{{ix.cx}}}\times q^{{{rk}}}"),
                                   ("result", "P_{n}=" + first + powl(k, e2))]))
    if hv.func == sp.log and kind == "a":
        A = L(hv.args[0].subs(x, U))
        A0, R = sp.simplify(sp.exp(v0)), sp.simplify(sp.exp(k))
        pr = [_quiet(lambda: num(hv.args[0].subs({x: t, n: s + j}))) for j, t in enumerate(ts[:6])]
        if None not in pr:
            out.append(("الجداء", [("text", rf"نضع $w_n={A}$، أي $w_n=e^{{v_n}}$، ومنه:"),
                                   ("result", rf"w_{s}\times w_{s + 1}\times\cdots\times w_{{n}}=e^{{S_{{n}}}}=" + ("" if A0 == 1 else powl(A0, ix.cx) + r"\times ") + powl(R, r"\frac{n(n+1)}{2}" if s == 0 else r"\frac{n(n-1)}{2}"))]))
    return out


def analyse_pair(f, u0, h, s=0, how="u"):
    """u_{n+1} = f(u_n, n), first term u_s, and v_n = h(u_n, u_{n+1}, n); how: the way of the proof by induction"""
    if not (h.has(x) or h.has(W)):
        raise Bad("اكتب عبارة $v_n$ بدلالة $u_n$.")
    ix = Ix(s)
    res = E.analyse_rec(f, u0, s, aux=False, how=how)
    ts = res["terms"]
    if len(ts) < 4:
        raise Bad("حدود المتتالية كبيرة جدًا: غيّر المعطيات.")
    hv = h.subs(W, f)
    if h.has(W):
        hv = _quiet(lambda: sp.factor(sp.cancel(sp.together(hv)))) or hv
    vs = []
    for j, t in enumerate(ts[:9]):
        try:
            v = hv.subs({x: t, n: s + j})
            if v.has(sp.zoo, sp.nan, sp.oo):
                raise ValueError
            num(v)
        except Exception:
            if j >= 4:                                  # u_n already equal to its limit for the computer
                break
            raise Bad(f"الحد $v_{{{s + j}}}$ غير معرّف ($u_{{{s + j}}}{eq(t)}$): راجع عبارة $v_n$ أو الحد الأول.")
        if not v.has(sp.Float) and sp.count_ops(v) < 40:
            v = sp.simplify(v)
            if v.has(sp.log):
                v = min((v, sp.logcombine(v, force=True), sp.simplify(sp.expand_log(v, force=True))), key=sp.count_ops)
                if v.is_Add and any(not q.has(sp.log) for q in v.args):      # 2 - 2 ln 2, not 2 - ln 4
                    v = sp.expand_log(v, force=True)
        vs.append(v)
    res["full"] = [q for q in res["full"] if q[0] != "تخمين النهاية"]
    res["v"] = vs
    nat, proved = _nature(f, h, hv, ts, vs, s)
    head = f"v_{{n}}={L(h.subs(x, U))}"
    res["head_v"] = head
    firsts = [("math", rf"v_{{{s + j}}} {eq(v)}" + ("" if not short(v)[1] or v.is_Integer or v.is_Rational and False else rf" \approx {dec(v)}" if not v.is_Rational else "")) for j, v in enumerate(vs[:3])]
    res["v_nature"], res["v_first"] = nat, vs[0]
    if nat is None:
        res["full"].append(("طبيعة المتتالية $(v_n)$", firsts + [("ok", "$(v_n)$ ليست حسابية ولا هندسية: الفرق غير ثابت والنسبة غير ثابتة. راجع عبارة $v_n$.")]))
        return res
    kind, k = nat
    v0 = vs[0]
    if v0.has(sp.Float):
        v0 = exact(v0) or v0
    if kind == "c":
        res["full"].append(("طبيعة المتتالية $(v_n)$", firsts + [("ok", f"$(v_n)$ ثابتة: {ix.all}، $v_n={short(v0)[0]}$.")]))
        kind, k = "a", sp.Integer(0)
    elif not proved:
        w = "هندسية أساسها $q=" if kind == "g" else "حسابية أساسها $r="
        res["full"].append(("طبيعة المتتالية $(v_n)$", firsts + [("ok", f"من الحدود الأولى نخمّن أن $(v_n)$ {w}{L(k)}$.")]))
    else:
        lines, r = _proof(f, h, hv, kind, k)
        w = "هندسية أساسها $q=" if kind == "g" else "حسابية أساسها $r="
        res["full"].append(("طبيعة المتتالية $(v_n)$", [("text", f"{ix.all}، لدينا:")] + [("math", t) for t in lines] + [
            ("result", r), ("ok", f"إذن $(v_n)$ {w}{L(k)}$ وحدها الأول $v_{s}={L(v0)}$.")]))
    # v_n
    if kind == "g":
        vt = lin([(v0, powl(k, ix.ex))])
        it = [("math", rf"v_{{n}}=v_{{{s}}}\times q^{{{ix.ex}}}"), ("result", f"v_{{n}}={vt}")]
    else:
        c0 = sp.simplify(v0 - s * k)
        c0 = sp.logcombine(c0, force=True) if c0.has(sp.log) else c0
        vt = lin([(k, "n"), (c0, "")])
        it = [("math", rf"v_{{n}}=v_{{{s}}}+" + ("n" if s == 0 else "(n-1)") + r"\,r"), ("result", f"v_{{n}}={vt}")]
    if k != 0:
        res["full"].append(("كتابة $v_n$ بدلالة $n$", it))
    # u_n
    g = _invert(hv, ts, vs, s)
    if g is not None:
        done = _quiet(_closed, g, kind, k, v0, ix)
        if done and _agree(done[0], [num(t) for t in ts[:8]], s):
            expr, tex = done
            at = {V: sp.N(vs[3]), n: s + 3}
            N, D = _flip(g, at) if not g.has(sp.exp) else (g, sp.Integer(1))
            res["expr"] = expr
            res["full"].append(("استنتاج $u_n$ بدلالة $n$", [
                ("text", "من عبارة $v_n$ نستخرج $u_n$:"), ("math", f"{L(hv.subs(x, U))}=v_{{n}}"), ("math", f"u_{{n}}={_frac(N, D)}"), ("text", "ومنه:"), ("result", f"u_{{n}}={tex}")]))
            _limit(res, expr, kind, k, v0, ix, ts)
    # sums
    if k != 0 and not (kind == "g" and k == 1):
        S, it = _sum_v(kind, k, v0, ix)
        if _agree(S, _partial(vs), s):
            res["sum_v"] = S
            res["full"].append(("المجموع $S_n$", [("text", rf"$S_n=v_{s}+v_{s + 1}+\cdots+v_n$ (عدد الحدود ${ix.cx}$):")] + it))
            res["full"] += _quiet(_more_sums, hv, g, kind, k, v0, ix, ts, vs) or []
    return res


def _limit(res, expr, kind, k, v0, ix, ts):
    """limit of u_n from its formula"""
    t = sp.Symbol("t", positive=True)
    if kind == "g" and num(k) < 0:
        if abs(num(k)) >= 1:
            return
        # |q|^n and (-|q|)^n have the same limit 0
        e2 = expr.subs(k ** ix.e, 0).subs(k ** n, 0)
        if any(q.base.is_number and num(q.base) < 0 and q.exp.has(n) for q in e2.atoms(sp.Pow)):
            return
        lim = _quiet(lambda: sp.limit(e2.subs(n, t), t, sp.oo)) if e2.has(n) else e2
    else:
        lim = _quiet(lambda: sp.limit(expr.subs(n, t), t, sp.oo))
    if lim is None or not isinstance(lim, sp.Expr) or lim.has(sp.nan, sp.zoo, sp.Limit, sp.AccumBounds):
        return
    lim = sp.radsimp(sp.simplify(lim)) if lim.is_finite else lim
    a, b = num(ts[3]), num(ts[min(len(ts) - 1, 30)])
    if lim.is_finite and abs(b - num(lim)) > abs(a - num(lim)) + 1e-9:
        return
    if not lim.is_finite and (lim not in (sp.oo, -sp.oo) or (b - a) * (1 if lim == sp.oo else -1) <= 0):
        return
    if kind == "g":
        why = E._limit_geo(k, ix.ex) if abs(num(k)) < 1 else rf"${L(k)}>1$، ومنه $\displaystyle {LIM}{powl(k, ix.ex)}=+\infty$" if num(k) > 1 else ""
    else:
        why = rf"$\displaystyle {LIM}v_{{n}}={'+' if num(k) > 0 else '-'}\infty$" if k != 0 else ""
    tex = L(lim) if lim.is_finite else ("+" if lim == sp.oo else "-") + r"\infty"
    old = res.get("limit")
    res["full"].append(("النهاية بدلالة عبارة الحد العام", ([("text", why + "، ومنه:")] if why else []) + [("result", LIM + f"u_{{n}}={tex}")]))
    if old is None or old.is_finite:
        res["limit"] = lim


# ------------------------------------------------------------------ two equations between the terms
def parse_eq(text):
    """'u_1+2u_2+u_3=32' -> (SymPy expression = 0, set of ranks)"""
    t = re.sub(r"ln\s*u_?\s*[({]?\s*(\d+)\s*[)}]?", r"ln(u_\1)", str(text or ""))
    if t.count("=") != 1:
        raise Bad("اكتب كل معادلة مع علامة المساواة، مثل: $u_1+u_3=20$.")
    ks = sorted({int(k) for k in re.findall(r"u_?\s*[({]?\s*(\d+)", t)})
    if not ks:
        raise Bad("كل معادلة تحتوي على حدود من المتتالية، مثل: $u_1+u_3=20$.")
    if max(ks) > 60:
        raise Bad("استعمل رتبًا لا تتجاوز $60$.")
    nm = {k: "u" + "".join(chr(97 + int(c)) for c in str(k)) + "z" for k in ks}
    sy = {nm[k]: sp.Symbol(f"u_{{{k}}}", real=True) for k in ks}
    t = re.sub(r"u_?\s*(?:[({]\s*(\d+)\s*[)}]|(\d+))", lambda m: f" {nm[int(m[1] or m[2])]} ", t)
    a, b = (E.parse(q, (), sy) for q in t.split("="))
    e = a - b
    if not e.free_symbols:
        raise Bad("معادلة لا تحتوي على حدود المتتالية.")
    return a, b, ks


def T(k):
    return sp.Symbol(f"u_{{{k}}}", real=True)


def _unlog(a, b):
    """ln a + ln b = c -> a b = e^c (positive terms)"""
    e = sp.expand(sp.expand_log(a - b, force=True))
    lg, rest = [], sp.Integer(0)
    for t in sp.Add.make_args(e):
        if t.free_symbols:
            c, m = t.as_coeff_Mul()
            if m.func != sp.log or not m.args[0].is_Symbol:
                raise Bad("معادلة باللوغاريتم: اكتبها على الشكل $\\ln u_1+\\ln u_2=5$.")
            lg.append((c, m.args[0]))
        else:
            rest += t
    if any(not c.is_Integer for c, _ in lg):
        raise Bad("معادلة باللوغاريتم: اكتبها على الشكل $\\ln u_1+\\ln u_2=5$.")
    return sp.Mul(*[v ** c for c, v in lg]), sp.simplify(sp.exp(-rest))


def _roots(P, t):
    """real roots of a polynomial, short exact numbers"""
    P = sp.Poly(P, t)
    out = []
    if all(c.is_Rational for c in P.all_coeffs()):
        rs = sp.roots(P) if P.degree() <= 4 else {}
        rs = list(rs) or [exact(sp.re(q)) for q in P.nroots(n=40, maxsteps=200) if abs(sp.im(q)) < 1e-25]
    else:
        with mpmath.workdps(60):            # not Poly.nroots: before sympy 1.14 (the phone's version) its coefficients keep 15 digits only
            r = mpmath.polyroots([mpmath.mpf(str(sp.N(c, 60))) for c in P.all_coeffs()], maxsteps=300, extraprec=200) if P.degree() > 0 else []
            rs = [sp.Float(str(mpmath.re(q)), 45) for q in r if abs(mpmath.im(q)) < mpmath.mpf(10) ** -20]
        rs = [exact(q) for q in rs]
    for q in rs:
        if q is not None and abs(complex(sp.N(q)).imag) < 1e-12 and sp.count_ops(q) < 12 and not any(abs(num(q) - num(o)) < 1e-12 for o in out):
            out.append(sp.nsimplify(sp.radsimp(sp.simplify(q))) if q.is_Rational else sp.radsimp(sp.simplify(q)))
    return sorted(out, key=num)


COND = {"": "", "pos": "حدودها موجبة تمامًا", "inc": "متزايدة تمامًا", "dec": "متناقصة تمامًا"}


def analyse_sys(kind, e1, e2, s=0, cond=""):
    """kind 'a' or 'g'; two equations (text); first rank s; cond: '', 'pos', 'inc', 'dec'"""
    eqs, ks, steps, logs = [], set(), [], False
    for i, t in enumerate((e1, e2)):
        a, b, k = parse_eq(t)
        ks |= set(k)
        if (a - b).has(sp.log):
            logs = True
            c, d = _unlog(a, b)
            steps += [("text", f"المعادلة $({i + 1})$ تكافئ (حدودها موجبة تمامًا):"), ("math", f"{L(c)}={L(d)}")]
            a, b = c, d
        eqs.append((a, b))
    ks = sorted(ks)
    if ks[0] < s:
        raise Bad("الحد الأول هو $u_1$: الرتبة $0$ غير موجودة.")
    if len(ks) == 1:
        raise Bad("المعادلتان تحتويان على حد واحد فقط: نحتاج حدين مختلفين على الأقل.")
    c = ks[len(ks) // 2] if len(ks) % 2 and ks[-1] - ks[len(ks) // 2] == ks[len(ks) // 2] - ks[0] else ks[0]
    m, q = sp.Symbol(f"u_{{{c}}}", real=True), sp.Symbol("r" if kind == "a" else "q", real=True)
    val = {k: m + (k - c) * q if kind == "a" else m * q ** (k - c) for k in ks}
    z = {T(k): val[k] for k in ks}
    ex = [(sp.together(sp.expand((a - b).subs(z, simultaneous=True)))) for a, b in eqs]
    if any(not e.free_symbols & {m, q} for e in ex):
        raise Bad("هذه المعادلة لا تعطي معلومة عن المتتالية (أو هي مستحيلة).")
    # ---- the equations with two unknowns
    other = [k for k in ks if k != c]
    first = [("text", f"نكتب الحدود بدلالة $u_{{{c}}}$ والأساس ${q}$:"),
             ("math", r"\quad;\quad ".join(f"u_{{{k}}}=" + (lin([(1, f"u_{{{c}}}"), (k - c, "r")]) if kind == "a" else
                                          (rf"u_{{{c}}}\,q" + (f"^{{{k - c}}}" if k - c > 1 else "") if k > c else rf"\frac{{u_{{{c}}}}}{{q" + (f"^{{{c - k}}}" if c - k > 1 else "") + "}")) for k in other[:4]))]
    forms = []
    for e in ex:
        N = sp.numer(e)
        P = sp.Poly(sp.expand(N), m, q)
        if kind == "g" and num_zero(P.as_expr().subs({m: 0, q: 2})):       # a u = b u: divide by the term (not zero)
            while sp.rem(sp.Poly(P.as_expr(), m), sp.Poly(m, m)).is_zero:
                P = sp.Poly(sp.cancel(P.as_expr() / m), m, q)
        forms.append(P)

    def sysline(i):
        a, b = eqs[i]
        if kind == "a" and a.is_Mul and b.is_number and all(t.is_Symbol for t in a.args):
            ps = [lin([(1, f"u_{{{c}}}"), (k - c, "r")]) for k in ks if a.has(T(k))]
            return r"\times ".join(rf"\left({t}\right)" if "r" in t else t for t in ps) + f"={L(b)}"
        l_ = sp.factor(sp.expand(a.subs(z, simultaneous=True))) if b.is_number else None
        return f"{L(l_)}={L(b)}" if l_ is not None and sp.count_ops(l_) < 40 else f"{L(sp.factor(forms[i].as_expr()))}=0"
    body, sols = [("text", "فتصبح الجملة:"), ("math", "(1)\\quad " + sysline(0)), ("math", "(2)\\quad " + sysline(1))], []
    one = [i for i in (0, 1) if not forms[i].as_expr().has(q)]
    oneq = [i for i in (0, 1) if not forms[i].as_expr().has(m)]
    tu = f"u_{{{c}}}"

    def poly_line(P, t):
        P = sp.Poly(P, t)
        g = sp.gcd_list([w for w in P.all_coeffs()]) if all(w.is_Rational for w in P.all_coeffs()) else 1
        P = sp.Poly(P.as_expr() / g, t)
        if P.LC().is_number and num(P.LC()) < 0:
            P = -P
        co = P.all_coeffs()
        if len(P.terms()) == 2 and P.eval(0) != 0:                  # q^2 = 4, 5 r = 15
            d, v = P.degree(), sp.radsimp(sp.simplify(-co[-1] / (co[0] if P.degree() > 1 else 1)))
            return [] if d == 1 and co[0] == 1 else [("math", (L(co[0]) + r"\," if d == 1 else "") + str(t).replace("u_{", "u_{") + (f"^{{{d}}}" if d > 1 else "") + f"={L(v)}")]
        r = [("math", L(P.as_expr()) + "=0")]
        if P.degree() == 2 and all(w.is_Rational for w in co):
            r.append(("math", rf"\Delta={L(co[1] ** 2 - 4 * co[0] * co[2])}"))
        return r

    def two(i, t, other_sym, name, oname):
        """equation i has one unknown t"""
        P = sp.Poly(forms[i].as_expr(), t)
        rt = [w for w in _roots(P, t) if not (kind == "g" and w == 0)]
        if logs and t is m:
            rt = [w for w in rt if num(w) > 0]
        body.append(("text", f"المعادلة $({i + 1})$ تعطي:"))
        if P.degree() > 1 and len(P.terms()) > 2:
            body.extend(poly_line(P, t))
        body.append(("result", r"\quad\text{,}\quad ".join(f"{name}={L(w)}" for w in rt) or r"\varnothing"))
        for w in rt:
            e = sp.expand(forms[1 - i].as_expr().subs(t, w))
            if not e.has(other_sym):
                continue
            o = [v for v in _roots(e, other_sym) if not (kind == "g" and v == 0)]
            body.append(("text", f"نعوض ${name}={L(w)}$ في المعادلة $({2 - i})$، فنجد:"))
            body.extend(poly_line(e, other_sym))
            body.append(("result", r"\quad\text{,}\quad ".join(f"{oname}={L(v)}" for v in o) or r"\varnothing"))
            sols.extend((w, v) if t is m else (v, w) for v in o)
    if one:
        two(one[0], m, q, tu, str(q))
    elif oneq:
        two(oneq[0], q, m, str(q), tu)
    elif all(P.degree(m) <= 1 and P.degree(q) <= 1 and P.total_degree() <= 1 for P in forms):
        sol = sp.solve([P.as_expr() for P in forms], [m, q], dict=True)
        sols = [(w[m], w[q]) for w in sol if m in w and q in w and not (w[m].free_symbols | w[q].free_symbols)]
        if sols:
            (a1, b1, c1), (a2, b2, c2) = [(P.coeff_monomial(m), P.coeff_monomial(q), -P.coeff_monomial(1)) for P in forms]
            g = sp.gcd(a1, a2) if a1.is_Rational and a2.is_Rational else 1
            f1, f2 = sp.simplify(a2 / g), sp.simplify(a1 / g)
            if num(f1) < 0 and num(f2) < 0:
                f1, f2 = -f1, -f2
            D, G = sp.simplify(f2 * b2 - f1 * b1), sp.simplify(f2 * c2 - f1 * c1)
            if num(D) < 0:
                D, G = -D, -G
            w = [f"المعادلة $({i})$ في ${L(t)}$" for i, t in ((1, f1), (2, f2)) if t != 1]
            body += [("text", ("نضرب " + " و".join(w) + " ثم نطرح طرفًا من طرف:") if w else "بطرح المعادلتين طرفًا من طرف:")]
            body += ([("math", f"{L(D)}\\,r={L(G)}")] if D != 1 else []) + [("result", f"r={L(sols[0][1])}"), ("text", "نعوض $r$ في المعادلة $(1)$، فنجد:"), ("result", f"{tu}={L(sols[0][0])}")]
    else:
        done = kind == "g" and _homog(forms, eqs, m, q, tu, body, sols, poly_line, logs)
        if not done:
            P = sp.resultant(forms[0].as_expr(), forms[1].as_expr(), m)
            body.append(("text", f"نحذف ${tu}$ بين المعادلتين، فنجد:"))
            rt = [w for w in _roots(P, q) if not (kind == "g" and w == 0)]
            body.extend(poly_line(sp.factor_list(P, q)[1][-1][0] if len(rt) == 1 and all(w.is_Rational for w in sp.Poly(P, q).all_coeffs()) else P, q))
            body.append(("result", r"\quad\text{,}\quad ".join(f"{q}={L(v)}" for v in rt) or r"\varnothing"))
            for v in rt:
                a = {w for w in _roots(forms[0].as_expr().subs(q, v), m)} if forms[0].as_expr().subs(q, v).has(m) else set()
                sols.extend((w, v) for w in a)
    # ---- check, condition
    good = []
    for a, r in sols:
        if kind == "g" and (a == 0 or r == 0):
            continue
        if all(abs(num((p_ - q_).subs({T(k): val[k].subs({m: a, q: r}) for k in ks}, simultaneous=True))) < 1e-9 * max(1, abs(num(q_)) if q_.is_number else 1) for p_, q_ in eqs):
            good.append((a, r))
    good = list(dict.fromkeys(good))
    if logs:
        good = [(a, r) for a, r in good if num(a) > 0 and num(r) > 0]
    if not good:
        raise Bad("لا توجد متتالية حقيقية تحقق المعادلتين. راجع المعطيات.")

    def first_term(a, r):
        return sp.radsimp(sp.simplify(a + (s - c) * r if kind == "a" else a * r ** (s - c)))

    def fits(a, r):
        u = num(first_term(a, r))
        r_ = num(r)
        if cond == "pos":
            return u > 0 and (r_ > 0 if kind == "g" else r_ >= 0)
        up = r_ > 0 if kind == "a" else (r_ > 1 and u > 0) or (0 < r_ < 1 and u < 0)
        dn = r_ < 0 if kind == "a" else (r_ > 1 and u < 0) or (0 < r_ < 1 and u > 0)
        return {"": True, "inc": up, "dec": dn}[cond]
    keep = [t for t in good if fits(*t)]
    if not keep:
        raise Bad(f"لا توجد متتالية {COND[cond]} تحقق المعادلتين. غيّر الشرط أو راجع المعطيات.")
    sy = str(q)
    if len(keep) < len(sols) or cond:
        a, r = keep[0]
        if len(keep) == 1:
            body.append(("ok", (f"المتتالية {COND[cond]}، إذن: " if cond and len(good) > 1 else "نأخذ: ") + f"${tu}={L(a)}$ و ${sy}={L(r)}$."))
    res = {"full": [("حل الجملة: تعيين الحد الأول والأساس", steps + first + body)], "free": [], "cases": [], "start": s}
    for a, r in keep:
        u = first_term(a, r)
        k = E.analyse_known(kind, s, u, ratio=r, s=s)
        sf = f" (الحالة ${sy}={L(r)}$)" if len(keep) > 1 else ""
        res["full"].append(("النتيجة" + sf, [("result", rf"u_{{{s}}}={L(u)}\quad;\quad {sy}={L(r)}")]))
        res["full"] += [(t + sf, i) for t, i in k["full"]]
        res["cases"] += k["cases"]
        if not res["free"]:
            res["free"], res["terms"] = k["free"], k["terms"]
    res["first"] = [(first_term(a, r), r) for a, r in keep]
    return res


def num_zero(e):
    return e == 0


def _homog(forms, eqs, m, q, tu, body, sols, poly_line, logs):
    """both equations are  u^a x A(q) = c : remove u by a quotient"""
    d = []
    for P in forms:
        t = sp.Poly(P.as_expr(), m)
        if len(t.terms()) != 2 or t.terms()[1][0][0] != 0:
            return False
        a, A, c = t.terms()[0][0][0], t.terms()[0][1], -t.terms()[1][1]
        d.append((a, A, c))
    (a, A, c), (b, B, e) = d
    if not all(sp.sympify(t).free_symbols <= {q} for t in (A, B, c, e)):
        return False
    # (A/c)^b = (B/e)^a
    g = sp.igcd(a, b)
    p1, p2 = b // g, a // g
    P = sp.expand(sp.numer(sp.together((A / c) ** p1 - (B / e) ** p2)))
    if not P.has(q):
        return False
    P = sp.Poly(P, q)
    while P.eval(0) == 0:
        P = sp.Poly(sp.cancel(P.as_expr() / q), q)
    rt = [w for w in _roots(P, q) if w != 0]
    if a == b:
        (A, c), (B, e) = [(t, v) if sp.Poly(t, q).LC().is_Rational else (sp.expand(t / sp.Poly(t, q).LC()), sp.simplify(v / sp.Poly(t, q).LC())) for t, v in ((A, c), (B, e))]
        ra, rb = sp.factor(sp.cancel(A / B)), sp.simplify(c / e)
        if sp.degree(sp.numer(ra), q) < sp.degree(sp.denom(ra), q):
            ra, rb = sp.factor(1 / ra), sp.simplify(1 / rb)
        body.append(("text", "بقسمة المعادلتين طرفًا على طرف:"))
        if not rb.has(q):
            P = sp.Poly(sp.expand(sp.numer(sp.together(ra - rb))), q)
            rt = [w for w in _roots(P, q) if w != 0]
            body.append(("math", f"{L(ra)}={L(rb)}"))
        else:
            body.append(("math", f"{L(sp.factor(sp.cancel(A * e)))}={L(sp.factor(sp.cancel(B * c)))}"))
        mono = ra.is_Pow or ra == q
    else:
        body.append(("text", f"نحذف ${tu}$ بين المعادلتين" + (f" (نرفع المعادلة $({1 if p1 > 1 else 2})$ إلى القوة ${max(p1, p2)}$ ثم نقسم)" if max(p1, p2) > 1 else "") + ":"))
        l_, r_ = sp.factor(sp.cancel(A ** p1 / B ** p2)), c ** p1 / e ** p2
        if l_.has(q) and not r_.has(q):
            body.append(("math", f"{L(l_)}={L(sp.powsimp(r_))}"))
        mono = False
    if len(P.terms()) > 2 or P.degree() < 2:
        if all(w.is_Rational for w in P.all_coeffs()) and P.degree() > 1:
            body.extend(poly_line(P.as_expr(), q))
    elif not mono:
        (k, lc), (_, c0) = P.terms()
        v = sp.simplify(-c0 / lc)
        body.append(("math", f"q^{{{k[0]}}}={L(exact(sp.N(v, 34)) or v)}"))
    if logs and any(num(w) < 0 for w in rt):
        body.append(("text", "الحدود موجبة تمامًا (لأن $\\ln$ معرّف عليها)، إذن $q>0$:"))
    rt = [w for w in rt if not logs or num(w) > 0]
    body.append(("result", r"\quad\text{,}\quad ".join(f"q={L(w)}" for w in rt) or r"\varnothing"))
    for w in rt:
        i = 0 if a <= b else 1
        aa, AA, cc = d[i]
        v = sp.N((cc / AA).subs(q, w), 40)
        us = []
        if aa % 2:
            us = [sp.sign(v) * abs(v) ** sp.Rational(1, aa)]
        elif v > 0:
            us = [v ** sp.Rational(1, aa), -v ** sp.Rational(1, aa)]
        for u in us:
            u = exact(u)
            if u is not None and not (logs and num(u) < 0):
                sols.append((u, w))
                body.append(("math", rf"q={L(w)}\;:\quad {tu}={L(u)}"))
    return True
