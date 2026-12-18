# -*- coding: utf-8 -*-
"""Space geometry page: what the pupil types, exact vectors, affine expressions, and the 2 x 2 system solved as at school (no floats, no sympy).

A vector or a point is a tuple of three numbers R (cplx_num.py: rationals and square roots). A plane a x + b y + c z + d = 0 is (a, b, c, d). A line is (A, u).
An affine expression is a dictionary {letter: R}, the constant under "" : 1 + 2t = {"": 1, "t": 2}."""
import math
import re
from fractions import Fraction as F

from arith_num import Bad, clean
from cplx_num import R, real

XYZ = "xyz"
SP = r"\,;\,"


# ------------------------------------------------------------------ reading
TOK = re.compile(r"\d+(?:\.\d+)?|sqrt|[a-zλμαβ]|\S")


def poly(text, letters, what, deg=1):
    """what is typed -> {monomial: R}; the monomials are sorted words of letters ("", "x", "xx", "xy")"""
    s = clean(text).lower().replace("**", "^").replace("√", "sqrt").replace("\\", "")
    s = re.sub(r"(\d),(\d)", r"\1.\2", s)
    for a in "×⋅·":
        s = s.replace(a, "*")
    s = s.replace("÷", "/")
    tk = [t for t in TOK.findall(s) if t.strip()]
    if not tk:
        raise Bad(f"اكتب {what}.")
    if len(tk) > 90 or any(len(t) > 9 for t in tk):
        raise Bad(f"{what}: عبارة طويلة جدًا.")
    i = 0

    def peek():
        return tk[i] if i < len(tk) else ""

    def mulp(p, q):
        o = {}
        for a, u in p.items():
            for b, v in q.items():
                k = "".join(sorted(a + b))
                if len(k) > 2:
                    raise Bad(f"{what}: الدرجة كبيرة، راجع العبارة.")
                o[k] = o.get(k, R(0)) + u * v
        return {k: v for k, v in o.items() if v}

    def atom():
        nonlocal i
        q = peek()
        i += 1
        if q[:1].isdigit():
            return {"": R(F(q))} if F(q) else {}
        if q == "sqrt":
            v = atom()
            r = real(v.get("", 0)).rat() if set(v) <= {""} else None
            if r is None or r < 0:
                raise Bad(f"{what}: تحت الجذر عدد ناطق موجب.")
            r = R(r).sqrt()
            return {"": r} if r else {}
        if q == "(":
            r = add()
            if peek() != ")":
                raise Bad(f"{what}: قوس غير مغلق.")
            i += 1
            return r
        if q in letters and q:
            return {q: R(1)}
        if not q or q in "+-*/^)=;":
            raise Bad(f"{what}: عبارة ناقصة، راجع الكتابة.")
        raise Bad(f"{what}: الرمز «{q}» غير مقبول هنا.")

    def power():
        nonlocal i
        b = atom()
        while peek() == "^":
            i += 1
            e = atom()
            if e != {"": R(2)} and e != {"": R(1)}:
                raise Bad(f"{what}: الأس المقبول هو 2.")
            b = mulp(b, b) if e == {"": R(2)} else b
        return b

    def unary():
        nonlocal i
        if peek() == "-":
            i += 1
            return {k: -v for k, v in unary().items()}
        return power()

    def mul():
        nonlocal i
        L = power()
        while peek() and peek() not in "+-)=;":
            if peek() == "/":
                i += 1
                d = unary()
                if not d:
                    raise Bad(f"{what}: قسمة على صفر.")
                if set(d) != {""}:
                    raise Bad(f"{what}: لا يمكن القسمة على مجهول.")
                L = {k: v / d[""] for k, v in L.items()}
                continue
            if peek() == "*":
                i += 1
            L = mulp(L, unary() if peek() == "-" else power())
        return L

    def add():
        nonlocal i
        sg, L = 1, {}
        if peek() and peek() in "+-":
            sg = -1 if peek() == "-" else 1
            i += 1
        while True:
            for k, v in mul().items():
                L[k] = L.get(k, R(0)) + sg * v
            if not (peek() and peek() in "+-"):
                return {k: v for k, v in L.items() if v}
            sg = -1 if peek() == "-" else 1
            i += 1
    r = add()
    if peek() == "=":
        if "=" in letters:
            i += 1
            for k, v in add().items():
                r[k] = r.get(k, R(0)) - v
            r = {k: v for k, v in r.items() if v}
        else:
            raise Bad(f"{what}: لا تكتب علامة $=$ هنا.")
    if i < len(tk):
        raise Bad(f"{what}: لم أفهم العبارة، راجع الكتابة.")
    if any(len(k) > deg for k in r):
        raise Bad(f"{what}: العبارة من الدرجة الأولى فقط.")
    for v in r.values():
        if any(abs(q.numerator) > 9999 or q.denominator > 9999 for q in v.t.values()):
            raise Bad(f"{what}: خذ أعدادًا أصغر.")
    return r


def _three(text, what, hint):
    t = re.sub(r"\s", "", text or "")
    if not t:
        raise Bad(f"اكتب {what}: {hint}.")
    if t[0] == "(" and t[-1] == ")" and ";" in t:              # (1;2;-1)
        d, out = 0, True
        for c in t[:-1]:
            d += {"(": 1, ")": -1}.get(c, 0)
            out = out and d > 0
        t = t[1:-1] if out else t
    p = t.split(";")
    if len(p) != 3 or not all(p):
        raise Bad(f"{what}: اكتب ثلاثة أعداد بينها فاصلة منقوطة، مثل {hint}." if "t" not in hint else f"{what}: اكتب عبارات $x$ و $y$ و $z$ بينها فاصلة منقوطة، مثل {hint}.")
    return p


def point(text, what):
    return tuple(poly(q, "", what).get("", R(0)) for q in _three(text, what, "$1;-2;3$"))


def vector(text, what):
    v = point(text, what)
    if not any(v):
        raise Bad(f"{what} غير معدوم.")
    return v


def number(text, what, pos=False):
    v = poly(text, "", what).get("", R(0))
    if pos and v.sign() <= 0:
        raise Bad(f"{what} عدد موجب تمامًا.")
    return v


def plane(text, what):
    e = poly(text, "xyz=", what)
    if not any(k for k in e):
        raise Bad(f"{what}: المعادلة لا تحتوي على $x$ أو $y$ أو $z$.")
    if "=" not in (text or "") and not e:
        raise Bad(f"اكتب {what}.")
    return tuple(e.get(k, R(0)) for k in (*XYZ, ""))


def line(text, what):
    L = [poly(q, "tkm", what) for q in _three(text, what, "$1+2t;3-t;t$")]
    v = {k for e in L for k in e if k}
    if len(v) != 1:
        raise Bad(f"{what}: اكتب التمثيل الوسيطي بوسيط واحد $t$." if v else f"{what}: التمثيل الوسيطي يحتوي على الوسيط $t$.")
    k = v.pop()
    return tuple(e.get("", R(0)) for e in L), tuple(e.get(k, R(0)) for e in L)


def plane_param(text, what):
    L = [poly(q, "ts", what) for q in _three(text, what, "$1+t;t+s;2-s$")]
    if {k for e in L for k in e if k} != {"t", "s"}:
        raise Bad(f"{what}: اكتب التمثيل الوسيطي بوسيطين $t$ و $s$.")
    A, u, v = (tuple(e.get(k, R(0)) for e in L) for k in ("", "t", "s"))
    if not any(cross(u, v)):
        raise Bad(f"{what}: الشعاعان مرتبطان خطيًا، هذا تمثيل لمستقيم لا لمستوٍ.")
    return A, u, v


# ------------------------------------------------------------------ vectors
def sub(a, b):
    return tuple(p - q for p, q in zip(a, b))


def addv(a, b, k=1):
    return tuple(p + q * k for p, q in zip(a, b))


def mulv(k, a):
    return tuple(p * k for p in a)


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def at(P, M):
    """value of a x + b y + c z + d at the point M"""
    return dot(P, M) + P[3]


def ratio(u, v):
    """k such that v = k u, or None"""
    if any(cross(u, v)):
        return None
    i = next(i for i in range(3) if u[i])
    return v[i] / u[i]


def norm(v, what=""):
    """length of a vector, or of a number already squared"""
    n2 = dot(v, v) if isinstance(v, tuple) else v
    r = n2.sqrt()
    if r is None:
        raise Bad("هذه القيم تعطي جذورًا متداخلة: خذ أعدادًا صحيحة أو كسورًا.")
    return r


def simple(v):
    """the vector with whole coordinates, no common factor -> (vector, factor), the factor multiplies v; (v, 1) when there are square roots"""
    q = [c.rat() for c in v]
    if any(c is None for c in q):
        g = {d for c in v for d in c.t}
        if len(g) == 1:                                          # sqrt(d) everywhere
            d = g.pop()
            w, k = simple(tuple(c / R({d: 1}) for c in v))
            return w, k / R({d: 1})
        return v, R(1)
    k = math.lcm(*[c.denominator for c in q])
    k = F(k, math.gcd(*[int(c * k) for c in q]) or 1)
    return tuple(R(c * k) for c in q), R(k)


def flt(v):
    return tuple(float(c) for c in v)


# ------------------------------------------------------------------ writing
def co(v):
    """(1 ; -2 ; 3)"""
    return "(" + SP.join(c.tex() for c in v) + ")"


def V(n):
    return rf"\overrightarrow{{{n}}}"


def par(v):
    """a number after a sign or a multiplication"""
    t = v.tex()
    return f"({t})" if t[0] == "-" or len(v.t) > 1 and not t.startswith(r"\frac") else t


def term(c, name, first):
    """+2x, -x, +(1+sqrt 2)x"""
    if not c:
        return ""
    if len(c.t) > 1 and name:
        sg, t = "+", c.tex()
        if t[0] == "-" and "+" not in t:
            sg, t = "-", (-c).tex()
        t = t if t.startswith(r"\frac") else f"({t})"
    else:
        sg, a = ("-", -c) if c.sign() < 0 and len(c.t) == 1 else ("+", c)
        t = a.tex()
        if t[0] == "-":
            sg, t = "-", t[1:] if "+" not in t else f"({t})"
        if name and a == R(1):
            t = ""
    return ("" if first and sg == "+" else sg) + t + name


def aff(d, order=None, first=True):
    """affine expression; the constant first (1+2t) or last (2x-y+5) : order gives the letters, "" for the constant"""
    order = order if order is not None else [""] + sorted(k for k in d if k)
    o = ""
    for k in order:
        if d.get(k):
            o += term(d[k], k, first and not o)
    return o or ("0" if first else "")


def lin3(v, names=XYZ):
    """a x + b y + c z"""
    return aff(dict(zip(names, v)), list(names))


def pl(P, end="=0"):
    """equation of a plane"""
    return aff(dict(zip((*XYZ, ""), P)), [*XYZ, ""]) + end


def sumvals(L):
    """2-2-6+3 from the numbers; the zeros are left out"""
    o = ""
    for v in L:
        if v:
            o += term(v, "", not o)
    return o or "0"


def vals(P, M, last=True):
    """the plane at the point M, written with numbers"""
    return sumvals([a * b for a, b in zip(P, M)] + ([P[3]] if last else []))


def times(c, e, first):
    """c (1+2t) with its sign; e: dictionary"""
    t = aff(e)
    one = sum(bool(v) for v in e.values()) <= 1 and t[0] != "-"
    if c == R(1):
        return ("" if first else "+") + (t if one or first else f"({t})")
    if c == R(-1):
        return "-" + (t if one else f"({t})")
    num = set(e) <= {""}
    return term(c, "", first) + ((r"\times " + (t if one else f"({t})")) if num else f"({t})")


def param(A, u, t="t"):
    """[{...}, {...}, {...}] of a line"""
    return [{k: v for k, v in (("", a), (t, b)) if v} for a, b in zip(A, u)]


def cases(L, tag=False, end=""):
    return r"\begin{cases}" + r"\\ ".join(q + (rf"\quad({i})" if tag else "") for i, q in enumerate(L, 1)) + r"\end{cases}" + end


def line_tex(A, u, t="t", end=True):
    return cases([f"{n}={aff(e)}" for n, e in zip(XYZ, param(A, u, t))], end=rf"\quad({t}\in\mathbb{{R}})" if end else "")


def plane_tex(A, u, v):
    L = [{k: c for k, c in (("", a), ("t", b), ("s", q)) if c} for a, b, q in zip(A, u, v)]
    return cases([f"{n}={aff(e, ['', 't', 's'])}" for n, e in zip(XYZ, L)], end=r"\quad(t\in\mathbb{R}\,,\,s\in\mathbb{R})")


# ------------------------------------------------------------------ two equations, two unknowns (the other letters are known)
def add(a, b, k=1):
    o = dict(a)
    for n, v in b.items():
        o[n] = o.get(n, R(0)) + v * k
    return {n: v for n, v in o.items() if v}


def scale(a, k):
    return {n: v * k for n, v in a.items() if v * k}


def eqt(e, un, order=None):
    """e = 0 written with the unknowns on the left"""
    l = {k: v for k, v in e.items() if k in un}
    r = {k: -v for k, v in e.items() if k not in un}
    return aff(l, order or list(un)) + "=" + aff(r)


def put(e, v, x, un):
    """left side of e = 0 where the unknown v is replaced by the expression x -> text"""
    o = ""
    for k in un:
        if e.get(k):
            o += times(e[k], x, not o) if k == v else term(e[k], k, not o)
    return o + "=" + aff({k: -c for k, c in e.items() if k not in un})


def solve2(e1, e2, un, names=("(1)", "(2)")):
    """e1 = 0 and e2 = 0 for the two letters un -> (items, {letter: expression})"""
    p, q = un
    E, N = [e1, e2], names
    its = []
    lone = [(i, v) for i in (0, 1) for v in un if E[i].get(v) and not E[i].get(q if v == p else p)]
    unit = sorted((sum(abs(float(c)) for k, c in E[i].items() if k != v), i, v) for i in (0, 1) for v in un if abs(E[i].get(v, R(0))) == R(1))
    kill = []
    for v in un:
        a, b = E[0].get(v, R(0)).rat(), E[1].get(v, R(0)).rat()
        if a and b:
            m = F(b) / F(a)
            kill.append((abs(m.numerator) + abs(m.denominator), v, m))

    def lone_items(i, v, head):
        """k v = ... -> v = ..."""
        e = E[i] if isinstance(i, int) else i
        k = e[v]
        x = scale({n: c for n, c in e.items() if n != v}, -k.inv())
        t = eqt(e, [v])
        return x, f"{head}${t}$" + ("." if k == R(1) else f"، أي ${v}={aff(x)}$.")

    if lone:
        i, v = lone[0]
        x, t = lone_items(i, v, f"من {N[i]}: ")
        its.append(("text", t))
    elif kill and min(kill)[0] == 2 or not unit and kill:
        _, v, m = min(kill, key=lambda z: (z[0], z[1]))
        k1, k2 = m.numerator, -m.denominator                    # k1 (1) + k2 (2) has no v
        if k1 < 0:
            k1, k2 = -k1, -k2
        w = q if v == p else p
        e = add(scale(e1, R(k1)), e2, R(k2))
        if e[w].sign() < 0 and (abs(k1), abs(k2)) == (1, 1) and k2 == -1:
            e, how = scale(e, R(-1)), f"بطرح {N[0]} من {N[1]}"
        elif (k1, k2) == (1, 1):
            how = f"بجمع {N[0]} و {N[1]}"
        elif (k1, k2) == (1, -1):
            how = f"بطرح {N[1]} من {N[0]}"
        else:
            f1 = "" if k1 == 1 else rf"{k1}\times "
            f2 = ("+" if k2 > 0 else "-") + ("" if abs(k2) == 1 else rf"{abs(k2)}\times ")
            how = f"نحسب ${f1}{N[0]}{f2}{N[1]}$"
        x, t = lone_items(e, w, f"{how}: ")
        its.append(("text", t))
        v = w
        i = min((0, 1), key=lambda j: (abs(E[j].get(q if v == p else p, R(0))) != R(1), sum(abs(float(c)) for c in E[j].values())))
        i = 1 - i                                                # the equation used next is the simplest one
    elif unit:
        _, i, v = unit[0]
        x = scale({n: c for n, c in E[i].items() if n != v}, -E[i][v].inv())
        its.append(("text", f"من {N[i]}: ${v}={aff(x)}$."))
    else:                                                        # square roots everywhere
        i, v = 0, p
        x = scale({n: c for n, c in E[0].items() if n != v}, -E[0][v].inv())
        its.append(("text", f"من {N[0]}: ${v}={aff(x)}$."))
    w, j = (q if v == p else p), 1 - i
    e = E[j]
    k = e.get(v, R(0))
    g = add({n: c for n, c in e.items() if n != v}, x, k)         # the other equation, v replaced
    if not g.get(w):
        raise ZeroDivisionError
    y = scale({n: c for n, c in g.items() if n != w}, -g[w].inv())
    L = []
    if k and x:
        L.append(put(e, v, x, un))
        if g[w] != R(1):
            L.append(eqt(g, [w]))
    elif e[w] != R(1):
        L.append(eqt(g, [w]))
    L.append(f"{w}={aff(y)}")
    L = [t for n, t in enumerate(L) if t not in L[:n]]
    its += [("text", f"بالتعويض في {N[j]}:" if k and x else f"ومن {N[j]}:" if not k else f"والمعادلة {N[j]} تصبح:"), ("math", L[0] if len(L) == 1 else r"\begin{gathered}" + r"\\[5pt] ".join(L) + r"\end{gathered}")]
    if x.get(w):
        z = add({n: c for n, c in x.items() if n != w}, y, x[w])
        o = ""
        for n in (w, *[n for n in x if n != w]):
            o += times(x[n], y, not o) if n == w else term(x[n], n, not o)
        t = aff(z)
        its += [("text", "ومنه:"), ("math", f"{v}={o}" + ("" if o == t else f"={t}"))]
        x = z
    return its, {v: x, w: y}


def cost(e1, e2, un):
    """how hard the system is for a pupil: fractions, then size of the numbers"""
    its, s = solve2(e1, e2, un)
    bad = sum(c.rat() is None or c.rat().denominator > 1 for x in s.values() for c in x.values())
    return bad * 10 + len(its) + sum(min(9, abs(float(c))) for x in s.values() for c in x.values()) * .3


def kernel(u, v, names=("a", "b", "c"), tag=("(1)", "(2)")):
    """a vector n(a;b;c) with n.u = 0 and n.v = 0 -> (items after the system, n)"""
    E = [dict((k, c) for k, c in zip(names, w) if c) for w in (u, v)]
    best = None
    for f in range(2, -1, -1):
        un = tuple(n for i, n in enumerate(names) if i != f)
        i, j = (k for k in range(3) if k != f)
        if not (u[i] * v[j] - u[j] * v[i]):
            continue
        c = cost(*E, un) + (2 - f) * .4
        if best is None or c < best[0] - 1e-9:
            best = (c, f, un)
    _, f, un = best
    its, s = solve2(*E, un, tag)
    w = [R(1) if i == f else s[n].get(names[f], R(0)) for i, n in enumerate(names)]
    n, k = simple(tuple(w))
    if k.sign() < 0:
        n, k = mulv(R(-1), n), -k
    first = next(c for c in n if c)
    if first.sign() < 0:
        n, k = mulv(R(-1), n), -k
    o = [f"{m}={n[i].tex()}" for i, m in enumerate(names) if i != f]
    its.append(("text", f"نأخذ ${names[f]}={k.tex()}$، فنجد ${o[0]}$ و ${o[1]}$."))
    return its, n


def meet(P, Q, tag=("(1)", "(2)")):
    """intersection of two planes that are not parallel -> (letter put equal to t, system as texts, items, (A, u))"""
    best = None
    for f in (2, 1, 0):
        i, j = (k for k in range(3) if k != f)
        if not (P[i] * Q[j] - P[j] * Q[i]):
            continue
        E = [{k: c for k, c in ((XYZ[i], S[i]), (XYZ[j], S[j]), ("t", S[f]), ("", S[3])) if c} for S in (P, Q)]
        c = cost(*E, (XYZ[i], XYZ[j])) + (2 - f) * .5
        if best is None or c < best[0] - 1e-9:
            best = (c, f, (XYZ[i], XYZ[j]), E)
    _, f, un, E = best
    its, s = solve2(*E, un, tag)
    s[XYZ[f]] = {"t": R(1)}
    A, u = (tuple(s[n].get(k, R(0)) for n in XYZ) for k in ("", "t"))
    return XYZ[f], [eqt(e, un) for e in E], its, (A, u)
