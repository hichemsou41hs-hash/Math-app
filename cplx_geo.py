# -*- coding: utf-8 -*-
"""Complex numbers and geometry: triangle, quadrilateral, barycentre; sets of points; transformations (translation, homothety, rotation, direct similarity)."""
import cmath
import math
from fractions import Fraction as F

import cplx_draw as D
from arith_engine import Sol
from arith_num import Bad, al, rows
from cplx_engine import EASY, algebra, arg_items, join, node, short_ang, small, summed
from cplx_num import I, R, Z, Pol, ang, bar, br, cis, coef, cx, eit, ev, expo, has, norm, plus, rational, real, root, tex, trig, typed
from integ_tex import MAX, chain, width

SKY, GOLD, MUT = "#8FD6E8", "#F2C177", "#9FB3C4"
KZ = r"k\in\mathbb{Z}"
VEC = lambda t: rf"\overrightarrow{{{t}}}"


def guard(*L):
    if not all(small(z, 10 ** 5) for z in L):
        raise Bad("خذ أعدادًا أصغر.")


def given_items(names, L):
    """z_A = ..., z_B = ..."""
    return ("math", rows([f"z_{n}=" + tex(nd) + ("" if typed(nd, v) else "") for n, (nd, v) in zip(names, L)]))


def lin_tex(p, q, r):
    """p x + q y + r, reduced to whole numbers when possible, first coefficient positive"""
    c = [real(p), real(q), real(r)]
    f = [u.rat() for u in c]
    if None not in f:
        d = math.lcm(*[u.denominator for u in f])
        g = math.gcd(*[int(u * d) for u in f]) or 1
        k = R(F(d, g))
        c = [u * k for u in c]
    elif c[0] or c[1]:
        k = (c[0] or c[1]).inv()
        c = [u * k for u in c]
    if (c[0] or c[1]).sign() < 0:
        c = [-u for u in c]
    return plus(coef(Z(c[0]), "x") if c[0] else "", coef(Z(c[1]), "y") if c[1] else "", c[2].tex())


def diff(a, b):
    """z_B - z_A"""
    return f"z_{b}-z_{a}"


class Pts:
    """named points with their affixes"""
    def __init__(s, **k):
        s.z = k

    def __getitem__(s, n):
        return s.z[n]

    def d2(s, a, b):
        return (s.z[b] - s.z[a]).abs2()

    def length(s, a, b, dif=True):
        w = s.z[b] - s.z[a]
        return chain(f"{a}{b}", f"|{diff(a, b)}|" if dif else "", rf"|{w.tex()}|" if "frac" not in w.tex() else rf"\left|{w.tex()}\right|", root(w.abs2()))

    def ratio(s, v, p, q):
        """L = (z_q - z_v) / (z_p - z_v) -> items, value"""
        a, b = s.z[q] - s.z[v], s.z[p] - s.z[v]
        nm = rf"\frac{{{diff(v, q)}}}{{{diff(v, p)}}}"
        L = a / b
        its = [("math", rows([f"{diff(v, q)}={a.tex()}", f"{diff(v, p)}={b.tex()}"]))]
        w = algebra(("/", node(a), node(b)), nm)
        return its + w, L, nm


def eq_center(P, names):
    """centre of the circle through three points: 2 (xB-xA) x + 2 (yB-yA) y = |zB|^2 - |zA|^2 ..."""
    a, b, c = names
    E = []
    for p, q in ((a, b), (a, c)):
        u = P[q] - P[p]
        E.append((u.x * 2, u.y * 2, P[q].abs2() - P[p].abs2()))
    d = E[0][0] * E[1][1] - E[0][1] * E[1][0]
    x, y = (E[0][2] * E[1][1] - E[0][1] * E[1][2]) / d, (E[0][0] * E[1][2] - E[0][2] * E[1][0]) / d
    return Z(x, y), [plus(coef(Z(p), "x") if p else "", coef(Z(q), "y") if q else "") + "=" + r.tex() for p, q, r in E]


def circle_items(P, names):
    """centre and radius of the circle round a triangle -> items, centre, radius^2"""
    a, b, c = names
    n2 = [P[q].abs2() for q in names]
    if n2[0] == n2[1] == n2[2]:
        r = root(n2[0])
        return [("text", f"لدينا $|z_{a}|=|z_{b}|=|z_{c}|={r}$، أي $O{a}=O{b}=O{c}={r}$."), ("ok", f"إذن النقط ${a}$ و ${b}$ و ${c}$ تنتمي إلى الدائرة التي مركزها $O$ ونصف قطرها ${r}$.")], Z(0), n2[0]
    for v, p, q in ((a, b, c), (b, a, c), (c, a, b)):
        L = (P[q] - P[v]) / (P[p] - P[v])
        if not L.x:
            w = (P[p] + P[q]) / 2
            r2 = P.d2(p, q) / 4
            return [("text", f"المثلث قائم في ${v}$، إذن مركز الدائرة المحيطة به هو منتصف الوتر $[{p}{q}]$:"), ("math", chain(r"z_{\Omega}", rf"\frac{{z_{p}+z_{q}}}{{2}}", w.tex())),
                    ("text", "ونصف قطرها نصف طول الوتر:"), ("math", chain("R", rf"\frac{{{p}{q}}}{{2}}", root(r2))), ("ok", f"إذن الدائرة المحيطة بالمثلث مركزها $\\Omega\\left({w.tex()}\\right)$ ونصف قطرها ${root(r2)}$." if "frac" in w.tex() else f"إذن الدائرة المحيطة بالمثلث مركزها $\\Omega({w.tex()})$ ونصف قطرها ${root(r2)}$.")], w, r2
    w, E = eq_center(P, names)
    r2 = (P[a] - w).abs2()
    if not small(w, 10 ** 4):
        return None, w, r2
    return [("text", f"مركز الدائرة $\\Omega$ ذات اللاحقة $x+iy$ يحقق $\\Omega {a}^2=\\Omega {b}^2$ و $\\Omega {a}^2=\\Omega {c}^2$. بعد النشر والاختزال نجد:"), ("math", r"\begin{cases}" + r"\\ ".join(E) + r"\end{cases}"),
            ("math", rows([f"x={w.x.tex()}", f"y={w.y.tex()}"])), ("text", "ونصف القطر:"), ("math", chain("R", rf"\Omega {a}", rf"\left|{(P[a] - w).tex()}\right|" if "frac" in (P[a] - w).tex() else f"|{(P[a] - w).tex()}|", root(r2))),
            ("ok", f"إذن الدائرة المحيطة بالمثلث مركزها $\\Omega$ ذات اللاحقة ${w.tex()}$ ونصف قطرها ${root(r2)}$.")], w, r2


# ================================================================== triangle
def nature(P, names):
    """best vertex and nature: (kind, v, p, q) with v the vertex; kind: eq, ri, iso, right, line, any"""
    T = [(names[i], names[(i + 1) % 3], names[(i + 2) % 3]) for i in range(3)]
    R_ = {t: (P[t[2]] - P[t[0]]) / (P[t[1]] - P[t[0]]) for t in T}
    if not R_[T[0]].y:
        return ("line",) + T[0]
    if P.d2(names[0], names[1]) == P.d2(names[0], names[2]) == P.d2(names[1], names[2]):
        return ("eq",) + T[0]
    for k, f in (("ri", lambda L: L in (I, -I)), ("iso", lambda L: L.abs2() == R(1)), ("right", lambda L: not L.x)):
        for t in T:
            if f(R_[t]):
                return (k,) + t
    return ("any",) + T[0]


def nature_items(P, k, v, p, q, L, nm):
    """from the number L to the nature of the triangle v p q"""
    N = "".join(sorted((v, p, q)))
    a = L.arg()
    ab, ac = f"{v}{p}", f"{v}{q}"
    an = rf"({VEC(ab)};{VEC(ac)})"
    if k == "line":
        return [("text", f"العدد ${nm}$ حقيقي، إذن الشعاعان ${VEC(ab)}$ و ${VEC(ac)}$ مرتبطان خطيًا."), ("ok", f"إذن النقط ${v}$ و ${p}$ و ${q}$ في استقامية.")]
    if k == "eq":
        return [("math", f"{nm}={eit(a)}"), ("text", f"الطويلة: $\\frac{{{ac}}}{{{ab}}}=1$، أي ${ac}={ab}$."), ("text", f"العمدة: ${an}={ang(a)}+2k\\pi$."), ("ok", f"إذن المثلث ${N}$ متقايس الأضلاع.")]
    if k == "ri":
        return [("text", f"الطويلة: $\\frac{{{ac}}}{{{ab}}}=|{L.tex()}|=1$، أي ${ac}={ab}$."), ("text", f"العمدة: ${an}={ang(a)}+2k\\pi$."), ("ok", f"إذن المثلث ${N}$ قائم في ${v}$ ومتساوي الساقين.")]
    if k == "right":
        return [("text", f"العدد ${nm}$ تخيلي صرف، إذن ${an}={ang(a)}+2k\\pi$."), ("ok", f"إذن المثلث ${N}$ قائم في ${v}$.")]
    if k == "iso":
        return [("math", chain(rf"\left|{nm}\right|", "1")), ("text", f"أي $\\frac{{{ac}}}{{{ab}}}=1$، ومنه ${ac}={ab}$."), ("ok", f"إذن المثلث ${N}$ متساوي الساقين رأسه ${v}$.")]
    return []


def wide(t):
    """a long formula is shown alone"""
    return "frac" in t and width(t) > 9


def tri_drawing(P, names, kind, v, p, q, extra=()):
    c = {n: complex(P[n]) for n in names}
    it = [("poly", [c[n] for n in names])] if kind != "line" else []
    it += [("seg", c[names[0]], c[names[1]]), ("seg", c[names[1]], c[names[2]]), ("seg", c[names[2]], c[names[0]])]
    if kind in ("ri", "right"):
        it.append(("sq", c[v], c[p], c[q]))
    return D.plane(list(extra) + it + [("pt", c[n], n) for n in names])


NAT = {"eq": "متقايس الأضلاع", "ri": "قائم ومتساوي الساقين", "iso": "متساوي الساقين", "right": "قائم"}


def analyse_tri(A, B, C):
    names = "ABC"
    L0 = [(A, ev(A)), (B, ev(B)), (C, ev(C))]
    guard(*[v for _, v in L0])
    P = Pts(**{n: v for n, (_, v) in zip(names, L0)})
    if any(P[a] == P[b] for a, b in ("AB", "AC", "BC")):
        raise Bad("النقط الثلاث يجب أن تكون متمايزة.")
    s = Sol(r"في المستوي المركب المنسوب إلى المعلم المتعامد والمتجانس $(O;\vec{u},\vec{v})$ نعتبر النقط $A$ و $B$ و $C$ التي لواحقها على الترتيب:", given_items(names, L0))
    calc = [(n, nd, v) for n, (nd, v) in zip(names, L0) if not typed(nd, v)]
    if calc:
        its = []
        for n, nd, v in calc:
            its += algebra(nd, f"z_{n}")
        s.add("لواحق النقط", its, "a", "اكتب " + join([f"z_{n}" for n, _, _ in calc]) + " على الشكل الجبري.")
    k, v, p, q = nature(P, names)
    s.add("الأطوال", [("math", P.length(*e)) for e in ("AB", "AC", "BC")], "a", "احسب الأطوال $AB$ و $AC$ و $BC$.")
    its, L, nm = P.ratio(v, p, q)
    if k == "any":
        mx = sorted(((P.d2(*e), e) for e in ("AB", "AC", "BC")), key=lambda x: float(x[0]))
        o = [e for _, e in mx]
        same = [e for e in ("AB", "AC", "BC") if sum(P.d2(*e) == P.d2(*f) for f in ("AB", "AC", "BC")) > 1]
        its += [("text", f"العدد ${nm}$ ليس حقيقيًا، إذن النقط $A$ و $B$ و $C$ ليست في استقامية."), ("text", "الأطوال الثلاثة مختلفة، إذن المثلث ليس متساوي الساقين."),
                ("math", rows([f"{o[2]}^2={mx[2][0].tex()}", f"{o[0]}^2+{o[1]}^2={(mx[0][0] + mx[1][0]).tex()}"])), ("ok", f"حسب مبرهنة فيثاغورس المثلث $ABC$ ليس قائمًا: هو مثلث كيفي.")]
        s.add("طبيعة المثلث $ABC$", its, "b", f"احسب العدد ${nm}$، ثم عيّن طبيعة المثلث $ABC$.")
    else:
        s.add("استقامية النقط" if k == "line" else "طبيعة المثلث $ABC$", its + nature_items(P, k, v, p, q, L, nm), "b", f"اكتب العدد ${nm}$ على الشكل الجبري، ثم " + ("بيّن أن النقط $A$ و $B$ و $C$ في استقامية." if k == "line" else "استنتج طبيعة المثلث $ABC$."))
    a = L.arg()
    if k != "line" and a is not None and a.denominator in EASY:
        m = root(L.abs2())
        rot = m == "1"
        s.add("التحويل الذي يحول نقطة إلى أخرى", [("text", f"لدينا $z_{q}-z_{v}=" + (f"{expo(L.abs2(), a)}(z_{p}-z_{v})$.")), ("ok", f"إذن ${q}$ صورة ${p}$ " + (f"بالدوران الذي مركزه ${v}$ وزاويته ${ang(a)}$." if rot else f"بالتشابه المباشر الذي مركزه ${v}$ ونسبته ${m}$ وزاويته ${ang(a)}$."))], "b",
              f"استنتج أن ${q}$ صورة ${p}$ بتحويل نقطي مركزه ${v}$، يُطلب تعيين طبيعته وعناصره المميزة.")
    if k != "line":
        g = (P["A"] + P["B"] + P["C"]) / 3
        s.add("مركز ثقل المثلث", [("math", chain("z_G", r"\frac{z_A+z_B+z_C}{3}", g.tex()))], "c", "عيّن لاحقة النقطة $G$ مركز ثقل المثلث $ABC$.")
        s.full[-1][1][0] = ("result", s.full[-1][1][0][1])
        its, w, r2 = circle_items(P, names)
        if its:
            s.add("الدائرة المحيطة بالمثلث", its + [("svg", tri_drawing(P, names, k, v, p, q, [("circ", complex(w), math.sqrt(float(r2)), GOLD), ("pt", complex(w), "Ω" if w else "", SKY)]))], "c", "عيّن مركز الدائرة المحيطة بالمثلث $ABC$ ونصف قطرها.")
        d = P["A"] + P["C"] - P["B"]
        M = Pts(A=P["A"], B=P["B"], C=P["C"], D=d)
        r = (P["C"] - P["B"]) / (P["A"] - P["B"])
        its = [("text", f"$ABCD$ متوازي أضلاع معناه ${VEC('AB')}={VEC('DC')}$، أي $z_B-z_A=z_C-z_D$:"), ("result", chain("z_D", "z_A+z_C-z_B", d.tex()))]
        n4 = "مربع" if r in (I, -I) else "معين" if r.abs2() == R(1) else "مستطيل" if not r.x else ""
        if n4:
            why = {"مربع": "$BA=BC$ والزاوية في $B$ قائمة", "معين": "$BA=BC$", "مستطيل": "الزاوية في $B$ قائمة"}[n4]
            its.append(("ok", f"وبما أن {why}، فإن $ABCD$ {n4}."))
        s.add("متوازي الأضلاع $ABCD$", its, "c", "عيّن لاحقة النقطة $D$ بحيث يكون الرباعي $ABCD$ متوازي أضلاع" + ("، ثم حدّد طبيعته بدقة." if n4 else "."))
        s.data.update(G=complex(g), w=complex(w), r=math.sqrt(float(r2)), D=complex(d), n4=n4)
    s.free = [("الشكل", [("svg", tri_drawing(P, names, k, v, p, q)), ("text", "النقط $A$ و $B$ و $C$ في المستوي المركب."), ("text", "الأطوال:"), ("math", rows([f"{e}={root(P.d2(*e))}" for e in ("AB", "AC", "BC")]))])]
    s.data.update(kind=k, v=v)
    return s.out()


# ================================================================== quadrilateral
def analyse_quad(A, B, C, E):
    names = "ABCD"
    L0 = [(q, ev(q)) for q in (A, B, C, E)]
    guard(*[v for _, v in L0])
    P = Pts(**{n: v for n, (_, v) in zip(names, L0)})
    if len({v for _, v in L0}) < 4:
        raise Bad("النقط الأربع يجب أن تكون متمايزة.")
    s = Sol(r"في المستوي المركب المنسوب إلى المعلم المتعامد والمتجانس $(O;\vec{u},\vec{v})$ نعتبر النقط $A$ و $B$ و $C$ و $D$ التي لواحقها على الترتيب:", given_items(names, L0))
    calc = [(n, nd, v) for n, (nd, v) in zip(names, L0) if not typed(nd, v)]
    if calc:
        its = []
        for n, nd, v in calc:
            its += algebra(nd, f"z_{n}")
        s.add("لواحق النقط", its, "a", "اكتب " + join([f"z_{n}" for n, _, _ in calc]) + " على الشكل الجبري.")
    par = next((o for o in ("ABCD", "ABDC", "ACBD") if P[o[1]] - P[o[0]] == P[o[2]] - P[o[3]]), None)
    kind = "كيفي"
    o = par or "ABCD"
    line3 = [t for t in ("ABC", "ABD", "ACD", "BCD") if not ((P[t[2]] - P[t[0]]) / (P[t[1]] - P[t[0]])).y]
    if len(line3) == 4:
        its, L, nm = P.ratio("A", "B", "C")
        i2, L2, nm2 = P.ratio("A", "B", "D")
        s.add("استقامية النقط", its + i2 + [("text", "العددان حقيقيان."), ("ok", "إذن النقط $A$ و $B$ و $C$ و $D$ في استقامية.")], "b", "بيّن أن النقط $A$ و $B$ و $C$ و $D$ في استقامية.")
        kind = "line"
    elif par:
        a, b, c, d = par
        u = P[b] - P[a]
        its = [("math", rows([f"{diff(a, b)}={u.tex()}", f"{diff(d, c)}={(P[c] - P[d]).tex()}"])), ("text", f"إذن ${VEC(a + b)}={VEC(d + c)}$."), ("ok", f"إذن الرباعي ${par}$ متوازي أضلاع.")]
        s.add(f"الرباعي ${par}$ متوازي أضلاع", its, "b", f"بيّن أن الرباعي ${par}$ متوازي أضلاع.")
        its, L, nm = P.ratio(a, b, d)
        kind = "مربع" if L in (I, -I) else "معين" if L.abs2() == R(1) else "مستطيل" if not L.x else "متوازي أضلاع"
        if kind == "مربع":
            its += [("text", f"الطويلة $1$، أي ${a}{d}={a}{b}$، والعمدة ${ang(L.arg())}$، أي $({a}{b})\\perp({a}{d})$."), ("ok", f"متوازي أضلاع له ضلعان متتاليان متقايسان ومتعامدان: إذن ${par}$ مربع.")]
        elif kind == "معين":
            its += [("math", chain(rf"\left|{nm}\right|", "1")), ("text", f"أي ${a}{d}={a}{b}$."), ("ok", f"متوازي أضلاع له ضلعان متتاليان متقايسان: إذن ${par}$ معين.")]
        elif kind == "مستطيل":
            its += [("text", f"هذا العدد تخيلي صرف، إذن $({a}{b})\\perp({a}{d})$."), ("ok", f"متوازي أضلاع له زاوية قائمة: إذن ${par}$ مستطيل.")]
        else:
            its += [("text", "هذا العدد ليس تخيليًا صرفًا وطويلته تختلف عن $1$: الضلعان المتتاليان غير متعامدين وغير متقايسين."), ("ok", f"إذن ${par}$ متوازي أضلاع فقط (ليس معينًا ولا مستطيلًا).")]
        s.add("طبيعته بدقة", its, "b", f"احسب العدد ${nm}$، ثم حدّد بدقة طبيعة الرباعي ${par}$.")
        m = (P[a] + P[c]) / 2
        s.add("مركز متوازي الأضلاع", [("text", f"مركزه منتصف القطر $[{a}{c}]$:"), ("result", chain(r"z_I", rf"\frac{{z_{a}+z_{c}}}{{2}}", m.tex()))], "b", f"عيّن لاحقة النقطة $I$ مركز الرباعي ${par}$.")
    else:
        # trapezium: two parallel sides, in a convex order
        best = None
        for q in ("ABCD", "ABDC", "ACBD"):
            for a, b, c, d in (q, q[1:] + q[0]):
                t = (P[c] - P[d]) / (P[b] - P[a])
                if not t.y and t.x.sign() > 0 and not best and ((P[c] - P[a]) / (P[b] - P[a])).y:
                    best = (q, a, b, c, d, t)
        if best:
            q, a, b, c, d, t = best
            o = q
            nm = rf"\frac{{{diff(d, c)}}}{{{diff(a, b)}}}"
            its = [("math", rows([f"{diff(d, c)}={(P[c] - P[d]).tex()}", f"{diff(a, b)}={(P[b] - P[a]).tex()}"])), ("math", f"{diff(d, c)}={coef(t, f'({diff(a, b)})')}"), ("text", f"إذن ${VEC(d + c)}={coef(t, VEC(a + b))}$، فالمستقيمان $({a}{b})$ و $({d}{c})$ متوازيان."),
                   ("text", "ولنقارن طولي الضلعين الآخرين:"), ("math", P.length(a, d)), ("math", P.length(b, c))]
            iso = P.d2(a, d) == P.d2(b, c)
            kind = "شبه منحرف متساوي الساقين" if iso else "شبه منحرف"
            its.append(("ok", f"إذن الرباعي ${q}$ {kind}." if iso else f"إذن الرباعي ${q}$ شبه منحرف (ساقاه غير متقايسين)."))
            s.add(f"طبيعة الرباعي ${q}$", its, "b", f"بيّن أن المستقيمين $({a}{b})$ و $({d}{c})$ متوازيان، ثم استنتج طبيعة الرباعي ${q}$.")
        else:
            its = [("math", rows([f"z_B-z_A={(P['B'] - P['A']).tex()}", f"z_C-z_D={(P['C'] - P['D']).tex()}"])), ("math", P.length("A", "B")), ("math", P.length("B", "C")), ("math", P.length("C", "D")), ("math", P.length("D", "A"))]
            kite = P.d2("A", "B") == P.d2("A", "D") and P.d2("C", "B") == P.d2("C", "D") or P.d2("B", "A") == P.d2("B", "C") and P.d2("D", "A") == P.d2("D", "C")
            its += [("text", "لا يوجد ضلعان متقابلان متوازيان."), ("ok", "إذن الرباعي $ABCD$ ليس متوازي أضلاع ولا شبه منحرف" + ("، لكن له زوجان من الأضلاع المتتالية المتقايسة." if kite else "."))]
            s.add("طبيعة الرباعي $ABCD$", its, "b", "ادرس طبيعة الرباعي $ABCD$.")
    cyc = False
    circ = []
    if not line3 and kind not in ("معين", "متوازي أضلاع"):
        w, _ = eq_center(P, "ABC")
        r2 = (P["A"] - w).abs2()
        cyc = (P["D"] - w).abs2() == r2
        rt = root(r2)
        if cyc and not w:
            its = [("math", rows([f"|z_{n}|={rt}" for n in names])), ("text", f"أي $OA=OB=OC=OD={rt}$."), ("ok", f"إذن النقط $A$ و $B$ و $C$ و $D$ تنتمي إلى الدائرة التي مركزها $O$ ونصف قطرها ${rt}$.")]
        else:
            its, _, _ = circle_items(P, "ABC")
            if its:
                its = [i for i in its if i[0] != "ok"]
                u = P["D"] - w
                its += [("text", "ولدينا أيضًا:"), ("math", chain(r"\Omega D", r"|z_D-z_{\Omega}|", rf"\left|{u.tex()}\right|" if "frac" in u.tex() else f"|{u.tex()}|", root(u.abs2())))]
                its.append(("ok", f"إذن النقط $A$ و $B$ و $C$ و $D$ تنتمي إلى الدائرة التي مركزها $\\Omega$ ونصف قطرها ${rt}$." if cyc else f"$\\Omega D\\neq {rt}$، إذن النقط $A$ و $B$ و $C$ و $D$ لا تنتمي إلى دائرة واحدة."))
        if its:
            circ = [("circ", complex(w), math.sqrt(float(r2)), GOLD, not cyc), ("pt", complex(w), "Ω" if w else "", SKY)]
            s.add("هل النقط من دائرة واحدة؟", its, "c", "بيّن أن النقط $A$ و $B$ و $C$ و $D$ تنتمي إلى دائرة واحدة، يُطلب تعيين مركزها ونصف قطرها." if cyc else "هل تنتمي النقط $A$ و $B$ و $C$ و $D$ إلى دائرة واحدة؟")
    c = [complex(P[n]) for n in o]
    fig = [("poly", c)] + [("seg", c[i], c[(i + 1) % 4]) for i in range(4)] + [("pt", complex(P[n]), n) for n in names]
    if circ:
        s.full[-1][1].append(("svg", D.plane(circ + fig)))
    s.free = [("الشكل", [("svg", D.plane(fig)), ("text", "النقط $A$ و $B$ و $C$ و $D$ في المستوي المركب.")])]
    s.data.update(kind=kind, cyc=cyc, order=o)
    return s.out()


# ================================================================== barycentre
def analyse_bary(pts, w, k=None):
    """pts: 2 or 3 nodes; w: weights (R); k: R or None, the set ||a MA + b MB + c MC|| = k"""
    names = "ABC"[:len(pts)]
    L0 = [(q, ev(q)) for q in pts]
    guard(*[v for _, v in L0])
    t = R(0)
    for u in w:
        t = t + u
    if not any(w):
        raise Bad("المعاملات كلها معدومة.")
    ws = r"\,;\,".join(f"({n},{u.tex()})" for n, u in zip(names, w))
    if not t:
        raise Bad("مجموع المعاملات معدوم: لا يوجد مرجح.")
    s = Sol(r"في المستوي المركب المنسوب إلى المعلم المتعامد والمتجانس $(O;\vec{u},\vec{v})$ نعتبر النقط " + join(list(names)) + " التي لواحقها على الترتيب:", given_items(names, L0))
    g = Z(0)
    for (_, v), u in zip(L0, w):
        g = g + v * u
    g = g / t
    nz = [(n, u) for n, u in zip(names, w) if u]
    num = plus(*[coef(Z(u), f"z_{n}") for n, u in nz])
    s.add("لاحقة المرجح", [("text", f"مجموع المعاملات: ${plus(*[br(u.tex()) if i else u.tex() for i, u in enumerate(w)])}={t.tex()}\\neq 0$، إذن $G$ موجودة، ولاحقتها:"), ("math", chain("z_G", rf"\frac{{{num}}}{{{t.tex()}}}" if t != R(1) else num)),
                           ("result", f"z_G={g.tex()}")], "a", f"عيّن لاحقة النقطة $G$ مرجح الجملة المثقلة $\\{{{ws}\\}}$.")
    c = [complex(v) for _, v in L0]
    G = complex(g)
    fig = ([("poly", c)] if len(c) == 3 else []) + [("seg", c[i], c[(i + 1) % len(c)]) for i in range(len(c) if len(c) > 2 else 1)] + [("pt", z, n, SKY) for z, n in zip(c, names)] + [("pt", G, "G")]
    s.free = [("الشكل", [("svg", D.plane(fig)), ("text", "النقط " + join(list(names)) + " ومرجحها $G$.")])]
    s.data.update(G=G)
    if k is not None:
        if k.sign() < 0:
            raise Bad("الطول $k$ عدد موجب.")
        r = k / abs(t)
        sm = plus(*[coef(Z(u), VEC("M" + n)) for n, u in nz])
        one = rf"\left\|{sm}\right\|={k.tex()}"
        ab = abs(t)
        its = [("text", "من خاصية المرجح، من أجل كل نقطة $M$ من المستوي:"), ("math", f"{sm}={coef(Z(t), VEC('MG'))}" if width(sm) < 22 else al([f"&{sm}", f"&={coef(Z(t), VEC('MG'))}"])), ("text", "فالشرط يكافئ:"), ("math", rows([f"{coef(Z(ab), 'MG')}={k.tex()}"] + ([f"MG={r.tex()}"] if ab != R(1) else [])))]
        its.append(("ok", f"إذن المجموعة $(\\Gamma)$ هي الدائرة التي مركزها $G$ ونصف قطرها ${r.tex()}$." if r else "إذن المجموعة $(\\Gamma)$ هي النقطة $G$ وحدها."))
        on = [n for n, (_, v) in zip(names, L0) if (v - g).abs2() == r * r] if r else []
        if on:
            its.append(("text", f"ونلاحظ أن ${on[0]}$ تنتمي إلى $(\\Gamma)$، لأن $G{on[0]}=|z_{on[0]}-z_G|={r.tex()}$."))
        s.add("مجموعة النقط $(\\Gamma)$", its + [("svg", D.plane(([("circ", G, float(r), GOLD)] if r else []) + fig))], "b", f"عيّن المجموعة $(\\Gamma)$ للنقط $M$ من المستوي التي تحقق: ${one}$.")
        s.data.update(r=float(r))
    return s.out()


# ================================================================== sets of points
SETQ = "عيّن المجموعة $(E)$ للنقط $M$ من المستوي ذات اللاحقة $z$ التي تحقق:"


def _aff(P):
    """a z + b or a conj(z) + b -> (a, z0, sign): a (z - z0) or a conj(z - z0)"""
    k = P.kind()
    if P.deg() != 1 or k == "zc":
        raise Bad("كل عامل يجب أن يكون من الدرجة الأولى، مثل $z-1+2i$ أو $2z-i$.")
    if k == "z":
        a = P.c(1)
        return a, -P.c(0) / a, 1
    a = P.c(0, 1)
    return a, (-P.c(0) / a).conj(), -1


def _minus(z0, v="z"):
    """z - z0"""
    return plus(v, (-z0).tex()) if z0 else v


def _minp(z0):
    """z - (z0), as in |z - (1+2i)|"""
    return "z" if not z0 else f"z-{br(z0.tex())}"


def ab(t):
    """|t|"""
    return rf"\left|{t}\right|" if "frac" in t else f"|{t}|"


def where(n, z):
    """A(1+i)، or A هي المبدأ O"""
    return point(n, z) if z else f"${n}$ هي المبدأ $O$"


def point(n, z):
    return f"${n}\\left({z.tex()}\\right)$" if "frac" in z.tex() else f"${n}({z.tex()})$"


def _cart_circle(z0, r2):
    f = lambda v, c: f"({plus(v, (-c).tex())})^2" if "frac" not in c.tex() else rf"\left({plus(v, (-c).tex())}\right)^2"
    return f"{f('x', z0.x) if z0.x else 'x^2'}+{f('y', z0.y) if z0.y else 'y^2'}={r2.tex()}"


def _side(nd):
    """one side of |u| = k |v| -> (constant^2 R, [P up], [P down])"""
    k = nd[0]
    if k == "abs":
        a, b = rational(nd[1])
        c, up, dn = R(1), [], []
        for P, L, s in ((a, up, 1), (b, dn, -1)):
            if P.deg():
                L.append(P)
            else:
                m = P.c(0).abs2()
                if not m and s > 0:
                    return R(0), [], []
                c = c * (m if s > 0 else m.inv())
        return c, up, dn
    if not has(nd):
        v = ev(nd)
        if v.y or v.x.sign() < 0:
            raise Bad("الطويلة عدد حقيقي موجب: راجع الطرف الثاني.")
        return v.x * v.x, [], []
    if k in "*/":
        L = nd[1] if k == "*" else [nd[1], nd[2]]
        c, up, dn = R(1), [], []
        for i, q in enumerate(L):
            a, u, d = _side(q)
            if k == "/" and i:
                a, u, d = a.inv(), d, u
            c, up, dn = c * a, up + u, dn + d
        return c, up, dn
    if k == "^" and nd[2] == 2:
        raise Bad("اكتب الشرط بدون مربعات: $|u|=k|v|$.")
    raise Bad("اكتب الشرط على الشكل $|u|=r$ أو $|u|=k|v|$.")


def analyse_mod(A, B):
    """|u| = r, |u| = k |v| ... or an equation between z and its conjugate that gives a circle or a line"""
    lhs, rhs = tex(A), tex(B)
    if width(lhs) > 34 or width(rhs) > 34:
        raise Bad("الشرط طويل جدًا.")
    s = Sol(r"المستوي المركب منسوب إلى المعلم المتعامد والمتجانس $(O;\vec{u},\vec{v})$. " + SETQ, ("math", f"{lhs}={rhs}" if width(lhs + rhs) < 28 else al([f"&{lhs}", f"&={rhs}"])))
    if not has(A, ("abs",)) and not has(B, ("abs",)):
        return _cartesian(s, A, B)
    c1, u1, d1 = _side(A)
    c2, u2, d2 = _side(B)
    L, M = u1 + d2, u2 + d1                                      # c1 |L| = c2 |M|
    if len(L) + len(M) == 0:
        raise Bad("اكتب الشرط بدلالة $z$.")
    if len(L) > 1 or len(M) > 1:
        raise Bad("الشرط مركّب جدًا: اكتبه على الشكل $|u|=k|v|$ حيث $u$ و $v$ من الدرجة الأولى.")
    if not L:
        c1, L, c2, M = c2, M, c1, L
    a, zA, e = _aff(L[0])
    K2 = c2 / (c1 * a.abs2()) if c1 else None
    if K2 is None:
        raise Bad("راجع الشرط: أحد الطرفين معدوم.")
    Q = "عيّن طبيعة المجموعة $(E)$ وعناصرها المميزة."
    if M:
        b, zB, f = _aff(M[0])
        K2 = K2 * b.abs2()
    guard(zA, *([zB] if M else []))
    K = K2.sqrt()
    if K is None:
        raise Bad("نسبة الطويلتين جذر متداخل: خذ معطيات أخرى.")
    its = []

    def simplify(P, a, z0, e):
        """|2z - 4| = 2|z - 2|"""
        t = ab(P.tex())
        m = root(a.abs2())
        end = ("" if m == "1" else br(m)) + ab(_minp(z0))
        if t.replace("(", "").replace(")", "") == end.replace("(", "").replace(")", "") and e > 0:
            return
        mid = ""
        if e < 0:
            w = a.conj()
            mid = ab(bar(P.tex()))
            its.append(("text", "طويلة عدد تساوي طويلة مرافقه:"))
            P = Pol({(1, 0): w, (0, 0): P.c(0).conj()})
            its.append(("math", chain(t, mid, ab(P.tex()), end if end != ab(P.tex()) else "")))
        else:
            its.append(("math", chain(t, rf"|{a.tex()}|\times {ab(_minp(z0))}" if a != 1 and "frac" not in a.tex() else "", end)))
    simplify(L[0], a, zA, e)
    if not M:
        if (u2 or d1 or u1 == [] or d2) and d2 + d1:
            its.append(("text", "بضرب الطرفين في المقام ثم التبسيط:"))
        g = point("A", zA)
        if not K:
            its += [("math", f"{ab(_minp(zA))}=0"), ("ok", f"إذن المجموعة $(E)$ هي النقطة {g} وحدها.")]
        else:
            its += [("text", "فالشرط يكافئ:"), ("math", rows([f"{ab(_minp(zA))}={K.tex()}", f"AM={K.tex()}"])), ("text", f"حيث {g}." if zA else "حيث $A$ هي المبدأ $O$."), ("ok", f"إذن المجموعة $(E)$ هي الدائرة التي مركزها {g if zA else '$O$'} ونصف قطرها ${K.tex()}$.")]
        s.add("المجموعة $(E)$", its, "a", Q)
        if K:
            s.add("معادلتها الديكارتية", [("text", "بوضع $z=x+iy$ نجد معادلة الدائرة:"), ("result", _cart_circle(zA, K2))], "b", "اكتب معادلة ديكارتية للمجموعة $(E)$.")
        s.free = [("رسم المجموعة", [("svg", D.plane([("circ", complex(zA), float(K), GOLD), ("pt", complex(zA), "A" if zA else "", SKY)] if K else [("pt", complex(zA), "A")])), ("text", "المجموعة $(E)$ بالذهبي." if K else "المجموعة $(E)$.")])]
        s.data.update(set=("circ", complex(zA), float(K)) if K else ("point", complex(zA)))
        return s.out()
    simplify(M[0], b, zB, f)
    gA, gB = point("A", zA), point("B", zB)
    if zA == zB:
        s.add("المجموعة $(E)$", its + ([("ok", "الطرفان متساويان دائمًا: إذن المجموعة $(E)$ هي المستوي كله" + (f" ما عدا النقطة {gA}." if d1 or d2 else "."))] if K == R(1) else [("math", f"{ab(_minp(zA))}={K.tex()}{ab(_minp(zA))}"), ("ok", f"إذن المجموعة $(E)$ هي النقطة {gA} وحدها." if not (d1 or d2) else "إذن المجموعة $(E)$ خالية.")]), "a", Q)
        s.free = [("المجموعة $(E)$", [("svg", D.plane([("pt", complex(zA), "A", SKY)]))])]
        s.data.update(set=("all" if K == R(1) else "none" if d1 or d2 else "point", complex(zA)))
        return s.out()
    kt = "" if K == R(1) else br(K.tex()) if summed(Z(K)) else K.tex()
    its += [("text", "فالشرط يكافئ:"), *([("math", rows([f"{ab(_minp(zA))}={kt}{ab(_minp(zB))}", f"AM={kt}BM"]))] if width(f"{ab(_minp(zA))}={kt}{ab(_minp(zB))}") < 36 else [("math", chain(ab(_minp(zA)), kt + ab(_minp(zB)))), ("math", f"AM={kt}BM")]), ("text", f"حيث {where('A', zA)} و {where('B', zB)}.")]
    A_, B_ = complex(zA), complex(zB)
    if K == R(1):
        its += [("ok", "إذن المجموعة $(E)$ هي محور القطعة $[AB]$.")]
        s.add("المجموعة $(E)$", its, "a", Q)
        d = zB - zA
        c = (zA.abs2() - zB.abs2())
        E = lin_tex(d.x * 2, d.y * 2, c)
        ex = lambda z: f"({plus('x', (-z.x).tex())})^2" if z.x else "x^2"
        ey = lambda z: f"({plus('y', (-z.y).tex())})^2" if z.y else "y^2"
        eq = [f"{ex(zA)}+{ey(zA)}", f"{ex(zB)}+{ey(zB)}"]
        s.add("معادلتها الديكارتية", [("text", "بوضع $z=x+iy$ وتربيع الطرفين:")] + ([("math", f"{eq[0]}={eq[1]}" if width(eq[0] + eq[1]) < 27 else al([f"&{eq[0]}", f"&={eq[1]}"]))] if "frac" not in eq[0] + eq[1] else []) + [("text", "بعد النشر والاختزال نجد معادلة المستقيم:"), ("result", E + "=0")], "b", "اكتب معادلة ديكارتية للمجموعة $(E)$.")
        m = (A_ + B_) / 2
        s.free = [("رسم المجموعة", [("svg", D.plane([("line", m, 1j * (B_ - A_)), ("seg", A_, B_, SKY, True), ("pt", A_, "A", SKY), ("pt", B_, "B", SKY)])), ("text", "المجموعة $(E)$ بالذهبي.")])]
        s.data.update(set=("line", m, 1j * (B_ - A_)))
        return s.out()
    # circle: |z-a|^2 = K^2 |z-b|^2
    q = R(1) - K2
    w = (zA - zB * K2) / q
    r2 = (zA - zB).abs2() * K2 / (q * q)
    if not small(w, 10 ** 4):
        raise Bad("أعداد كبيرة: خذ معطيات أبسط.")
    p1, p2, p3 = -w.x * 2, -w.y * 2, w.abs2() - r2
    gen = plus("x^2+y^2", coef(Z(p1), "x") if p1 else "", coef(Z(p2), "y") if p2 else "", p3.tex())
    ex = lambda z: f"({plus('x', (-z.x).tex())})^2" if z.x else "x^2"
    ey = lambda z: f"({plus('y', (-z.y).tex())})^2" if z.y else "y^2"
    kk = br(K2.tex(), False) if "frac" not in K2.tex() else K2.tex()
    its += [("text", "نضع $z=x+iy$، وبتربيع الطرفين:"), ("math", al([f"&{ex(zA)}+{ey(zA)}", rf"&={kk}\left[{ex(zB)}+{ey(zB)}\right]"])), ("text", "بعد النشر والاختزال والقسمة على معامل $x^2$:"), ("math", (gen if width(gen) < 26 else al([f"&x^2+y^2", f"&{plus('0', coef(Z(p1), 'x'), coef(Z(p2), 'y'), p3.tex())}" if plus(coef(Z(p1), 'x'))[0] == "-" else f"&+{plus(coef(Z(p1), 'x') if p1 else '', coef(Z(p2), 'y') if p2 else '', p3.tex())}"])) + "=0"),
            ("text", "أي:"), ("math", _cart_circle(w, r2)), ("ok", f"إذن المجموعة $(E)$ هي الدائرة التي مركزها {point(chr(92) + 'Omega', w)} ونصف قطرها ${root(r2)}$.")]
    s.add("المجموعة $(E)$", its, "a", Q)
    W, r = complex(w), math.sqrt(float(r2))
    s.free = [("رسم المجموعة", [("svg", D.plane([("circ", W, r, GOLD), ("pt", W, "Ω", SKY), ("pt", A_, "A", SKY), ("pt", B_, "B", SKY)])), ("text", "المجموعة $(E)$ بالذهبي.")])]
    s.data.update(set=("circ", W, r))
    return s.out()


def _cartesian(s, A, B):
    a, b = rational(A)
    c, d = rational(B)
    if b.deg() or d.deg():
        raise Bad("هذا الشرط غير مدعوم هنا: جرّب «نسبة حقيقية أو تخيلية».")
    P = a * d - c * b
    if P.deg() > 2 or not P.deg():
        raise Bad("اكتب شرطًا من الدرجة الأولى أو الثانية بدلالة $z$ و $\\overline{z}$.")
    # P(x + iy) = q1 (x^2 + y^2) + q2 (x^2 - y^2) + q3 xy + q4 x + q5 y + q6, complex coefficients
    u, v, w = P.c(2), P.c(0, 2), P.c(1, 1)
    q = [w + u + v, w - u - v, (u - v) * 2 * I, P.c(1) + P.c(0, 1), (P.c(1) - P.c(0, 1)) * I, P.c(0)]        # x^2, y^2, xy, x, y, 1
    re_, im = [t.x for t in q], [t.y for t in q]
    if any(re_) and any(im):
        k = next(i for i in range(6) if re_[i])
        f = im[k] / re_[k]
        if any(im[i] != f * re_[i] for i in range(6)):
            raise Bad("هذا الشرط يعطي نقطًا معزولة: استعمل صفحة «المعادلات».")
    e = re_ if any(re_) else im
    if e[2] or e[0] != e[1]:
        raise Bad("هذه المجموعة ليست دائرة ولا مستقيمًا: غير مدعومة هنا.")
    its = [("text", r"نضع $z=x+iy$، فيكون $\overline{z}=x-iy$ و $z\overline{z}=x^2+y^2$:")]
    Q = "عيّن طبيعة المجموعة $(E)$ وعناصرها المميزة."
    if not e[0]:
        L = lin_tex(e[3], e[4], e[5])
        its += [("text", "بعد التعويض والاختزال:"), ("math", L + "=0"), ("ok", "إذن المجموعة $(E)$ هي المستقيم الذي هذه معادلته.")]
        p, r, t = float(e[3]), float(e[4]), float(e[5])
        m = complex(-t * p, -t * r) / (p * p + r * r)
        s.add("المجموعة $(E)$", its, "a", Q)
        s.free = [("رسم المجموعة", [("svg", D.plane([("line", m, complex(-r, p))])), ("text", "المجموعة $(E)$ بالذهبي.")])]
        s.data.update(set=("line", m, complex(-r, p)))
        return s.out()
    k = e[0].inv()
    p, r, t = e[3] * k, e[4] * k, e[5] * k
    z0 = Z(-p / 2, -r / 2)
    r2 = z0.abs2() - t
    its += [("text", "بعد التعويض والاختزال:"), ("math", plus("x^2+y^2", coef(Z(p), "x") if p else "", coef(Z(r), "y") if r else "", t.tex()) + "=0"), ("text", "أي:"), ("math", _cart_circle(z0, r2))]
    g = point(r"\Omega", z0) if z0 else "$O$"
    sg = r2.sign()
    its.append(("ok", f"إذن المجموعة $(E)$ هي الدائرة التي مركزها {g} ونصف قطرها ${root(r2)}$." if sg > 0 else f"إذن المجموعة $(E)$ هي النقطة {g} وحدها." if not sg else "مجموع مربعين لا يكون سالبًا: إذن المجموعة $(E)$ خالية."))
    s.add("المجموعة $(E)$", its, "a", Q)
    W = complex(z0)
    s.free = [("رسم المجموعة", [("svg", D.plane([("circ", W, math.sqrt(float(r2)), GOLD), ("pt", W, "Ω" if z0 else "", SKY)])), ("text", "المجموعة $(E)$ بالذهبي.")])] if sg > 0 else [("المجموعة $(E)$", [("text", "المجموعة $(E)$ نقطة واحدة." if not sg else "المجموعة $(E)$ خالية.")])]
    s.data.update(set=("circ", W, math.sqrt(float(r2))) if sg > 0 else ("point", W) if not sg else ("none",))
    return s.out()


RI = {"re": "حقيقيًا", "im": "تخيليًا صرفًا", "pos": "حقيقيًا موجبًا تمامًا", "neg": "حقيقيًا سالبًا تمامًا"}


def analyse_arg(A, th=None, full=True, kind=""):
    """arg Q(z) = th [2 pi] (full) or [pi]; or Q(z) real / imaginary / > 0 / < 0 (kind)"""
    t = tex(A)
    if width(t) > 26:
        raise Bad("العبارة طويلة جدًا.")
    if not has(A):
        raise Bad("اكتب العبارة بدلالة $z$.")
    P, N = rational(A)
    if kind:
        cond, th, full = None, F(0) if kind in ("re", "pos") else F(1) if kind == "neg" else F(1, 2), kind in ("pos", "neg")
        s = Sol(r"المستوي المركب منسوب إلى المعلم المتعامد والمتجانس $(O;\vec{u},\vec{v})$. عيّن المجموعة $(E)$ للنقط $M$ من المستوي ذات اللاحقة $z$ التي يكون من أجلها العدد التالي " + RI[kind] + ":", ("math", t))
    else:
        per = r"2k\pi" if full else r"k\pi"
        one = rf"\arg{{{rf'{chr(92)}left({t}{chr(92)}right)' if 'frac' in t else f'({t})'}}}={ang(th)}+{per}" if th else rf"\arg{{{rf'{chr(92)}left({t}{chr(92)}right)' if 'frac' in t else f'({t})'}}}={per}"
        s = Sol(r"المستوي المركب منسوب إلى المعلم المتعامد والمتجانس $(O;\vec{u},\vec{v})$. " + SETQ, ("math", one), f"حيث ${KZ}$.")
    L = []                                                       # (coefficient, point, +1/-1 for the argument)
    k0, its = F(0), []
    const = Z(1)
    for q, sg in ((P, 1), (N, -1)):
        if q.deg():
            a, z0, e = _aff(q)
            const = const * a if sg > 0 else const / a
            L.append([z0, sg * e, e])
        else:
            const = const * q.c(0) if sg > 0 else const / q.c(0)
    if not const:
        raise Bad("راجع العبارة.")
    k0 = const.arg()
    if k0 is None:
        raise Bad("معامل $z$ ليست عمدته زاوية شهيرة: خذ معطيات أخرى.")
    if len(L) == 2 and L[0][0] == L[1][0] and L[0][1] == -L[1][1]:
        raise Bad("العبارة لا تتعلق بـ $z$ بعد التبسيط.")
    guard(*[x[0] for x in L])
    Q = "عيّن طبيعة المجموعة $(E)$ وعناصرها المميزة."
    tq = norm(th - k0)                                           # argument of the part without the constant
    A_ = L[0][0]
    gA = point("A", A_)
    CW = rf"({VEC('MB')};{VEC('MA')})"
    per = r"2k\pi" if full else r"k\pi"
    lab = rf"\arg({t})" if "frac" not in t else rf"\arg\left({t}\right)"
    if kind:
        its.append(("text", f"يكون العدد {RI[kind]} إذا وفقط إذا كان" + (" معدومًا أو كانت عمدته" if kind in ("re", "im") else "ت عمدته") + f" ${'k' + chr(92) + 'pi' if kind == 're' else ang(th) + '+k' + chr(92) + 'pi' if kind == 'im' else '2k' + chr(92) + 'pi' if kind == 'pos' else chr(92) + 'pi+2k' + chr(92) + 'pi'}$."))
    conj = any(x[2] < 0 for x in L)
    AP = lambda a: f"{ang(a)}+{per}" if a else per
    if len(L) == 1 or len(L) == 2 and L[0][0] == L[1][0]:
        twice = len(L) == 2
        e = L[0][1]
        if twice:                                                # z / conj z: arg = 2 arg(z - a)
            if not full:
                raise Bad("هذا الشرط يعطي مستقيمين: غير مدعوم هنا.")
            a0, per2, line = norm(tq * e) / 2, r"k\pi", True
            its += [("text", r"نعلم أن $\arg\overline{w}=-\arg w$، إذن:"), ("math", rf"{lab}={'' if e > 0 else '-'}2\arg({_minp(A_)})" + (f"+{ang(k0)}" if k0 > 0 else ang(k0) if k0 else "")), ("text", "فالشرط يكافئ:"), ("math", rf"\arg({_minp(A_)})=" + (f"{ang(a0)}+" if a0 else "") + r"k\pi")]
        else:
            a0, line = norm(tq * e), not full
            if const != Z(1) or conj:
                bits = []
                if const != Z(1):
                    bits.append(f"$\\arg({const.tex()})={ang(k0)}$" if "frac" not in const.tex() else f"$\\arg\\left({const.tex()}\\right)={ang(k0)}$")
                if conj:
                    bits.append(r"$\arg\overline{w}=-\arg w$")
                form = ("" if const == Z(1) else br(const.tex()) if const != Z(-1) else "-") + (f"({_minp(A_)})" if L[0][2] > 0 else bar(_minp(A_))) if e == L[0][2] else ""
                if form and form.strip("()") != t:
                    its.append(("math", f"{t}={form}" if width(t + form) < 26 else al([f"&{t}", f"&={form}"])))
                its.append(("text", "لدينا " + " و ".join(bits) + "، إذن الشرط يكافئ:"))
                its.append(("math", rf"\arg({_minp(A_)})={AP(a0)}"))
        u = cmath.rect(1, float(a0) * math.pi)
        oA = "$A$ ذات اللاحقة $" + A_.tex() + "$" if A_ else "$A$ هي المبدأ $O$"
        its += [("text", rf"لدينا $\arg({_minp(A_)})=({VEC('u')};{VEC('AM')})$ حيث {oA}.")]
        inc = kind in ("re", "im") and P.deg()
        nm = gA if A_ else "$O$"
        d = f"وشعاع توجيهه $\\vec{{w}}$ ذو اللاحقة ${eit(a0)}$" if a0.denominator != 1 and a0 not in (F(1, 2), F(-1, 2)) else "وشعاع توجيهه $" + {F(0): r"\vec{u}", F(1): r"-\vec{u}", F(1, 2): r"\vec{v}", F(-1, 2): r"-\vec{v}"}[a0] + "$"
        if line:
            d = d.replace("$-\\vec", "$\\vec")
            its.append(("ok", f"إذن المجموعة $(E)$ هي المستقيم المار بالنقطة {nm} {d}" + ("." if inc else "، ما عدا النقطة " + ("$A$" if A_ else "$O$") + ".")))
            draw = [("line", complex(A_), u)]
            w_ = cis(a0)                                         # an angle such as pi/8: the line is drawn, its equation has no simple form
            E = "" if w_ is None else lin_tex(w_.y, -w_.x, w_.x * A_.y - w_.y * A_.x)
        else:
            its.append(("ok", f"إذن المجموعة $(E)$ هي نصف المستقيم الذي مبدؤه {nm} {d}، ما عدا النقطة " + ("$A$" if A_ else "$O$") + "."))
            draw = [("ray", complex(A_), u)]
            E = ""
        s.add("المجموعة $(E)$", its, "a", Q)
        if E:
            s.add("معادلتها الديكارتية", [("result", E + "=0")], "b", "اكتب معادلة ديكارتية للمستقيم الذي يحوي المجموعة $(E)$.")
        s.free = [("رسم المجموعة", [("svg", D.plane(draw + [("pt" if inc else "hole", complex(A_), "A")] + ([("ang", complex(A_), 0, float(a0) * math.pi, short_ang(a0))] if a0 and not line else []))), ("text", "المجموعة $(E)$ بالذهبي" + ("." if inc else "، والنقطة المفرغة لا تنتمي إليها."))])]
        s.data.update(set=("line" if line else "ray", complex(A_), u), out=[] if inc else [complex(A_)])
        return s.out()
    if L[0][1] == L[1][1]:
        raise Bad("هذا الشرط غير مدعوم هنا: استعمل نسبة من الشكل $\\frac{z-a}{z-b}$.")
    B_ = L[1][0]
    a0 = norm(tq * L[0][1])                                      # (MB ; MA)
    gB = point("B", B_)
    qn = rf"\frac{{{_minp(A_)}}}{{{_minp(B_)}}}"
    if not full and a0 < 0:
        a0 += 1
    if not full and a0 == 1:
        a0 = F(0)
    if a0 not in (F(0), F(1), F(1, 2), F(-1, 2)):
        raise Bad("هذه الزاوية تعطي قوسًا من دائرة، وهذا خارج البرنامج. الزوايا المقبولة هنا: $0$ و $\\pi$ و $\\pm\\frac{\\pi}{2}$.")
    if const != Z(1) or conj:
        if const != Z(1):
            cs = const.tex()
            its += [("math", chain(t, (br(cs) if cs != "-1" else "-") + (r"\times " if "frac" in cs else "") + (qn if not conj else bar(qn).replace(r"\overline", r"\overline"))))]
            if k0:
                its.append(("text", f"و $\\arg({cs})={ang(k0)}$" + (r"، و $\arg\overline{w}=-\arg w$." if conj else ".") if "frac" not in cs else f"و ${ang(k0)}$ عمدة للعدد ${cs}$."))
        else:
            its.append(("text", r"نعلم أن $\arg\overline{w}=-\arg w$."))
        its += [("text", "فالشرط يكافئ:"), ("math", rf"\arg\left({qn}\right)={AP(a0)}")]
    its += [("text", f"نعتبر النقطتين {point('A', A_)} و {point('B', B_)}. من أجل $M$ تختلف عن $A$ و $B$:"), ("math", rf"\arg\left({qn}\right)={CW}"), ("text", "فالشرط يكافئ:"), ("math", f"{CW}={AP(a0)}")]
    a, b = complex(A_), complex(B_)
    inA = kind in ("re", "im") and L[0][1] > 0 and P.deg()
    cut = "ما عدا النقطة $B$" if inA else "ما عدا النقطتين $A$ و $B$"
    pa = ("pt", a, "A", SKY) if inA else ("hole", a, "A")
    base = [pa, ("hole", b, "B")]
    out = [b] if inA else [a, b]
    if a0 in (F(0), F(1)):
        u = b - a
        if not full:
            its.append(("ok", f"النقط $A$ و $B$ و $M$ في استقامية: إذن المجموعة $(E)$ هي المستقيم $(AB)$ {cut}."))
            draw, st = [("line", a, u)], ("line", a, u)
        elif a0 == 1:
            its.append(("ok", r"الشعاعان متعاكسان في الاتجاه: إذن المجموعة $(E)$ هي القطعة $[AB]$ ما عدا $A$ و $B$."))
            draw, st = [("seg", a, b, GOLD)], ("seg", a, b)
        else:
            its.append(("ok", "الشعاعان لهما نفس الاتجاه: إذن المجموعة $(E)$ هي المستقيم $(AB)$ ما عدا القطعة $[AB]$."))
            draw, st = [("ray", a, -u), ("ray", b, u)], ("out", a, b)
        d = B_ - A_
        E = lin_tex(d.y, -d.x, d.x * A_.y - d.y * A_.x)
        more = ("معادلة المستقيم $(AB)$", [("result", E + "=0")], "اكتب معادلة ديكارتية للمستقيم $(AB)$.")
    else:
        m, r = (A_ + B_) / 2, (B_ - A_).abs2() / 4
        M_, r_ = complex(m), abs(b - a) / 2
        if not full:
            its.append(("ok", f"المثلث $AMB$ قائم في $M$: إذن المجموعة $(E)$ هي الدائرة التي قطرها $[AB]$، {cut}."))
            draw, st = [("circ", M_, r_, GOLD)], ("circ", M_, r_)
        else:
            t0 = cmath.phase(b - a)
            up = M_ + cmath.rect(r_, t0 + math.pi / 2)
            side = 1 if abs(cmath.phase((a - up) / (b - up)) - float(a0) * math.pi) < 1e-6 else -1
            its.append(("ok", "المثلث $AMB$ قائم في $M$ والزاوية موجّهة: إذن المجموعة $(E)$ هي نصف دائرة قطرها $[AB]$ ما عدا $A$ و $B$ (انظر الرسم)."))
            draw, st = [("half", M_, r_, t0, t0 + side * math.pi), ("seg", a, b, SKY, True)], ("half", M_, r_, side * cmath.rect(1, t0 + math.pi / 2))
            T = up if side > 0 else 2 * M_ - up
            zt = m + (B_ - A_) / 2 * I * side
            its.append(("text", f"للتحقق نأخذ النقطة {point('C', zt)} من نصف الدائرة: $\\frac{{z_A-z_C}}{{z_B-z_C}}={((A_ - zt) / (B_ - zt)).tex()}$، وعمدته ${ang(a0)}$."))
            draw.append(("pt", T, "C"))
        more = ("مركز الدائرة ونصف قطرها", [("text", "المركز $\\Omega$ منتصف $[AB]$:"), ("result", rows([r"z_{\Omega}" + f"={m.tex()}", f"R={root(r)}"]))], "عيّن مركز هذه الدائرة ونصف قطرها.")
        base.append(("pt", M_, "Ω", SKY))
    s.add("المجموعة $(E)$", its, "a", Q)
    s.add(more[0], more[1], "b", more[2])
    s.free = [("رسم المجموعة", [("svg", D.plane(draw + base)), ("text", "المجموعة $(E)$ بالذهبي، والنقط المفرغة لا تنتمي إليها.")])]
    s.data.update(set=st, out=out)
    return s.out()


def analyse_param(a, w, kind):
    """z = a + r e^{i alpha}: kind 'ang' (w = r);  z = a + k w: kind 'R', 'R+', 'R+*'"""
    za, vw = ev(a), ev(w)
    guard(za, vw)
    if not vw:
        raise Bad("العدد الثاني يجب أن يكون غير معدوم.")
    at = za.tex()
    if kind == "ang":
        if vw.y or vw.x.sign() < 0:
            raise Bad("نصف القطر $r$ عدد حقيقي موجب.")
        eq = plus(at if za else "", "") if za else ""
        e = plus(at if za else "0", ("" if vw == Z(1) else br(vw.tex())) + r"e^{i\theta}")
        s = Sol(r"المستوي المركب منسوب إلى المعلم المتعامد والمتجانس $(O;\vec{u},\vec{v})$. " + SETQ, ("math", f"z={e}"), r"حيث $\theta$ يمسح المجموعة $\mathbb{R}$.")
        r = vw.x
        its = ([("text", "الشرط يكافئ:"), ("math", f"{_minp(za)}={('' if r == R(1) else br(r.tex())) + r'e^{i' + chr(92) + 'theta}'}")] if za else []) + [("text", "بأخذ الطويلة:"), ("math", rows([f"{ab(_minp(za))}={r.tex()}", f"AM={r.tex()}"])), ("text", "وعكسيًا، كل نقطة من هذه الدائرة تُكتب لاحقتها على هذا الشكل."),
               ("ok", f"إذن المجموعة $(E)$ هي الدائرة التي مركزها {point('A', za) if za else '$O$'} ونصف قطرها ${r.tex()}$.")]
        s.add("المجموعة $(E)$", its, "a", "عيّن طبيعة المجموعة $(E)$ وعناصرها المميزة.")
        s.add("معادلتها الديكارتية", [("result", _cart_circle(za, r * r))], "b", "اكتب معادلة ديكارتية للمجموعة $(E)$.")
        s.free = [("رسم المجموعة", [("svg", D.plane([("circ", complex(za), float(r), GOLD), ("pt", complex(za), "A" if za else "", SKY)])), ("text", "المجموعة $(E)$ بالذهبي.")])]
        s.data.update(set=("circ", complex(za), float(r)))
        return s.out()
    wt = tex(w)
    e = plus(at if za else "0", "k" + (br(wt) if wt != "1" else ""))
    dom = {"R": r"\mathbb{R}", "R+": r"\mathbb{R}_+", "R+*": r"\mathbb{R}_+^*"}[kind]
    s = Sol(r"المستوي المركب منسوب إلى المعلم المتعامد والمتجانس $(O;\vec{u},\vec{v})$. " + SETQ, ("math", f"z={e}"), f"حيث $k$ يمسح المجموعة ${dom}$.")
    its = []
    if not typed(w, vw):
        its += algebra(w, wt) if wt != vw.tex() else []
    its += [("text", "الشرط يكافئ:"), ("math", f"{_minp(za)}=k{br(wt) if wt != '1' else ''}"), ("text", f"أي ${VEC('AM')}=k\\vec{{w}}$ حيث " + ("$A$ هي المبدأ $O$" if not za else f"لاحقة $A$ هي ${at}$") + f" و $\\vec{{w}}$ الشعاع ذو اللاحقة ${vw.tex()}$.")]
    nm = point("A", za) if za else "$O$"
    z0 = "$A$" if za else "$O$"
    if kind == "R":
        its.append(("ok", f"إذن المجموعة $(E)$ هي المستقيم المار بالنقطة {nm} وشعاع توجيهه $\\vec{{w}}$."))
    else:
        its.append(("ok", f"إذن المجموعة $(E)$ هي نصف المستقيم الذي مبدؤه {nm} وشعاع توجيهه $\\vec{{w}}$" + (f"، ما عدا النقطة {z0}." if kind == "R+*" else ".")))
    s.add("المجموعة $(E)$", its, "a", "عيّن طبيعة المجموعة $(E)$ وعناصرها المميزة.")
    E = lin_tex(vw.y, -vw.x, vw.x * za.y - vw.y * za.x)
    s.add("معادلة المستقيم", [("result", E + "=0")], "b", "اكتب معادلة ديكارتية للمستقيم الذي يحوي المجموعة $(E)$.")
    A_, u = complex(za), complex(vw)
    s.free = [("رسم المجموعة", [("svg", D.plane([("line" if kind == "R" else "ray", A_, u), ("vec", A_, A_ + u, SKY), ("hole" if kind == "R+*" else "pt", A_, "A" if za else "")])), ("text", "المجموعة $(E)$ بالذهبي، والشعاع $\\vec{w}$ بالأزرق.")])]
    s.data.update(set=("line" if kind == "R" else "ray", A_, u), out=[A_] if kind == "R+*" else [])
    return s.out()
