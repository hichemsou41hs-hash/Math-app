# -*- coding: utf-8 -*-
"""Arithmetic page: whole numbers, reading the pupil's expressions, and the small steps shared by the solutions (Euclid, Bezout, ax = b [n]).

An expression is a small tree: ('i', 12) · ('v',) the letter · ('+', [(sign, node)]) · ('*', [node]) · ('^', base, exponent).
Nothing is computed with floats, and a power such as 1945^2023 is never expanded: only its remainder is computed."""
import math
import re
from functools import reduce

from integ_tex import MAX, width

N, Z = r"\mathbb{N}", r"\mathbb{Z}"


class Bad(ValueError):
    """message for the pupil"""


# ------------------------------------------------------------------ input
DIG = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def clean(t):
    return re.sub(r"[‎‏⁦-⁩]", "", str(t or "")).translate(DIG).replace("−", "-").replace("–", "-").strip()


def whole(t, name, lo=None, hi=10 ** 7, empty=False):
    """text -> int"""
    s = clean(t).replace(" ", "")
    if not s:
        if empty:
            return None
        raise Bad(f"اكتب {name}.")
    m = re.fullmatch(r"([+-]?)(\d+)", s) or re.fullmatch(r"(\d+)(-)", s)     # «2-»: an Arabic keyboard puts the sign after the number
    if not m:
        raise Bad(f"{name} عدد صحيح، مثل 12 أو -5.")
    v = int(s) if s[-1] != "-" else -int(s[:-1])
    if abs(v) > hi:
        raise Bad(f"{name} كبير جدًا هنا (الحد الأقصى {hi}).")
    if lo is not None and v < lo:
        raise Bad(f"{name} يجب أن يكون أكبر من أو يساوي {lo}.")
    return v


def parse(text, var="n"):
    s = clean(text).lower().replace("**", "^").replace("xx", "*" if var != "x" else "xx")
    s = s.replace("×", "*").replace("⋅", "*").replace("·", "*")
    if not s:
        raise Bad("اكتب العبارة أولًا.")
    if "/" in s or "÷" in s:
        raise Bad("هنا الأعداد صحيحة: لا تستعمل القسمة.")
    tk = re.findall(r"\d+|[a-z]+|\S", s)
    for q in tk:
        if not (q.isdigit() or q in "+-*^()" or q == var):
            raise Bad(f"الرمز «{q}» غير مقبول هنا: استعمل الأعداد و {var} و + و - و × والأس فقط.")
    if len(tk) > 90 or any(len(q) > 9 for q in tk):
        raise Bad("عبارة طويلة جدًا.")
    i = 0

    def peek():
        return tk[i] if i < len(tk) else ""

    def atom():
        nonlocal i
        q = peek()
        i += 1
        if q.isdigit():
            return ("i", int(q))
        if q == var and q:
            return ("v",)
        if q == "(":
            r = add()
            if peek() != ")":
                raise Bad("قوس غير مغلق.")
            i += 1
            return r
        raise Bad("لم أفهم العبارة. راجع الأقواس والعمليات.")

    def power():
        nonlocal i
        b = atom()
        if peek() == "^":
            i += 1
            neg = peek() == "-"
            e = power() if not neg else None
            if neg:
                raise Bad("الأس يجب أن يكون عددًا طبيعيًا.")
            return ("^", b, e)
        return b

    def mul():
        nonlocal i
        L = [power()]
        while peek() == "*" or peek() and peek() not in "+-*^)":
            if peek() == "*":
                i += 1
                if peek() == "-":
                    raise Bad("ضع العدد السالب بين قوسين.")
            L.append(power())
        return L[0] if len(L) == 1 else ("*", L)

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
        raise Bad("لم أفهم العبارة. راجع الأقواس والعمليات.")
    _bound(r)
    return r


def _bound(nd):
    """bound of the number of digits of a tree (letter = one digit), computed with logarithms. The exponents are the only numbers really
    computed (the rest is done modulo m): 9^9^9^9 in an exponent would freeze the server, so more than 20000 digits are refused"""
    k = nd[0]
    if k == "i":
        return math.log10(nd[1] + 1)
    if k == "v":
        return 1.0
    if k == "+":
        return max(_bound(q) for _, q in nd[1]) + math.log10(len(nd[1]))
    if k == "*":
        return sum(map(_bound, nd[1]))
    b, e = _bound(nd[1]), _bound(nd[2])
    if e > 20000 or nd[1][0] != "i" and has(nd[1]) and nd[2][0] == "i" and nd[2][1] > 1000:
        raise Bad("الأس كبير جدًّا.")
    return b * 10 ** min(e, 300)


def has(nd):
    """does the letter appear?"""
    return nd[0] == "v" or nd[0] == "^" and (has(nd[1]) or has(nd[2])) or nd[0] == "*" and any(map(has, nd[1])) or nd[0] == "+" and any(has(q) for _, q in nd[1])


def tex(nd, var="n"):
    k = nd[0]
    if k == "i":
        return str(nd[1])
    if k == "v":
        return var
    if k == "^":
        b = tex(nd[1], var)
        return (b if nd[1][0] in "iv" else rf"\left({b}\right)") + "^{" + tex(nd[2], var) + "}"
    if k == "+":
        o = ""
        for s, q in nd[1]:
            t = tex(q, var)
            if q[0] == "+" and (s < 0):
                t = rf"\left({t}\right)"
            o += ("-" if s < 0 else "+" if o else "") + t
        return o
    o = ""
    for q in nd[1]:
        t = tex(q, var)
        if q[0] == "+":
            t = rf"\left({t}\right)"
        o += (r"\times " if o and (t[0].isdigit() or o[-1] in ")}" and t[0] != var and q[0] != "+") else "") + t
    return o


def size(nd):
    """number of digits (rough) of a numeric tree"""
    if nd[0] == "i":
        return math.log10(max(nd[1], 1)) + 1
    if nd[0] == "^":
        e = size(nd[2])
        return 1e9 if e > 7 else size(nd[1]) * exact(nd[2])
    if nd[0] == "*":
        return sum(map(size, nd[1]))
    return max(size(q) for _, q in nd[1]) + 1


def exact(nd, v=0):
    """value of the tree (small numbers; the exponents may have some thousand digits)"""
    k = nd[0]
    if k == "i":
        return nd[1]
    if k == "v":
        return v
    if k == "+":
        return sum(s * exact(q, v) for s, q in nd[1])
    if k == "*":
        return math.prod(exact(q, v) for q in nd[1])
    return exact(nd[1], v) ** exact(nd[2], v)


def mod(nd, m, v=0):
    """remainder of the value modulo m, powers by fast exponentiation"""
    k = nd[0]
    if k == "i":
        return nd[1] % m
    if k == "v":
        return v % m
    if k == "+":
        return sum(s * mod(q, m, v) for s, q in nd[1]) % m
    if k == "*":
        return math.prod(mod(q, m, v) for q in nd[1]) % m
    return pow(mod(nd[1], m, v), exact(nd[2], v), m)


# ------------------------------------------------------------------ writing
def cg(a, b, m):
    return rf"{a}\equiv {b}\,[{m}]"


def lin(*parts):
    """lin((3,'x'),(-2,'y'),(5,'')) -> 3x-2y+5"""
    o = ""
    for c, v in parts:
        if not c:
            continue
        o += ("-" if c < 0 else "+" if o else "") + ("" if abs(c) == 1 and v else str(abs(c))) + v
    return o or "0"


def par(v):
    return f"({v})" if v < 0 else str(v)


def rows(ls, sep=r"\;;\;", room=MAX):
    """formulas side by side, on as many lines as needed"""
    out, cur = [], ""
    for q in ls:
        if cur and width(cur + sep + q) > room:
            out.append(cur)
            cur = q
        else:
            cur = cur + sep + q if cur else q
    out.append(cur)
    return out[0] if len(out) == 1 else r"\begin{gathered}" + r"\\[5pt] ".join(out) + r"\end{gathered}"


def al(ls, gap="5pt"):
    """aligned lines (each with its &)"""
    return ls[0].replace("&", "") if len(ls) == 1 else r"\begin{aligned}" + (r"\\[%s] " % gap).join(ls) + r"\end{aligned}"


def listed(ls, sep="، "):
    """Arabic sentence: $a$، $b$ و $c$"""
    ls = [f"${q}$" for q in ls]
    return ls[0] if len(ls) == 1 else sep.join(ls[:-1]) + " و " + ls[-1]


def setof(ls):
    return r"\{" + r"\,;\,".join(str(q) for q in ls) + r"\}"


def dset(name, ls, rel="=", room=MAX):
    """D = { ... } cut on several lines when it is long"""
    s = [str(q) for q in ls]
    one = name + rel + setof(s)
    if width(one) <= room:
        return one
    out, cur = [], ""
    for i, q in enumerate(s):
        q += "" if i == len(s) - 1 else r"\,;\,"
        if width(cur + q) > room - 4:
            out.append(cur)
            cur = q
        else:
            cur += q
    out.append(cur)
    return r"\begin{aligned}" + name + "&" + rel + r"\{" + r"\\[4pt] &\quad ".join(out) + r"\}\end{aligned}"


def k_(P, r, k="k"):
    """P k + r"""
    return lin((P, k), (r, ""))


# ------------------------------------------------------------------ whole numbers
def lcm(a, b):
    return a * b // math.gcd(a, b)


def factor(v):
    out, p = {}, 2
    while p * p <= v:
        while v % p == 0:
            out[p] = out.get(p, 0) + 1
            v //= p
        p += 1 if p == 2 else 2
    if v > 1:
        out[v] = out.get(v, 0) + 1
    return out


def divisors(v):
    L = [1]
    for p, e in factor(abs(v)).items():
        L = [d * p ** i for d in L for i in range(e + 1)]
    return sorted(L)


def ftex(v):
    f = factor(v)
    return r"\times ".join(f"{p}^{{{e}}}" if e > 1 else str(p) for p, e in f.items()) or "1"


def primes(hi):
    s = bytearray([1]) * (hi + 1)
    out = []
    for p in range(2, hi + 1):
        if s[p]:
            out.append(p)
            s[p * p::p] = bytes(len(s[p * p::p]))
    return out


def period(r, m):
    """(t, p): r^(n+p) = r^n [m] for n >= t, both the smallest"""
    seen, v, i = {}, 1 % m, 0
    while v not in seen:
        seen[v] = i
        v, i = v * r % m, i + 1
    return seen[v], i - seen[v]


# ------------------------------------------------------------------ steps used everywhere
def euclid(a, b):
    """[(a, b, q, r)] from the larger number"""
    a, b = max(a, b), min(a, b)
    out = []
    while b:
        out.append((a, b, a // b, a % b))
        a, b = b, a % b
    return out


def euclid_items(a, b):
    """the algorithm, then its conclusion; a, b > 0"""
    a, b = max(a, b), min(a, b)
    L, d = euclid(a, b), math.gcd(a, b)
    its = [("text", f"نطبق خوارزمية إقليدس على ${a}$ و ${b}$:"), ("math", al([rf"{p}&={q}\times {k}+{r}" for p, q, k, r in L], "3pt"))]
    if len(L) == 1:
        return its + [("text", f"الباقي معدوم، أي أن ${b}$ يقسم ${a}$، إذن:"), ("result", rf"\mathrm{{PGCD}}({a};{b})={d}")]
    return its + [("text", f"آخر باقٍ غير معدوم هو ${d}$، إذن:"), ("result", rf"\mathrm{{PGCD}}({a};{b})={d}")]


def bezout(a, b):
    """a, b > 0 -> (u, v) with a u + b v = PGCD, from Euclid's algorithm"""
    (p, s), (q, t) = (1, 0), (0, 1)
    x, y = a, b
    while y:
        k = x // y
        x, y, p, q, s, t = y, x % y, q, p - k * q, t, s - k * t
    return p, s


def _two(u, x, v, y):
    """u*x + v*y written with the positive term first"""
    T = lambda c, z: (str(z) if abs(c) == 1 else rf"{abs(c)}\times {z}")
    if u > 0 or v <= 0:
        return ("-" if u < 0 else "") + T(u, x) + ("-" if v < 0 else "+") + T(v, y)
    return T(v, y) + "-" + T(u, x)


def bezout_items(a, b):
    """the remainders replaced from the last one to the first; a > b > 0, b does not divide a -> items, (u, v)"""
    L = euclid(a, b)
    d = math.gcd(a, b)
    L = L[:-1]                                   # the line of the zero remainder is not used
    u, v = 1, -L[-1][2]                          # d = u * L[-1].a + v * L[-1].b
    ls = [f"{d}&=" + _two(u, L[-1][0], v, L[-1][1])]
    for p, q, k, r in reversed(L[:-1]):          # the second number of the current line is the remainder r = p - k q
        u, v = v, u - k * v
        ls.append("&=" + _two(u, p, v, q))
    return [("text", "نكتب كل باقٍ بدلالة العددين السابقين له، ونعوّض من آخر باقٍ غير معدوم إلى الأول:"), ("math", al(ls, "4pt"))], (u, v)


def inverse_items(a, n, var="x"):
    """c with a c = 1 [n] (1 < a < n, coprime) -> items, c"""
    c = pow(a, -1, n)
    if n <= 30 or c <= 12:
        return [("text", f"نبحث عن عدد $c$ يحقق ${cg(f'{a}c', 1, n)}$. نجد:"), ("math", rf"{a}\times {c}={a * c}={n}\times {a * c // n}+1"), ("text", f"أي ${cg(rf'{a}\times {c}', 1, n)}$.")], c
    its, (u, v) = bezout_items(n, a)
    its = [("text", f"نبحث عن عدد $c$ يحقق ${cg(f'{a}c', 1, n)}$ بخوارزمية إقليدس:"),
           ("math", al([rf"{p}&={q}\times {k}+{r}" for p, q, k, r in euclid(n, a)], "3pt"))] + its
    its += [("text", f"إذن ${cg(rf'{a}\times {par(v)}', 1, n)}$" + (f"، و ${cg(v, c, n)}$، إذن $c={c}$." if v != c else f"، أي $c={c}$."))]
    return its, c


def lincong(a, b, n, var="x", head=True):
    """a x = b [n] -> items, (r, n') with x = r [n'], or None (no solution), or () (every number)"""
    its = []
    a0, b0, n0 = a, b, n
    a, b = a % n, b % n
    if a == 0:
        its.append(("text", f"${lin((a0, var))}$ يقبل القسمة على ${n}$ من أجل كل عدد صحيح ${var}$، " + (f"و ${b0}$ كذلك: العلاقة محققة دائمًا." if b == 0 else f"لكن ${b0}$ لا يقبل القسمة على ${n}$: لا توجد حلول.")))
        return its, (() if b == 0 else None)
    if head and (a, b) != (a0, b0):
        its += [("text", f"نختزل المعاملات بترديد ${n}$:"), ("math", cg(lin((a, var)), b, n))]
    d = math.gcd(a, n)
    if d > 1:
        if b % d:
            return its + [("text", rf"$\mathrm{{PGCD}}({a};{n})={d}$ و ${d}$ لا يقسم ${b}$، إذن لا توجد حلول.")], None
        a, b, n = a // d, b // d, n // d
        its += [("text", rf"$\mathrm{{PGCD}}({a * d};{n * d})={d}$ و ${d}$ يقسم ${b * d}$: نقسم الأطراف الثلاثة على ${d}$:"), ("math", cg(lin((a, var)), b, n))]
        if n == 1:
            return its + [("text", "وهذا محقق دائمًا.")], ()
    if a == 1:
        return its, (b, n)
    if a == n - 1:
        r = -b % n
        return its + [("text", f"${cg(a, -1, n)}$، إذن ${cg('-' + var, b, n)}$، أي:"), ("math", cg(var, r, n))], (r, n)
    for j in range(3):                           # b + j n is a multiple of a: divide
        if (b + j * n) % a == 0:
            t = (b + j * n) // a
            w = f"نلاحظ أن ${cg(b, b + j * n, n)}$ و ${b + j * n}={a}\\times {t}$" if j else f"نلاحظ أن ${b}={a}\\times {t}$" if b else "الطرف الثاني معدوم"
            return its + [("text", rf"{w}، و $\mathrm{{PGCD}}({a};{n})=1$، إذن يمكن الاختزال على ${a}$:"), ("math", cg(var, t, n))], (t % n, n)
    i, c = inverse_items(a, n, var)
    r = b * c % n
    its += i + [("text", f"نضرب الطرفين في ${c}$:"), ("math", cg(var, f"{c * b}" + (rf"\equiv {r}" if c * b != r else ""), n))]
    return its, (r, n)


def join(r1, m1, r2, m2):
    """x = r1 [m1] and x = r2 [m2] -> (r, lcm) or None"""
    g = math.gcd(m1, m2)
    if (r2 - r1) % g:
        return None
    k = (r2 - r1) // g * pow(m1 // g, -1, m2 // g) % (m2 // g) if m2 // g > 1 else 0
    L = lcm(m1, m2)
    return (r1 + m1 * k) % L, L


def shrink(S, L):
    """a set of remainders modulo L written with the smallest modulus"""
    S = set(S)
    for M in divisors(L):
        R = {s % M for s in S}
        if len(R) * (L // M) == len(S):
            return sorted(R), M
    return sorted(S), L


def product(L):
    return reduce(lambda a, b: a * b, L, 1)
