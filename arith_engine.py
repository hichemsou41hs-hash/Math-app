# -*- coding: utf-8 -*-
"""Arithmetic, 3AS programme of رياضيات and تقني رياضي (teacher 2026-12-17): the maths only, no screen.

analyse_eq(a,b,c,...)      : a x + b y = c in Z^2, with an extra condition of the Bac
analyse_mod(E, m, r, ...)  : remainders of powers, of a large number, values of n such that E(n) = r [m]
analyse_cong / analyse_sys : P(x) = Q(x) [n]; x = r1 [m1], x = r2 [m2]
(arith_more.py: PGCD, prime numbers, unknown a and b, expressions in n, numeration)
Each returns {'free', 'full', 'stmt', ...}: sections (title, [(kind, content)]) as in the other lessons, and the exercise in words for the PDF.
The method is the one of the teacher's summary (documents/3as/arithmetique); the tests compare every result with a direct search."""
import math
import re

import arith_draw as D
from arith_num import (N, Z, Bad, al, bezout_items, cg, divisors, dset, euclid, euclid_items, exact, factor, has, k_, lcm, lin, lincong, listed, mod, par, period, rows,
                       setof, shrink, size, tex)
from integ_tex import MAX, _cut, chain, width
from lessontext import Quiz

E = "$(E)$"
KZ, KN = rf"k\in{Z}", rf"k\in{N}"


def _let(lead, name, nd, t):
    """«lead: name = t.», a long sum cut on several lines"""
    if width(t) < 24 or nd[0] != "+":
        return (f"{lead}{':' if 'كل' in lead else ''} ${name}={t}$.",)
    L, cur = [], ""
    for i, (s, q) in enumerate(nd[1]):
        u = tex(("+", [(s, q)]))
        u = ("+" if i and u[0] != "-" else "") + u
        if cur and width(cur + u) > 23:
            L.append(cur)
            cur = u
        else:
            cur += u
    L.append(cur)
    return f"{lead}:", ("math", al([f"{name}&={L[0]}"] + [rf"&\quad {q}" for q in L[1:]]))


def _w(c):
    a = len(re.findall("[\u0600-\u06ff]", c))
    return 1.15 * len(c) if "$" not in c else width(re.sub("[\u0600-\u06ff]", "", c.replace("$", ""))) + .8 * a


def wrap(t):
    """an equality too wide for a phone, even in small letters -> two or three lines"""
    if "&" in t or r"\\" in t or "cases" in t or width(t) <= 37.4:
        return t
    d, c = 0, 0
    for i, q in enumerate(t):
        d += {"{": 1, "}": -1}.get(q, 0)
        if q == "=" and not d:
            c = i
            break
    if not c:
        return t
    a, b = t[:c], t[c + 1:]

    def cut(u, lead):
        L, cur = [], ""
        for q in _cut(u):
            if cur and width(cur + q) > 28:
                L.append(cur)
                cur = q
            else:
                cur += q
        return [lead + L_ if not i else r"&\quad " + L_ for i, L_ in enumerate(L + [cur])]
    if width(b) < 4:
        L = cut(a, "&")
        L[-1] += "=" + b
        return al(L)
    return al([a + " &=" + cut(b, "")[0]] + cut(b, "")[1:]) if width(a) < 8 else al(cut(a, "&") + cut(b, "&="))


def lying(its):
    """tables of values lie along the page (teacher 2026-12-17): n on the first line, the remainders under it; cut in equal parts on a phone"""
    out = []
    for k, c in its:
        if k in ("math", "result"):
            c = wrap(c)
        if k != "table" or not c[0][0].startswith("$") or len(c) < 3:
            out.append((k, c))
            continue
        lab, cols = c[0], c[1:]
        first, ws = max(map(_w, lab)) + 1.5, [max(map(_w, r)) + 1.5 for r in cols]
        n = 1                                          # number of parts
        while n < len(cols):
            m = -(-len(cols) // n)
            if all(first + sum(ws[i:i + m]) <= 41 for i in range(0, len(cols), m)) and m <= 8:
                break
            n += 1
        m = -(-len(cols) // n)
        if m < 3 and len(cols) > 3 and any(len(q) > 11 and "$" not in q for r in cols for q in r):                    # long words in the cells: the table stays as it is
            out.append((k, c))
            continue
        out += [("table", [list(r) for r in zip(lab, *cols[i:i + m])]) for i in range(0, len(cols), m)]
    return out


class Sol:
    """free sections, full sections, and the question answered by each section"""
    def __init__(s, *text):
        s.free, s.full, s.quiz, s.text, s.data = [], [], Quiz(), [t if isinstance(t, tuple) else ("text", t) for t in text], {}

    def add(s, title, its, key, q=None, lead="", one=None):
        its = lying(its)
        s.full.append((title, its))
        s.quiz.add((title, its), key, q, lead, one)

    def out(s):
        return {"free": [(t, lying(its)) for t, its in s.free], "full": s.full, "stmt": s.quiz.out(s.text), **s.data}


def G(a, b):
    return rf"\mathrm{{PGCD}}({a};{b})"


def M(a, b):
    return rf"\mathrm{{PPCM}}({a};{b})"


def pair(x, y):
    return f"({x}\\,;\\,{y})"


def sol(P, x0, Q, y0, k="k", S=Z):
    return rows([f"x={k_(P, x0, k)}", f"y={k_(Q, y0, k)}", rf"({k}\in{S})"])


def some(ls):
    return [("result", rows(ls, r"\;,\;"))]


# ================================================================== a x + b y = c
COND = {"": "بلا شرط", "nat": "x و y طبيعيان", "gcd": "قيم PGCD(x ; y)", "mg": "PGCD و PPCM معلومان", "rel": "αx + βy = γ", "abs": "|αx + βy + γ| ≤ K", "cong": "αx + βy ≡ γ [m]"}


def _tm(a, v):
    """a x v with the sign in front: 13 x 3"""
    return rf"{a}\times {par(v)}" if abs(a) != 1 else ("-" if a < 0 else "") + (par(v) if a < 0 else str(v))


def _tp(a, v):
    """the same after a sign: a > 0"""
    return rf"{a}\times {par(v)}" if a != 1 else par(v)


def _sg(b):
    return "-" if b < 0 else "+"


def _mul(a, v):
    return rf"{a}\times {par(v)}"


def analyse_eq(a, b, c, given=None, cond=("",)):
    if not a or not b:
        raise Bad("المعاملان $a$ و $b$ غير معدومين.")
    ab = lin((a, "x"), (b, "y"))
    eq = f"{ab}={c}"
    s = Sol(rf"نعتبر المعادلة {E}: ${eq}$ ذات المجهولين الصحيحين $x$ و $y$.")
    A, B = abs(a), abs(b)
    d = math.gcd(A, B)
    g = G(A, B)
    # 1. existence
    its = [("text", f"${g}=1$ لأن $1$ لا يقبل إلا القاسم الطبيعي $1$.")] if min(A, B) == 1 else euclid_items(A, B) if max(A, B) > 10 or d > 1 else [("text", f"العددان ${A}$ و ${B}$ ليس لهما قاسم مشترك طبيعي غير $1$، إذن:"), ("result", f"{g}=1")]
    if c % d:
        no = [("text", f"${ab}$ مضاعف لـ ${d}$ من أجل كل عددين صحيحين $x$ و $y$، و ${d}$ لا يقسم ${c}$."), ("ok", "إذن المعادلة لا تقبل حلولًا في $\\mathbb{Z}^2$.")]
        s.free = [("هل تقبل المعادلة حلولًا؟", [("text", f"${g}={d}$.")] + no)]
        s.add("هل تقبل المعادلة حلولًا؟", its + no, "e", f"احسب ${g}$، ثم بيّن أن المعادلة {E} لا تقبل حلولًا.")
        s.data["none"] = True
        return s.out()
    its += [("text", f"${d}$ يقسم ${c}$، إذن المعادلة {E} تقبل حلولًا في $\\mathbb{{Z}}^2$.")]
    a1, b1, c1 = a // d, b // d, c // d
    A1, B1 = abs(a1), abs(b1)
    ab1 = lin((a1, "x"), (b1, "y"))
    if d > 1:
        its += [("text", f"نقسم الطرفين على ${d}$، فالمعادلة {E} تكافئ:"), ("math", f"{ab1}={c1}"), ("text", f"حيث ${G(A1, B1)}=1$.")]
    # 2. a particular solution
    if given:
        x0, y0 = given
        if a * x0 + b * y0 != c:
            raise Bad(f"الثنائية $({x0};{y0})$ ليست حلًّا: من أجلها ${ab}={a * x0 + b * y0}$، وليس ${c}$.")
        part = [("math", chain(f"{_tm(a, x0)}{_sg(b)}{_tp(abs(b), y0)}", *([f"{a * x0}{b * y0:+d}"] if x0 and y0 else []), str(c))), ("text", f"إذن الثنائية $({x0};{y0})$ حل للمعادلة {E}.")]
        q2 = f"تحقق أن الثنائية $({x0};{y0})$ حل للمعادلة {E}."
    else:
        part, x0, y0 = _particular(a1, b1, c1)
        q2 = f"عيّن حلًّا خاصًّا $(x_0;y_0)$ للمعادلة {E}."
    # 3. all the solutions: x = P k + x0, y = Q k + y0
    P, Q = B1, -a1 if b1 > 0 else a1
    X, Y = f"x{-x0:+d}" if x0 else "x", f"y{-y0:+d}" if y0 else "y"
    T = lambda k, v: (str(k) if k > 1 else "") + (f"({v})" if len(v) > 1 and k > 1 else v)
    lhs = T(A1, X)
    neg = (b1 > 0) == (a1 > 0)
    rhs = ("-" + (T(B1, Y) if B1 > 1 or not y0 else f"({Y})")) if neg else T(B1, Y)
    gen = [("text", "لدينا:"), ("math", al([f"{ab1}&={c1}", f"{_tm(a1, x0)}{_sg(b1)}{_tp(abs(b1), y0)}&={c1}"])), ("text", "بالطرح طرفًا من طرف نجد:"), ("math", f"{lhs}={rhs}")]
    if B1 > 1:
        gen += [("text", (f"${B1}$ يقسم ${lhs}$، و ${G(A1, B1)}=1$، فحسب مبرهنة غوص ${B1}$ يقسم ${X}$" if A1 > 1 else f"إذن ${B1}$ يقسم ${X}$") + "، أي يوجد عدد صحيح $k$ حيث:"),
                ("math", rows([f"{X}={B1}k"] + ([f"x={k_(P, x0)}"] if x0 else [])))]
    else:
        gen += [("text", f"نضع ${X}=k$ حيث $k\\in\\mathbb{{Z}}$" + (f"، أي $x={k_(1, x0)}$." if x0 else "."))]
    gen += [("text", "بالتعويض نجد:"), ("math", rows([f"{Y}={lin((Q, 'k'))}"] + ([f"y={k_(Q, y0)}"] if y0 else []))),
            ("text", f"وعكسيًا، كل ثنائية من هذا الشكل تحقق {E}، لأن ${_mul(a1, P)}{_sg(b1)}{_mul(abs(b1), Q)}=0$."), ("text", "إذن حلول المعادلة هي الثنائيات $(x;y)$ حيث:"), ("result", sol(P, x0, Q, y0))]
    s.free = [("هل تقبل المعادلة حلولًا؟", [("text", f"${g}={d}$ و ${d}$ يقسم ${c}$، إذن المعادلة تقبل حلولًا في $\\mathbb{{Z}}^2$.")]),
              ("الحلول على المستقيم", [("svg", D.line(P, Q, x0, y0)), ("text", f"كل نقطة من المستقيم ${eq}$ إحداثياها عددان صحيحان تمثل حلًّا للمعادلة.")])]
    s.add("هل تقبل المعادلة حلولًا؟", its, "e", f"احسب ${g}$، ثم بيّن أن المعادلة {E} تقبل حلولًا في $\\mathbb{{Z}}^2$.")
    s.add("حل خاص للمعادلة", part, "g", q2)
    s.add("كل حلول المعادلة", gen + [("text", "الحلول من أجل $k$ من $-2$ إلى $2$:"), ("svg", D.line(P, Q, x0, y0, True))], "g", f"استنتج مجموعة حلول المعادلة {E}.")
    s.data.update(P=P, Q=Q, x0=x0, y0=y0)
    if cond[0]:
        t, its, q, r = _condition(P, x0, Q, y0, c1, cond, ab1)
        s.add(t, its, "c", q)
        s.data["cond"] = r
    return s.out()


def _particular(a, b, c):
    """coprime a, b -> items, x0, y0"""
    A, B = abs(a), abs(b)
    if c == 0:
        return [("text", "الثنائية $(0;0)$ حل واضح.")], 0, 0
    small = min(A, B)
    if small == 1:
        x0, y0 = (0, c // b) if B == 1 else (c // a, 0)
        return [("text", f"نأخذ $x=0$ فنجد $y={y0}$." if B == 1 else f"نأخذ $y=0$ فنجد $x={x0}$."), ("ok", f"إذن الثنائية $({x0};{y0})$ حل خاص.")], x0, y0
    if small <= 16:
        u, v, ca, cb = ("x", "y", a, b) if B <= A else ("y", "x", b, a)
        q = abs(cb)
        r, t = ca % q, c % q
        z = next(i for i in range(q) if (r * i - t) % q == 0)
        e1, e2 = cg(lin((ca, u)), c, q), cg(lin((r, u)), t, q)
        its = [("text", f"المعادلة تعطي ${e1}$" + (f"، أي ${e2}$." if e1 != e2 else "."))]
        if r != 1:
            its += [("text", f"نعوّض ${u}$ بالبواقي الممكنة بترديد ${q}$:"), ("table", [[f"${u}$", f"${lin((r, u))}$ بترديد ${q}$"]] + [[f"${i}$", f"${r * i % q}$"] for i in range(z + 1)])]
        w = (c - ca * z) // cb
        its += [("text", f"نأخذ ${u}={z}$، فنجد ${lin((cb, v))}={c - ca * z}$، أي ${v}={w}$.")]
        x0, y0 = (z, w) if u == "x" else (w, z)
        return its + [("ok", f"إذن الثنائية $({x0};{y0})$ حل خاص.")], x0, y0
    p, q = max(A, B), small
    its, (u, v) = bezout_items(p, q)
    its = [("text", "من خوارزمية إقليدس:"), ("math", al([rf"{i}&={j}\times {k}+{r}" for i, j, k, r in euclid(p, q)], "3pt"))] + its
    if A < B:
        u, v = v, u                             # A u + B v = 1
    u, v = u * (1 if a > 0 else -1), v * (1 if b > 0 else -1)
    its += [("text", "إذن:"), ("math", f"{_mul(a, u)}{_sg(b)}{_mul(abs(b), v)}=1")]
    x0, y0 = u * c, v * c
    if c != 1:
        its += [("text", f"نضرب الطرفين في ${c}$:"), ("math", chain(f"{_mul(a, x0)}{_sg(b)}{_mul(abs(b), y0)}", str(c)))]
    its += [("ok", f"إذن الثنائية $({x0};{y0})$ حل خاص.")]
    e = min((-(x0 // b), -(x0 // b) - 1, -(x0 // b) + 1), key=lambda t: abs(x0 + b * t) + abs(y0 - a * t))
    x1, y1 = x0 + b * e, y0 - a * e
    if abs(x1) + abs(y1) < abs(x0) + abs(y0):
        its += [("text", f"وللحصول على حل أبسط: الثنائية $(x_0{lin((b, 't')) if b < 0 else '+' + lin((b, 't'))}\\,;\\,y_0{lin((-a, 't')) if a > 0 else '+' + lin((-a, 't'))})$ حل أيضًا من أجل كل عدد صحيح $t$. من أجل $t={e}$ نجد:"), ("math", pair(x1, y1))]
        x0, y0 = x1, y1
    return its, x0, y0


def _q(a, b):
    """a/b simplified"""
    d = math.gcd(a, b) * (1 if b > 0 else -1)
    a, b = a // d, b // d
    return str(a) if b == 1 else ("-" if a < 0 else "") + rf"\frac{{{abs(a)}}}{{{b}}}"


def _bound(P, r, k="k"):
    """P k + r >= 0 -> (latex, side, whole bound of k)"""
    if P > 0:
        return rf"{k}\geqslant {_q(-r, P)}", "lo", -(r // P)
    return rf"{k}\leqslant {_q(r, -P)}", "hi", r // -P


def _pairs(P, x0, Q, y0, ks):
    ps = [(P * k + x0, Q * k + y0) for k in ks]
    if not ps:
        return [("ok", "إذن لا توجد ثنائية تحقق هذا الشرط.")], ps
    if len(ps) > 24:
        raise Bad("عدد الثنائيات كبير جدًا: غيّر الشرط.")
    its = [("table", [["$k$", "$x$", "$y$"]] + [[f"${k}$", f"${x}$", f"${y}$"] for k, (x, y) in zip(ks, ps)])] if len(ps) > 1 else []
    return its + [("text", "إذن الثنائيات المطلوبة هي:" if len(ps) > 1 else "إذن الثنائية الوحيدة هي:")] + some([pair(*p) for p in ps]), ps


def _kin(ks):
    if not ks:
        return "لا توجد قيمة لـ $k$."
    return f"$k={ks[0]}$." if len(ks) == 1 else rf"$k\in{setof(ks)}$." if len(ks) < 7 else rf"${ks[0]}\leqslant k\leqslant {ks[-1]}$."


def _condition(P, x0, Q, y0, c, cond, ab):
    """-> title, items, question, result"""
    X, Y = k_(P, x0), k_(Q, y0)
    k0 = cond[0]
    if k0 == "nat":
        B = [_bound(P, x0), _bound(Q, y0)]
        its = [("text", r"$x$ و $y$ طبيعيان يعني $x\geqslant 0$ و $y\geqslant 0$:"), ("math", al([rf"{X}\geqslant 0\;:\;&{B[0][0]}", rf"{Y}\geqslant 0\;:\;&{B[1][0]}"], "8pt"))]
        q = f"عيّن الثنائيات $(x;y)$ من الأعداد الطبيعية حلول المعادلة {E}."
        lo, hi = [v for _, t, v in B if t == "lo"], [v for _, t, v in B if t == "hi"]
        if hi:
            ks = list(range(max(lo), min(hi) + 1))
            t, ps = _pairs(P, x0, Q, y0, ks)
            return "الحلول الطبيعية", its + [("text", "و $k$ عدد صحيح، إذن " + _kin(ks))] + t, q, ps
        m = max(lo)
        its += [("text", rf"و $k$ عدد صحيح، إذن $k\geqslant {m}$.")]
        if m:
            its += [("text", f"نضع $k=n{m:+d}$ حيث $n$ عدد طبيعي، فالحلول الطبيعية هي:")]
        return "الحلول الطبيعية", its + [("result", sol(P, P * m + x0, Q, Q * m + y0, "n" if m else "k", N))], q, ("ray", m)
    if k0 in ("gcd", "mg"):
        C = abs(c)
        if not C:
            raise Bad("الطرف الثاني معدوم: اختر شرطًا آخر.")
        dv = divisors(C)
        if len(dv) > 12:
            raise Bad("للطرف الثاني قواسم كثيرة: اختر شرطًا آخر.")
        its = [("text", f"نضع $d={G('x', 'y')}$. العدد $d$ يقسم $x$ و $y$، فهو يقسم ${ab}$، أي $d$ يقسم ${C}$. إذن القيم الممكنة هي:"), ("result", dset("d", dv, r"\in"))]
        v = cond[1]
        if k0 == "mg":
            return _mg(P, x0, Q, y0, v, cond[2], its, dv)
        q = f"نضع $d={G('x', 'y')}$ حيث $(x;y)$ حل للمعادلة {E}. عيّن القيم الممكنة للعدد $d$" + (f"، ثم عيّن الثنائيات $(x;y)$ التي من أجلها $d={v}$." if v else ".")
        if not v:
            return "القيم الممكنة للقاسم المشترك الأكبر", its, q, dv
        t = f"الثنائيات التي من أجلها $d={v}$"
        if v not in dv:
            return t, its + [("ok", f"${v}$ لا يقسم ${C}$، إذن لا توجد ثنائية تحقق $d={v}$.")], q, None
        s0, KV = 0, "k"
        if v > 1:
            z, s0 = _both(P, x0, Q, y0, v)
            KV = "n"
            its += z + [("text", f"نضع $k={k_(v, s0, KV)}$ حيث ${KV}\\in\\mathbb{{Z}}$، فنجد:"), ("math", rows([f"x={k_(P * v, P * s0 + x0, KV)}", f"y={k_(Q * v, Q * s0 + y0, KV)}"]))]
        x1, y1 = P * s0 + x0, Q * s0 + y0
        ex = [(p, next(i for i in range(p) if (P * v * i + x1) % (v * p) == 0 and (Q * v * i + y1) % (v * p) == 0)) for p in factor(C // v)]
        if ex:
            its += [("text", f"ونستبعد الحالات التي يكون فيها $d$ أكبر من ${v}$:" if v > 1 else "ونستبعد الحالات التي يكون فيها $d$ أكبر من $1$:")]
            its += [("text", f"• ${v * p}$ يقسم $x$ و $y$ يعني ${cg(KV, z, p)}$.") for p, z in ex]
            its += [("text", f"إذن $d={v}$ يعني:"), ("result", rows([f"x={k_(P * v, x1, KV)}", f"y={k_(Q * v, y1, KV)}"])), ("ok", f"حيث ${KV}\\in\\mathbb{{Z}}$ و " + " و ".join(rf"${KV}\not\equiv {z}\,[{p}]$" for p, z in ex) + ".")]
        else:
            its += [("text", f"${v}$ هو أكبر قيمة ممكنة، إذن $d={v}$ يعني:"), ("result", sol(P * v, x1, Q * v, y1, KV))]
        return t, its, q, (v, s0, ex)
    al_, be, ga, K = (*cond[1:], None)[:4]
    if not al_ and not be:
        raise Bad("اكتب $\\alpha$ أو $\\beta$.")
    F = lin((al_, "x"), (be, "y"), (ga if k0 == "abs" else 0, ""))
    m, r = al_ * P + be * Q, al_ * x0 + be * y0 + (ga if k0 == "abs" else 0)
    sb = _sub(al_, X, be, Y, ga if k0 == "abs" else 0)
    its = [("text", "نعوّض $x$ و $y$ بعبارتيهما بدلالة $k$:"), ("math", chain(F, *([sb] if sb != k_(m, r) else []), k_(m, r)))]
    allq, no = "الشرط محقق من أجل كل حلول المعادلة.", "إذن لا توجد ثنائية تحقق هذا الشرط."
    if k0 == "rel":
        q = f"عيّن الثنائيات $(x;y)$ حلول المعادلة {E} التي تحقق: ${F}={ga}$."
        t = f"الحلول التي تحقق ${F}={ga}$"
        if not m:
            return t, its + [("ok", allq if r == ga else no)], q, "all" if r == ga else []
        its += [("text", "إذن:"), ("math", rows(([f"{k_(m, r)}={ga}"] if r else []) + [f"{lin((m, 'k'))}={ga - r}"]))]
        if (ga - r) % m:
            return t, its + [("ok", f"${abs(m)}$ لا يقسم ${ga - r}$، {no}")], q, []
        k = (ga - r) // m
        p = (P * k + x0, Q * k + y0)
        return t, its + [("text", f"إذن $k={k}$، والثنائية الوحيدة هي:"), ("result", pair(*p))], q, [p]
    if k0 == "abs":
        if K is None or K < 0:
            raise Bad("اكتب $K$ عددًا طبيعيًا.")
        q = rf"عيّن الثنائيات $(x;y)$ حلول المعادلة {E} التي تحقق: $|{F}|\leqslant {K}$."
        t = rf"الحلول التي تحقق $|{F}|\leqslant {K}$"
        if not m:
            return t, its + [("ok", allq if abs(r) <= K else no)], q, "all" if abs(r) <= K else []
        lo, hi = (-K - r, K - r) if m > 0 else (K - r, -K - r)            # over m
        ks = list(range(-(-lo // m) if m > 0 else -(-lo // m), hi // m + 1))
        ls = [rf"-{K}&\leqslant {k_(m, r)}\leqslant {K}" if K else f"{k_(m, r)}&=0"]
        if K and r:
            ls.append(rf"{-K - r}&\leqslant {lin((m, 'k'))}\leqslant {K - r}")
        if m != 1:
            ls.append(rf"{_q(lo, m)}&\leqslant k\leqslant {_q(hi, m)}" if K else f"k&={_q(lo, m)}")
        x, ps = _pairs(P, x0, Q, y0, ks)
        return t, its + [("text", "إذن:"), ("math", al(ls, "8pt")), ("text", "و $k$ عدد صحيح، إذن " + _kin(ks))] + x, q, ps
    if not K or K < 2:
        raise Bad("اكتب الترديد $m$ (عددًا طبيعيًا أكبر من 1).")
    C = cg(F, ga, K)
    q = f"عيّن الثنائيات $(x;y)$ حلول المعادلة {E} التي تحقق: ${C}$."
    t = f"الحلول التي تحقق ${C}$"
    if not m:
        ok = (ga - r) % K == 0
        return t, its + [("ok", allq if ok else no)], q, "all" if ok else []
    its += [("text", "إذن:"), ("math", rows(([cg(k_(m, r), ga, K)] if r else []) + [cg(lin((m, "k")), ga - r, K)]))]
    x, R = lincong(m, ga - r, K, "k")
    its += x
    if R is None:
        return t, its + [("ok", no)], q, []
    if R == ():
        return t, its + [("ok", "إذن " + allq)], q, "all"
    r1, n1 = R
    its += [("text", f"إذن $k={k_(n1, r1, 'n')}$ حيث $n\\in\\mathbb{{Z}}$، ومنه:"), ("result", sol(P * n1, P * r1 + x0, Q * n1, Q * r1 + y0, "n"))]
    return t, its, q, (r1, n1)


def _sub(a, X, b, Y, g=0):
    o = ""
    for c, v in ((a, X), (b, Y)):
        if c:
            w = f"({v})" if (c != 1 and (len(v) > 1)) or o and v[0] == "-" else v
            o += ("-" if c < 0 else "+" if o else "") + (str(abs(c)) if abs(c) != 1 else "") + w
    return o + (f"{g:+d}" if g else "")


def _both(P, x0, Q, y0, v):
    """v divides P k + x0 and Q k + y0 -> items, the remainder of k modulo v"""
    s = next(i for i in range(v) if (P * i + x0) % v == 0 and (Q * i + y0) % v == 0)
    for u, p, r, w, wt in (("x", P, x0, "y", k_(Q, y0)), ("y", Q, y0, "x", k_(P, x0))):
        if math.gcd(p, v) == 1:
            its, _ = lincong(p, -r, v, "k")
            a, b = cg(k_(p, r), 0, v), cg(lin((p, "k")), -r, v)
            return [("text", f"${v}$ يقسم ${u}$ يعني ${a}$" + (f"، أي ${b}$." if a != b else "."))] + its + [("text", f"إذن ${cg('k', s, v)}$، وعندئذ ${cg(wt, 0, v)}$ أيضًا، أي ${v}$ يقسم ${w}$.")], s
    return [("text", f"نبحث بين البواقي بترديد ${v}$ عن $k$ الذي يجعل $x$ و $y$ معًا من مضاعفات ${v}$، فنجد ${cg('k', s, v)}$ فقط.")], s


def _mg(P, x0, Q, y0, d, m, its, dv):
    if not d or not m or d < 1 or m < 1:
        raise Bad("اكتب قيمتي PGCD و PPCM.")
    q = f"نضع $d={G('x', 'y')}$ و $m={M('x', 'y')}$. عيّن القيم الممكنة للعدد $d$، ثم عيّن الثنائيات $(x;y)$ حلول المعادلة {E} حيث $d={d}$ و $m={m}$."
    t = f"الثنائيات التي من أجلها $d={d}$ و $m={m}$"
    if d not in dv or m % d:
        return t, its + [("ok", (f"${d}$ ليس من هذه القيم" if d not in dv else f"${d}$ لا يقسم ${m}$") + "، إذن لا توجد ثنائية.")], q, []
    T = d * m
    its += [("text", "نعلم أن $|xy|=dm$، إذن:"), ("math", rows([rf"|xy|={d}\times {m}={T}", f"|({k_(P, x0)})({k_(Q, y0)})|={T}"]))]
    ps = []
    for sg in (1, -1):
        a, b, c = P * Q, P * y0 + Q * x0, x0 * y0 - sg * T
        g = math.gcd(a, b, c) * (1 if a > 0 else -1)
        a, b, c = a // g, b // g, c // g
        dl = b * b - 4 * a * c
        rt = math.isqrt(dl) if dl >= 0 else -1
        its += [("text", f"**• الحالة $xy={sg * T}$:** بالنشر والتبسيط نجد:"), ("math", rows([lin((a, "k^2"), (b, "k"), (c, "")) + "=0", rf"\Delta={dl}"]))]
        ks = [] if dl < 0 or rt * rt != dl else sorted({(-b + e * rt) // (2 * a) for e in (1, -1) if (-b + e * rt) % (2 * a) == 0})
        if dl < 0:
            its.append(("text", r"$\Delta<0$: لا توجد حلول."))
        elif not ks:
            its.append(("text", (rf"$\sqrt{{\Delta}}={rt}$، لكن الحلين ليسا عددين صحيحين." if rt * rt == dl else rf"$\Delta$ ليس مربعًا تامًّا ($ {rt}^2<\Delta<{rt + 1}^2$): لا يوجد حل صحيح.".replace("$ ", "$"))))
        else:
            its.append(("text", rf"$\sqrt{{\Delta}}={rt}$، والحلول الصحيحة: " + listed([f"k={k}" for k in ks]) + "."))
        for k in ks:
            x, y = P * k + x0, Q * k + y0
            ok = math.gcd(x, y) == d
            its.append(("text", f"من أجل $k={k}$: $(x;y)=({x};{y})$ و ${G(x, y)}={math.gcd(x, y)}$، " + ("مقبول." if ok else "مرفوض.")))
            if ok:
                ps.append((x, y))
    return t, its + ([("text", "إذن:")] + some([f"(x;y)={pair(*p)}" for p in ps]) if ps else [("ok", "إذن لا توجد ثنائية تحقق الشرطين.")]), q, ps


# ================================================================== powers modulo m
class Pw:
    """b^(p n + q), b a numeric tree"""
    def __init__(s, b, p, q, ex):
        s.b, s.p, s.q, s.ex = b, p, q, ex


def _linear(nd):
    """exponent -> (p, q) when it is p n + q, p and q natural"""
    if not has(nd):
        return 0, None
    v = [exact(nd, i) for i in range(4)]
    if v[2] - 2 * v[1] + v[0] or v[3] - 2 * v[2] + v[1]:
        raise Bad("الأس يجب أن يكون من الشكل $pn+q$.")
    if v[0] < 0 or v[1] < v[0]:
        raise Bad("الأس يجب أن يكون عددًا طبيعيًا من أجل كل $n$: اكتبه $pn+q$ مع $p$ و $q$ طبيعيين.")
    return v[1] - v[0], v[0]


def expand(nd):
    """-> [(coefficient, [Pw], degree of n)]"""
    k = nd[0]
    if k == "i":
        return [(nd[1], [], 0)]
    if k == "v":
        return [(1, [], 1)]
    if k == "+":
        return [(s * c, w, d) for s, q in nd[1] for c, w, d in expand(q)]
    if k == "*":
        out = [(1, [], 0)]
        for q in nd[1]:
            e = expand(q)
            out = [(a * c, w + z, d + f) for a, w, d in out for c, z, f in e]
            if len(out) > 30:
                raise Bad("عبارة طويلة جدًا.")
        return out
    b, e = nd[1], nd[2]
    if has(b):
        if has(e):
            raise Bad("عبارة فيها $n$ في الأساس والأس معًا: خارج البرنامج.")
        if size(e) > 2 or exact(e) > 4:
            raise Bad("أس كبير للمتغير $n$.")
        return expand(("*", [b] * exact(e))) if exact(e) else [(1, [], 0)]
    p, q = _linear(e)
    if not p:
        if size(e) > 20000:
            raise Bad("الأس كبير جدًا.")
        if size(nd) < 5:
            return [(exact(nd), [], 0)]
    return [(1, [Pw(b, p, q, e)], 0)]


def _cgchain(l, mids, r, m):
    """l = mid = r [m], cut on several lines"""
    L = []
    for q in list(map(str, mids)) + [str(r)]:
        if q != (L[-1] if L else l):
            L.append(q)
    if not L:
        L = [str(r)]
    one = l + "".join(r"\equiv " + q for q in L) + rf"\,[{m}]"
    if width(one) <= MAX:
        return one
    end = lambda i: rf"\,[{m}]" if i == len(L) - 1 else ""
    if width(l) > 11 or any(width(q) > MAX - 5 - width(l) for q in L):
        return al([f"&{l}"] + [rf"&\equiv {q}{end(i)}" for i, q in enumerate(L)])
    return al([(l if i == 0 else "") + rf"&\equiv {q}{end(i)}" for i, q in enumerate(L)])


def residue(nd, m, its):
    """items that reduce a numeric tree modulo m -> remainder"""
    if nd[0] == "i":
        v = nd[1]
        if v >= m:
            its += [("text", rf"${v}={m}\times {v // m}{'+' + str(v % m) if v % m else ''}$، إذن ${cg(v, v % m, m)}$" + (f"، أي ${cg(v, -1, m)}$" if v % m == m - 1 and m > 2 else "") + ".")]
        return v % m
    return number(nd, m, its)


def number(nd, m, its):
    """numeric tree without n: its remainder modulo m, step by step"""
    T = expand(nd)
    big = [w for _, ws, _ in T for w in ws]
    vs = iter([_big(w, m, its) for w in big])
    r = mod(nd, m)
    if len(T) == 1 and T[0][0] == 1 and len(big) == 1:
        return r
    o = ""
    for c, ws, _ in T:
        a = [str(abs(c) % m if abs(c) >= m else abs(c))] if abs(c) != 1 or not ws else []
        o += ("-" if c < 0 else "+" if o else "") + r"\times ".join(a + [str(next(vs)) for _ in ws])
    its += [("text", "بالتعويض نجد:" if big else "بترديد ${}$:".format(m)), ("math", _cgchain(tex(nd), [o], r, m))]
    return r


def powers(r, m, t, p):
    """r^1, r^2 ... until the cycle closes"""
    ls, v = [], 1 % m
    for i in range(1, t + p + 1):
        v = v * r % m
        ls.append(rf"{r}^{{{i}}}\equiv {v}")
    return rows(ls, r"\;,\;", MAX - 4)


def _long(r, m, p):
    return Bad(f"دور بواقي ${r}^n$ على ${m}$ طويل جدًا ({p}): خذ ترديدًا أصغر.")


def _big(w, m, its):
    """b^e, a number: items, remainder"""
    b, e = tex(w.b), tex(w.ex)
    B = b if w.b[0] == "i" else rf"\left({b}\right)"
    L = f"{B}^{{{e}}}"
    its.append(("text", f"**• باقي ${L}$ على ${m}$:**"))
    r = residue(w.b, m, its)
    if w.b[0] != "i" and r > 1:
        its.append(("text", f"إذن يكفي باقي ${r}^{{{e}}}$ على ${m}$."))
    X = exact(w.ex)
    res = pow(r, X, m)
    if r in (0, 1):
        its.append(("math", _cgchain(L, [f"{r}^{{{e}}}"], res, m)))
        return res
    if r == m - 1:
        its += [("text", f"الأس ${e}$ عدد " + ("زوجي" if X % 2 == 0 else "فردي") + "، إذن:"), ("math", _cgchain(L, [f"(-1)^{{{e}}}"] + ([] if X % 2 == 0 else ["-1"]), res, m))]
        return res
    t, p = period(r, m)
    if t + p > 40:
        raise _long(r, m, p)
    if X <= 4 and r ** X < 10 ** 6:
        its.append(("math", _cgchain(L, [f"{r}^{{{X}}}", r ** X], res, m)))
        return res
    its += [("text", f"نحسب قوى ${r}$ بترديد ${m}$:"), ("math", powers(r, m, t, p))]
    if not t and w.ex[0] == "i":
        q, s = divmod(X, p)
        its += [("text", rf"إذن ${cg(f'{r}^{{{p}}}', 1, m)}$، و ${X}={p}\times {q}{'+' + str(s) if s else ''}$، ومنه:" if p > 1 else "ومنه:")]
        its.append(("math", _cgchain(L, [rf"\left({r}^{{{p}}}\right)^{{{q}}}" + (rf"\times {r}^{{{s}}}" if s > 1 else rf"\times {r}" if s else ""), "1" + (rf"\times {r ** s % m}" if s else "")], res, m)))
        return res
    if not t:
        its.append(("text", f"إذن ${cg(f'{r}^{{{p}}}', 1, m)}$: البواقي دورية ودورها ${p}$، ويكفي باقي الأس ${e}$ على ${p}$."))
        s = number(w.ex, p, its)
        x = f"{p}k{'+' + str(s) if s else ''}"
        its += [("text", f"أي ${e}={x}$ حيث $k\\in\\mathbb{{N}}$، ومنه:"), ("math", _cgchain(L, [f"{r}^{{{x}}}"] + ([f"{r}^{{{s}}}"] if s > 1 else []), res, m))]
        return res
    z = X % p
    s = z if z >= t else z + p * -(-(t - z) // p)
    its.append(("text", f"${r}$ و ${m}$ ليسا أوليين فيما بينهما، فلا نجد الباقي $1$، لكن البواقي تتكرر ابتداءً من الأس ${t}$ ودورها ${p}$."))
    if p > 1:
        its.append(("text", f"${cg(e, s, p)}$ و ${s}\\geqslant {t}$، إذن:"))
    its.append(("math", _cgchain(L, [f"{r}^{{{e}}}", f"{r}^{{{s}}}"], res, m)))
    return res


def _fam(w, m, its):
    """b^(p n + q) = c^n * s modulo m -> (c, s)"""
    b, e = tex(w.b), tex(w.ex)
    B = b if w.b[0] == "i" else rf"\left({b}\right)"
    r = residue(w.b, m, its)
    c, s = pow(r, w.p, m), pow(r, w.q, m)
    L = f"{B}^{{{e}}}"
    if w.p == 1 and w.q == 0:
        if b != str(r):
            its.append(("math", cg(L, f"{r}^{{n}}", m)))
        return c, s
    A = rf"\left({r}^{{{w.p}}}\right)^{{n}}" if w.p > 1 else f"{r}^{{n}}"
    if not c:
        if s:
            its.append(("text", r"من أجل $n\geqslant 1$:"))
        its.append(("math", _cgchain(L, [f"{r}^{{{e}}}"], 0, m)))
        return c, s
    mid = [f"{r}^{{{e}}}", A + (rf"\times {r}^{{{w.q}}}" if w.q > 1 else rf"\times {r}" if w.q else "")]
    end = str(s) if c == 1 else (rf"{s}\times " if s != 1 else "") + f"{c}^{{n}}"
    its.append(("math", _cgchain(L, mid, end, m)))
    return c, s


def _class(b, j, t=0):
    """first column of a table of cases; j = first value of the class (j >= t)"""
    return f"${k_(b, j)}$" if b > 1 else "$n$" if not t else rf"$n\geqslant {t}$"


def _cycle(c, m):
    """study of c^n modulo m"""
    if c in (0, 1):
        return [("text", f"${c}^n={c}$ من أجل كل عدد طبيعي $n$" + (" غير معدوم" if not c else "") + ".")]
    t, p = period(c, m)
    if t + p > 40:
        raise _long(c, m, p)
    its = [("text", f"نحسب بواقي القوى المتتابعة للعدد ${c}$ بترديد ${m}$:"), ("math", powers(c, m, t, p))]
    R = [["$n$", f"${c}^n$ بترديد ${m}$"]] + [[f"${i}$", f"${pow(c, i, m)}$"] for i in range(t)]
    R += [[_class(p, j, t), f"${pow(c, j, m)}$"] for j in range(t, t + p)]
    if not t:
        its += [("text", f"${cg(f'{c}^{{{p}}}', 1, m)}$، إذن من أجل كل عدد طبيعي $k$: ${cg(f'{c}^{{{p}k}}', 1, m)}$، فالبواقي دورية ودورها ${p}$:")]
    else:
        its += [("text", f"${cg(f'{c}^{{{t + p}}}', f'{c}^{{{t}}}', m)}$، إذن البواقي دورية ودورها ${p}$ ابتداءً من $n={t}$:")]
    return its + [("table", R)]


def ptx(c, v="n"):
    return lin(*[(c[d], (v if d == 1 else f"{v}^{{{d}}}") if d else "") for d in range(len(c) - 1, -1, -1)])


def _simp(K):
    """A_n written with small coefficients"""
    o = ""
    for c in sorted((c for c in K if c > 1), reverse=True):
        k = sum(1 for v in K[c] if v)
        p = ptx(K[c])
        o += ("+" if o else "") + ("" if p == "1" else (f"({p})" if k > 1 else p) + r"\times ") + f"{c}^{{n}}"
    if 1 in K:
        o += ("+" if o else "") + ptx(K[1])
    return o or "0"


def analyse_mod(E_, m, r=None, extra=None):
    """E_: tree; r: wanted remainder; extra = (s, q): n = s [q]"""
    if m < 2:
        raise Bad("الترديد عدد طبيعي أكبر من 1.")
    if m > 400:
        raise Bad("الترديد كبير: خذ عددًا أصغر من 400.")
    t = tex(E_)
    if width(t) > 46:
        raise Bad("عبارة طويلة جدًا.")
    if not has(E_):
        return _number(E_, m, r, t)
    T = expand(E_)
    if max(d for _, _, d in T) > 4:
        raise Bad("درجة كثير الحدود كبيرة.")
    w0 = T[0][1][0] if len(T) == 1 and len(T[0][1]) == 1 and T[0][0] == 1 and not T[0][2] else None
    bare = bool(w0 and w0.p == 1 and w0.q == 0 and w0.b[0] == "i")
    s = Sol("$n$ عدد طبيعي.") if bare else Sol(*_let("نضع من أجل كل عدد طبيعي $n$", "A_n", E_, t))
    name = t if bare else "A_n"
    # every power -> c^n * s
    red, K, mixed, seen, raw, many, zero = [], {}, False, set(), "", False, False
    for c0, ws, d in T:
        c, k = 1, c0
        for w in ws:
            z = []
            if w.p:
                u, v = _fam(w, m, z)
                c, k = c * u % m, k * v
            else:
                k *= _big(w, m, z)
            key = (tex(w.b), tex(w.ex))
            if key not in seen:
                red += z
            seen.add(key)
        many |= K.get(c, [0] * 5)[d] != 0 or not 0 <= k < m
        K.setdefault(c, [0] * 5)[d] += k
        u = abs(k) % m if abs(k) >= m else abs(k)
        if not u or not c:                         # a base that m divides: 0 from n = 1
            zero |= bool(u)
            continue
        v = r"\times ".join(([str(u)] if u != 1 or c == 1 and not d else []) + ([f"{c}^{{n}}"] if c != 1 else [])) + (("n" if d == 1 else f"n^{{{d}}}") if d else "")
        raw += ("-" if k < 0 else "+" if raw else "") + v
        mixed |= d > 0 and c != 1
    K = {c: [v % m for v in p] for c, p in K.items() if any(v % m for v in p)}
    cs = sorted(c for c in K if c != 1)
    tp = {c: period(c, m) for c in cs}
    t0, P = max([tp[c][0] for c in cs] + [0]), math.lcm(1, *[tp[c][1] for c in cs])
    poly = K.get(1, [0] * 5)
    deg = max([d for d in range(5) if poly[d]] + [0])
    f = lambda i: mod(E_, m, i)
    bases = sorted({c for c in (pow(mod(w.b, m), w.p, m) for _, ws, _ in T for w in ws if w.p) if c > 1})
    # ---- free: first values and the wheel
    s.free = [("القيم الأولى", [("text", f"باقي قسمة {f'${t}$' if width(t) < 30 else 'العبارة'} على ${m}$ من أجل القيم الأولى لـ $n$:"), ("table", [["$n$", "الباقي"]] + [[f"${i}$", f"${f(i)}$"] for i in range(min(7, max(4, t0 + P)))])])]
    if bases:
        c = bases[0]
        a, b = period(c, m)
        if a + b <= 18 and a < 4:
            s.free.append(("دورة البواقي", [("text", f"بواقي ${c}^n$ بترديد ${m}$: نضرب كل مرة في ${c}$."), ("svg", D.wheel([pow(c, i, m) for i in range(a + b)], a, c))]))
    # ---- 1. the powers
    if bare:
        c = mod(w0.b, m)
        s.add(f"بواقي ${t}$ على ${m}$", red + _cycle(c, m), "p", f"ادرس حسب قيم العدد الطبيعي $n$ بواقي القسمة الإقليدية للعدد ${t}$ على ${m}$.")
    else:
        for c in bases:
            s.add(f"بواقي ${c}^n$ على ${m}$", _cycle(c, m), "p", f"${c}^n$" + ("." if len(bases) == 1 else ""), f"ادرس حسب قيم العدد الطبيعي $n$ بواقي القسمة الإقليدية على ${m}$ لكل من العددين:" if len(bases) == 2 else f"ادرس حسب قيم العدد الطبيعي $n$ بواقي القسمة الإقليدية على ${m}$ لكل من الأعداد:",
                  f"ادرس حسب قيم العدد الطبيعي $n$ بواقي القسمة الإقليدية على ${m}$ للعدد")
        sm = _simp(K)
        if red or many:
            every = "كل عدد طبيعي $n$" + (" غير معدوم" if zero else "")
            s.add(f"تبسيط $A_n$ بترديد ${m}$", red + [("text", "بالتعويض في $A_n$ واختزال المعاملات" + (r"، من أجل $n\geqslant 1$:" if zero else ":")), ("math", _cgchain("A_n", [raw or "0"], sm, m))], "s", f"بيّن أنه من أجل {every}: ${cg('A_n', sm, m)}$.")
    s.data.update(f=f, t0=t0)
    nopoly = not deg and not mixed
    L = P if nopoly else lcm(P, m)
    R = None if r is None else r % m
    at = lambda i, l: next(x for x in range(t0, t0 + l) if x % l == i)
    # ---- 2. the remainders of A_n in a table, then the values of n
    if nopoly or r is None:
        if L + t0 > 32:
            raise Bad("عدد الحالات كبير جدًا: خذ ترديدًا أصغر" + ("، أو اكتب الباقي المطلوب $r$." if not nopoly and m < 37 else "."))
        vals = {i: f(at(i, L)) for i in range(L)}
        one = set(vals.values()) | {f(i) for i in range(t0)}
        wide = [c for c in cs if c] if nopoly and 1 < len([c for c in cs if c]) < 4 else []
        H = [["$n$"] + [f"${c}^n$" for c in wide] + [f"${name}$" if wide else f"${name}$ بترديد ${m}$"]]
        for i in range(t0):
            H.append([f"${i}$"] + [f"${pow(c, i, m)}$" for c in wide] + [f"${f(i)}$"])
        for j in range(t0, t0 + L):
            H.append([_class(L, j, t0)] + [f"${pow(c, j, m)}$" for c in wide] + [f"${f(j)}$"])
        tab = [("text", f"${L}$ مضاعف مشترك لأدوار البواقي، فنميز حالات $n$ بترديد ${L}$:" if (len(cs) > 1 or not nopoly) and L > 1 else "نعوّض كل قوة بباقيها:"), ("table", H)] if cs or not nopoly else [("text", f"من أجل كل عدد طبيعي $n$: ${cg(name, f(0), m)}$.")]
        if len(one) == 1 and not bare and not (extra and R in one):
            v = f(0)
            end = f"إذن من أجل كل عدد طبيعي $n$: ${cg(name, v, m)}$" + (f"، أي أن ${name}$ يقبل القسمة على ${m}$." if not v else ".")
            q = f"بيّن أنه من أجل كل عدد طبيعي $n$، " + (f"العدد ${name}$ يقبل القسمة على ${m}$." if not v else f"باقي القسمة الإقليدية للعدد ${name}$ على ${m}$ هو ${v}$.")
            s.data["S"] = ([], [0] if R in (None, v) else [], 1)
            if R is not None and R != v:
                end += f" ولا توجد قيمة لـ $n$ تحقق ${cg(name, R, m)}$."
                q = _qv(name, R, m, extra)
            s.add(f"بواقي $A_n$ على ${m}$", tab + [("ok", end)], "r", q)
            return s.out()
        if not bare:
            s.add(f"بواقي $A_n$ على ${m}$", tab, "r", f"استنتج حسب قيم العدد الطبيعي $n$ بواقي القسمة الإقليدية للعدد $A_n$ على ${m}$.")
        if r is not None:
            its = [("text", f"نبحث في الجدول عن الحالات التي يكون فيها الباقي ${R}$." if len(tab) > 1 else "هذه الموافقة " + ("محققة" if R in one else "غير محققة") + " مهما كان العدد الطبيعي $n$.")]
            _answer(s, its, [i for i in range(t0) if f(i) == R], [i for i in vals if vals[i] == R], L, name, R, m, extra, t0)
        return s.out()
    # ---- polynomial part: cases of the powers, then n modulo m
    if m > 36 or mixed and L > 36 or P > 24:
        raise Bad("عدد الحالات كبير جدًا: خذ ترديدًا أصغر.")
    if mixed:
        its = [("text", f"البواقي دورية ودورها ${L}$ (مضاعف مشترك لـ ${P}$ و ${m}$)، فنحسب:"), ("table", [["$n$", f"$A_n$ بترديد ${m}$"]] + [[f"${i}$", f"${f(i)}$"] for i in range(t0)] + [[_class(L, j, t0), f"${f(j)}$"] for j in range(t0, t0 + L)])]
        _answer(s, its, [i for i in range(t0) if f(i) == R], [i for i in range(L) if f(at(i, L)) == R], L, name, R, m, extra, t0)
        return s.out()
    pt = ptx([0] + poly[1:])
    g = lambda i: sum(c * i ** d for d, c in enumerate(poly) if d) % m
    const = {i: (f(at(i, P)) - g(at(i, P))) % m for i in range(P)}
    fits = [i for i in range(P) if not extra or (i - extra[0]) % math.gcd(P, extra[1]) == 0]
    its, S = [], set()
    if extra and len(fits) < P and extra[1] != P:
        its += [("text", f"الشرط ${cg('n', extra[0] % extra[1], extra[1])}$ يعطي " + " أو ".join(f"${cg('n', i, P)}$" for i in fits) + ".")]
    direct = deg == 1 and len(fits) == 1
    if direct:
        z, sl = lincong(poly[1], (R - const[fits[0]]) % m, m, "n")
    else:
        its += [("text", f"نحسب بواقي ${pt}$ بترديد ${m}$ حسب باقي $n$:"), ("table", [[f"$n$ بترديد ${m}$", f"${pt}$"]] + [[f"${i}$", f"${g(i)}$"] for i in range(m)])]
    for i in fits:
        W = (R - const[i]) % m
        head = f"• من أجل ${cg('n', i, P)}$: " if P > 1 else ""
        its.append(("text", head + (f"${cg(name, f'{pt}+{const[i]}', m)}$، إذن " if const[i] else "") + f"${cg(name, R, m)}$ تكافئ ${cg(pt, W, m)}$."))
        if direct:
            its += z
        rs = [x for x in range(m) if g(x) == W]
        if not rs:
            its.append(("text", "لا توجد حلول في هذه الحالة."))
            continue
        cl, mm = shrink(rs, m)
        got = [x for x in range(L) if x % P == i and g(x) == W]
        S |= set(got)
        u = "أي " + " أو ".join(f"${cg('n', x, mm)}$" for x in cl) if mm > 1 else "وهذا محقق دائمًا"
        if P > 1 and mm > 1:
            if got:
                a, b = shrink(got, L)
                u += f"، ومع ${cg('n', i, P)}$ نجد: " + " أو ".join(f"${cg('n', x, b)}$" for x in a)
            else:
                u += f"، وهذا غير ممكن مع ${cg('n', i, P)}$"
        its.append(("text", u + "."))
    _answer(s, its, [i for i in range(t0) if f(i) == R], sorted(S), L, name, R, m, extra, t0)
    return s.out()


def _qv(name, R, m, extra):
    c = cg(name, R, m)
    if extra:
        return rf"عيّن الأعداد الطبيعية $n$ التي تحقق: ${cg('n', extra[0], extra[1])}$ و ${c}$."
    return f"عيّن قيم العدد الطبيعي $n$ التي من أجلها يقبل العدد ${name}$ القسمة على ${m}$." if not R else f"عيّن قيم العدد الطبيعي $n$ التي من أجلها يكون: ${c}$."


def _answer(s, its, alone, S, L, name, R, m, extra, t0):
    """alone: values of n under t0; S: classes modulo L for n >= t0; then the extra condition"""
    S = set(S)
    if extra:
        e, q = extra[0] % extra[1], extra[1]
        L2 = lcm(L, q)
        if S and any(x % math.gcd(L, q) != e % math.gcd(L, q) for x in S) or S and L2 > L:
            a, b = shrink(S, L)
            if b > 1 and len(a) < 7:
                its.append(("text", f"إذن ${cg(name, R, m)}$ تكافئ: " + " أو ".join(f"${cg('n', x, b)}$" for x in a) + "."))
            S2 = {x for x in range(L2) if x % L in S and x % q == e}
            its.append(("text", f"ونضيف الشرط ${cg('n', e, q)}$" + (f". المضاعف المشترك الأصغر للعددين ${b}$ و ${q}$ هو ${lcm(b, q)}$، فالقيم التي تحقق الشرطين معًا تتكرر كل ${lcm(b, q)}$" + (f"، وأصغرها $n={min(S2)}$." if S2 else ".") if b > 1 and S2 else "." if S2 else "، وهو لا يتحقق مع أي حالة منها.")))
            S = S2
        else:
            S = {x for x in range(L2) if x % L in S and x % q == e}
        alone = [i for i in alone if i % q == e]
        L = L2
    s.data["S"] = (alone, sorted(S), L)
    a, b = shrink(S, L) if S else ([], 1)
    if not S and not alone:
        its.append(("ok", "إذن لا توجد قيمة لـ $n$ تحقق المطلوب."))
    elif S and b == 1 and len(alone) == t0:
        its.append(("ok", "إذن كل عدد طبيعي $n$ يحقق المطلوب."))
    else:
        bad = any(i % b in a and i not in alone for i in range(t0)) if S else False      # a class that would also give a wrong small value
        lo = [x if x >= t0 or not bad else x + b * -(-(t0 - x) // b) for x in a]
        ls = [f"n={x}" for x in alone if not S or bad or x % b not in a]
        rs = [f"n={k_(b, x)}" if b > 1 else rf"n\geqslant {t0}" for x in lo]
        if len(rs) > 16:
            raise Bad("عدد الحلول كبير جدًا: خذ ترديدًا أصغر.")
        its += [("text", "إذن القيم المطلوبة هي:"), ("result", rows(ls + rs + ([rf"({KN})"] if rs and b > 1 else [])))]
    s.add("قيم $n$ المطلوبة", its, "v", _qv(name, R, m, extra))


def _number(nd, m, r, t):
    s = Sol(*_let("نعتبر العدد", "A", nd, t))
    big = [w for _, ws, _ in expand(nd) for w in ws]
    if not big:
        raise Bad("هذا عدد صغير: اكتب قوة كبيرة مثل $1945^{2023}$، أو عبارة فيها $n$.")
    its, fr, seen = [], [], set()
    res = number(nd, m, its)
    for w in big:
        c = mod(w.b, m)
        a, b = period(c, m)
        if c > 1 and a + b <= 18 and a < 4 and len(seen) < 2 and c not in seen:
            seen.add(c)
            fr += [("text", f"بواقي ${c}^n$ بترديد ${m}$: نضرب كل مرة في ${c}$."), ("svg", D.wheel([pow(c, i, m) for i in range(a + b)], a, c))]
    s.free = [("دورة البواقي", fr)] if fr else [("اختزال الأساس", [("text", f"بترديد ${m}$: " + "، ".join(f"${cg(tex(w.b), mod(w.b, m), m)}$" for w in big) + ".")])]
    R = None if r is None else r % m
    its += [("text", f"إذن باقي القسمة الإقليدية للعدد $A$ على ${m}$ هو:"), ("result", str(res))] + ([("ok", f"أي أن $A$ يقبل القسمة على ${m}$.")] if not res else [])
    q = f"عيّن باقي القسمة الإقليدية للعدد $A$ على ${m}$."
    if R == res:
        q = f"بيّن أن العدد $A$ يقبل القسمة على ${m}$." if R == 0 else f"بيّن أن ${cg('A', R, m)}$."
    elif R is not None:
        q = f"هل ${cg('A', R, m)}$؟ علّل."
        its.append(("ok", f"إذن ${cg('A', R, m)}$ غير صحيحة."))
    s.add(f"باقي $A$ على ${m}$", its, "a", q)
    s.data["res"] = res
    return s.out()


# ================================================================== P(x) = Q(x) [n]
def _pm(a, b):
    o = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            o[i + j] += x * y
    return o


def poly(nd):
    """tree -> coefficients (degree <= 6)"""
    k = nd[0]
    if k == "i":
        return [nd[1]]
    if k == "v":
        return [0, 1]
    if k == "+":
        out = [0]
        for s, q in nd[1]:
            p = poly(q)
            out += [0] * (len(p) - len(out))
            for i, c in enumerate(p):
                out[i] += s * c
    elif k == "*":
        out = [1]
        for q in nd[1]:
            out = _pm(out, poly(q))
    else:
        if has(nd[2]):
            raise Bad("هنا كثيرات حدود فقط: المتغير لا يكون في الأس.")
        if size(nd[2]) > 2 and has(nd[1]) or not has(nd) and size(nd) > 9 or has(nd[1]) and exact(nd[2]) > 6:
            raise Bad("أس كبير جدًا.")
        out = [1]
        if not has(nd):
            return [exact(nd)]
        for _ in range(exact(nd[2])):
            out = _pm(out, poly(nd[1]))
    while len(out) > 1 and not out[-1]:
        out.pop()
    if len(out) > 7:
        raise Bad("الدرجة كبيرة: 6 على الأكثر.")
    return out


def analyse_cong(P, Q, n, below=None):
    """P(x) = Q(x) [n], trees in x"""
    if n < 2:
        raise Bad("الترديد عدد طبيعي أكبر من 1.")
    if n > 10 ** 6:
        raise Bad("الترديد كبير جدًا.")
    a, b = poly(P), poly(Q)
    c = [(a[i] if i < len(a) else 0) - (b[i] if i < len(b) else 0) for i in range(max(len(a), len(b)))]
    while len(c) > 1 and not c[-1]:
        c.pop()
    if len(c) < 2:
        raise Bad("اكتب المجهول $x$ في العبارة.")
    e0 = cg(tex(P, "x"), tex(Q, "x"), n)
    s = Sol(f"نعتبر في $\\mathbb{{Z}}$ المعادلة: ${e0}$.")
    if len(c) == 2:
        its, e1 = [], cg(lin((c[1], "x")), -c[0], n)
        if e1 != e0:
            its += [("text", "ننقل الحدود لنعزل المجهول:"), ("math", e1)]
        d = math.gcd(c[1], n)
        ok = c[0] % d == 0
        s.free = [("هل تقبل حلولًا؟", ([("text", f"المعادلة تكافئ ${e1}$.")] if e1 != e0 else []) + [("text", f"${G(abs(c[1]), n)}={d}$ و ${d}$ " + ("يقسم" if ok else "لا يقسم") + f" ${-c[0]}$، إذن المعادلة " + ("تقبل حلولًا." if ok else "لا تقبل حلولًا."))])]
        z, R = lincong(c[1], -c[0], n)
        its += z
        S = [] if R is None else ([0], 1) if R == () else ([R[0]], R[1])
    else:
        if n > 24:
            raise Bad("نستعمل جدول البواقي: خذ ترديدًا أصغر من 25.")
        val = lambda p, x: sum(v * x ** d for d, v in enumerate(p)) % n
        T = [x for x in range(n) if val(c, x) == 0]
        ps = [d for d in range(2, len(a)) if a[d]]
        l, rt, vr = ptx(a, "x"), ptx(b, "x"), len(b) > 1
        sq = ps[0] if len(ps) == 1 and l != f"x^{{{ps[0]}}}" else 0
        its = [("text", f"نعوّض $x$ بالبواقي الممكنة بترديد ${n}$ ونحسب بواقي " + ("الطرفين:" if vr else "الطرف الأول:")),
               ("table", [["$x$"] + ([f"$x^{{{sq}}}$"] if sq else []) + [f"${l}$"] + ([f"${rt}$"] if vr else [])]
                + [[f"${x}$"] + ([f"${x ** sq % n}$"] if sq else []) + [f"${val(a, x)}$"] + ([f"${val(b, x)}$"] if vr else []) for x in range(n)])]
        if not vr and not 0 <= b[0] < n:
            its.append(("text", f"والطرف الثاني: ${cg(b[0], b[0] % n, n)}$."))
        w = "نجد الباقيين متساويين" if vr else f"نجد الباقي ${b[0] % n}$"
        its.append(("text", w + " من أجل: " + " أو ".join(f"${cg('x', x, n)}$" for x in T) + "." if T else "لا " + w + " في أي حالة."))
        s.free = [("تجربة القيم الأولى", [("table", [["$x$", f"${l}$ بترديد ${n}$"]] + [[f"${x}$", f"${val(a, x)}$"] for x in range(min(5, n))])])]
        S = shrink(T, n) if T else []
    if not S:
        its.append(("ok", "إذن المعادلة لا تقبل حلولًا في $\\mathbb{Z}$."))
    elif S[1] == 1:
        its.append(("ok", "إذن كل عدد صحيح $x$ حل للمعادلة."))
    else:
        its += [("text", "إذن حلول المعادلة هي:"), ("result", rows([f"x={k_(S[1], x)}" for x in S[0]] + [rf"({KZ})"]))]
    s.add("حل المعادلة", its, "a", "حل هذه المعادلة.")
    s.data["S"] = S
    if below and S:
        _below(s, S, below)
    return s.out()


def _below(s, S, B):
    L = [x for x in range(B) if x % S[1] in S[0]]
    if not L:
        its = [("ok", "لا يوجد حل طبيعي أصغر من هذا العدد.")]
    elif len(L) > 40:
        its = [("text", f"عددها ${len(L)}$، أصغرها ${L[0]}$ وأكبرها ${L[-1]}$.")]
    else:
        r = S[0][0]
        its = [("text", rf"الشرط $0\leqslant {k_(S[1], r)}<{B}$ " + (f"يعطي $k=0$ فقط." if len(L) == 1 else f"يعطي $k$ من $0$ إلى ${(B - 1 - r) // S[1]}$.") if len(S[0]) == 1 else "نعوّض $k$ بالأعداد الطبيعية المتتابعة:"), ("result", dset("S", L))]
    s.add(f"الحلول الطبيعية الأصغر من ${B}$", its, "b", f"عيّن الحلول الطبيعية الأصغر من ${B}$.")
    s.data["below"] = L


def analyse_sys(R, below=None):
    """x = r [m] for two or three pairs"""
    if len(R) < 2:
        raise Bad("اكتب موافقتين على الأقل.")
    if any(m < 2 for _, m in R):
        raise Bad("كل ترديد عدد طبيعي أكبر من 1.")
    cs = [cg("x", r, m) for r, m in R]
    s = Sol("نعتبر في $\\mathbb{Z}$ الجملة: " + " و ".join(f"${c}$" for c in cs) + ".")
    s.free = [("القيم الأولى لكل موافقة", [("text", f"${c}$: " + "، ".join(f"${r % m + m * i}$" for i in range(6)) + r"، $\ldots$") for c, (r, m) in zip(cs, R)] + [("text", "نبحث عن الأعداد المشتركة بين هذه القوائم.")])]
    r, m = R[0][0] % R[0][1], R[0][1]
    its = []
    if (r, m) != tuple(R[0]):
        its.append(("text", f"${cs[0]}$ تعني ${cg('x', r, m)}$."))
    for i, (r2, m2) in enumerate(R[1:]):
        v = "uvw"[i]
        e1, e2 = cg(k_(m, r, v), r2, m2), cg(lin((m, v)), r2 - r, m2)
        its += [("text", ("الموافقة الأولى تعني" if not i else "النتيجة السابقة تعني") + f" $x={k_(m, r, v)}$ حيث ${v}\\in\\mathbb{{Z}}$. نعوّض في الموافقة {'الثانية' if not i else 'الثالثة'}:"), ("math", rows([e1, e2] if e1 != e2 else [e1]))]
        z, S = lincong(m, r2 - r, m2, v)
        its += z
        if S is None:
            s.add("حل الجملة", its + [("ok", "إذن الجملة لا تقبل حلولًا.")], "a", "حل هذه الجملة.")
            s.data["S"] = []
            return s.out()
        a, b = S or (0, 1)
        x = k_(b, a)
        its += [("text", f"إذن ${v}={x}$ حيث $k\\in\\mathbb{{Z}}$، وبالتعويض:"), ("math", chain("x", (rf"{m}({x})" if len(x) > 1 else f"{m}{x}") + (f"{r:+d}" if r else ""), k_(m * b, m * a + r)))]
        r, m = (m * a + r) % (m * b), m * b
    its += [("text", "تحقق: " + "، ".join(f"${cg(r, q, p)}$" for q, p in R) + "."), ("text", "إذن حلول الجملة هي:"), ("result", rf"x={k_(m, r)}\quad({KZ})")]
    s.add("حل الجملة", its, "a", "حل هذه الجملة.")
    s.data["S"] = ([r], m)
    if below:
        _below(s, ([r], m), below)
    return s.out()
