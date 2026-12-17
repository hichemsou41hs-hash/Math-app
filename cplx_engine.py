# -*- coding: utf-8 -*-
"""Complex numbers, 3AS (teacher 2026-12-17): forms of a number and powers. The maths only, no screen.

analyse_form(z, N, cond)  : algebraic, trigonometric and exponential forms of an expression, exact cos and sin, z^n real / imaginary, z^N
(cplx_eq.py: equations in C and square roots; cplx_geo.py: points and triangles, sets of points, transformations)
Each returns {'free', 'full', 'stmt', ...} as in the other lessons (class Sol of arith_engine: the solution and the question of each section).
The method is the one of the teacher's summary (documents/3as/complexes); the tests compare every displayed result with complex floats."""
import cmath
import math
import re
from fractions import Fraction as F

import cplx_draw as D
from arith_engine import Sol
from arith_num import Bad, al, rows
from cplx_num import I, R, Z, ang, angle, bar, br, cis, coef, cx, eit, ev, expo, has, norm, plus, root, tex, trig, typed
from integ_tex import chain, width

KZ = r"k\in\mathbb{Z}"
EASY = (1, 2, 3, 4, 6)                      # denominators of the remarkable angles of the lesson


def join(L):
    """«أ و ب» of formulas"""
    L = [f"${q}$" for q in L]
    return L[0] if len(L) == 1 else "، ".join(L[:-1]) + " و " + L[-1]


def small(v, hi=10 ** 7):
    v = cx(v)
    return all(abs(q.numerator) < hi and q.denominator < hi for r in (v.x, v.y) for q in r.t.values())


def summed(v):
    """is the number written with several terms?"""
    return bool(v.x) and bool(v.y) or any(len(r.t) > 1 for r in (v.x, v.y))


def sq(t):
    return (t if t.isdigit() else rf"\left({t}\right)" if "frac" in t else f"({t})") + "^2"


# ================================================================== modulus and argument
def mod_chain(v, name):
    """|z| = sqrt(a^2+b^2) = r"""
    r = root(v.abs2())
    ab = lambda t: rf"\left|{t}\right|" if "frac" in t else f"|{t}|"
    if not v.y or not v.x:
        return chain(ab(name), ab(v.tex()) if v.tex() != name else "", r)
    a, b, m = v.x.tex(), v.y.tex(), v.abs2()
    e = rf"\sqrt{{{sq(a)}+{sq(b)}}}"
    if width(e) > 22:
        return al([f"{ab(name)}^2&={sq(a)}", f"&\\quad +{sq(b)}", f"&={m.tex()}", f"{ab(name)}&={r}"])
    return chain(ab(name), e, rf"\sqrt{{{m.tex()}}}" if m.sqrt() is not None and m != 1 else "", r)


def arg_items(v, name="z", th=r"\theta"):
    """items that find the argument of v (Z), and its value (fraction of pi) or None"""
    k = v.arg()
    if not v.y:
        return [("text", f"${name}$ عدد حقيقي {'موجب' if v.x.sign() > 0 else 'سالب'}، إذن ${ang(k)}$ عمدة له.")], k
    if not v.x:
        return [("text", f"${name}$ تخيلي صرف جزؤه التخيلي {'موجب' if v.y.sign() > 0 else 'سالب'}، إذن ${ang(k)}$ عمدة له.")], k
    r, rr = v.abs2().sqrt(), root(v.abs2())

    def ratio(f, a):
        q = a / r if r is not None else None
        one = ("-" if a.tex()[0] == "-" and len(a.t) == 1 else "") + rf"\frac{{{abs(a).tex() if len(a.t) == 1 else a.tex()}}}{{{rr}}}" if "frac" not in a.tex() + rr else ""
        return f"{f}{th}" + (f"={one}" if one and rr != "1" and (q is None or q.tex() != one) else "") + (f"={q.tex()}" if q is not None else "")
    cs = rows([ratio(r"\cos", v.x), ratio(r"\sin", v.y)])
    if k is not None and k.denominator in EASY:
        return [("text", f"لتكن ${th}$ عمدة للعدد ${name}$:"), ("math", cs), ("text", f"إذن ${th}={ang(k)}$ (بتقدير $2k\\pi$).")], k
    if k is not None:                                            # pi/12, pi/8: through the square of z
        w = v * v
        kw = w.arg()
        if kw is not None and kw.denominator in EASY:
            k1, k2 = norm(kw / 2), norm(kw / 2 + 1)
            o = k2 if k1 == k else k1
            n2 = (name if len(name) == 1 else br(name)) + "^2"
            return [("text", f"نحسب ${n2}$:"), ("math", chain(n2, plus((v.x * v.x).tex(), coef(v.x * v.y * 2, "i"), (-(v.y * v.y)).tex()), w.tex())), ("math", chain(n2, expo(w.abs2(), kw))),
                    ("text", f"إذا كانت ${th}$ عمدة للعدد ${name}$ فإن $2{th}={ang(kw)}+2k\\pi$، أي ${th}={ang(k1)}$ أو ${th}={ang(k2)}$ (بتقدير $2k\\pi$)."),
                    ("text", f"لدينا $\\cos{th}{'>' if v.x.sign() > 0 else '<'}0$ و $\\sin{th}{'>' if v.y.sign() > 0 else '<'}0$، إذن ${th}={ang(k)}$ وليس ${ang(o)}$.")], k
    t = math.atan2(float(v.y), float(v.x))
    return [("text", f"لتكن ${th}$ عمدة للعدد ${name}$:"), ("math", cs), ("text", f"${th}$ ليست زاوية شهيرة؛ بالآلة الحاسبة: ${th}\\approx {f'{t:.2f}'.replace('.', '{,}')}$ راديان.")], None


def forms_items(m2, k, name="z"):
    return [("text", "الشكل المثلثي:"), ("result", chain(name, trig(m2, k))), ("text", "الشكل الأسي:"), ("result", chain(name, expo(m2, k)))]


# ------------------------------------------------------------------ products, quotients and powers through the exponential form
class Fac:
    """a factor of the expression: node, exponent, value (Z or None), modulus^2, argument"""
    def __init__(s, nd, e):
        s.nd, s.e, s.v = nd, e, None
        if nd[0] == "e":
            s.m, s.k = R(1), angle(nd[1], True)
            return
        t = trigsum(nd)
        if t is not None:
            s.m, s.k = R(1), t
            return
        s.v = ev(nd)
        if not s.v:
            raise ZeroDivisionError
        s.m, s.k = s.v.abs2(), s.v.arg()

    def real(s):
        return s.k == 0


def trigsum(nd):
    """cos a + i sin a, sin a + i cos a ... -> argument, else None"""
    if nd[0] != "+" or len(nd[1]) != 2 or not has(nd, ("cos", "sin")):
        return None
    w, d, A, names = 0j, 1, set(), set()
    for s, q in nd[1]:
        L = q[1] if q[0] == "*" else [q]
        f = [x for x in L if x[0] in ("cos", "sin")]
        r = [x for x in L if x[0] not in ("cos", "sin")]
        if len(f) != 1 or any(x != ("i",) for x in r) or len(r) > 1:
            return None
        t = angle(f[0][1])
        A.add(t)
        names.add(f[0][0] + ("i" if r else ""))
        d = max(d, t.denominator)
        w += s * (1j if r else 1) * (math.cos if f[0][0] == "cos" else math.sin)(float(t) * math.pi)
    if len(A) != 1 or len(names) != 2 or abs(abs(w) - 1) > 1e-9:
        return None
    k = F(round(cmath.phase(w) / math.pi * 2 * d), 2 * d)
    return k if abs(cmath.phase(w) / math.pi - float(k)) < 1e-9 else None


def plain_trig(nd):
    """already cos a + i sin a"""
    return nd[1][0][1][0] == "cos" and nd[1][0][0] > 0 and nd[1][1][0] > 0


def factors(nd, e=1):
    k = nd[0]
    if k == "*":
        return [f for q in nd[1] for f in factors(q, e)]
    if k == "/":
        return factors(nd[1], e) + factors(nd[2], -e)
    if k == "^":
        if abs(nd[2]) > 4 and nd[1][0] in "*/":                      # ((1+i)/(1-i))^2024: the base first
            f = Fac(nd[1], e * nd[2])
            if f.k is not None:
                return [f]
        return factors(nd[1], e * nd[2])
    if k == "+" and len(nd[1]) == 1:
        return [Fac(("q", F(-1)), 1)] + factors(nd[1][0][1], e)
    return [Fac(nd, e)]


def mpow(m2, n):
    """(sqrt m2)^n -> (LaTeX, exact R or None when it is too big)"""
    r = m2.sqrt()
    if r is not None and r == 1 or n == 0:
        return "1", R(1)
    if abs(n) * abs(math.log10(float(m2))) / 2 < 7 and (r is not None or n % 2 == 0):
        v = R(1)
        for _ in range(abs(n) // 2 if n % 2 == 0 else abs(n)):
            v = v * (m2 if n % 2 == 0 else r)
        v = v.inv() if n < 0 else v
        return v.tex(), v
    q = r.rat() if r is not None else None
    if q is not None:
        return (str(q) if q.denominator == 1 else rf"\left({R(q).tex()}\right)") + f"^{{{n}}}", None
    q = m2.rat()
    if q is not None and q.denominator == 1 and n > 0:
        b, e = q.numerator, 1
        return f"{b}^{{{n // 2}}}" + (rf"\sqrt{{{q.numerator}}}" if n % 2 else ""), None
    return rf"\left({root(m2)}\right)^{{{n}}}", None


def big(m2, n, k):
    """(sqrt m2)^n cis(k) written x + iy -> (LaTeX or None, Z or None)"""
    t, v = mpow(m2, n)
    w = cis(k)
    if w is None:
        return None, None
    if v is not None:
        return (w * Z(v)).tex(), w * Z(v)
    if w in (Z(1), Z(-1), I, -I):
        return ("-" if w in (Z(-1), -I) else "") + t + ("" if not w.y else r"\,i"), None
    if re.fullmatch(r"2\^\{\d+\}", t) and "frac" not in (w * 2).tex():
        return f"2^{{{int(t[3:-1]) - 1}}}" + br((w * 2).tex()), None
    return t + br(w.tex()), None


def turns(a):
    """angle a pi = m x 2 pi + r pi -> LaTeX of the equality (None when nothing to do), r"""
    r = norm(a)
    m = (a - r) / 2
    if not m:
        return None, r
    return f"{ang(a)}=" + ("" if m == 1 else f"{br(str(int(m)))}\\times ") + "2\\pi" + (("+" if r > 0 else "") + ang(r) if r else ""), r


def expo_items(fs):
    """the exponential form of each factor"""
    its, seen = [], []
    for f in fs:
        t = tex(f.nd)
        if t in seen or f.nd[0] == "e" or f.real() and typed(f.nd, f.v):
            continue
        seen.append(t)
        if f.v is not None and not typed(f.nd, f.v):
            its += algebra(f.nd, t)
            if f.real():
                continue
        if f.v is None:
            if not plain_trig(f.nd):
                its += [("text", f"لدينا ${t}={eit(f.k)}$" + (r"، لأن $\sin\alpha=\cos\left(\frac{\pi}{2}-\alpha\right)$ و $\cos\alpha=\sin\left(\frac{\pi}{2}-\alpha\right)$" if not any(q[0] == "cos" for q in [f.nd[1][0][1]] + (f.nd[1][0][1][1] if f.nd[1][0][1][0] == "*" else [])) else "") + ".")]
        elif not f.v.y or not f.v.x:
            its.append(("math", chain(t, expo(f.m, f.k))))
        elif f.k.denominator in EASY:
            r = f.m.sqrt()
            its += [("text", f"العدد ${t}$:"), ("math", rows([f"|{t}|={root(f.m)}"] + ([rf"\cos\theta={(f.v.x / r).tex()}", rf"\sin\theta={(f.v.y / r).tex()}"] if r is not None else []))), ("math", chain(t, expo(f.m, f.k)))]
        else:
            its += [("text", f"العدد ${t}$:"), ("math", mod_chain(f.v, t))] + arg_items(f.v, t)[0] + [("math", chain(t, expo(f.m, f.k)))]
    return its


def prod_of(fs):
    """-> (modulus^2 without the big powers, [(m2, n)] big powers, sum of the arguments)"""
    m, bigs, k = R(1), [], F(0)
    for f in fs:
        k += f.k * f.e
        if abs(f.e) * abs(math.log10(float(f.m))) > 9:
            bigs.append((f.m, f.e))
        else:
            for _ in range(abs(f.e)):
                m = m * (f.m if f.e > 0 else f.m.inv())
    return m, bigs, k


def combine(fs, name="z"):
    """z = 2e^{i pi/3} / (sqrt2 e^{i pi/4}) = sqrt2 e^{i(pi/3 - pi/4)} = ... -> items, m2, bigs, k in ]-1; 1]"""
    m, bigs, k = prod_of(fs)

    def P(f):
        t = expo(f.m, f.k) if not f.real() else br(root(f.m))
        return t if abs(f.e) == 1 else rf"\left({t}\right)^{{{abs(f.e)}}}"
    up, dn = ([P(f) for f in fs if f.e * s > 0 and not (f.real() and f.m == 1)] for s in (1, -1))
    X = r"\times ".join
    one = rf"\frac{{{X(up) or '1'}}}{{{X(dn)}}}" if dn else X(up)
    A = []                                                          # the sum of the angles
    for f in fs:
        if f.k:
            a = f.k * f.e
            A.append(("-" if a < 0 else "+" if A else "") + ang(abs(a)))
    M = r"\times ".join(([br(root(m))] if root(m) != "1" else []) + [mpow(a, n)[0] for a, n in bigs])
    mid = M + rf"e^{{i\left({''.join(A)}\right)}}" if len(A) > 1 else ""
    end = M + eit(k)
    its = [("math", chain(name, one, mid if mid != one else "", end if end != one else ""))] if one != end else []
    t, r = turns(k)
    if t:
        its += [("text", "نرد الزاوية إلى المجال $]-\\pi;\\pi]$:"), ("math", t)]
    return its, m, bigs, r


# ================================================================== the calculation of x + iy
def algebra(nd, name="z"):
    """items of the calculation of an expression written x + iy"""
    v, k, its = ev(nd), nd[0], []

    def part(q):
        """value of a piece, with its own lines when it is not already written x + iy"""
        u = ev(q)
        if not typed(q, u) and q[0] not in ("q", "i", "s") and (has(q, ("i", "e")) or q[0] != "/"):
            its.extend(algebra(q, tex(q)))
        return u

    def times(p, q):
        if p == 1:
            return q.tex()
        return br(p.tex(), False) + br(q.tex()) if summed(p) or summed(q) else rf"{p.tex()}\times {br(q.tex())}"
    if k == "/":
        a, b = part(nd[1]), part(nd[2])
        if b.y:
            c = b.conj() if b.x else -I if b.y.sign() > 0 else I
            n, d = a * c, b * c
            its += [("text", f"نضرب البسط والمقام في ${c.tex()}$" + ("، مرافق المقام:" if b.x else ":")),
                    ("math", chain(name, rf"\frac{{{times(a, c)}}}{{{times(b, c) if width(times(b, c)) < 41 else d.tex()}}}", rf"\frac{{{n.tex()}}}{{{d.tex()}}}" if d != 1 and "frac" not in n.tex() + d.tex() else "", v.tex()))]
            return its
        t = rf"\frac{{{a.tex()}}}{{{b.tex()}}}" if "frac" not in a.tex() + b.tex() else ""
        return its + [("math", chain(name, t if t != name else "", v.tex()))]
    if k == "^":
        a, n = part(nd[1]), nd[2]
        A = a.tex()
        if not re.fullmatch(r"i|\d+|\\sqrt\{\d+\}", A):                 # (2i)^2, not 2i^2
            A = rf"\left({A}\right)" if r"\frac" in A else f"({A})"
        if n == 2 and a.x and a.y:
            return its + [("math", chain(name, plus((a.x * a.x).tex(), (a.x * a.y * 2 * I).tex(), (-(a.y * a.y)).tex()), v.tex()))]
        if n < 0:
            w = a ** -n
            return its + ([("math", chain(f"{A}^{{{-n}}}", w.tex()))] if n < -1 else []) + algebra(("/", ("q", F(1)), node(w)), name)
        p, w = 1, a
        while p * 2 < n:
            w, p = w * w, p * 2
            its.append(("math", chain(f"{A}^{{{p}}}", w.tex())))
        return its + [("math", chain(name, v.tex()))]
    if k == "*":
        us = [ev(q) if q[0] in ("e", "cos", "sin") or q[0] == "+" and has(q, ("cos", "sin", "e")) else part(q) for q in nd[1]]
        mid = "".join(br(u.tex()) if i or summed(u) else u.tex() for i, u in enumerate(u for u in us if u != 1))
        if has(nd, ("e",)) and not any(has(q, ("e",)) and q[0] != "e" for q in nd[1]):
            t = "".join(rf"\left({trig(R(1), angle(q[1], True))}\right)" if q[0] == "e" else br(tex(q), False) for q in nd[1])
            return its + [("math", chain(name, t, mid, v.tex()))]
        rest = [u for u in us if u != 1]
        ex = ""
        if len(rest) == 2 and all(u.x and u.y for u in rest):
            a, b = rest
            ex = plus((a.x * b.x).tex(), (a.x * b.y * I).tex(), (a.y * b.x * I).tex(), (-(a.y * b.y)).tex())
        return its + [("math", chain(name, mid if mid != tex(nd) else "", ex, v.tex()))]
    if k == "e":
        return [("math", chain(name, trig(R(1), angle(nd[1], True)), v.tex()))]
    if k == "c":
        u = part(nd[1])
        return its + [("math", chain(name, bar(u.tex()) if bar(u.tex()) != name else "", v.tex()))]
    if k == "+":
        ps = []
        for s, q in nd[1]:
            u = ev(q)
            if q[0] in ("^", "/", "*") and has(q, ("i", "e")) and not typed(q, u):
                its.extend(algebra(q, tex(q)))
            ps.append(("-" if s < 0 else "") + (br(u.tex()) if s < 0 or u.tex()[0] == "-" or summed(u) else u.tex()))
        mid = plus(*ps)
        return its + [("math", chain(name, mid if mid not in (tex(nd), v.tex()) else "", v.tex()))]
    return [("math", chain(name, v.tex()))]


def node(v):
    """tree of an exact number (only to write it again)"""
    L = []
    for r, im in ((v.x, False), (v.y, True)):
        for d, q in sorted(r.t.items(), key=lambda x: (x[0] != 1, -x[0])):
            p = [("q", abs(q))] if abs(q) != 1 or d == 1 and not im else []
            p += [("i",)] if im else []
            p += [("s", ("q", F(d)))] if d > 1 else []
            L.append((1 if q > 0 else -1, p[0] if len(p) == 1 else ("*", p)))
    if not L:
        return ("q", F(0))
    return L[0][1] if len(L) == 1 and L[0][0] == 1 else ("+", L)


# ================================================================== z^n
CW = {"re": "عددًا حقيقيًا", "pos": "عددًا حقيقيًا موجبًا", "neg": "عددًا حقيقيًا سالبًا", "im": "عددًا تخيليًا صرفًا"}


def ntheta(k):
    if not k:
        return "0"
    p, q = abs(k.numerator), k.denominator
    n = ("" if p == 1 else str(p)) + r"n\pi"
    return ("-" if k < 0 else "") + (n if q == 1 else rf"\frac{{{n}}}{{{q}}}")


def nsol(k, cond):
    """values of n with z^n real...: (step, first) or None; and the explanation"""
    p, q = abs(k.numerator), k.denominator
    if not p:
        return ((1, 0) if cond in ("re", "pos") else None), [("text", "العمدة معدومة، إذن $z^n$ حقيقي موجب من أجل كل عدد طبيعي $n$.")]
    sg, c = "-" if k < 0 else "", lambda a: "" if a == 1 else str(a)
    f = lambda n, d: n if d == 1 else rf"\frac{{{n}}}{{{d}}}"
    right = {"re": r"k\pi", "pos": r"2k\pi", "neg": r"\pi+2k\pi", "im": r"\frac{\pi}{2}+k\pi"}[cond]
    head = [("math", f"{ntheta(k)}={right}\\quad({KZ})")]
    tail = lambda a, b: [("text", "و $n$ عدد طبيعي، إذن:"), ("result", f"n={c(a)}k" + (f"+{b}" if b else "") + r"\quad(k\in\mathbb{N})")]
    if cond in ("re", "pos"):
        t = q if cond == "re" else 2 * q
        g = math.gcd(t, p)
        a, b = t // g, p // g                                      # n = a k / b
        mid = [("math", f"n={sg}" + f(c(t) + "k", p) + (f"={sg}" + f(c(a) + "k", b) if g > 1 else ""))]
        if b > 1:
            mid.append(("text", f"الكسر ${f(str(a), b)}$ غير قابل للاختزال، فيكون $n$ عددًا صحيحًا إذا وفقط إذا كان $k$ مضاعفًا لـ ${b}$."))
        return (a, 0), head + mid + tail(a, 0)
    h, left = (q, p) if cond == "neg" else (q // 2, p) if q % 2 == 0 else (q, 2 * p)       # left n = h (2k+1)
    if left % 2 == 0:
        return None, head + [("text", f"أي ${sg}{left}n={f'{h}(2k+1)' if h > 1 else '2k+1'}$. الطرف الأول زوجي والطرف الثاني فردي، وهذا مستحيل.")]
    mid = [("math", f"n={sg}" + f(f"{h}(2k+1)" if h > 1 else "(2k+1)" if sg and p == 1 else "2k+1", p))]
    if p > 1:
        mid.append(("text", f"$n$ عدد صحيح إذا وفقط إذا كان $2k+1$ مضاعفًا لـ ${p}$" + (f" (الكسر ${f(str(h), p)}$ غير قابل للاختزال)، أي $n$ مضاعف فردي لـ ${h}$." if h > 1 else "، أي $n$ عدد فردي.")))
    return (2 * h, h), head + mid + tail(2 * h, h)


def power_items(m2, k, n, name="z"):
    """z = r e^{i k pi} -> z^n"""
    t, a = mpow(m2, n)[0], k * n
    t = "" if t == "1" else br(t)
    lhs = f"{name}^{{{n}}}"
    its = [("math", chain(lhs, rf"\left({expo(m2, k)}\right)^{{{n}}}", t + eit(a)))]
    s, r = turns(a)
    if s:
        its += [("text", "نكتب الزاوية بدلالة $2\\pi$:"), ("math", s)]
    res = big(m2, n, r)[0]
    return its + [("text", "إذن:"), ("result", chain(lhs, t + eit(r) if r or not res else "", res or ""))]


def short_ang(k):
    """7π/12 for a drawing"""
    k = F(k)
    n, d = abs(k.numerator), k.denominator
    return ("-" if k < 0 else "") + ("" if n == 1 else str(n)) + "π" + (f"/{d}" if d > 1 else "") if k else "0"


def picture(v, name="M", k=None):
    it = [("vec", 0j, v)]
    if k:
        it.append(("ang", 0j, 0, float(k) * math.pi, short_ang(k)))
    return D.plane(it + [("pt", v, name)])


def powers_in(nd, out=None):
    """nodes base^n with a big n (|n| > 4) and a complex base"""
    out = [] if out is None else out
    if nd[0] == "^" and abs(nd[2]) > 4 and has(nd[1], ("i", "e")):
        if nd not in out:
            out.append(nd)
    elif nd[0] in "+*":
        for q in nd[1]:
            powers_in(q[1] if nd[0] == "+" else q, out)
    elif nd[0] == "/":
        powers_in(nd[1], out)
        powers_in(nd[2], out)
    return out


def analyse_form(nd, N=None, cond=""):
    t = tex(nd)
    if width(t) > 42:
        raise Bad("العبارة طويلة جدًا: اكتب عددًا أقصر.")
    s = Sol("نعتبر العدد المركب $z$ حيث:", ("math", chain("z", t)))
    if nd[0] == "+" and len(nd[1]) > 1 and powers_in(nd):
        return _sum_powers(s, nd, N, cond)
    v, fs, why = None, [], None
    try:
        v = ev(nd)
    except Bad as e:
        why = e
    if v is not None and not v:
        raise Bad("هذا العدد معدوم: ليس له شكل مثلثي.")
    try:
        fs = factors(nd)
    except (Bad, ZeroDivisionError):
        fs = []
    good = bool(fs) and all(f.k is not None for f in fs)
    if v is None and not good:
        raise why
    cpx = [f for f in fs if not f.real()]
    hard = v is None or any(abs(f.e) > 4 for f in cpx) or not small(v)         # only the exponential form is reasonable
    if hard and not good:
        raise Bad("عمدة أساس القوة ليست زاوية شهيرة: خذ أسًّا أصغر.")
    direct = good and len(cpx) == 1 and cpx[0].e == 1 and cpx[0].v is None and nd[0] != "/" and all(f.e == 1 for f in fs)     # r e^{i theta}
    multi = good and not direct and not (v is not None and typed(nd, v)) and (len(cpx) > 1 or any(f.e != 1 for f in cpx))
    bigs, m2 = [], v.abs2() if v is not None else None
    # 1. algebraic form
    if not hard and not typed(nd, v):
        a = algebra(nd)
        a.append(("result", a.pop()[1]))
        s.add("الشكل الجبري", a, "a", "اكتب العدد $z$ على الشكل الجبري.")
    # 2. modulus, argument, trigonometric and exponential form
    if direct:
        m2, _, k = prod_of(fs)
        t, r = turns(k)
        its = expo_items(fs) or [("text", "العدد مكتوب على الشكل $re^{i\\theta}$ حيث $r>0$." if cpx[0].nd[0] == "e" else "العدد مكتوب على الشكل $r(\\cos\\theta+i\\sin\\theta)$ حيث $r>0$.")]
        if t:
            its += [("text", "نرد الزاوية إلى المجال $]-\\pi;\\pi]$:"), ("math", t)]
        k = r
        s.add("الطويلة والعمدة", its + [("text", f"إذن $|z|={root(m2)}$ و ${ang(k)}$ عمدة للعدد $z$.")] + forms_items(m2, k), "b", "عيّن الطويلة وعمدة للعدد $z$، ثم اكتبه على الشكل المثلثي.")
    elif multi:
        its, m2, bigs, k = combine(fs)
        its = expo_items(fs) + [("text", "ومنه:")] + its
        if bigs:
            M = r"\times ".join(([br(root(m2))] if root(m2) != "1" else []) + [mpow(a, n)[0] for a, n in bigs])
            its += [("text", "الشكل الأسي:"), ("result", chain("z", M + eit(k)))]
        else:
            its += forms_items(m2, k)
        s.add("الطويلة والعمدة والشكل الأسي", its, "b", "اكتب العدد $z$ على الشكل المثلثي ثم على الشكل الأسي.")
        if hard and cis(k) is not None:
            res = None
            if not bigs:
                r = m2.sqrt()
                res = (cis(k) * Z(r)).tex() if r is not None and small(cis(k) * Z(r)) else None
            elif len(bigs) == 1 and m2 == 1:
                res = big(*bigs[0], k)[0]
            if res:
                s.add("الشكل الجبري", [("text", "من الشكل الأسي نجد:"), ("result", chain("z", res))], "b", "استنتج الشكل الجبري للعدد $z$.")
    else:
        a, k = arg_items(v)
        its = [("text", "الطويلة:"), ("math", mod_chain(v, "z")), ("text", "العمدة:")] + a
        if k is not None:
            its += forms_items(m2, k)
        s.add("الطويلة والعمدة" + ("" if k is None else " والشكل الأسي"), its, "b", "احسب طويلة العدد $z$ وعمدة له" + ("، ثم اكتبه على الشكل المثلثي وعلى الشكل الأسي." if k is not None else "."))
    # 3. exact values of cos and sin
    if not hard and multi and k.denominator == 12 and m2.sqrt() is not None:
        r = m2.sqrt()
        A, Rt = ang(k, True), "" if r == 1 else br(root(m2))
        its = [("text", "كتبنا العدد $z$ على الشكلين الجبري والمثلثي؛ بمطابقة الجزأين الحقيقيين ثم الجزأين التخيليين نجد:"), ("math", rows([rf"{Rt}\cos{A}={v.x.tex()}", rf"{Rt}\sin{A}={v.y.tex()}"])),
               ("text", "إذن:"), ("result", rows([rf"\cos{A}={(v.x / r).tex()}", rf"\sin{A}={(v.y / r).tex()}"]))]
        s.add("القيمتان المضبوطتان", its, "c", rf"استنتج القيمة المضبوطة لكل من $\cos{A}$ و $\sin{A}$.")
    # 4. z^n real, imaginary
    if cond:
        if k is None:
            raise Bad("عمدة هذا العدد ليست زاوية شهيرة: لا يمكن دراسة $z^n$ بهذه الطريقة.")
        res, its = nsol(k, cond)
        its = [("text", f"من أجل كل عدد طبيعي $n$، العدد ${ntheta(k)}$ عمدة للعدد $z^n$."), ("text", f"يكون $z^n$ {CW[cond]} إذا وفقط إذا كان:")] + its
        if not k:
            its = its[:1] + [("text", "إذن $z^n$ حقيقي موجب من أجل كل عدد طبيعي $n$.")]
        if res is None:
            its.append(("ok", f"إذن لا يوجد عدد طبيعي $n$ يكون من أجله $z^n$ {CW[cond]}."))
        elif not k:
            its.append(("ok", "إذن كل عدد طبيعي $n$ يحقق المطلوب."))
        s.add(f"متى يكون $z^n$ {CW[cond]}؟", its, "d", f"عيّن قيم العدد الطبيعي $n$ التي يكون من أجلها $z^n$ {CW[cond]}.")
        s.data["n"] = res
    if N is not None:
        if bigs:
            raise Bad("العبارة تحوي قوة كبيرة: لا تكتب معها الأس $N$.")
        if k is None and N > 8:
            raise Bad("عمدة هذا العدد ليست زاوية شهيرة: خذ أسًّا لا يتجاوز $8$.")
        if k is None or N < 2:
            its, w = [], v if v is not None else None
            if N < 2:
                its = [("result", "z^{0}=1" if not N else "z^{1}=z")]
            for j in range(2, N + 1):
                w = w * v
                its.append(("math" if j < N else "result", chain(f"z^{{{j}}}", w.tex() if j == 2 else r"z^{%d}\times z" % (j - 1), w.tex())))
        else:
            its = power_items(m2, k, N)
        s.add(f"حساب $z^{{{N}}}$", its, "e", f"احسب العدد $z^{{{N}}}$.")
    if v is not None and not hard:
        if not typed(nd, v):
            s.free.append(("الشكل الجبري", [("result", chain("z", v.tex()))]))
        s.free.append(("صورة العدد في المستوي المركب", [("svg", picture(complex(v), "M", k)), ("text", "النقطة $M$ صورة العدد $z$، والزاوية $(\\overrightarrow{u};\\overrightarrow{OM})$ عمدة له.")]))
    else:
        u = cmath.rect(1, float(k) * math.pi)
        s.free.append(("عمدة العدد", [("text", f"${ang(k)}$ عمدة للعدد $z$."), ("svg", D.plane([("circ", 0j, 1, "#9FB3C4", True), ("vec", 0j, u)] + ([("ang", 0j, 0, float(k) * math.pi, short_ang(k))] if k else [])))]))
    s.data.update(k=k, m2=None if bigs else float(m2))
    return s.out()


def _sum_powers(s, nd, N, cond):
    if N is not None or cond:
        raise Bad("في مجموع قوى اترك الأس $N$ والشرط فارغين.")
    done = []
    for p in powers_in(nd):
        b = p[1]
        f = factors(b)
        if any(x.k is None for x in f):
            raise Bad(f"عمدة العدد ${tex(b)}$ ليست زاوية شهيرة: لا يمكن حساب هذه القوة بالشكل الأسي.")
        m, bigs, k = prod_of(f)
        k = norm(k)
        u = None if bigs or cis(norm(k * p[2])) is None else big(m, p[2], norm(k * p[2]))[1]
        if u is None or not small(u):
            raise Bad("نتيجة القوة كبيرة جدًا داخل مجموع: خذ عددًا طويلته $1$ أو أسًّا أصغر.")
        nm = rf"\left({tex(b)}\right)" if "frac" in tex(b) else br(tex(b))
        if b not in done:
            done.append(b)
            cp = [x for x in f if not x.real()]
            if len(cp) > 1 or cp and cp[0].e != 1 or b[0] == "e":
                its = expo_items(f) + combine(f, tex(b))[0]
            else:
                v = ev(b)
                its = ([] if typed(b, v) else algebra(b, tex(b))) + [("text", "الطويلة والعمدة:"), ("math", mod_chain(v, tex(b)))] + arg_items(v, tex(b))[0]
            its.append(("result", chain(tex(b), expo(m, k))))
            s.add("الشكل الأسي لأساس القوة" + {1: "", 2: " الثانية"}.get(len(done), f" رقم {len(done)}"), its, "a", f"اكتب العدد ${tex(b)}$ على الشكل الأسي.")
        s.add("حساب القوة", power_items(m, k, p[2], nm), "a", f"احسب العدد ${tex(p)}$.")
    tot, parts = Z(0), []
    for sg, q in nd[1]:
        u = ev(q)
        tot = tot + u if sg > 0 else tot - u
        parts.append(("-" if sg < 0 else "") + (br(u.tex()) if sg < 0 or u.tex()[0] == "-" or summed(u) else u.tex()))
    s.add("النتيجة", [("text", "بالتعويض:"), ("result", chain("z", plus(*parts), tot.tex()))], "b", "استنتج الشكل الجبري للعدد $z$.")
    s.free = [("النتيجة", [("result", chain("z", tot.tex()))] + ([("svg", picture(complex(tot)))] if tot else []))]
    s.data.update(k=tot.arg() if tot else None, m2=float(tot.abs2()))
    return s.out()
