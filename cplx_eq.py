# -*- coding: utf-8 -*-
"""Complex numbers: equations in C (degree 1 to 4, product of factors, conjugate, quotient) and the two square roots of a number (علوم تجريبية)."""
import cmath
import math
from fractions import Fraction as F

import cplx_draw as D
from arith_engine import Sol
from arith_num import Bad, al, rows
from cplx_engine import algebra, join, node, small, summed
from cplx_num import I, R, Z, Pol, bar, br, coef, ev, expo, has, plus, rational, root, rt, tex, trig, typed
from integ_tex import MAX, chain, width

INC = r"$\mathbb{C}$"


def setof(L, name="S"):
    """S = { a ; b } cut on several lines when it is long"""
    L = [q.tex() if isinstance(q, Z) else q for q in L]
    one = name + r"=\{" + r"\,;\,".join(L) + r"\}"
    if width(one) <= MAX and "frac" not in one:
        return one
    one = name + r"=\left\{" + r"\,;\,".join(L) + r"\right\}"
    if width(one) <= MAX:
        return one
    return al([name + r"=\bigg\{&" + L[0] + r"\,;"] + ["&" + q + r"\,;" for q in L[1:-1]] + ["&" + L[-1] + r"\bigg\}"])


def order(L):
    """real solutions first, then by the real part, negative imaginary part first; no repetition"""
    out = []
    for z in L:
        if z not in out:
            out.append(z)
    return sorted(out, key=lambda z: (bool(z.y), float(z.x), float(z.y)))


def csqrt(w):
    """exact square root of w (Z) or None"""
    if not w.y:
        r = abs(w.x).sqrt()
        return None if r is None else Z(r) if w.x.sign() >= 0 else Z(0, r)
    m = w.abs2().sqrt()
    if m is None:
        return None
    a, b = ((m + w.x) / 2).sqrt(), ((m - w.x) / 2).sqrt()
    if a is None or b is None:
        return None
    return Z(a, b if w.y.sign() > 0 else -b)


def root_items(w, d="w"):
    """the two square roots of w by the method of the lesson: d = x + iy"""
    r = csqrt(w)
    if r is None:
        raise Bad(f"الجذران التربيعيان للعدد ${w.tex()}$ ليس لهما كتابة بسيطة: خذ معطيات أخرى.")
    m = root(w.abs2())
    X, Y, xy = r.x * r.x, r.y * r.y, w.y / 2
    its = [("text", f"نبحث عن العدد ${d}=x+iy$ ($x$ و $y$ حقيقيان) حيث ${d}^2={w.tex()}$."), *([("text", f"لدينا $|{d}|^2=|{w.tex()}|={m}$، إذن:")] if width(w.tex() + str(m)) < 24 else [("text", "ولدينا:"), ("math", chain(f"|{d}|^2", f"|{w.tex()}|", str(m))), ("text", "إذن:")]),
           ("math", r"\begin{cases}x^2+y^2=" + m + r"\\ x^2-y^2=" + w.x.tex() + r"\\ 2xy=" + w.y.tex() + r"\end{cases}"),
           ("text", "بجمع المعادلتين الأوليين ثم بطرحهما:"), ("math", rows([f"x^2={X.tex()}", f"y^2={Y.tex()}"])),
           ("text", f"و $xy={xy.tex()}{'>' if xy.sign() > 0 else '<'}0$، إذن $x$ و $y$ {'من نفس الإشارة' if xy.sign() > 0 else 'مختلفان في الإشارة'}:"),
           ("result", rows([f"{d}={r.tex()}", f"{d}={(-r).tex()}"], r"\;;\;"))]
    return its, r


# ================================================================== one equation P(v) = 0, P a polynomial in one letter
def half(a, b, c):
    """(a + b) / c written with the calculation"""
    return rf"\frac{{{plus(a, b)}}}{{{c}}}"


def deg1(a, b, v):
    """a v + b = 0"""
    w = -b / a
    its = [("math", f"{coef(a, v)}={(-b).tex()}")] if b and a != 1 else []
    if a == 1 or a == -1 or not b:
        return its[:0] + [("result", f"{v}={w.tex()}")], [w]
    if not a.y and not a.x.rat() is None and not summed(b) and "frac" in w.tex() and a.x.rat().denominator == 1:
        return its + [("result", f"{v}={w.tex()}")], [w]
    q = algebra(("/", node(-b), node(a)), v)
    t = rf"\frac{{{(-b).tex()}}}{{{a.tex()}}}" if "frac" not in a.tex() + b.tex() else ""
    if a.y and t:
        its.append(("math", f"{v}={t}"))
    return its + q[:-1] + [("result", q[-1][1])], [w]


def deg2(a, b, c, v):
    """a v^2 + b v + c = 0 -> items, solutions"""
    if not c and b:                                              # v (a v + b) = 0
        i, s = deg1(a, b, v)
        f = Pol({(1, 0): a, (0, 0): b}).tex(v)
        return [("math", f"{v}({f})=0"), ("text", f"أي ${v}=0$ أو ${f}=0$:")] + i, [Z(0)] + s
    if not b:                                                    # v^2 = d
        d = -c / a
        its = [("math", f"{v}^2={d.tex()}")]
        if not d:
            return its + [("result", f"{v}=0")], [Z(0)]
        if d.y:
            i, r = root_items(d, v)
            return its + i, [r, -r]
        r = csqrt(d)
        if r is None:
            raise Bad("الحلول تحوي جذورًا متداخلة: خذ معطيات أخرى.")
        if d.x.sign() < 0:
            its.append(("math", f"{v}^2=" + ("i^2" if r == I else f"({r.tex()})^2" if "frac" not in r.tex() else rf"\left({r.tex()}\right)^2")))
        return its + [("result", rows([f"{v}={r.tex()}", f"{v}={(-r).tex()}"]))], [r, -r]
    dl = b * b - a * c * 4
    B = lambda z: br(z.tex())
    e = (f"{B(b)}^2" if b.tex().isdigit() or B(b)[0] in "(\\" and B(b) != b.tex() or b == I else f"({b.tex()})^2" if "frac" not in b.tex() else rf"\left({b.tex()}\right)^2") + r"-4\times " + B(a) + r"\times " + B(c)
    its = [("text", "المميز:"), ("math", chain(r"\Delta", e, dl.tex()))]
    two = a * 2
    if not dl:
        w = -b / two
        return its + [("text", "$\\Delta=0$، إذن للمعادلة حل مضاعف:"), ("result", chain(v, rf"-\frac{{{b.tex()}}}{{2\times {B(a)}}}" if "frac" not in a.tex() + b.tex() else "", w.tex()))], [w]
    r = csqrt(dl)
    if r is None:
        raise Bad("المميز ليس له جذر تربيعي بسيط: خذ معطيات أخرى.")
    if dl.y:
        its.append(("text", "$\\Delta$ عدد مركب غير حقيقي: نعيّن أحد جذريه التربيعيين $\\delta$."))
        i, r = root_items(dl, r"\delta")
        its += i + [("text", f"نأخذ $\\delta={r.tex()}$، فيكون للمعادلة حلان:")]
    elif dl.x.sign() < 0:
        its += [("math", r"\Delta=" + ("i^2" if r == I else f"({r.tex()})^2" if "frac" not in r.tex() else rf"\left({r.tex()}\right)^2"))]
        its.append(("text", "$\\Delta<0$، إذن للمعادلة حلان مركبان مترافقان:" if not a.y and not b.y else "إذن للمعادلة حلان:"))
    else:
        its.append(("text", "$\\Delta>0$، إذن للمعادلة حلان حقيقيان:" if not a.y and not b.y else "إذن للمعادلة حلان:"))
    z1, z2 = (-b - r) / two, (-b + r) / two
    for n, z, s in (("1", z1, -r), ("2", z2, r)):
        t = rf"\frac{{{plus((-b).tex(), s.tex() if not summed(s) else ('-' + br(r.tex()) if n == '1' else br(r.tex())))}}}{{{two.tex()}}}" if "frac" not in b.tex() + r.tex() + two.tex() else ""
        its.append(("result", chain(f"{v}_{n}", t, z.tex())))
    return its, [z1, z2]


def guesses(x):
    """exact reals near the float x: q, q sqrt d, p + q sqrt d"""
    for d in (1, 2, 3, 5, 6, 7, 10, 11, 13):
        q = F(x / math.sqrt(d)).limit_denominator(24)
        if abs(float(q) * math.sqrt(d) - x) < 1e-7:
            yield rt(d, q)
    for d in (2, 3, 5, 6, 7):
        for h in range(-24, 25):
            p = F(h, 2)
            if h:
                q = F((x - float(p)) / math.sqrt(d)).limit_denominator(6)
                if q and abs(float(p) + float(q) * math.sqrt(d) - x) < 1e-7:
                    yield R(p) + rt(d, q)


def froots(cs):
    """float roots (Durand-Kerner); cs from the highest degree"""
    n = len(cs) - 1
    c = [complex(x) / complex(cs[0]) for x in cs]
    f = lambda z: sum(q * z ** (n - i) for i, q in enumerate(c))
    z = [(0.4 + 0.9j) ** i * (1 + max(map(abs, c))) ** .5 for i in range(n)]
    for _ in range(400):
        for i in range(n):
            d = 1
            for j in range(n):
                if i != j:
                    d *= z[i] - z[j]
            z[i] -= f(z[i]) / (d or 1e-12)
    return z


def easy_root(P, n):
    """a simple exact root of P (degree n), real ones first"""
    cs = [P.c(i) for i in range(n, -1, -1)]
    out = []
    for z in froots(cs):
        for x in ([R(0)] if abs(z.real) < 1e-7 else list(guesses(z.real))[:4]):
            for y in ([R(0)] if abs(z.imag) < 1e-7 else list(guesses(z.imag))[:4]):
                w = Z(x, y)
                if not P.at(w):
                    out.append(w)
    key = lambda w: (bool(w.x) and bool(w.y), bool(w.y), sum(d > 1 for r in (w.x, w.y) for d in r.t), sum(q.denominator for r in (w.x, w.y) for q in r.t.values()), abs(complex(w)), -float(w.x))
    return min(out, key=key) if out else None


def solve_poly(P, n, v, given=None):
    """P(v) = 0 -> items, solutions, steps with a question of their own (degree 3 and 4): [(title, items, question)]"""
    c = [P.c(i) for i in range(n + 1)]
    if n == 1:
        i, s = deg1(c[1], c[0], v)
        return i, s, []
    if n == 2:
        i, s = deg2(c[2], c[1], c[0], v)
        return i, s, []
    if n == 4 and not c[1] and not c[3]:                         # in v^2
        t = "t" if v != "t" else "u"
        its = [("text", f"نضع ${t}={v}^2$، فتصبح المعادلة:"), ("math", Pol({(2, 0): c[4], (1, 0): c[2], (0, 0): c[0]}).tex(t) + "=0")]
        i, s = deg2(c[4], c[2], c[0], t)
        its, out = its + i, []
        for k, w in enumerate(order(s)):
            its.append(("text", f"من أجل ${t}={w.tex()}$:"))
            i, q = deg2(Z(1), Z(0), -w, v)
            its += i
            out += q
        return its, out, []
    if n > 4:
        raise Bad("درجة المعادلة أكبر من $4$: اكتبها على شكل جداء عوامل.")
    z0 = given if given is not None and not P.at(given) else easy_root(P, n)
    if z0 is None:
        raise Bad("لم أجد لهذه المعادلة حلًّا بسيطًا نبدأ به. اكتبها على شكل جداء عوامل، أو راجع المعطيات.")
    steps = []
    # the root
    pw = []
    for i in range(n, -1, -1):
        if c[i] and i:
            w = (z0 ** i).tex()
            pw.append(w if pw == [] and c[i] == 1 else ("-" if c[i] == -1 else "" if c[i] == 1 else c[i].tex() + r"\times " if not summed(c[i]) else br(c[i].tex())) + br(w))
        elif c[i]:
            pw.append(c[i].tex())
    Pv = f"P({z0.tex()})"
    steps.append(("حل ظاهر للمعادلة", [*([("text", f"نضع $P({v})={P.tex(v)}$ ونحسب ${Pv}$:")] if width(P.tex(v)) < 28 else [("text", "نضع:"), ("math", chain(f"P({v})", P.tex(v))), ("text", f"ونحسب ${Pv}$:")]), ("math", chain(Pv, plus(*pw), "0")), ("ok", f"إذن ${z0.tex()}$ حل للمعادلة.")], f"تحقق أن ${z0.tex()}$ حل للمعادلة $(E)$."))
    # identification
    L = ["a", "b", "c", "d"][:n]
    q, cur = [], Z(0)
    for i in range(n, 0, -1):
        cur = c[i] + cur * z0
        q.append(cur)
    Q = Pol({(n - 1 - j, 0): x for j, x in enumerate(q)})
    fac = f"({plus(v, (-z0).tex())})" if z0 else v
    gen = plus(*[a + (f"{v}^{n - 1 - j}" if n - 1 - j > 1 else v if n - 1 - j == 1 else "") for j, a in enumerate(L)])
    eq = [f"a={c[n].tex()}"]
    for j in range(1, n):
        eq.append(plus(L[j], coef(-z0, L[j - 1])) + f"={c[n - j].tex()}")
    eq.append(f"{coef(-z0, L[-1])}={c[0].tex()}")
    its = [("text", "نبحث عن الأعداد " + join(L) + " بحيث من أجل كل عدد مركب $" + v + "$:"), ("math", chain(f"P({v})", f"{fac}({gen})")), ("text", "بالنشر والمطابقة:"), ("math", r"\begin{cases}" + r"\\ ".join(eq) + r"\end{cases}"),
           ("text", "إذن:"), ("math", rows([f"{a}={x.tex()}" for a, x in zip(L, q)])), ("result", chain(f"P({v})", f"{fac}({Q.tex(v)})"))]
    steps.append(("تحليل كثير الحدود", its, f"عيّن الأعداد {join(L)} بحيث من أجل كل عدد مركب ${v}$: $P({v})={fac}({gen})$." if width(gen) < 16 else f"اكتب $P({v})$ على شكل جداء العامل ${fac}$ وكثير حدود من الدرجة {'الثانية' if n == 3 else 'الثالثة'}."))
    i, s, st = solve_poly(Q, n - 1, v)
    head = [("text", f"المعادلة تكافئ: ${plus(v, (-z0).tex())}=0$ أو:"), ("math", Q.tex(v) + "=0")] if z0 else [("text", f"المعادلة تكافئ: ${v}=0$ أو:"), ("math", Q.tex(v) + "=0")]
    for t, u, _ in st:                                             # degree 4: the second root inside the same section
        head += u
    return head + i, [z0] + s, steps


# ================================================================== the page's equation
def _factors(nd):
    """factors of a product that contain z, each once"""
    if nd[0] == "*":
        return [f for q in nd[1] for f in _factors(q)]
    if nd[0] == "^" and nd[2] > 0:
        return _factors(nd[1])
    if nd[0] == "+" and len(nd[1]) == 1:
        return _factors(nd[1][0][1])
    return [nd] if has(nd) else []


def _one(P, its_head=()):
    """P(z, conj z) = 0 -> items, solutions, steps"""
    k, n = P.kind(), P.deg()
    if k == "z":
        return solve_poly(P, n, "z")
    if k == "c":                                                 # in the conjugate only
        Q = Pol({(q, 0): c for (_, q), c in P.t.items()})
        if n == 1:
            i, s = deg1(Q.c(1), Q.c(0), bar("z"))
            return i + [("text", "بأخذ المرافق:"), ("result", f"z={s[0].conj().tex()}")], [s[0].conj()], []
        i, s, st = solve_poly(Q, n, "Z")
        s = [x.conj() for x in s]
        its = [("text", r"نضع $Z=\overline{z}$، فتصبح المعادلة:"), ("math", Q.tex("Z") + "=0")]
        for _, u, _ in st:
            its += u
        return its + i + [("text", r"وبما أن $z=\overline{Z}$، فحلول المعادلة هي مرافقات هذه الأعداد:"), ("result", rows([f"z={x.tex()}" for x in order(s)]))], s, []
    if n > 1:
        raise Bad("هذه المعادلة تحوي $z$ و $\\overline{z}$ بدرجة أكبر من $1$: جرّب صفحة «مجموعات النقط».")
    a, b, c = P.c(1), P.c(0, 1), P.c(0)
    u, w = a + b, (a - b) * I                                    # u x + w y + c = 0
    E1, E2 = (u.x, w.x, c.x), (u.y, w.y, c.y)
    lin = lambda e: plus(coef(Z(e[0]), "x") if e[0] else "", coef(Z(e[1]), "y") if e[1] else "") + "=" + (-e[2]).tex()
    its = [("text", r"نضع $z=x+iy$ حيث $x$ و $y$ حقيقيان، فيكون $\overline{z}=x-iy$:"), ("math", f"{plus(coef(a, '(x+iy)'), coef(b, '(x-iy)'), c.tex())}=0" if width(plus(coef(a, '(x+iy)'), coef(b, '(x-iy)'), c.tex())) < 27 else al([f"&{coef(a, '(x+iy)')}", f"&{'+' if coef(b, 'x')[0] != '-' else ''}{coef(b, '(x-iy)')}", f"&{'+' if c.tex()[0] != '-' else ''}{c.tex()}=0"])),
           ("text", "الجزء الحقيقي معدوم والجزء التخيلي معدوم:"), ("math", r"\begin{cases}" + lin(E1) + r"\\ " + lin(E2) + r"\end{cases}")]
    d = E1[0] * E2[1] - E1[1] * E2[0]
    if not d:
        raise Bad("هذه المعادلة لا تقبل حلًّا وحيدًا (لا حلول لها، أو لها ما لا نهاية من الحلول): جرّب صفحة «مجموعات النقط».")
    x, y = (E1[1] * E2[2] - E2[1] * E1[2]) / d, (E2[0] * E1[2] - E1[0] * E2[2]) / d
    return its + [("text", "بحل الجملة نجد:"), ("math", rows([f"x={x.tex()}", f"y={y.tex()}"])), ("result", f"z={Z(x, y).tex()}")], [Z(x, y)], []


def _dens(nd):
    """denominators of the tree"""
    k = nd[0]
    if k == "/":
        return _dens(nd[1]) + _dens(nd[2]) + [nd[2]]
    if k == "+":
        return [d for _, q in nd[1] for d in _dens(q)]
    if k == "*":
        return [d for q in nd[1] for d in _dens(q)]
    return _dens(nd[1]) if k in ("c", "^") else []


def analyse_eq(A, B=None, given=None):
    """A(z) = B(z) in C; given: a solution written by the pupil (Z) or None"""
    B = B or ("q", F(0))
    zero = not has(B) and B[0] in ("q", "+", "*", "i", "s") and not ev(B)
    lhs, rhs = tex(A), tex(B)
    if width(lhs) > 46 or width(rhs) > 34:
        raise Bad("المعادلة طويلة جدًا.")
    if not has(A) and not has(B):
        raise Bad("اكتب المعادلة بدلالة المجهول $z$.")
    s = Sol(f"نعتبر في المجموعة {INC} المعادلة $(E)$ ذات المجهول $z$:", ("math", f"{lhs}={rhs}" if width(lhs + rhs) < 28 else al([lhs + "&", f"&={rhs}"])))
    fs = _factors(A) if zero else []
    uniq = []
    for f in fs:
        if f not in uniq:
            uniq.append(f)
    sols, Q0 = [], "حل في المجموعة $\\mathbb{C}$ المعادلة $(E)$."
    if len(uniq) > 1 and not any(has(f, ("/",)) and rational(f)[1].deg() for f in uniq):
        s.add("معادلة جداء معدوم", [("text", "يكون جداء عوامل معدومًا إذا وفقط إذا كان أحدها على الأقل معدومًا:"), ("math", rows([f"{tex(f)}=0" for f in uniq], r"\;;\;"))], "a", Q0)
        for i, f in enumerate(uniq):
            P = rational(f)[0]
            if not P.deg():
                continue
            it, so, st = _one(P)
            its = []
            for _, u, _ in st:
                its += u
            s.add(f"حل المعادلة ${tex(f)}=0$" if width(tex(f)) < 20 else f"حل المعادلة {['الأولى', 'الثانية', 'الثالثة', 'الرابعة', 'الخامسة'][min(i, 4)]}", its + it, "a")
            sols += so
        steps = []
    else:
        a, b = rational(A)
        c, d = rational(B)
        P, den, its = a * d - c * b, [], []
        for q in _dens(A) + _dens(B):
            q = rational(q)[0]
            if q.deg():
                if q.deg() > 1 or q.kind() == "zc":
                    raise Bad("المقام من الدرجة الثانية أو أكثر: بسّط المعادلة أولًا.")
                w = _one(q)[1][0]
                if w not in den:
                    den.append(w)
        if P.deg() and P.c(P.deg()) and not P.c(P.deg()).y and P.c(P.deg()).x.sign() < 0 and (den or P.kind() == "zc" or has(B)):
            P = P * Z(-1)
        if not P.deg():
            s.free = [("عدد الحلول", [("text", "المعادلة لا تقبل حلولًا في $\\mathbb{C}$." if P.t else "كل عدد مركب يحقق المعادلة.")])]
            s.add("حل المعادلة", [("text", "بنقل كل الحدود إلى الطرف الأول نجد مساواة لا تتعلق بـ $z$."), ("ok", "إذن المعادلة لا تقبل حلولًا في $\\mathbb{C}$." if P.t else "إذن كل عدد مركب حل للمعادلة.")], "a", Q0)
            s.data.update(sols=[], all=not P.t)
            return s.out()
        if den:
            its += [("text", f"المعادلة معرّفة من أجل {join([f'z{chr(92)}neq {w.tex()}' for w in den])}. بضرب الطرفين في المقام:")]
            l, r = (a * d).tex(), (c * b).tex()
            its.append(("math", f"{l}={r}" if width(l + r) < 27 else al([f"&{l}", f"&={r}"])))
            its += [("text", "أي:"), ("math", P.tex() + "=0")]
        elif f"{P.tex()}=0" != f"{lhs}={rhs}" and not (P.deg() == 1 and P.kind() == "z" and not c.deg()) and not (P.deg() == 2 and not P.c(1) and P.kind() == "z" and not c.deg()):
            its += [("text", "المعادلة تكافئ:"), ("math", P.tex() + "=0")]
        it, sols, steps = _one(P) if given is None else _one_given(P, given)
        for j, (t, u, q) in enumerate(steps):
            s.add(t, (its if not j else []) + u, "a", q)
        s.add("حل المعادلة", ([] if steps else its) + it, "a", Q0 if not steps else "استنتج حلول المعادلة $(E)$ في المجموعة $\\mathbb{C}$.")
        out = [w for w in sols if w in den]
        if out:
            s.full[-1][1].append(("text", f"القيمة {join([w.tex() for w in out])} مرفوضة لأنها تعدم المقام."))
            sols = [w for w in sols if w not in den]
    sols = order(sols)
    if not all(small(z, 10 ** 6) for z in sols):
        raise Bad("أعداد كبيرة جدًا: خذ معطيات أصغر.")
    if sols:
        if len(sols) > 1 or len(uniq) > 1:
            s.add("مجموعة الحلول", [("result", setof(sols))], "a")
    else:
        s.add("مجموعة الحلول", [("ok", "إذن المعادلة لا تقبل حلولًا في $\\mathbb{C}$.")], "a")
    # exponential form of the solutions
    nz = [z for z in sols if z and z.arg() is not None and z.y]
    if nz and len(nz) == len([z for z in sols if z.y]):
        its = []
        for z in nz:
            its.append(("math", f"{z.tex()}={expo(z.abs2(), z.arg())}" if width(z.tex()) < 14 else chain(z.tex(), expo(z.abs2(), z.arg()))))
        s.add("الحلول على الشكل الأسي", [("text", "طويلة كل حل وعمدته تعطيان:")] + its, "b", "اكتب الحلول غير الحقيقية على الشكل الأسي." if len(nz) < len(sols) else "اكتب كل حل على الشكل الأسي." if len(nz) > 1 else "اكتب الحل على الشكل الأسي.")
    n = len(sols)
    s.free = [("عدد الحلول", [("text", f"للمعادلة {'حل واحد' if n == 1 else 'حلان' if n == 2 else f'{n} حلول'} في $\\mathbb{{C}}$" + ("، وهذه صورها في المستوي المركب:" if n > 1 else "، وهذه صورته في المستوي المركب:")), ("svg", picture(sols))] if n else [("text", "المعادلة لا تقبل حلولًا في $\\mathbb{C}$.")])]
    s.data.update(sols=sols)
    return s.out()


def _one_given(P, z0):
    if P.kind() != "z":
        return _one(P)
    if P.at(z0):
        raise Bad(f"العدد ${z0.tex()}$ ليس حلًّا لهذه المعادلة.")
    if P.deg() < 3:
        return _one(P)
    return solve_poly(P, P.deg(), "z", z0)


def picture(sols):
    L = [complex(z) for z in sols]
    it = []
    for i, z in enumerate(L):
        if abs(z.imag) > 1e-9 and z.imag > 0 and any(abs(w - z.conjugate()) < 1e-9 for w in L):
            it.append(("seg", z, z.conjugate(), None, True))
    return D.plane(it + [("pt", z, f"M{'₁₂₃₄₅₆₇₈'[i]}" if len(L) > 1 else "M") for i, z in enumerate(L)])


def analyse_root(nd):
    w = ev(nd)
    if not w:
        raise Bad("اكتب عددًا غير معدوم.")
    s = Sol("نعتبر العدد المركب $a$ حيث:", ("math", chain("a", tex(nd), w.tex() if not typed(nd, w) else "")))
    if not w.y:
        r = csqrt(w)
        if r is None:
            raise Bad("هذا العدد ليس له جذر تربيعي بسيط.")
        its = [("text", f"$a$ عدد حقيقي {'موجب' if w.x.sign() > 0 else 'سالب'}:"), ("math", chain(f"{w.tex()}", f"({r.tex()})^2" if "frac" not in r.tex() else rf"\left({r.tex()}\right)^2")), ("result", rows([f"w={r.tex()}", f"w={(-r).tex()}"]))]
    else:
        its, r = root_items(w)
    s.add("الجذران التربيعيان", its, "a", "عيّن الجذرين التربيعيين للعدد $a$.")
    sq = r * r
    s.add("التحقق", [("math", chain(f"({r.tex()})^2" if "frac" not in r.tex() else rf"\left({r.tex()}\right)^2", plus((r.x * r.x).tex(), (r.x * r.y * 2 * I).tex(), (-(r.y * r.y)).tex()) if r.x and r.y else "", sq.tex()))], "a", "تحقق من النتيجة.")
    k = r.arg()
    if k is not None and r.y:
        s.add("الشكل الأسي", [("math", chain(r.tex(), expo(r.abs2(), k))), ("math", chain((-r).tex(), expo(r.abs2(), (-r).arg())))], "a", "اكتب كل جذر على الشكل الأسي.")
    a = complex(r)
    s.free = [("صورتا الجذرين", [("text", "للعدد $a$ جذران تربيعيان متناقضان: صورتاهما متناظرتان بالنسبة إلى المبدأ $O$."), ("svg", D.plane([("seg", -a, a, None, True), ("pt", a, "M"), ("pt", -a, "M'"), ("pt", complex(w), "A", "#8FD6E8")]))])]
    s.data.update(sols=[r, -r])
    return s.out()
