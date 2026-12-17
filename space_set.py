# -*- coding: utf-8 -*-
"""Space geometry page: sets of points (mediator plane, MA.MB = k, barycentre and norms, equal distances to two planes) and the sphere (equation, sphere and plane)."""
import math
from fractions import Fraction as F

import space_draw as D
from arith_num import Bad, rows
from cplx_num import R
from space_engine import (Sol, GOLD, IN, OK, PP, SKY, check_small, dist_plane, dot_line, gather, length, normal, on_plane, plane_eq, pts, same, sq, vecs)
from space_num import V, XYZ, addv, aff, at, co, dot, flt, lin3, mulv, norm, pl, ratio, simple, sub, term

MT = "(رياضيات وتقني رياضي)"


def mid(A, B):
    return mulv(R(F(1, 2)), addv(A, B))


def binom(q, a):
    """(x-a)^2"""
    return f"{q}^2" if not a else f"({q}{term(-a, '', False)})^2"


def center_eq(C, r2):
    return "+".join(binom(q, c) for q, c in zip(XYZ, C)) + f"={r2.tex()}"


def squares(e, its, rhs_name=""):
    """x^2+y^2+z^2+ax+by+cz+d=0 (e: monomials, x^2 with coefficient 1) -> centre, r^2, items added"""
    a = [e.get(q, R(0)) for q in XYZ]
    d = e.get("", R(0))
    C = tuple(-c / R(2) for c in a)
    r2 = dot(C, C) - d
    grp = "+".join(f"({q}^2{term(c, q, False)})" if c else f"{q}^2" for q, c in zip(XYZ, a))
    its.append(("math", gather([grp + "=" + (-d).tex(), "+".join(binom(q, c) + (term(-c * c, "", False) if c else "") for q, c in zip(XYZ, C)) + "=" + (-d).tex(), center_eq(C, r2)])))
    return C, r2


def sphere_end(its, C, r2, what="مجموعة النقط"):
    """conclusion from (x-a)^2+... = r2"""
    if r2.sign() > 0:
        r = norm(r2)
        its.append(("ok", f"{what} هي سطح الكرة التي مركزها $\\Omega{co(C)}$ ونصف قطرها $r={r.tex()}$."))
        return "sphere", r
    if not r2:
        its.append(("ok", f"مجموع مربعات معدوم، إذن {what} هي النقطة $\\Omega{co(C)}$ وحدها."))
        return "point", R(0)
    its.append(("ok", f"مجموع مربعات لا يكون سالبًا، إذن {what} خالية."))
    return "empty", None


def sphere_pic(C, r, more=()):
    return D.space([("sphere", flt(C), float(r), SKY), *more, ("pt", flt(C), "Ω")])


def expand(M, its):
    """MA^2 written with x, y, z -> dictionary"""
    o = {"xx": R(1), "yy": R(1), "zz": R(1)}
    for q, c in zip(XYZ, M):
        if c:
            o[q] = -2 * c
    o[""] = dot(M, M)
    return o


def poly2(e):
    """x^2+y^2+z^2-2x+... from a dictionary"""
    s = ""
    for k, name in (("xx", "x^2"), ("yy", "y^2"), ("zz", "z^2"), ("x", "x"), ("y", "y"), ("z", "z"), ("", "")):
        if e.get(k):
            s += term(e[k], name, not s)
    return s or "0"


# ------------------------------------------------------------------ MA = MB
def analyse_med(A, B):
    check_small(A, B)
    if A == B:
        raise Bad("النقطتان متطابقتان: غيّر الإحداثيات.")
    s = Sol(IN + "النقطتين:", ("math", pts("AB", (A, B))), "ومجموعة النقط $M(x;y;z)$ من الفضاء حيث $MA=MB$.")
    I, AB = mid(A, B), sub(B, A)
    n, k = simple(AB)
    s.add("طبيعة المجموعة", [("text", "مجموعة النقط المتساوية المسافة عن $A$ و $B$ هي المستوي المحوري للقطعة $[AB]$: يشمل منتصفها $I$ ويعامد $(AB)$.")], "a", "عيّن طبيعة مجموعة النقط $M$.")
    its, P = plane_eq(n, I, "I", PP)
    s.add("معادلة المستوي المحوري", [("text", r"$I$ منتصف $[AB]$، إذن $x_I=\frac{x_A+x_B}{2}$، وبالمثل:"), ("math", f"I{co(I)}"), ("text", rf"والشعاع ${V('AB')}{co(AB)}$ ناظمي له" + ("." if k == R(1) else rf"، ونأخذ $\vec{{n}}{co(n)}$ المرتبط به خطيًا."))] + its, "a", "اكتب معادلة ديكارتية لهذه المجموعة.")
    a, b = expand(A, []), expand(B, [])
    diff = {q: a.get(q, R(0)) - b.get(q, R(0)) for q in ("x", "y", "z", "")}
    s.add("طريقة ثانية: $MA^2=MB^2$", [("text", "المسافتان موجبتان، إذن $MA=MB$ تكافئ $MA^2=MB^2$:"), ("math", "+".join(binom(q, c) for q, c in zip(XYZ, A)) + "=" + "+".join(binom(q, c) for q, c in zip(XYZ, B))),
                                         ("text", r"بالنشر تختصر الحدود $x^2$ و $y^2$ و $z^2$:"), ("math", poly2(a) + "=" + poly2(b)), ("math", aff(diff, ["x", "y", "z", ""]) + "=0"), ("ok", f"وهي معادلة المستوي نفسه ${pl(P)}$ (بعد القسمة أو الضرب في عدد غير معدوم).")], "b", "تحقق من النتيجة بكتابة $MA^2=MB^2$.")
    a3, b3, i3 = flt(A), flt(B), flt(I)
    far = D.add(i3, D.frame(flt(n))[0], 1.0)
    pic = D.space([("plane", flt(P), [a3, b3], SKY, "(P)"), ("seg", a3, b3, GOLD), ("sq", i3, b3, far), ("pt", a3, "A"), ("pt", b3, "B"), ("pt", i3, "I", OK)])
    s.free = [("الشكل", [("svg", pic), ("text", "منتصف القطعة والشعاع الناظمي:"), ("math", rows([f"I{co(I)}", rf"{V('AB')}{co(AB)}"]))])]
    s.data.update(P=P, I=I)
    return s.out()


# ------------------------------------------------------------------ MA . MB = k
def analyse_dia(A, B, k=R(0)):
    check_small(A, B)
    if A == B:
        raise Bad("النقطتان متطابقتان: غيّر الإحداثيات.")
    rel = rf"{V('MA')}\cdot {V('MB')}={k.tex()}"
    s = Sol(IN + "النقطتين:", ("math", pts("AB", (A, B))), f"ومجموعة النقط $M(x;y;z)$ من الفضاء حيث ${rel}$.")
    e = {"xx": R(1), "yy": R(1), "zz": R(1)}
    for q, a, b in zip(XYZ, A, B):
        if a + b:
            e[q] = -(a + b)
    e[""] = dot(A, B) - k
    prod = "+".join(f"({a.tex() if a else ''}{term(R(-1), q, not a)})({b.tex() if b else ''}{term(R(-1), q, not b)})".replace("(-", "(-") for q, a, b in zip(XYZ, A, B))
    its = [("text", rf"إحداثيات الشعاعين: ${V('MA')}({';'.join(aff({'': a, q: R(-1)}) for q, a in zip(XYZ, A))})$ و ${V('MB')}({';'.join(aff({'': b, q: R(-1)}) for q, b in zip(XYZ, B))})$، ومنه:"),
           ("math", prod + f"={k.tex()}"), ("text", "بالنشر والتبسيط:"), ("math", poly2(e) + "=0"), ("text", "نكتب كل مجموعة حدود على شكل مربع:")]
    C, r2 = squares(e, its)
    kind, r = sphere_end(its, C, r2)
    I = mid(A, B)
    if not k:
        its.append(("text", f"المركز هو منتصف $[AB]$ ونصف القطر هو ${same(r'\frac{AB}{2}', r.tex())}$: هي سطح الكرة التي قطرها $[AB]$."))
    s.add(f"معادلة المجموعة {MT}", its, "a", "عيّن طبيعة مجموعة النقط $M$ وعناصرها المميزة.")
    if kind == "sphere":
        s.add("انتماء النقطتين $A$ و $B$", [("text", "نعوض إحداثيات $A$ ثم $B$ في المعادلة:"), ("math", gather([f"{'+'.join(sq(c - w) for c, w in zip(A, C))}={dot(sub(A, C), sub(A, C)).tex()}", f"{'+'.join(sq(c - w) for c, w in zip(B, C))}={dot(sub(B, C), sub(B, C)).tex()}"])),
                                                ("ok", "إذن $A$ و $B$ تنتميان إلى سطح الكرة." if dot(sub(A, C), sub(A, C)) == r2 and dot(sub(B, C), sub(B, C)) == r2 else "النقطتان لا تنتميان إلى سطح الكرة (تنتميان إليه فقط عندما $k=0$).")], "b", "هل تنتمي النقطتان $A$ و $B$ إلى هذه المجموعة؟")
    a3, b3 = flt(A), flt(B)
    pic = sphere_pic(C, r, [("seg", a3, b3, GOLD), ("pt", a3, "A"), ("pt", b3, "B")]) if kind == "sphere" else D.space([("seg", a3, b3, GOLD), ("pt", a3, "A"), ("pt", b3, "B"), ("pt", flt(C), "Ω")])
    s.free = [("الشكل", [("svg", pic), ("text", "منتصف القطعة $[AB]$:"), ("math", f"I{co(I)}")])]
    s.data.update(kind=kind, C=C, r2=r2)
    return s.out()


# ------------------------------------------------------------------ sphere
def analyse_sph(e, P=None):
    a = e.get("xx", R(0))
    if not a or e.get("yy") != a or e.get("zz") != a or any(e.get(q) for q in ("xy", "xz", "yz")):
        raise Bad("معادلة سطح كرة تكون من الشكل $x^2+y^2+z^2+ax+by+cz+d=0$: معاملات $x^2$ و $y^2$ و $z^2$ متساوية ولا يوجد $xy$ ولا $xz$ ولا $yz$.")
    e = {q: c / a for q, c in e.items()}
    check_small(tuple(e.values()))
    s = Sol(IN + "المجموعة $(S)$ ذات المعادلة:", ("math", poly2(e) + "=0"), *([("math", rf"(P):\;{pl(P)}")] if P else []))
    its = [("text", "نكتب كل مجموعة حدود على شكل مربع:")] if a == R(1) else [("text", f"بالقسمة على ${a.tex()}$ ثم نكتب كل مجموعة حدود على شكل مربع:")]
    C, r2 = squares(e, its)
    kind, r = sphere_end(its, C, r2, "$(S)$")
    s.add(f"طبيعة المجموعة $(S)$ {MT}", its, "a", "بيّن أن $(S)$ سطح كرة يُطلب تعيين مركزها ونصف قطرها." if kind == "sphere" else "عيّن طبيعة المجموعة $(S)$.")
    if kind != "sphere":
        s.free = [("الشكل", [("text", "المعادلة بعد الإكمال إلى مربعات:"), ("math", center_eq(C, r2))])]
        s.data.update(kind=kind)
        return s.out()
    pic = [("plane", flt(P), [flt(D.proj(flt(P), flt(C)))], GOLD, "(P)")] if P else []
    if P:
        t, d = dist_plane(P, C, r"\Omega", PP)
        its = [("math", t)]
        cmp_ = (d * d - r2).sign()
        rr = None
        if cmp_ > 0:
            its.append(("ok", rf"$d(\Omega;(P))>r$، إذن المستوي $(P)$ لا يقطع سطح الكرة $(S)$."))
            q = "ادرس الوضع النسبي لسطح الكرة $(S)$ والمستوي $(P)$."
        else:
            n = P[:3]
            k_ = -at(P, C) / dot(n, n)
            H = addv(C, n, k_)
            its += [("ok", rf"$d(\Omega;(P))=r$، إذن $(P)$ يمس سطح الكرة $(S)$ في النقطة $H$ المسقط العمودي للمركز." if not cmp_ else rf"$d(\Omega;(P))<r$، إذن $(P)$ يقطع سطح الكرة $(S)$ وفق دائرة مركزها $H$ المسقط العمودي للمركز.")]
            its += [("text", rf"المستقيم الذي يشمل $\Omega$ ويعامد $(P)$: $x={aff({'': C[0], 't': n[0]})}$، $y={aff({'': C[1], 't': n[1]})}$، $z={aff({'': C[2], 't': n[2]})}$، ونعوض في معادلة $(P)$ فنجد $t={k_.tex()}$:"), ("result", f"H{co(H)}")]
            if cmp_:
                rr = norm(r2 - d * d)
                its.append(("result", same(r"r'=\sqrt{r^2-d^2}", rf"\sqrt{{{r2.tex()}-{par2(d * d)}}}", rr.tex())))
            if not d:
                its.append(("text", r"المستوي $(P)$ يشمل المركز $\Omega$: الدائرة نصف قطرها $r$ نفسه."))
            q = "ادرس الوضع النسبي لسطح الكرة $(S)$ والمستوي $(P)$، وعيّن العناصر المميزة للتقاطع."
            h = flt(H)
            pic += [("seg", flt(C), h, OK), ("pt", h, "H", OK)] + ([("circ", h, float(rr), flt(n), GOLD)] if rr else [])
            e1, e2 = D.frame(flt(n))
            w_ = float(rr) if rr else float(r) * .6
            pic[0] = ("plane", flt(P), [D.add(h, e, s_ * w_) for e in (e1, e2) for s_ in (1, -1)], GOLD, "(P)")
            s.data.update(H=H, rr=rr)
        s.add("الوضع النسبي لسطح الكرة والمستوي", its, "b", q)
        s.data.update(d=d)
    s.free = [("الشكل", [("svg", sphere_pic(C, r, pic)), ("text", "المركز ونصف القطر:"), ("math", rows([rf"\Omega{co(C)}", f"r={r.tex()}"]))])]
    s.data.update(kind=kind, C=C, r=r)
    return s.out()


def par2(v):
    t = v.tex()
    return f"\\left({t}\\right)" if t[0] == "-" else t


# ------------------------------------------------------------------ barycentre
def wsum(w, names="ABC", M="M"):
    """2 MA - MB + 3 MC"""
    o = ""
    for c, n in zip(w, names):
        if c:
            o += term(c, V(M + n), not o)
    return o or r"\vec{0}"


def bary(P, w, names, g="G"):
    """barycentre -> items, point"""
    s_ = sum(w, R(0))
    G = mulv(s_.inv(), addv(addv(mulv(w[0], P[0]), mulv(w[1], P[1])), mulv(w[2], P[2]) if len(P) > 2 else (R(0),) * 3))
    pairs = r"\,;\,".join(f"({n},{c.tex()})" for n, c in zip(names, w))
    num = "".join(term(c, f"x_{n}", not i) for i, (n, c) in enumerate((n, c) for n, c in zip(names, w) if c))
    its = [("text", rf"مجموع المعاملات ${s_.tex()}\neq 0$، إذن ${g}$ مرجح الجملة $\{{{pairs}\}}$ موجود، و:"), ("math", rf"x_{{{g}}}=\frac{{{num}}}{{{s_.tex()}}}={G[0].tex()}"), ("text", "وبالمثل للترتيب والرقم:"), ("result", f"{g}{co(G)}")]
    return its, G, s_


def const_vec(P, w, names):
    """sum = 0: the vector does not depend on M"""
    v = (R(0),) * 3
    for p, c in zip(P, w):
        v = addv(v, mulv(c, p))
    first = next(i for i, c in enumerate(w) if c)
    o = ""
    for i, (c, n) in enumerate(zip(w, names)):
        if c and i != first:
            o += term(c, V(names[first] + n), not o)
    return v, o


def analyse_bary(P, w, mode="k", k=None, w2=None):
    names = "ABC"[:len(P)]
    check_small(*P)
    for i, a in enumerate(P):
        for b in P[:i]:
            if a == b:
                raise Bad("النقط يجب أن تكون متمايزة.")
    left = wsum(w, names)
    right = {"k": k.tex() if k is not None else "", "eq": rf"\left\|{wsum(w2, names)}\right\|" if w2 else "", "dot": "0"}[mode]
    rel = rf"\left\|{left}\right\|={right}" if mode != "dot" else rf"\left({left}\right)\cdot\left({wsum(w2, names)}\right)=0"
    s = Sol(IN + ("النقط:" if len(P) > 2 else "النقطتين:"), ("math", pts(names, P)), f"ومجموعة النقط $M$ من الفضاء حيث:", ("math", rel))
    s1 = sum(w, R(0))
    pic = [("pt", flt(p), n) for p, n in zip(P, names)] + ([("poly", [flt(p) for p in P])] if len(P) > 2 else [("seg", flt(P[0]), flt(P[1]), MUTE)])
    free = [("math", pts(names, P))]
    found = {}

    def reduce(wt, g, key):
        """sum of the vectors -> (items, 'G' point and sum) or the constant vector"""
        st = sum(wt, R(0))
        if st:
            its, G, _ = bary(P, wt, names, g)
            its.append(("text", f"ومن خاصية المرجح: ${wsum(wt, names)}={term(st, V('M' + g), True)}$."))
            return its, G, st, None
        v, o = const_vec(P, wt, names)
        its = [("text", f"مجموع المعاملات معدوم، إذن الشعاع ${wsum(wt, names)}$ لا يتعلق بالنقطة $M$ (علاقة شال):"), ("math", f"{wsum(wt, names)}={o}" + "=" + rf"\vec{{v}}{co(v)}")]
        return its, None, R(0), v
    its, G, sg, v = reduce(w, "G", "a")
    s.add("تبسيط الطرف الأول", its, "a", f"بسّط الشعاع ${left}$.")
    if G:
        pic.append(("pt", flt(G), "G", OK))
        free.append(("math", f"G{co(G)}"))
    if mode == "k":
        if G:
            r = k / abs(sg)
            its = [("math", gather([rf"\left\|{term(sg, V('MG'), True)}\right\|={k.tex()}", same(f"MG=\\frac{{{k.tex()}}}{{{abs(sg).tex()}}}" if abs(sg) != R(1) else f"MG={k.tex()}", r.tex())]))]
            its.append(("ok", f"مجموعة النقط هي سطح الكرة التي مركزها $G$ ونصف قطرها ${r.tex()}$." if r else "مجموعة النقط هي النقطة $G$ وحدها."))
            found.update(kind="sphere" if r else "point", C=G, r=r)
            if r:
                pic.insert(0, ("sphere", flt(G), float(r), SKY))
        else:
            n = norm(v)
            its = [("math", length(r"\left\|\vec{v}\right\|", v)), ("ok", "الطول الثابت يساوي $k$: كل نقط الفضاء تحقق العلاقة." if n == k else "الطول الثابت لا يساوي $k$: مجموعة النقط خالية.")]
            found.update(kind="all" if n == k else "empty")
        s.add("مجموعة النقط", its, "b", "عيّن طبيعة مجموعة النقط $M$ وعناصرها المميزة.")
    else:
        its2, G2, s2, v2 = reduce(w2, "G'", "b")
        s.add("تبسيط الطرف الثاني", its2, "a", f"بسّط الشعاع ${wsum(w2, names)}$.")
        if G2:
            pic.append(("pt", flt(G2), "G'", OK))
            free.append(("math", f"G'{co(G2)}"))
        if mode == "eq":
            its = []
            if G and G2:
                if abs(sg) == abs(s2):
                    if G == G2:
                        its.append(("ok", "$G=G'$، إذن كل نقط الفضاء تحقق العلاقة."))
                        found["kind"] = "all"
                    else:
                        e2, Pm = plane_eq(simple(sub(G2, G))[0], mid(G, G2), "I", PP)
                        its += [("math", rf"{abs(sg).tex() if abs(sg) != R(1) else ''}MG={abs(s2).tex() if abs(s2) != R(1) else ''}MG'"), ("text", "أي $MG=MG'$: مجموعة النقط هي المستوي المحوري للقطعة $[GG']$، يشمل منتصفها $I$ ويعامد $(GG')$:"), ("math", f"I{co(mid(G, G2))}")] + e2
                        found.update(kind="plane", P=Pm)
                else:
                    e = {"xx": R(1), "yy": R(1), "zz": R(1)}
                    c1, c2 = sg * sg, s2 * s2
                    a1, a2 = expand(G, []), expand(G2, [])
                    e = {q: (c1 * a1.get(q, R(0)) - c2 * a2.get(q, R(0))) / (c1 - c2) for q in ("xx", "yy", "zz", "x", "y", "z", "")}
                    its += [("math", rf"{c1.tex()}MG^2={c2.tex()}MG'^2"), ("text", "نكتب $MG^2$ و $MG'^2$ بدلالة $x$ و $y$ و $z$، ثم نبسط:"), ("math", poly2({q: c for q, c in e.items() if c}) + "=0")]
                    C, r2 = squares({q: c for q, c in e.items() if c}, its)
                    kind, r = sphere_end(its, C, r2)
                    found.update(kind=kind, C=C, r2=r2)
                    if kind == "sphere":
                        pic.insert(0, ("sphere", flt(C), float(r), SKY))
            else:
                G0, s0, vv = (G, sg, v2) if G else (G2, s2, v)
                if G0 is None:
                    same_ = norm(v) == norm(v2)
                    its.append(("ok", "الطرفان ثابتان ومتساويان: كل نقط الفضاء تحقق العلاقة." if same_ else "الطرفان ثابتان ومختلفان: المجموعة خالية."))
                    found["kind"] = "all" if same_ else "empty"
                else:
                    n = norm(vv)
                    r = n / abs(s0)
                    gn = "G" if G else "G'"
                    its += [("math", length(r"\left\|\vec{v}\right\|", vv)), ("math", same(f"M{gn}=\\frac{{{n.tex()}}}{{{abs(s0).tex()}}}" if abs(s0) != R(1) else f"M{gn}={n.tex()}", r.tex())), ("ok", f"مجموعة النقط هي سطح الكرة التي مركزها ${gn}$ ونصف قطرها ${r.tex()}$.")]
                    found.update(kind="sphere", C=G0, r=r)
                    pic.insert(0, ("sphere", flt(G0), float(r), SKY))
        else:
            its = []
            if G and G2:
                c = sg * s2
                its += [("math", ("" if c == R(1) else "-" if c == R(-1) else c.tex()) + rf"{V('MG')}\cdot {V("MG'")}=0"), ("text", rf"أي ${V('MG')}\cdot {V("MG'")}=0$.")]
                if G == G2:
                    its.append(("ok", "$G=G'$، إذن $MG^2=0$: المجموعة هي النقطة $G$ وحدها."))
                    found.update(kind="point", C=G)
                else:
                    C, r = mid(G, G2), norm(sub(G2, G)) / R(2)
                    its += [("ok", f"مجموعة النقط هي سطح الكرة التي قطرها $[GG']$: مركزها منتصفها $\\Omega{co(C)}$ ونصف قطرها ${same(r"\frac{GG'}{2}", r.tex())}$.")]
                    found.update(kind="sphere", C=C, r=r)
                    pic.insert(0, ("sphere", flt(C), float(r), SKY))
            elif G or G2:
                G0, s0, vv, gn = (G, sg, v2, "G") if G else (G2, s2, v, "G'")
                if not any(vv):
                    its.append(("ok", "الشعاع الثابت معدوم: كل نقط الفضاء تحقق العلاقة."))
                    found["kind"] = "all"
                else:
                    its.append(("math", rf"{V('M' + gn)}\cdot\vec{{v}}=0"))
                    e2, Pm = plane_eq(simple(vv)[0], G0, gn, PP)
                    its += [("text", rf"مجموعة النقط هي المستوي الذي يشمل ${gn}$ ويعامد $\vec{{v}}$.")] + e2
                    found.update(kind="plane", P=Pm)
            else:
                c = dot(v, v2)
                its += [("math", dot_line(r"\vec{v}\cdot\vec{v'}", v, v2)), ("ok", "الجداء الثابت معدوم: كل نقط الفضاء تحقق العلاقة." if not c else "الجداء الثابت غير معدوم: المجموعة خالية.")]
                found["kind"] = "all" if not c else "empty"
        s.add("مجموعة النقط", its, "b", "عيّن طبيعة مجموعة النقط $M$ وعناصرها المميزة.")
    if found.get("kind") == "plane":
        pic.insert(0, ("plane", flt(found["P"]), [flt(p) for p in P], SKY, "(P)"))
    s.free = [("الشكل", [("svg", D.space(pic))] + free)]
    s.data.update(found)
    return s.out()


MUTE = D.MUT


# ------------------------------------------------------------------ d(M, P) = k d(M, Q)
def analyse_eqd(P, Q, k=R(1)):
    check_small(P, Q)
    if k.sign() <= 0:
        raise Bad("النسبة $k$ عدد موجب تمامًا.")
    nP, nQ = norm(dot(P[:3], P[:3])), norm(dot(Q[:3], Q[:3]))
    rel = f"d(M;(P))={'' if k == R(1) else k.tex()}d(M;(Q))"
    s = Sol(IN + "المستويين:", ("math", rows([rf"(P):\;{pl(P)}", rf"(Q):\;{pl(Q)}"])), f"ومجموعة النقط $M(x;y;z)$ من الفضاء حيث ${rel}$.")
    m = k * nP / nQ
    if m.rat() is None:
        raise Bad(r"النسبة $k\times\frac{\|\vec{n}\|}{\|\vec{n'}\|}$ ليست عددًا ناطقًا هنا. اختر $k$ مثل بكالوريا 2014: $\sqrt{6}\,d(M;(P))=\sqrt{14}\,d(M;(Q))$ أي $k=\frac{\sqrt{14}}{\sqrt{6}}$.")
    fp, fq = pl(P, ""), pl(Q, "")
    its = [("math", rf"\frac{{\left|{fp}\right|}}{{{nP.tex()}}}={'' if k == R(1) else k.tex()}\frac{{\left|{fq}\right|}}{{{nQ.tex()}}}"), ("text", "ومنه:"), ("math", rf"\left|{fp}\right|={m.tex() if m != R(1) else ''}\left|{fq}\right|" if m != R(1) else rf"\left|{fp}\right|=\left|{fq}\right|"),
           ("text", "والعددان لهما القيمة المطلقة نفسها، إذن هما متساويان أو متعاكسان:")]
    res = []
    rhs = lambda sg: fq if sg > 0 and m == R(1) else ("-" if sg < 0 else "") + ("" if m == R(1) else m.tex()) + f"({fq})"
    for sg, word in ((1, "إما"), (-1, "أو")):
        e = tuple(a - sg * m * b for a, b in zip(P, Q))
        if not any(e[:3]):
            its.append(("text", f"{word} ${fp}={rhs(sg)}$" + (": مساواة محققة دائمًا." if not e[3] else ": مساواة مستحيلة.")))
            if not e[3]:
                res.append("all")
            continue
        E, _ = simple(e)
        if next(c for c in E if c).sign() < 0:
            E = mulv(R(-1), E)
        res.append(E)
        its.append(("text", f"{word} ${fp}={rhs(sg)}$، أي ${pl(E)}$."))
    planes = [e for e in res if e != "all"]
    if "all" in res:
        its.append(("ok", "المستويان متوازيان والمساواة محققة دائمًا في حالة: كل نقط الفضاء تحقق العلاقة."))
    elif len(planes) == 2:
        its.append(("ok", "مجموعة النقط هي اتحاد المستويين:"))
        its.append(("result", rows([rf"(R_1):\;{pl(planes[0])}", rf"(R_2):\;{pl(planes[1])}"])))
        if not dot(planes[0], planes[1][:3] + (R(0),)) and k == R(1):
            its.append(("text", "وهما متعامدان: المستويان المنصفان للزوايا بين $(P)$ و $(Q)$."))
    else:
        its.append(("ok", "مجموعة النقط هي المستوي:"))
        its.append(("result", pl(planes[0])))
    s.add("مجموعة النقط", [("text", r"المسافة بين $M$ ومستوٍ $ax+by+cz+d=0$ هي $\frac{|ax+by+cz+d|}{\sqrt{a^2+b^2+c^2}}$:")] + its, "a", "عيّن مجموعة النقط $M$ واكتب معادلة لكل مستوٍ منها.")
    O = (0., 0., 0.)
    pic = [("plane", flt(P), [D.proj(flt(P), O)], SKY, "(P)"), ("plane", flt(Q), [D.proj(flt(Q), O)], OK, "(Q)")]
    s.free = [("الشكل", [("svg", D.space(pic)), ("text", "طولا الشعاعين الناظميين:"), ("math", rows([rf"\left\|\vec{{n}}\right\|={nP.tex()}", rf"\left\|\vec{{n'}}\right\|={nQ.tex()}"]))])]
    s.data.update(planes=planes, all="all" in res)
    return s.out()
