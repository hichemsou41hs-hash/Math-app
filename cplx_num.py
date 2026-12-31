# -*- coding: utf-8 -*-
"""Complex numbers page: exact numbers and the pupil's expressions (no floats, no sympy).

R : a real number q1 + q2 sqrt(2) + q3 sqrt(3) + ... = {squarefree d: Fraction}; two equal numbers have the same dictionary.
Z : x + iy with x, y in R.  arg() gives the argument as a fraction of pi when it is a remarkable one (checked exactly on a power of z).
An expression is a small tree: ('q', Fraction) ('i',) ('pi',) ('v',) z · ('c', node) conjugate · ('s', node) root · ('e', node) e^node · ('cos'|'sin', node) · ('abs', node)
                               · ('+', [(sign, node)]) · ('*', [node]) · ('/', a, b) · ('^', node, int)"""
import math
import re
from fractions import Fraction as F
from functools import lru_cache

from arith_num import Bad, clean


@lru_cache(maxsize=5000)
def sqfree(n):
    """n = a^2 d -> (a, d)"""
    a, d, p = 1, 1, 2
    while p * p <= n and p < 4000:
        e = 0
        while n % p == 0:
            n //= p
            e += 1
        a *= p ** (e // 2)
        d *= p ** (e % 2)
        p += 1
    r = math.isqrt(n)
    return (a * r, d) if r * r == n else (a, d * n)


class R:
    __slots__ = ("t",)

    def __init__(s, t=0):
        s.t = {d: q for d, q in t.items() if q} if isinstance(t, dict) else ({1: F(t)} if t else {})

    def __add__(s, o):
        if isinstance(o, Z):
            return NotImplemented
        o = real(o)
        t = dict(s.t)
        for d, q in o.t.items():
            t[d] = t.get(d, 0) + q
        return R(t)
    __radd__ = __add__

    def __neg__(s):
        return R({d: -q for d, q in s.t.items()})

    def __sub__(s, o):
        return s + (-real(o))

    def __rsub__(s, o):
        return real(o) + (-s)

    def __mul__(s, o):
        if isinstance(o, Z):
            return NotImplemented
        o, t = real(o), {}
        for d, q in s.t.items():
            for e, r in o.t.items():
                g = math.gcd(d, e)
                k = d // g * (e // g)
                t[k] = t.get(k, 0) + q * r * g
        return R(t)
    __rmul__ = __mul__

    def inv(s):
        if not s.t:
            raise ZeroDivisionError
        n, d = R(1), s
        while any(k != 1 for k in d.t):
            k = max(d.t)
            p = next(p for p in range(2, k + 1) if k % p == 0)
            c = R({e: -q if e % p == 0 else q for e, q in d.t.items()})
            n, d = n * c, d * c
        return n * R(1 / d.t[1])

    def __truediv__(s, o):
        return s * real(o).inv()

    def __rtruediv__(s, o):
        return real(o) * s.inv()

    def __eq__(s, o):
        return s.t == real(o).t

    def __hash__(s):
        return hash(tuple(sorted(s.t.items())))

    def __bool__(s):
        return bool(s.t)

    def __float__(s):
        try:
            return math.fsum(float(q) * math.sqrt(d) for d, q in s.t.items())
        except OverflowError:
            raise Bad("العدد الناتج كبير جدًا: خذ أسًّا أصغر.")

    def sign(s):
        return 0 if not s.t else 1 if float(s) > 0 else -1

    def __abs__(s):
        return s if s.sign() >= 0 else -s

    def rat(s):
        """Fraction, or None"""
        return F(0) if not s.t else s.t[1] if list(s.t) == [1] else None

    def sqrt(s):
        """the root when it is again such a number, else None"""
        if s.sign() < 0:
            return None
        q = s.rat()
        if q is not None:
            a, d = sqfree(q.numerator * q.denominator)
            return R({d: F(a, q.denominator)}) if q else R(0)
        if len(s.t) == 2 and 1 in s.t:                     # a + b sqrt(d) = (sqrt x + sqrt y)^2
            d = next(k for k in s.t if k != 1)
            a, b = s.t[1], s.t[d]
            w = R(a * a - b * b * d).sqrt() if a * a >= b * b * d else None
            w = w.rat() if w is not None else None
            if w is not None and a > 0:
                x, y = R((a + w) / 2).sqrt(), R((a - w) / 2).sqrt()
                r = x + y if b > 0 else x - y
                r = abs(r)
                return r if r * r == s else None
        if len(s.t) == 1:
            return None
        for d in s.t:                                       # q sqrt(d) (a + b sqrt(e))^2 ... only the simple common factor
            if d != 1 and 1 not in s.t:
                return None
        return None

    def tex(s):
        if not s.t:
            return "0"
        D = math.lcm(*[q.denominator for q in s.t.values()])
        L = sorted(s.t.items(), key=lambda x: (x[0] != 1, -x[0]))
        if L[0][1] < 0 and any(q > 0 for _, q in L):
            p = next(x for x in L if x[1] > 0)
            L.remove(p)
            L.insert(0, p)
        if all(q < 0 for _, q in L):
            return "-" + (-s).tex() if D > 1 or len(L) == 1 else plus(*[R({d: q}).tex() for d, q in L])
        o = ""
        for d, q in L:
            n = int(q * D)
            o += ("-" if n < 0 else "+" if o else "") + ("" if abs(n) == 1 and d > 1 else str(abs(n))) + (rf"\sqrt{{{d}}}" if d > 1 else "")
        return o if D == 1 else rf"\frac{{{o}}}{{{D}}}"


def real(v):
    return v if isinstance(v, R) else R(v)


def rt(d, q=1):
    """q sqrt(d)"""
    a, f = sqfree(d)
    return R({f: F(q) * a})


class Z:
    __slots__ = ("x", "y")

    def __init__(s, x=0, y=0):
        s.x, s.y = real(x), real(y)

    def __add__(s, o):
        o = cx(o)
        return Z(s.x + o.x, s.y + o.y)
    __radd__ = __add__

    def __neg__(s):
        return Z(-s.x, -s.y)

    def __sub__(s, o):
        return s + (-cx(o))

    def __rsub__(s, o):
        return cx(o) + (-s)

    def __mul__(s, o):
        o = cx(o)
        return Z(s.x * o.x - s.y * o.y, s.x * o.y + s.y * o.x)
    __rmul__ = __mul__

    def conj(s):
        return Z(s.x, -s.y)

    def abs2(s):
        return s.x * s.x + s.y * s.y

    def inv(s):
        n = s.abs2().inv()
        return Z(s.x * n, -s.y * n)

    def __truediv__(s, o):
        return s * cx(o).inv()

    def __rtruediv__(s, o):
        return cx(o) * s.inv()

    def __pow__(s, n):
        if n < 0:
            return s.inv() ** -n
        r, b = Z(1), s
        while n:
            if n & 1:
                r = r * b
            n >>= 1
            if n:
                b = b * b
        return r

    def __eq__(s, o):
        o = cx(o)
        return s.x == o.x and s.y == o.y

    def __hash__(s):
        return hash((s.x, s.y))

    def __bool__(s):
        return bool(s.x) or bool(s.y)

    def __complex__(s):
        return complex(float(s.x), float(s.y))

    def arg(s):
        """argument / pi in ]-1; 1], a Fraction when it is a remarkable angle (multiple of pi/24, pi/10), else None"""
        if not s:
            return None
        t = math.atan2(float(s.y), float(s.x)) / math.pi
        for D in (24, 10):
            p = round(t * D)
            if abs(t * D - p) < 1e-7:
                k = F(p, D)
                if not (s ** k.denominator).y:
                    return F(1) if k == -1 else k
        return None

    def tex(s):
        if not s.y:
            return s.x.tex()
        sg, b = _im(s.y)
        return (s.x.tex() + ("-" if sg < 0 else "+") if s.x else "-" if sg < 0 else "") + b


def _im(y):
    """imaginary part y -> (sign, 'y i')"""
    if len(y.t) == 1:
        (d, q), = y.t.items()
        n, D = abs(q.numerator), q.denominator
        if D == 1:
            return q, ("" if n == 1 else str(n)) + "i" + (rf"\sqrt{{{d}}}" if d > 1 else "")
        return q, rf"\frac{{{n}}}{{{D}}}i" if d == 1 else rf"i\frac{{{'' if n == 1 else n}\sqrt{{{d}}}}}{{{D}}}"
    if all(q < 0 for q in y.t.values()):
        return -1, _im(-y)[1]
    t = y.tex()
    return 1, t + "i" if t.startswith(r"\frac") else f"({t})i"


def cx(v):
    return v if isinstance(v, Z) else Z(v)


I = Z(0, 1)
W24 = Z((rt(6) + rt(2)) / 4, (rt(6) - rt(2)) / 4)          # e^{i pi/12}


def cis(k):
    """e^{i k pi} when the angle is a multiple of pi/12, else None"""
    k = F(k) * 12
    return W24 ** (int(k) % 24) if k.denominator == 1 else None


def norm(k):
    """angle / pi brought back to ]-1; 1]"""
    k = F(k) % 2
    return k - 2 if k > 1 else k


# ------------------------------------------------------------------ writing
def plus(*ts):
    """terms side by side with their signs; '0' disappears"""
    o = ""
    for t in ts:
        if t in ("", "0"):
            continue
        o += ("+" if o and t[0] != "-" else "") + t
    return o or "0"


def top(t):
    """signs + and - outside brackets: is it a sum?"""
    d = 0
    for i, c in enumerate(t):
        d += {"{": 1, "(": 1, "[": 1, "}": -1, ")": -1, "]": -1}.get(c, 0)
        if c in "+-" and d == 0 and i:
            return True
    return False


def br(t, neg=True):
    """brackets round a sum or a negative number"""
    if not (top(t) or neg and t.startswith("-")):
        return t
    return rf"\left({t}\right)" if r"\frac" in t else f"({t})"


def coef(c, v):
    """c v with c in Z: -(1+i)z, 2z, z, iz"""
    c = cx(c)
    if c == 1:
        return v
    if c == -1:
        return "-" + v
    t = c.tex()
    if not c.x and len(c.y.t) > 1 or top(t):
        if t.startswith("-"):
            u = (-c).tex()
            if not u.startswith("-"):
                return "-" + br(u) + v
        return br(t) + v
    return t + v


def ang(k, par=False):
    """k pi; par: brackets when negative"""
    k = F(k)
    if not k:
        return "0"
    n, d = abs(k.numerator), k.denominator
    p = ("" if n == 1 else str(n)) + r"\pi"
    t = ("-" if k < 0 else "") + (p if d == 1 else rf"\frac{{{p}}}{{{d}}}")
    return (rf"\left({t}\right)" if d > 1 else f"({t})") if par and k < 0 else t


def root(m2):
    """sqrt of m2 (R >= 0) in LaTeX"""
    r = m2.sqrt()
    return r.tex() if r is not None else rf"\sqrt{{{m2.tex()}}}"


def eit(k):
    """e^{i k pi}"""
    k = F(k)
    a = ang(abs(k))
    return f"e^{{{'-' if k < 0 else ''}" + (f"i{a}" if k.denominator > 1 or abs(k) < 2 else f"{abs(k)}i\\pi") + "}"


def expo(m2, k):
    """modulus (its square) and angle -> r e^{i theta}"""
    r = root(m2)
    e = eit(k)
    return e if r == "1" else br(r) + e


def trig(m2, k):
    r = root(m2)
    a = ang(k, True)
    s = rf"\cos{a if a[0] != '0' else ' 0'}+i\sin{a if a[0] != '0' else ' 0'}"
    return s if r == "1" else br(r) + (rf"\left({s}\right)" if r"\frac" in s else f"({s})")


def bar(t):
    return rf"\overline{{{t}}}"


def lr(t):
    """Latin words inside Arabic"""
    return "⁦" + t + "⁩"


# ------------------------------------------------------------------ reading an expression
TOK = re.compile(r"\d+(?:\.\d+)?|overline|conj|sqrt|bar|cos|sin|abs|exp|pi|[a-z]|\^|\S")


def parse(text, var=False, what="العبارة"):
    s = clean(text).lower().replace("**", "^").replace("π", "pi").replace("θ", "t").replace("√", "sqrt").replace("z̄", "conj(z)")
    s = re.sub(r"(\d),(\d)", r"\1.\2", s)
    for a in "×⋅·":
        s = s.replace(a, "*")
    s = s.replace("÷", "/").replace("¯", "").replace("\\", "")
    tk = [t for t in TOK.findall(s) if t.strip()]
    if not tk:
        raise Bad(f"اكتب {what}.")
    if len(tk) > 120 or any(len(t) > 12 for t in tk):
        raise Bad(f"{what}: عبارة طويلة جدًا.")
    i = 0
    FUN = {"sqrt": "s", "cos": "cos", "sin": "sin", "abs": "abs", "conj": "c", "bar": "c", "overline": "c"}

    def peek():
        return tk[i] if i < len(tk) else ""

    def atom():
        nonlocal i
        q = peek()
        i += 1
        if q[:1].isdigit():
            return ("q", F(q))
        if q == "i":
            return ("i",)
        if q == "pi":
            return ("pi",)
        if q == "z" and var:
            return ("v",)
        if q in ("e", "exp"):
            if q == "e" and peek() != "^":
                raise Bad("العدد $e$ يُستعمل هنا في الشكل الأسي فقط، مثل $e^{i\\frac{\\pi}{3}}$.")
            i += q == "e"
            return ("e", unary())
        if q in FUN:
            if not peek():
                raise Bad(f"{what}: عبارة ناقصة.")
            return (FUN[q], atom() if peek() in ("(", "z") else power())
        if q == "(":
            r = add()
            if peek() != ")":
                raise Bad(f"{what}: قوس غير مغلق.")
            i += 1
            return r
        if not q or q in "+-*/^)":
            raise Bad(f"{what}: عبارة ناقصة، راجع الأقواس والعمليات.")
        raise Bad(f"الرمز «{q}» غير مقبول هنا." + (" اكتب العدد بدون $z$." if q == "z" else ""))

    def unary():
        nonlocal i
        if peek() == "-":
            i += 1
            return ("+", [(-1, power())])
        return power()

    def power():
        nonlocal i
        b = atom()
        while peek() == "^":
            i += 1
            e = unary()
            try:
                n = ev(e).x.rat() if not ev(e).y else None
            except (Bad, ZeroDivisionError):
                n = None
            if n is None or n.denominator != 1 or abs(n) > 9999:
                raise Bad(f"{what}: الأس عدد صحيح لا يتجاوز 9999.")
            b = ("^", b, int(n))
        return b

    def mul():
        nonlocal i
        L = power()
        while peek() and peek() not in "+-)":
            if peek() == "/":
                i += 1
                L = ("/", L, unary())
                continue
            if peek() == "*":
                i += 1
                if peek() == "-":
                    raise Bad("ضع العدد السالب بين قوسين.")
            u = power()
            L = ("*", (L[1] if L[0] == "*" else [L]) + [u])
        return L

    def add():
        nonlocal i
        sg = 1
        if peek() and peek() in "+-":
            sg = -1 if peek() == "-" else 1
            i += 1
        L = [(sg, mul())]
        while peek() and peek() in "+-":
            sg = -1 if peek() == "-" else 1
            i += 1
            L.append((sg, mul()))
        return L[0][1] if len(L) == 1 and L[0][0] == 1 else ("+", L)
    r = add()
    if i < len(tk):
        raise Bad(f"{what}: لم أفهم العبارة، راجع الأقواس والعمليات.")
    return r


def has(nd, kinds=("v",)):
    k = nd[0]
    if k in kinds:
        return True
    if k == "+":
        return any(has(q, kinds) for _, q in nd[1])
    if k == "*":
        return any(has(q, kinds) for q in nd[1])
    if k == "/":
        return has(nd[1], kinds) or has(nd[2], kinds)
    return len(nd) > 1 and isinstance(nd[1], tuple) and has(nd[1], kinds)


def piv(nd):
    """value = c0 + c1 pi -> (c0, c1)"""
    k = nd[0]
    if k == "pi":
        return Z(0), Z(1)
    if not has(nd, ("pi",)):
        return ev(nd), Z(0)
    if k == "+":
        a, b = Z(0), Z(0)
        for s, q in nd[1]:
            u, v = piv(q)
            a, b = a + u * s, b + v * s
        return a, b
    if k == "*":
        a, b = Z(1), Z(0)
        for q in nd[1]:
            u, v = piv(q)
            if b and v:
                raise Bad("لم أفهم الزاوية.")
            a, b = a * u, a * v + b * u
        return a, b
    if k == "/":
        u, v = piv(nd[1])
        w, t = piv(nd[2])
        if t or not w:
            raise Bad("لم أفهم الزاوية.")
        return u / w, v / w
    raise Bad("العدد $\\pi$ يُستعمل هنا في الزوايا فقط.")


def angle(nd, img=False):
    """angle (img: i x angle) -> fraction of pi"""
    a, b = piv(nd)
    if img:
        a, b = a / I, b / I
    if b.y or a:
        raise Bad("الزاوية يجب أن تكون عددًا حقيقيًا مكتوبًا بدلالة $\\pi$، مثل $\\frac{\\pi}{3}$.")
    q = b.x.rat()
    if q is None or q.denominator > 60 or abs(q) > 2000:
        raise Bad("الزاوية يجب أن تكون من الشكل $\\frac{p\\pi}{q}$ حيث $p$ و $q$ عددان صحيحان.")
    return q


NOT = "الزاوية ${}$ ليست من مضاعفات $\\frac{{\\pi}}{{12}}$: لا يمكن كتابة قيمها المضبوطة هنا."


def ev(nd):
    """exact value (Z) of an expression without z"""
    k = nd[0]
    if k == "q":
        return Z(nd[1])
    if k == "i":
        return I
    if k == "+":
        r = Z(0)
        for s, q in nd[1]:
            r = r + ev(q) if s > 0 else r - ev(q)
        return r
    if k == "*":
        r = Z(1)
        for q in nd[1]:
            r = r * ev(q)
        return r
    if k == "/":
        d = ev(nd[2])
        if not d:
            raise Bad("المقام معدوم: القسمة غير ممكنة.")
        return ev(nd[1]) / d
    if k == "^":
        b = ev(nd[1])
        if nd[2] < 0 and not b:
            raise Bad("المقام معدوم: القسمة غير ممكنة.")
        return b ** nd[2]
    if k == "c":
        return ev(nd[1]).conj()
    if k == "abs":
        r = ev(nd[1]).abs2().sqrt()
        if r is None:
            raise Bad("هذه الطويلة جذر متداخل غير مدعوم هنا.")
        return Z(r)
    if k == "s":
        a = ev(nd[1])
        if a.y or a.x.sign() < 0:
            raise Bad("ما تحت الجذر يجب أن يكون عددًا حقيقيًا موجبًا.")
        r = a.x.sqrt()
        if r is None:
            raise Bad("جذر داخل جذر: هذا العدد غير مدعوم هنا.")
        return Z(r)
    if k in ("e", "cos", "sin"):
        t = angle(nd[1], k == "e")
        w = cis(t)
        if w is None:
            raise Bad(NOT.format(ang(t)))
        return w if k == "e" else Z(w.x if k == "cos" else w.y)
    if k == "pi":
        raise Bad("العدد $\\pi$ يُستعمل هنا في الزوايا فقط.")
    raise Bad("اكتب العدد بدون $z$.")


def number(text, what="العدد"):
    nd = parse(text, what=what)
    v = ev(nd)
    if max([abs(q.numerator) + q.denominator for r in (v.x, v.y) for q in r.t.values()] + [0]) > 10 ** 9:
        raise Bad(f"{what}: خذ أعدادًا أصغر.")
    return nd, v


def turn(text, what="الزاوية"):
    """«2pi/3» -> Fraction of pi (0 is allowed)"""
    nd = parse(text, what=what)
    return angle(nd) if has(nd, ("pi",)) or nd != ("q", F(0)) else F(0)


def tex(nd, var="z"):
    """the expression written as in an exam paper"""
    k = nd[0]
    if k == "q":
        q = nd[1]
        if q.denominator == 1:
            return str(q)
        d = q.denominator
        while d % 2 == 0:
            d //= 2
        while d % 5 == 0:
            d //= 5
        return str(float(q)).replace(".", "{,}") if d == 1 and len(str(float(q))) < 7 else rf"\frac{{{q.numerator}}}{{{q.denominator}}}"
    if k in ("i", "v"):
        return "i" if k == "i" else var
    if k == "pi":
        return r"\pi"
    if k == "c":
        return bar(tex(nd[1], var))
    if k == "s":
        return rf"\sqrt{{{tex(nd[1], var)}}}"
    if k == "abs":
        t = tex(nd[1], var)
        return rf"\left|{t}\right|" if r"\frac" in t else f"|{t}|"
    if k == "e":
        try:
            k = angle(nd[1], True)
            return f"e^{{{'-' if k < 0 else ''}i{ang(abs(k))}}}"
        except Bad:
            return f"e^{{{tex(nd[1], var)}}}"
    if k in ("cos", "sin"):
        t = tex(nd[1], var)
        return rf"\{k}" + (br(t) if br(t) != t else (" " + t if t[0] != "\\" else t))
    if k == "+":
        return plus(*[("-" if s < 0 else "") + (br(tex(q, var)) if s < 0 or tex(q, var)[:1] == "-" else tex(q, var)) for s, q in nd[1]])
    if k == "/":
        return rf"\frac{{{tex(nd[1], var)}}}{{{tex(nd[2], var)}}}"
    if k == "^":
        t = tex(nd[1], var)
        simple = nd[1][0] in ("q", "i", "v", "c", "abs") and not (r"\frac" in t)
        return (t if simple else rf"\left({t}\right)" if r"\frac" in t or r"\overline" in t else f"({t})") + (f"^{{\\,{nd[2]}}}" if nd[1][0] == "c" else f"^{{{nd[2]}}}")
    o = ""
    for j, q in enumerate(nd[1]):
        t = tex(q, var)
        u = t if q[0] in ("abs", "c") else br(t, bool(j))
        if o and (u[0].isdigit() or u.startswith(r"\frac") and nd[1][j - 1][0] in ("/", "q")):
            o += r"\times "
        o += u
    return o


def typed(nd, v):
    """is the expression already written x + iy?  (then no calculation is shown)"""
    L, o = [nd], []
    while L:
        q = L.pop()
        if q[0] == "+":
            L += [t for _, t in q[1]]
        elif q[0] == "*" and any(t[0] == "+" for t in q[1]) and sum(t[0] == "+" for t in q[1]) == 1 and all(t[0] in ("+", "i") for t in q[1]) and not has([t for t in q[1] if t[0] == "+"][0], ("i",)):
            L += [t for t in q[1] if t[0] == "+"]             # i(sqrt 3 - 1)
        else:
            o.append(q)
    return len(o) == len(v.x.t) + len(v.y.t) and not any(has(q, ("e", "cos", "sin", "c", "abs", "^", "+")) or q[0] == "/" and has(q[2], ("i", "s")) for q in o)


# ------------------------------------------------------------------ polynomials in z and its conjugate: {(p, q): Z} for z^p conj(z)^q
class Pol:
    def __init__(s, t=None):
        s.t = {k: c for k, c in (t or {}).items() if c}

    def __add__(s, o):
        t = dict(s.t)
        for k, c in o.t.items():
            t[k] = t.get(k, Z(0)) + c
        return Pol(t)

    def __sub__(s, o):
        return s + o * Z(-1)

    def __mul__(s, o):
        if isinstance(o, Z):
            return Pol({k: c * o for k, c in s.t.items()})
        t = {}
        for (a, b), c in s.t.items():
            for (p, q), d in o.t.items():
                t[(a + p, b + q)] = t.get((a + p, b + q), Z(0)) + c * d
        if len(t) > 60 or any(a + b > 8 for a, b in t):
            raise Bad("درجة العبارة كبيرة جدًا هنا.")
        return Pol(t)

    def __eq__(s, o):
        return s.t == o.t

    def conj(s):
        return Pol({(q, p): c.conj() for (p, q), c in s.t.items()})

    def deg(s):
        return max((p + q for p, q in s.t), default=0)

    def at(s, z):
        r = Z(0)
        for (p, q), c in s.t.items():
            r = r + c * z ** p * z.conj() ** q
        return r

    def c(s, p, q=0):
        return s.t.get((p, q), Z(0))

    def kind(s):
        """'z', 'c' (conjugate only), 'zc' or '' (a number)"""
        a, b = any(p for p, _ in s.t), any(q for _, q in s.t)
        return ("z" if a else "") + ("c" if b else "")

    def tex(s, v="z", vb=None):
        vb = vb or bar(v)
        o = []
        for (p, q), c in sorted(s.t.items(), key=lambda x: (-(x[0][0] + x[0][1]), -x[0][0])):
            m = (v + (f"^{{{p}}}" if p > 1 else "") if p else "") + ((vb if q == 1 else f"{vb}^{{\\,{q}}}" if vb[0] == "\\" else f"{vb}^{{{q}}}") if q else "")
            o.append(coef(c, m) if m else c.tex())
        return plus(*o)


def rational(nd):
    """expression in z -> (numerator, denominator), polynomials"""
    k = nd[0]
    one = Pol({(0, 0): Z(1)})
    if not has(nd):
        return Pol({(0, 0): ev(nd)}), one
    if k == "v":
        return Pol({(1, 0): Z(1)}), one
    if k == "c":
        a, b = rational(nd[1])
        return a.conj(), b.conj()
    if k == "+":
        a, b = Pol(), one
        for s, q in nd[1]:
            u, v = rational(q)
            a, b = (a + u * Z(s), b) if v == b else (a * v + u * b * Z(s), b * v)
        return a, b
    if k == "*":
        a, b = one, one
        for q in nd[1]:
            u, v = rational(q)
            a, b = a * u, b * v
        return a, b
    if k == "/":
        a, b = rational(nd[1])
        c, d = rational(nd[2])
        if not c.t:
            raise Bad("المقام معدوم: القسمة غير ممكنة.")
        return a * d, b * c
    if k == "^":
        a, b = rational(nd[1])
        if nd[2] < 0:
            a, b = b, a
        if abs(nd[2]) > 8:
            raise Bad("درجة العبارة كبيرة جدًا هنا.")
        u, v = one, one
        for _ in range(abs(nd[2])):
            u, v = u * a, v * b
        return u, v
    raise Bad("لم أفهم العبارة: استعمل $z$ ومرافقه $\\overline{z}$ مع العمليات والقوى فقط.")
