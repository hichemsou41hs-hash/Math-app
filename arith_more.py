# -*- coding: utf-8 -*-
"""Arithmetic (second part): PGCD and PPCM of two numbers, one number (prime? divisors), unknown a and b, expressions in n, numeration systems.
Same conventions as arith_engine.py."""
import math
from fractions import Fraction as Fr

import arith_draw as D
from arith_engine import G, M, Sol, _mul, _q, pair, poly, ptx, some
from arith_num import N, Z, Bad, al, bezout_items, cg, clean, divisors, dset, euclid_items, factor, ftex, k_, lcm, lin, listed, primes, rows, setof, shrink
from integ_tex import chain, width

BIGN = 10 ** 7


# ================================================================== two numbers
def _ladder(v):
    R, x = [["العدد", "القاسم الأولي"]], v
    for p, e in factor(v).items():
        for _ in range(e):
            R.append([f"${x}$", f"${p}$"])
            x //= p
    return [("table", R + [["$1$", ""]])]


def analyse_two(a, b):
    if a < 2 or b < 2 or a == b:
        raise Bad("اكتب عددين طبيعيين مختلفين أكبر من 1.")
    if max(a, b) > BIGN:
        raise Bad("عدد كبير جدًا (الحد الأقصى 10000000).")
    d, m = math.gcd(a, b), lcm(a, b)
    fa, fb = factor(a), factor(b)
    s = Sol(f"نعتبر العددين الطبيعيين $a={a}$ و $b={b}$.")
    s.free = [("العوامل الأولية للعددين", [("svg", D.factors(a, b, fa, fb)), ("text", "العوامل المشتركة في الوسط.")] if sum(fa.values()) + sum(fb.values()) <= 26 else [("math", rows([f"{a}={ftex(a)}", f"{b}={ftex(b)}"]))])]
    s.add("القاسم المشترك الأكبر", euclid_items(a, b) + ([("ok", "إذن العددان أوليان فيما بينهما.")] if d == 1 else []), "a", f"عيّن باستعمال خوارزمية إقليدس ${G('a', 'b')}$.")
    if d > 1:
        s.add("القواسم المشتركة", [("text", f"القواسم المشتركة للعددين هي قواسم ${d}$:"), ("result", dset("D", divisors(d)))], "a", "استنتج مجموعة القواسم الطبيعية المشتركة للعددين $a$ و $b$.")
    s.add("التحليل والمضاعف المشترك الأصغر", [("text", "نحلل العددين إلى جداء عوامل أولية:"), ("math", rows([f"{a}={ftex(a)}", f"{b}={ftex(b)}"])),
          ("text", r"القاسم المشترك الأكبر هو جداء العوامل المشتركة، كل عامل بأصغر أس" + (f": نجد ${ftex(d)}$" + (f"، أي ${d}$." if ftex(d) != str(d) else ".") if d > 1 else ". لا يوجد عامل مشترك، فهو $1$.")),
          ("text", r"المضاعف المشترك الأصغر هو جداء كل العوامل، كل عامل بأكبر أس:"), ("result", chain(M(a, b), ftex(m), str(m))),
          ("text", rf"تحقق: ${d}\times {m}={a * b}$ و $a\times b={a * b}$.")],
          "b", f"حلّل $a$ و $b$ إلى جداء عوامل أولية، ثم عيّن ${M('a', 'b')}$.")
    hi, lo = max(a, b), min(a, b)
    if hi % lo:
        z, (u, v) = bezout_items(hi, lo)
        if a < b:
            u, v = v, u
        z = [("text", "ننطلق من القسمات الإقليدية في السؤال الأول.")] + z + [("text", "إذن الثنائية المطلوبة:"), ("result", rows([f"(u;v)=({u};{v})", f"{_mul(a, u)}+{_mul(b, v)}={d}"]))]
        s.add(f"عددان $u$ و $v$ حيث $au+bv={d}$", z, "c", f"عيّن عددين صحيحين $u$ و $v$ حيث: $au+bv={d}$.")
        s.data["uv"] = (u, v)
    s.data.update(d=d, m=m)
    return s.out()


def analyse_one(v):
    if v < 2:
        raise Bad("اكتب عددًا طبيعيًا أكبر من 1.")
    if v > BIGN:
        raise Bad("عدد كبير جدًا (الحد الأقصى 10000000).")
    f = factor(v)
    pr = f == {v: 1}
    s = Sol(f"نعتبر العدد الطبيعي $a={v}$.")
    q = math.isqrt(v)
    L = primes(q) if q > 1 else []
    its = [("text", rf"نبحث هل يقبل ${v}$ القسمة على عدد أولي $p$ حيث $p^2\leqslant {v}$. لدينا ${q}^2={q * q}$ و ${q + 1}^2={(q + 1) ** 2}$، إذن $p\leqslant {q}$.")]
    if pr:
        its += [("text", "الأعداد الأولية المعنية هي:"), ("math", rows([str(p) for p in L] if len(L) < 31 else [str(p) for p in L[:24]] + [r"\ldots"] + [str(p) for p in L[-2:]], r"\;,\;")),
                ("text", f"ولا أحد منها يقسم ${v}$.")] if L else [("text", "لا يوجد عدد أولي يحقق ذلك.")]
        its.append(("ok", f"إذن ${v}$ عدد أولي."))
    else:
        p = min(f)
        bef = [str(x) for x in L if x < p]
        its += [("text", "نجرب الأعداد الأولية بالترتيب. " + (f"العدد لا يقبل القسمة على " + (listed(bef) if len(bef) < 13 else "الأعداد الأولية الأصغر من $" + str(p) + "$") + "، لكن:" if bef else "نجد:")), ("math", rf"{v}={p}\times {v // p}"), ("ok", f"إذن ${v}$ ليس أوليًا.")]
    s.add("هل العدد أولي؟", its, "a", f"بيّن أن العدد ${v}$ أولي." if pr else f"هل العدد ${v}$ أولي؟ علّل.")
    dv = divisors(v)
    if pr:
        s.free = [("أين نتوقف في البحث؟", [("text", rf"$\sqrt{{{v}}}\approx {math.sqrt(v):.1f}$".replace(".", "{,}") + "، فيكفي تجريب الأعداد الأولية الأصغر من هذا العدد.")])]
        s.add("قواسم العدد", [("text", "العدد الأولي لا يقبل إلا قاسمين طبيعيين:"), ("result", dset("D", dv))], "b", "استنتج قواسمه الطبيعية.")
    else:
        lad = _ladder(v) if sum(f.values()) <= 16 else []
        s.free = [("التحليل إلى عوامل أولية", lad or [("math", f"{v}={ftex(v)}")])]
        ex = r"\times ".join(f"({e}+1)" for e in f.values())
        s.add("التحليل إلى جداء عوامل أولية", lad + [("result", f"{v}={ftex(v)}")], "b", "حلّل العدد $a$ إلى جداء عوامل أولية.")
        its = [("text", "عدد القواسم الطبيعية هو جداء الأسس بعد إضافة $1$ إلى كل أس:"), ("math", f"{ex}={len(dv)}")]
        if len(dv) <= 48:
            its += [("text", "وهي:"), ("result", dset("D", dv))]
        s.add("القواسم الطبيعية", its, "b", "استنتج عدد قواسمه الطبيعية" + ("، ثم اكتبها." if len(dv) <= 48 else "."))
        sq = [x for x in dv if v % (x * x) == 0]
        if len(sq) > 1:
            big = max(sq)
            s.add("الأعداد التي مربعها يقسم العدد", [("text", f"$x^2$ يقسم ${ftex(v)}$ يعني أن أس كل عامل أولي في $x$ لا يتجاوز نصف أسه في هذا التحليل، أي أن $x$ يقسم ${big}$:"), ("result", dset("S", sq))]
                  + ([("ok", f"و ${v}={big}^2$ مربع تام.")] if big * big == v else []), "b", "عيّن الأعداد الطبيعية $x$ التي مربع كل منها يقسم $a$.")
    s.data.update(prime=pr, div=dv)
    return s.out()


# ================================================================== unknown a and b
FIND = {"sum": "a + b = S", "prod": "a × b = P", "diff": "a² − b² = K", "ppcm": "PPCM(a ; b) = m", "lin": "α·m + β·d = K", "quad": "α·m² + β·d² = K"}


def _cop(T):
    """p <= q, coprime, p q = T"""
    return [(p, T // p) for p in divisors(T) if p * p <= T and math.gcd(p, T // p) == 1]


def analyse_find(kind, K, d=None, al_=1, be=1):
    """natural numbers a, b (not zero) from their PGCD d, their PPCM m..."""
    if K < 1:
        raise Bad("القيمة المعطاة عدد طبيعي غير معدوم.")
    gen = kind in ("lin", "quad")
    if not gen and (not d or d < 1):
        raise Bad("اكتب قيمة القاسم المشترك الأكبر $d$ (عدد طبيعي غير معدوم).")
    if gen and not al_:
        raise Bad("المعامل $\\alpha$ غير معدوم.")
    cond = {"sum": f"a+b={K}", "diff": f"a^2-b^2={K}", "prod": rf"a\times b={K}", "ppcm": f"{M('a', 'b')}={K}", "lin": lin((al_, "m"), (be, "d")) + f"={K}", "quad": lin((al_, "m^2"), (be, "d^2")) + f"={K}"}[kind]
    s = Sol("$a$ و $b$ عددان طبيعيان غير معدومين." + (f" نضع $d={G('a', 'b')}$ و $m={M('a', 'b')}$." if gen else ""))
    q = f"عيّن كل الثنائيات $(a;b)$ حيث: ${cond}$" + ("." if gen else f" و ${G('a', 'b')}={d}$.")
    D_ = "d" if gen else d
    A, B = ("a", "b") if d == 1 and not gen else ("a'", "b'")
    its = [("text", "العددان $a$ و $b$ أوليان فيما بينهما." if A == "a" else f"نضع $a={D_}a'$ و $b={D_}b'$ حيث ${G(A, B)}=1$.")]
    s.free = [("الخطوة الأولى", list(its))]
    res, bad = [], None
    if kind == "sum":
        if d > 1:
            its += [("text", f"العلاقة تصبح ${d}(a'+b')={K}$.")]
        if K % d:
            bad = f"${d}$ لا يقسم ${K}$"
        else:
            T = K // d
            if T > 60:
                raise Bad("عدد الثنائيات كبير جدًا.")
            ps = [(i, T - i) for i in range(1, T // 2 + 1)]
            ok = [p for p in ps if math.gcd(*p) == 1]
            if ps:
                its += [("math", f"{A}+{B}={T}"), ("text", f"مع ${A}\\leqslant {B}$، الثنائيات $({A};{B})$ التي مجموعها ${T}$:"), ("math", rows([pair(*p) for p in ps], r"\,,\,")),
                        ("text", "نحتفظ بالثنائيات المكوّنة من عددين أوليين فيما بينهما:"), ("math", rows([pair(*p) for p in ok], r"\,,\,"))]
                res = [(d * x, d * y) for x, y in ok]
            else:
                bad = f"مجموع عددين طبيعيين غير معدومين لا يساوي ${T}$"
    elif kind in ("prod", "ppcm"):
        dd = d * d if kind == "prod" else d
        if d > 1:
            its += [("text", f"العلاقة تصبح ${dd}a'b'={K}$." if kind == "prod" else f"نعلم أن ${M('a', 'b')}={d}a'b'$، إذن ${d}a'b'={K}$.")]
        elif kind == "ppcm":
            its += [("text", f"إذن ${M('a', 'b')}=ab$.")]
        if K % dd:
            bad = f"${dd}$ لا يقسم ${K}$"
        else:
            T = K // dd
            ok = _cop(T)
            if len(ok) > 16:
                raise Bad("عدد الثنائيات كبير جدًا.")
            its += [("math", f"{A}{B}={T}" + (f"={ftex(T)}" if ftex(T) != str(T) else "")), ("text", f"العددان أوليان فيما بينهما، فكل عامل أولي يقع بكل أسه في أحدهما. مع ${A}\\leqslant {B}$ نجد $({A};{B})$:"), ("math", rows([pair(*p) for p in ok], r"\,,\,"))]
            res = [(d * x, d * y) for x, y in ok]
    elif kind == "diff":
        if d > 1:
            its += [("text", f"العلاقة تصبح ${d * d}(a'^2-b'^2)={K}$.")]
        if K % (d * d):
            bad = f"${d * d}$ لا يقسم ${K}$"
        else:
            T = K // (d * d)
            ps = [(p, T // p) for p in divisors(T) if p * p < T]
            if len(ps) > 16:
                raise Bad("عدد الحالات كبير جدًا.")
            its += [("math", f"({A}-{B})({A}+{B})={T}"), ("text", f"العددان ${A}-{B}$ و ${A}+{B}$ قاسمان لـ ${T}$، ومجموعهما $2{A}$ عدد زوجي:")]
            tab = [[f"${A}-{B}$", f"${A}+{B}$", f"$({A};{B})$"]]
            for p, z in ps:
                x, y = (p + z) // 2, (z - p) // 2
                odd, g = (p + z) % 2, math.gcd(x, y) == 1
                tab.append([f"${p}$", f"${z}$", "المجموع فردي" if odd else f"${pair(x, y)}$" if g else "ليسا أوليين فيما بينهما"])
                if not odd and g:
                    res.append((d * x, d * y))
            if ps:
                its.append(("table", tab))
            else:
                bad = f"${T}$ لا يكتب على شكل جداء عاملين مختلفين"
    else:
        e = 1 if kind == "lin" else 2
        pw = "" if e == 1 else "^2"
        u = lin((al_, "p" + pw), (be, ""))
        its += [("text", "نعلم أن $m=da'b'$. نضع $p=a'b'$ ونعوّض:"), ("math", f"d{pw}({u})={K}"), ("text", f"إذن $d{pw}$ يقسم ${K}$" + (f"، أي ${ftex(K)}$." if ftex(K) != str(K) else "."))]
        dv = [x for x in divisors(K) if K % x ** e == 0]
        if len(dv) > 20:
            raise Bad("عدد الحالات كبير جدًا.")
        tab, good = [["$d$", f"${u}$", "$p$"]], []
        for x in dv:
            z, p = K // x ** e - be, None
            if z % al_ == 0 and z // al_ >= 1:
                p = z // al_
                if e == 2:
                    p = math.isqrt(p) if math.isqrt(p) ** 2 == p else None
            tab.append([f"${x}$", f"${K // x ** e}$", f"${p}$" if p else "مرفوض"])
            if p:
                good.append((x, p))
        its += [("table", tab), ("text", "نقبل $p$ إذا كان عددًا طبيعيًا غير معدوم.")]
        for x, p in good:
            ok = _cop(p)
            its.append(("text", f"• من أجل $d={x}$: $a'b'={p}$، إذن $(a';b')$ مع $a'\\leqslant b'$: " + listed([pair(*c) for c in ok]) + "."))
            res += [(x * i, x * j) for i, j in ok]
    if res:
        if len(res) > 30:
            raise Bad("عدد الثنائيات كبير جدًا.")
        its += [("text", "إذن الثنائيات $(a;b)$ هي:" if len(res) > 1 else "إذن الثنائية $(a;b)$ هي:")] + some([pair(*p) for p in res])
        if kind != "diff" and any(x != y for x, y in res):
            its.append(("ok", "وكذلك الثنائيات التي نحصل عليها بتبديل $a$ و $b$."))
    else:
        its.append(("ok", (bad + "، " if bad else "") + "إذن لا توجد ثنائية تحقق المطلوب."))
    s.add("تعيين $a$ و $b$", its, "a", q)
    s.data["res"] = res
    return s.out()


# ================================================================== expressions in n
def _div(a, b):
    """quotient and remainder in Z[n], or None"""
    a, q = a[:], [0] * max(1, len(a) - len(b) + 1)
    for i in range(len(a) - len(b), -1, -1):
        if a[i + len(b) - 1] % b[-1]:
            return None
        k = a[i + len(b) - 1] // b[-1]
        q[i] = k
        for j, v in enumerate(b):
            a[i + j] -= k * v
    r = a[:max(1, len(b) - 1)] if len(b) > 1 else [0]
    while len(r) > 1 and not r[-1]:
        r.pop()
    return q, r


def _times(a, b):
    """a, times the leading coefficient of b as often as needed for a whole quotient -> (k, k a)"""
    k = 1
    while _div(a, b) is None:
        k, a = k * b[-1], [v * b[-1] for v in a]
    return k, a


def _val(c, n):
    return sum(v * n ** d for d, v in enumerate(c))


def _terms(p):
    return sum(1 for v in p if v)


def _br(p):
    return f"({ptx(p)})" if _terms(p) > 1 or p[-1] < 0 else ptx(p)


def _bxq(b, q, r):
    """b(n) q(n) + r"""
    t = _br(b) + ("" if q == [1] else _br(q) if _terms(q) > 1 else rf"\times {_br(q)}")
    return t + (f"{r:+d}" if r else "")


def analyse_div(A, B, whole=False):
    """values of n such that B(n) divides A(n); B = alpha n + beta"""
    a, b = poly(A), poly(B)
    if len(b) != 2:
        raise Bad("القاسم من الشكل $\\alpha n+\\beta$، مثل $n+1$ أو $2n+3$.")
    if len(a) < 2:
        raise Bad("اكتب العبارة الأولى بدلالة $n$.")
    At, Bt = ptx(a), ptx(b)
    adj = "صحيح" if whole else "طبيعي"
    s = Sol(f"$n$ عدد {adj}.")
    k, a1 = _times(a, b)
    q, r = _div(a1, b)
    r = r[0]
    kA = At if k == 1 else (str(k) if k != -1 else "-") + f"({At})"
    its = [("text", f"نكتب ${At}$ باستعمال القسمة الإقليدية على ${Bt}$:" if k == 1 else f"إذا كان ${Bt}$ يقسم ${At}$ فهو يقسم ${kA}$. نكتب:"), ("math", chain(kA, _bxq(b, q, r)))]
    q1 = f"عيّن الأعداد {'الصحيحة' if whole else 'الطبيعية'} $n$ التي من أجلها ${Bt}$ يقسم ${At}$."
    s.free = [("القيم الأولى", [("table", [["$n$", f"${Bt}$", f"${At}$", "يقسم؟"]] + [[f"${n}$", f"${_val(b, n)}$", f"${_val(a, n)}$", "نعم" if _val(a, n) % _val(b, n) == 0 else "لا"] for n in [x for x in range(8) if _val(b, x)][:6]])])]
    if r == 0:
        if k != 1:
            raise Bad("حالة خاصة: العبارتان متناسبتان.")
        z = -b[0] % b[1] == 0 and (whole or -b[0] // b[1] >= 0)
        s.add("قيم $n$ المطلوبة", its + [("ok", f"إذن ${Bt}$ يقسم ${At}$ من أجل كل عدد {adj} $n$" + (f" حيث ${Bt}\\neq 0$." if z else "."))], "a", q1)
        s.data["S"] = "all"
        return s.out()
    dv = divisors(r)
    if len(dv) > 12:
        raise Bad(f"الباقي ${r}$ له قواسم كثيرة جدًا.")
    its += [("text", f"${Bt}$ يقسم ${_bxq(b, q, 0)}$، إذن ${Bt}$ يقسم ${kA}$ إذا وفقط إذا كان ${Bt}$ يقسم ${abs(r)}$.")]
    neg = whole or any(_val(b, n) < 0 for n in range(abs(b[0]) + 2))
    vals = sorted([-x for x in dv] + dv) if neg else dv
    its += [("text", f"قواسم ${abs(r)}$ " + (f"في $\\mathbb{{Z}}$" if neg else f"في $\\mathbb{{N}}$") + ", ومنه قيم $n$:".replace(",", "،"))]
    tab, ok = [[f"${Bt}$", "$n$"] + (["تحقق"] if k != 1 else [])], []
    for v in vals:
        z = v - b[0]
        n = z // b[1]
        if z % b[1] or n < 0 and not whole:
            tab.append([f"${v}$", "مرفوض" if z % b[1] else f"${n}$ مرفوض"] + ([""] if k != 1 else []))
            continue
        g = _val(a, n) % v == 0
        tab.append([f"${v}$", f"${n}$"] + (["نعم" if g else "لا"] if k != 1 else []))
        if g:
            ok.append(n)
    ok.sort()
    its.append(("table", tab))
    if k != 1:
        its.append(("text", f"ضربنا في ${k}$، لذلك تحققنا في الأخير أن ${Bt}$ يقسم ${At}$ فعلًا."))
    its += [("text", "إذن:"), ("result", dset("n", ok, r"\in"))] if ok else [("ok", "إذن لا توجد قيمة لـ $n$ تحقق المطلوب.")]
    s.add("قيم $n$ المطلوبة", its, "a", q1)
    s.data["S"] = ok
    return s.out()


def _common(a, b):
    """common polynomial factor with integer coefficients -> (factor, a / factor, b / factor)"""
    x, y = [Fr(v) for v in a], [Fr(v) for v in b]
    trim = lambda p: trim(p[:-1]) if len(p) > 1 and not p[-1] else p
    while any(y):
        y = trim(y)
        r = x[:]
        while len(r) >= len(y):
            k = r[-1] / y[-1]
            for j in range(len(y)):
                r[len(r) - len(y) + j] -= k * y[j]
            r.pop()
        x, y = y, trim(r or [Fr(0)])
    d = math.lcm(*[v.denominator for v in x])
    p = [int(v * d) for v in x]
    c = math.gcd(*p) * (1 if p[-1] > 0 else -1)
    p = [v // c for v in p] if len(p) > 1 else [1]
    a1, b1 = _div(a, p)[0], _div(b, p)[0]
    k = math.gcd(*a1, *b1)
    return [v * k for v in p], [v // k for v in a1], [v // k for v in b1]


def _prod(F, a):
    return _br(F) + (f"({ptx(a)})" if _terms(a) > 1 else "" if a == [1] else r"\times " + ptx(a))


def _comb(u, x, v, y):
    """u x - v y (u, v > 0 or both < 0)"""
    T = lambda c, z: (str(c) if c != 1 else "") + z
    if v < 0 < u:
        return T(u, x) + "+" + T(-v, y)
    return T(u, x) + "-" + T(v, y) if u > 0 else T(-v, y) + "-" + T(-u, x)


def analyse_gcdn(A, B):
    """PGCD of two expressions in n, according to n"""
    a, b = poly(A), poly(B)
    if len(a) < 2 and len(b) < 2 or not any(a) or not any(b):
        raise Bad("اكتب عبارتين بدلالة $n$.")
    a_, b_ = a, b
    s = Sol(f"$n$ عدد طبيعي. نضع: $a={ptx(a)}$ و $b={ptx(b)}$.")
    s.free = [("القيم الأولى", [("table", [["$n$", "$a$", "$b$", r"$\mathrm{PGCD}$"]] + [[f"${n}$", f"${_val(a, n)}$", f"${_val(b, n)}$", f"${math.gcd(_val(a, n), _val(b, n))}$"] for n in range(7)])])]
    # common factor of the two expressions
    F, a, b = _common(a, b)
    pre, nm, GG = [], ("a", "b"), G("a", "b")
    nz = r" من أجل $n\neq 0$" if F[0] == 0 else ""
    if F != [1]:
        nm = ("a'", "b'")
        pre = [("text", "نستخرج العامل المشترك للعبارتين:"), ("math", rows([f"a={_prod(F, a)}", f"b={_prod(F, b)}"])),
               ("text", f"نضع $a'={ptx(a)}$ و $b'={ptx(b)}$، فيكون{nz}:"), ("math", chain(GG, rf"{_br(F)}\times {G(*nm)}"))]
    X, Y, nx, ny = (a, b, *nm) if len(a) >= len(b) else (b, a, *nm[::-1])
    its = pre + [("text", f"نضع $d={G(*nm)}$.")]
    r = None
    for _ in range(6):
        if len(Y) == 1:
            r = abs(Y[0])
            its += [("text", f"${ny}={Y[0]}$ ثابت، إذن $d$ يقسم ${r}$.")]
            break
        if len(X) == 2 and len(Y) == 2:
            h = math.gcd(X[1], Y[1])
            u, v = Y[1] // h, X[1] // h
            c = u * X[0] - v * Y[0]
            if c < 0:
                u, v, c = -u, -v, -c
            its += [("text", f"$d$ يقسم ${nx}$ و ${ny}$، فهو يقسم كل تركيب خطي لهما. نختار تركيبًا يحذف $n$:"), ("math", chain(_comb(u, nx, v, ny), _comb(u, f"({ptx(X)})", v, f"({ptx(Y)})"), str(c)))]
            r = c
            break
        z = _div(X, Y)
        if z is None:
            if len(Y) != 2:
                raise Bad("عبارتان من درجة عالية: خذ إحداهما من الشكل $\\alpha n+\\beta$.")
            k, X1 = _times(X, Y)
            q, R = _div(X1, Y)
            its += [("text", f"نكتب ${k}{nx}$ بدلالة ${ny}$:"), ("math", chain(f"{k}{nx}", (_br(q) if q != [1] else "") + ny + (f"{R[0]:+d}" if R[0] else ""))), ("text", f"$d$ يقسم ${nx}$ و ${ny}$، إذن $d$ يقسم ${abs(R[0])}$.")]
            r = abs(R[0])
            break
        q, R = z
        rt = ptx(R)
        its += [("text", f"نكتب ${nx}$ بدلالة ${ny}$ بالقسمة الإقليدية:"), ("math", chain(nx, (_br(q) if q != [1] else "") + ny + ("" if rt == "0" else rt if rt[0] == "-" else "+" + rt)))]
        if len(R) == 1:
            r = abs(R[0])
            its += [("text", f"كل قاسم مشترك لـ ${nx}$ و ${ny}$ يقسم ${r}$، وكل قاسم مشترك لـ ${ny}$ و ${r}$ يقسم ${nx}$، إذن:"), ("math", f"{G(nx, ny)}={G(ny, r)}")]
            break
        its += [("text", f"إذن ${G(nx, ny)}={G(ny, 'r')}$ حيث $r={rt}$.")]
        X, Y, nx, ny = Y, R, ny, "r"
    if not r:
        raise Bad("لم أستطع عزل القاسم المشترك بدلالة $n$.")
    if r > 400:
        raise Bad(f"الثابت الناتج كبير جدًا (${r}$).")
    dv = divisors(r)
    h = lambda n: math.gcd(_val(a, n), _val(b, n))
    s.data.update(r=r, F=F)
    if r == 1:
        its += [("text", "إذن $d$ يقسم $1$، أي:"), ("result", "d=1"), ("ok", f"العددان ${nm[0]}$ و ${nm[1]}$ أوليان فيما بينهما من أجل كل عدد طبيعي $n$.")]
        if pre:
            its += [("text", f"ومنه{nz}:"), ("result", f"{GG}={ptx(F)}")]
        s.add("القاسم المشترك الأكبر", its, "a", f"عيّن ${GG}$ بدلالة $n$." if pre else "بيّن أن العددين $a$ و $b$ أوليان فيما بينهما من أجل كل عدد طبيعي $n$.")
        return s.out()
    its += [("text", f"إذن $d$ يقسم ${r}$، والقيم الممكنة هي:"), ("result", dset("d", dv, r"\in"))]
    s.add("القيم الممكنة للقاسم المشترك الأكبر", its, "a", (f"اكتب ${GG}$ على الشكل ${_br(F)}\\times d$، ثم عيّن القيم الممكنة للعدد $d$." if pre else f"عيّن القيم الممكنة لـ ${GG}$."))
    # the values of n for each d
    cls = {v: [n for n in range(r) if h(n) == v] for v in dv}
    its = [("text", f"نعوّض $n$ ببواقيه بترديد ${r}$:"), ("table", [[f"$n$ بترديد ${r}$", f"${nm[0]}$", f"${nm[1]}$", "$d$"]] + [[f"${n}$", f"${_val(a, n) % r}$", f"${_val(b, n) % r}$", f"${h(n)}$"] for n in range(r)])] if r <= 14 else []
    if not its:
        its = [("text", "نبحث عن قيم $n$ التي من أجلها يقسم كل عدد من هذه القيم العددين معًا:")]
        for v in dv[1:]:
            S = [n for n in range(r) if h(n) % v == 0]
            C, mm = shrink(S, r) if S else ([], r)
            its.append(("text", f"• ${v}$ " + (f"لا يقسم العددين معًا من أجل أي $n$." if not C else "يقسم العددين من أجل كل $n$." if mm == 1 else "يقسم العددين إذا وفقط إذا كان " + " أو ".join(f"${cg('n', x, mm)}$" for x in C) + ".")))
    its.append(("text", "النتيجة:"))
    for v in [x for x in dv if x > 1] + [1]:
        if not cls[v]:
            continue
        C, mm = shrink(cls[v], r)
        if mm == 1:
            t = f"$d={v}$ من أجل كل عدد طبيعي $n$."
        elif v == 1:
            t = "$d=1$ في الحالات الأخرى" + ("، أي أن $a$ و $b$ أوليان فيما بينهما." if not pre else ".")
        elif len(C) < 7:
            t = f"$d={v}$ إذا كان " + " أو ".join(f"$n={k_(mm, x)}$" for x in C) + " ($k\\in\\mathbb{N}$)."
        else:
            small = [(w, shrink([n for n in range(r) if h(n) % w == 0], r)) for w in dv if w % v == 0 and w > v and cls[w]]
            c0, m0 = shrink([n for n in range(r) if h(n) % v == 0], r)
            t = f"$d={v}$ إذا كان " + " أو ".join(f"${cg('n', x, m0)}$" for x in c0) + " ما عدا الحالات التي يكون فيها $d$ مضاعفًا أكبر: " + "، ".join(f"${w}$" for w, _ in small) + "."
        its.append(("ok", "• " + t))
    if pre:
        its.append(("text", f"وفي كل حالة{nz}: ${GG}={_br(F)}\\times d$."))
    s.add("قيم $d$ حسب قيم $n$", its, "a", f"عيّن حسب قيم العدد الطبيعي $n$ قيمة {'العدد $d$' if pre else '$' + GG + '$'}.")
    s.data["cls"] = cls
    return s.out()


# ================================================================== numeration
GR = {"a": r"\alpha", "b": r"\beta", "c": r"\gamma"}
UNI = {"a": "α", "b": "β", "c": "γ"}
BIG = [str(i) for i in range(10)] + [r"\alpha", r"\beta", r"\gamma", r"\delta", r"\varepsilon", r"\zeta"]
BIGU = [str(i) for i in range(10)] + list("αβγδεζ")


def read_digits(t, hi=12):
    s = clean(t).lower().replace(" ", "")
    for a, b in zip("αβγδεζ", "abcdef"):
        s = s.replace(a, b)
    if not s:
        raise Bad("اكتب العدد أولًا.")
    if len(s) > hi:
        raise Bad("عدد الأرقام كبير جدًا.")
    return s


def ov(ds, base):
    return r"\overline{" + "".join(d + (" " if d[0] == "\\" else "") for d in ds) + "}" + f"^{{({base})}}"


def _base(p):
    return f"النظام ذي الأساس ${p}$" if p != 10 else "النظام العشري"


def analyse_base(t, p, q):
    """conversion of a number from base p to base q"""
    if not 2 <= p <= 16 or not 2 <= q <= 16:
        raise Bad("الأساس بين 2 و 16.")
    if p == q:
        raise Bad("الأساسان متساويان: اختر أساسين مختلفين.")
    ds = []
    for c in read_digits(t, 30):
        v = int(c) if c.isdigit() else "abcdef".find(c) + 10
        if not c.isdigit() and v < 10 or v >= p:
            raise Bad(f"الرقم «{c}» غير مقبول في الأساس {p}: كل رقم أصغر من الأساس.")
        ds.append(v)
    while len(ds) > 1 and not ds[0]:
        ds = ds[1:]
    V = 0
    for d in ds:
        V = V * p + d
    if V > 10 ** 9 or V < 1:
        raise Bad("اكتب عددًا غير معدوم أصغر من مليار.")
    s = Sol(f"$A$ عدد طبيعي يكتب ${ov([BIG[d] for d in ds], p)}$ في {_base(p)}" + (" حيث " + " و ".join(f"${BIG[i]}={i}$" for i in sorted({d for d in ds if d > 9})) if max(ds) > 9 else "") + "." if p != 10 else f"نعتبر العدد الطبيعي $A={V}$ المكتوب في النظام العشري.")
    s.free = [("منازل الأرقام", [("svg", D.digits([BIGU[d] for d in ds], p))] + ([("text", "في هذا الأساس نستعمل الرموز: " + "، ".join(f"${BIG[i]}={i}$" for i in range(10, p)) + ".")] if p > 10 else []))]
    n = len(ds)
    if p != 10:
        ex = "+".join(str(d) if i == n - 1 else rf"{d}\times {p}" + (f"^{{{n - 1 - i}}}" if i < n - 2 else "") for i, d in enumerate(ds) if d)
        s.add("الكتابة في النظام العشري", [("text", "ننشر العدد بقوى الأساس:"), ("math", chain("A", ex, "+".join(str(d * p ** (n - 1 - i)) for i, d in enumerate(ds) if d))), ("text", "إذن:"), ("result", f"A={V}")], "a", "اكتب العدد $A$ في النظام العشري.")
    if q != 10:
        L, v = [], V
        while v:
            L.append((v, v // q, v % q))
            v //= q
        od = [r for _, _, r in reversed(L)]
        its = [("text", f"نقسم ${V}$ على ${q}$، ثم نقسم كل حاصل على ${q}$ إلى أن نحصل على حاصل معدوم:"), ("math", al([rf"{a}&={q}\times {b}+{r}" for a, b, r in L], "3pt"))]
        if max(od) > 9:
            its.append(("text", "نرمز لـ " + " و ".join(f"${i}$ بالرمز ${BIG[i]}$" for i in sorted({d for d in od if d > 9})) + "."))
        its += [("text", "نكتب البواقي من آخر باقٍ إلى أول باقٍ:"), ("result", f"A={ov([BIG[d] for d in od], q)}")]
        s.add(f"الكتابة في الأساس ${q}$", its, "b", f"اكتب العدد $A$ في النظام ذي الأساس ${q}$.")
        s.data["out"] = od
    s.data["val"] = V
    return s.out()


def _unknown(t, p):
    ds = []
    for c in read_digits(t):
        if c.isdigit():
            if int(c) >= p:
                raise Bad(f"الرقم {c} غير مقبول في الأساس {p}: كل رقم أصغر من الأساس.")
            ds.append(int(c))
        elif c in "abc":
            ds.append(c)
        else:
            raise Bad("الأرقام المجهولة تكتب a و b و c (أي α و β و γ).")
    if ds[0] == 0:
        raise Bad("الرقم الأول من اليسار غير معدوم.")
    return ds


def _form(ds, p):
    """-> constant, {letter: coefficient}"""
    k, L = 0, {}
    for i, d in enumerate(ds):
        w = p ** (len(ds) - 1 - i)
        if isinstance(d, int):
            k += d * w
        else:
            L[d] = L.get(d, 0) + w
    return k, L


def analyse_digits(t1, p1, t2=None, p2=None, cong=None):
    """unknown digits: two writings of one number, or one writing and N = r [m]"""
    for p in (p1, p2):
        if p is not None and not 2 <= p <= 12:
            raise Bad("الأساس بين 2 و 12.")
    tx = lambda ds: [GR.get(d, str(d)) for d in ds]
    W = [(_unknown(t1, p1), p1)] + ([(_unknown(t2, p2), p2)] if t2 else [])
    ub, lo = {}, {}
    for ds, p in W:
        for d in ds:
            if isinstance(d, str):
                ub[d] = min(ub.get(d, 99), p - 1)
        if isinstance(ds[0], str):
            lo[ds[0]] = 1
    vs = sorted(ub)
    if not vs:
        raise Bad("اكتب الأرقام المجهولة بالأحرف a و b و c.")
    Gs = listed([GR[v] for v in vs])
    bounds = rows([rf"{lo.get(v, 0)}\leqslant {GR[v]}\leqslant {ub[v]}" for v in vs])
    dev = lambda k, L: lin(*[(L[v], GR[v]) for v in sorted(L, key=lambda z: -L[z])], (k, ""))
    forms = [_form(*w) for w in W]
    o = [ov(tx(ds), p) for ds, p in W]
    where = "حيث " + Gs + (" رقم مجهول." if len(vs) == 1 else " رقمان مجهولان." if len(vs) == 2 else " أرقام مجهولة.")
    s = Sol(f"$N$ عدد طبيعي يكتب ${o[0]}$ في {_base(p1)}" + (f" ويكتب ${o[1]}$ في {_base(p2)}" if t2 else "") + "، " + where)
    s.free = [("منازل الأرقام", [("svg", D.digits([UNI.get(d, str(d)) for d in ds], p)) for ds, p in W])]
    k1, L1 = forms[0]
    R = []
    if t2:
        if p1 == p2:
            raise Bad("اختر أساسين مختلفين.")
        k2, L2 = forms[1]
        c, K = {v: L1.get(v, 0) - L2.get(v, 0) for v in vs}, k2 - k1
        g = math.gcd(K, *c.values()) or 1
        its = [("text", "ننشر الكتابتين بقوى الأساسين:"), ("math", f"N={dev(k1, L1)}"), ("math", f"N={dev(k2, L2)}"), ("text", "كل رقم أصغر من الأساس" + ("، والرقم الأول من اليسار غير معدوم" if lo else "") + ":"), ("math", bounds)]
        c, K = {v: x // g for v, x in c.items()}, K // g
        lead = next((v for v in vs if c[v]), None)
        if lead and c[lead] < 0:
            c, K = {v: -x for v, x in c.items()}, -K
        its += [("text", "بالمساواة والتبسيط" + (f" (القسمة على ${g}$)" if g > 1 else "") + " نجد:"), ("math", lin(*[(c[v], GR[v]) for v in vs]) + f"={K}")] + _solve_digits(vs, c, K, lo, ub, R)
        q = f"عيّن {Gs}، ثم اكتب $N$ في النظام العشري."
    else:
        r, m = cong
        if not m or not 2 <= m <= 60:
            raise Bad("اكتب الترديد $m$ بين 2 و 60.")
        if len(vs) > 2:
            raise Bad("مع شرط الموافقة: رقمان مجهولان على الأكثر.")
        red, w = {v: L1[v] % m for v in vs}, (r - k1) % m
        its = [("text", "ننشر الكتابة بقوى الأساس:"), ("math", f"N={dev(k1, L1)}"), ("text", "مع:"), ("math", bounds), ("text", f"نختزل المعاملات بترديد ${m}$، فالشرط ${cg('N', r, m)}$ يكافئ:"), ("math", cg(lin(*[(red[v], GR[v]) for v in vs]), w, m))]
        if len(vs) == 1:
            v = vs[0]
            R = [{v: x} for x in range(lo.get(v, 0), ub[v] + 1) if (red[v] * x - w) % m == 0]
            its += [("table", [[f"${GR[v]}$", f"${lin((red[v], GR[v]))}$ بترديد ${m}$"]] + [[f"${x}$", f"${red[v] * x % m}$"] for x in range(lo.get(v, 0), ub[v] + 1)])]
        else:
            u, v = vs
            tab = [[f"${GR[u]}$", f"${GR[v]}$"]]
            for x in range(lo.get(u, 0), ub[u] + 1):
                z = [y for y in range(lo.get(v, 0), ub[v] + 1) if (red[u] * x + red[v] * y - w) % m == 0]
                tab.append([f"${x}$", "$" + r"\,;\,".join(map(str, z)) + "$" if z else "لا توجد"])
                R += [{u: x, v: y} for y in z]
            its += [("text", f"من أجل كل قيمة لـ ${GR[u]}$ نبحث عن قيم ${GR[v]}$ التي تحقق الموافقة:"), ("table", tab)]
        q = f"عيّن {Gs} حتى يكون ${cg('N', r, m)}$، ثم اكتب $N$ في النظام العشري."
    f = lambda z: k1 + sum(L1[v] * z[v] for v in L1)
    if not R:
        its.append(("ok", "إذن لا توجد أرقام تحقق المطلوب."))
    elif len(R) == 1:
        its += [("text", "إذن:"), ("result", rows([f"{GR[v]}={R[0][v]}" for v in vs], r"\;,\;")), ("text", "وبالتعويض في النشر:"), ("result", f"N={f(R[0])}")]
    else:
        if len(R) > 24:
            raise Bad("عدد الحلول كبير جدًا: أضف معطيات.")
        its += [("text", "إذن الحلول هي:"), ("table", [[f"${GR[v]}$" for v in vs] + ["$N$"]] + [[f"${z[v]}$" for v in vs] + [f"${f(z)}$"] for z in R])]
    s.add("تعيين الأرقام المجهولة", its, "a", q)
    s.data["res"] = [(z, f(z)) for z in R]
    return s.out()


def _solve_digits(vs, c, K, lo, ub, R):
    """sum c[v] v = K inside the bounds -> items; R receives the solutions"""
    rg = lambda v: range(lo.get(v, 0), ub[v] + 1)
    act = [v for v in vs if c[v]]
    if not act and K:
        return [("text", "وهذا مستحيل.")]
    if len(act) < len(vs):
        raise Bad("أحد الأرقام المجهولة يختفي من المعادلة: المعطيات لا تكفي.")
    if len(act) == 1:
        v = act[0]
        if K % c[v] == 0 and K // c[v] in rg(v):
            R.append({v: K // c[v]})
        return [("text", f"إذن ${GR[v]}={_q(K, c[v])}$" + ("." if R else "، وهذا غير مقبول."))]
    if len(act) == 2:
        u, v = act if len(rg(act[0])) <= len(rg(act[1])) else act[::-1]
        tab = [[f"${GR[u]}$", f"${lin((c[v], GR[v]))}$", f"${GR[v]}$"]]
        for x in rg(u):
            z = K - c[u] * x
            ok = z % c[v] == 0 and z // c[v] in rg(v)
            tab.append([f"${x}$", f"${z}$", f"${z // c[v]}$" if ok else "مرفوض"])
            if ok:
                R.append({u: x, v: z // c[v]})
        return [("text", f"نعوّض ${GR[u]}$ بقيمه الممكنة ونحسب ${GR[v]}$:"), ("table", tab)]
    u = max(act, key=lambda z: abs(c[z]))
    o = [v for v in act if v != u]
    ends = [sorted((c[v] * rg(v)[0], c[v] * rg(v)[-1])) for v in o]
    lo2, hi2 = sum(e[0] for e in ends), sum(e[1] for e in ends)
    F = lin(*[(c[v], GR[v]) for v in o])
    its = [("text", f"الرقم ${GR[u]}$ له أكبر معامل، فنبدأ به. من الحصر السابق:"), ("math", rf"{lo2}\leqslant {F}\leqslant {hi2}"), ("text", f"نعوّض ${GR[u]}$ بقيمه الممكنة:")]
    tab, keep = [[f"${GR[u]}$", f"${F}$", "ممكن؟"]], []
    for x in rg(u):
        z = K - c[u] * x
        tab.append([f"${x}$", f"${z}$", "نعم" if lo2 <= z <= hi2 else "لا"])
        if lo2 <= z <= hi2:
            keep.append((x, z))
    its.append(("table", tab))
    for x, z in keep:
        S = []
        its += [("text", f"**• من أجل ${GR[u]}={x}$:**"), ("math", f"{F}={z}")] + _solve_digits(o, {v: c[v] for v in o}, z, lo, ub, S)
        R += [{u: x, **q} for q in S]
    return its


def analyse_radix(t, V):
    """a writing in the unknown base x and the value -> x"""
    s0 = read_digits(t)
    if not s0.isdigit() or len(s0) < 2 or s0[0] == "0":
        raise Bad("اكتب رقمين على الأقل أولهما غير معدوم، مثل 352.")
    if len(s0) > 7:
        raise Bad("عدد الأرقام كبير جدًا.")
    if not 2 <= V <= BIGN:
        raise Bad("القيمة في النظام العشري بين 2 و 10000000.")
    ds = [int(c) for c in s0]
    P, hi = ds[::-1], max(ds)
    s = Sol(rf"$x$ عدد طبيعي أكبر من $1$. العدد ${V}$ المكتوب في النظام العشري يكتب $\overline{{{s0}}}$ في النظام ذي الأساس $x$.")
    s.free = [("منازل الأرقام", [("svg", D.digits(list(s0), "x"))])]
    mn = max(hi + 1, 2)
    W, res = V - ds[-1], None
    its = [("text", f"أكبر رقم هو ${hi}$، إذن $x\\geqslant {mn}$. ننشر الكتابة بقوى الأساس:"), ("math", f"{ptx(P, 'x')}={V}")]
    if W <= 0:
        its.append(("text", "وهذا مستحيل لأن الطرف الأول أكبر."))
    elif len(ds) == 2:
        its += [("text", f"إذن $x={_q(W, ds[0])}$.")]
        if W % ds[0] == 0 and W // ds[0] >= mn:
            res = W // ds[0]
    else:
        its += [("text", "ننقل الرقم الأخير ونخرج $x$ عاملًا مشتركًا:" if ds[-1] else "نخرج $x$ عاملًا مشتركًا:"), ("math", f"x({ptx(P[1:], 'x')})={W}"), ("text", f"إذن $x$ يقسم ${W}={ftex(W)}$ و $x\\geqslant {mn}$. نجرب القواسم بالترتيب:" if ftex(W) != str(W) else f"إذن $x$ يقسم ${W}$ و $x\\geqslant {mn}$. نجرب القواسم بالترتيب:")]
        tab = []
        for x in [v for v in divisors(W) if v >= mn]:
            tab.append((x, _val(P, x)))
            if tab[-1][1] >= V:
                break
        if tab:
            its.append(("table", [["$x$", f"${ptx(P, 'x')}$"]] + [[f"${x}$", f"${y}$"] for x, y in tab[-14:]]))
        if tab and tab[-1][1] == V:
            res = tab[-1][0]
            its.append(("text", "وقيمة العبارة تزيد كلما زاد $x$، فلا يوجد أساس آخر."))
        else:
            its.append(("text", f"تتجاوز العبارة ${V}$ دون أن تساويه، وقيمتها تزيد كلما زاد $x$."))
    its += [("text", "إذن الأساس هو:"), ("result", f"x={res}")] if res else [("ok", "إذن لا يوجد أساس يحقق ذلك.")]
    s.add("تعيين الأساس", its, "a", "عيّن الأساس $x$.")
    s.data["res"] = res
    return s.out()
