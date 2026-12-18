# -*- coding: utf-8 -*-
"""Space geometry page: relative positions (line and plane, two lines, two planes, three planes) and distances (point and plane, point and line)."""
import math

import space_draw as D
from arith_num import Bad, rows
from cplx_num import R
from space_engine import (Sol, DL, GOLD, IN, OK, PP, QQ, SKY, check_small, collinear, cut_plane, dist_plane, dot_line, foot, foot_draw, gather, lead_pos, length, line_items, normal, on_plane,
                          plane_eq, put_in, same)
from space_num import V, XYZ, add, addv, aff, at, cases, co, dot, eqt, flt, kernel, line_tex, meet, mulv, norm, param, pl, ratio, simple, solve2, sub, sumvals, term

DL2 = r"(\Delta')"


def low(n):
    return n.replace("_1", "₁").replace("_2", "₂").replace("_3", "₃")


def sheet_near(P, pts, u=None):
    """points of a plane drawing: the given points and two points along u"""
    out = [flt(p) for p in pts]
    if u is not None:
        a, w = flt(pts[0]), D.unit(flt(u))
        out += [D.add(a, w, -1.5), D.add(a, w, 1.5)]
    return out


# ------------------------------------------------------------------ a line and a plane
def analyse_lp(A, u, P):
    check_small(A, u, P)
    n = P[:3]
    s = Sol(IN + rf"المستقيم ${DL}$ والمستوي $(P)$ حيث:", ("math", rf"{DL}:\;" + line_tex(A, u)), ("math", rf"(P):\;{pl(P)}"))
    k = dot(n, u)
    its = [("text", rf"$\vec{{u}}{co(u)}$ شعاع توجيه ${DL}$، و $\vec{{n}}{co(n)}$ شعاع ناظمي للمستوي $(P)$:"), ("math", dot_line(r"\vec{u}\cdot\vec{n}", u, n))]
    a = flt(A)
    if k:
        perp = ratio(u, n) is not None
        its.append(("ok", rf"الجداء السلمي غير معدوم، إذن $\vec{{u}}$ لا يعامد $\vec{{n}}$: المستقيم ${DL}$ يقطع المستوي $(P)$ في نقطة." + (rf" وبما أن $\vec{{u}}$ و $\vec{{n}}$ مرتبطان خطيًا فإن ${DL}$ يعامد $(P)$." if perp else "")))
        s.add("الوضع النسبي", its, "a", rf"بيّن أن المستقيم ${DL}$ يقطع المستوي $(P)$" + (" ويعامده." if perp else "."))
        its, t0, I = cut_plane(P, A, u, "(P)")
        s.add("نقطة التقاطع", its + [("result", f"I{co(I)}")], "a", rf"عيّن إحداثيات النقطة $I$ نقطة تقاطع ${DL}$ و $(P)$.")
        i = flt(I)
        pic = [("plane", flt(P), sheet_near(P, [I, A]), SKY, "(P)"), ("line", a, flt(u), GOLD, "(Δ)"), ("pt", i, "I", OK)]
        if not perp:
            its, m = normal(u, n, r"\vec{u}", r"\vec{n}")
            e2, Q = plane_eq(m, A, "A", QQ)
            s.add(rf"المستوي الذي يحوي ${DL}$ ويعامد $(P)$", [("text", r"شعاعه الناظمي يعامد $\vec{u}$ (لأنه يحوي المستقيم) ويعامد $\vec{n}$ (لأنه يعامد $(P)$).")] + its + [("text", rf"وهو يشمل النقطة $A$ من ${DL}$.")] + e2, "b", rf"اكتب معادلة ديكارتية للمستوي $(Q)$ الذي يحوي ${DL}$ ويعامد $(P)$.")
            s.data["Q"] = Q
        s.data.update(kind="cut", I=I, perp=perp)
        s.free = [("الشكل", [("svg", D.space(pic)), ("text", "شعاع التوجيه والشعاع الناظمي:"), ("math", rows([rf"\vec{{u}}{co(u)}", rf"\vec{{n}}{co(n)}"]))])]
        return s.out()
    inside = not at(P, A)
    its += [("text", rf"$\vec{{u}}\cdot\vec{{n}}=0$، إذن ${DL}$ يوازي $(P)$ أو محتوى فيه. نعوض إحداثيات $A$ في معادلة $(P)$:"), ("math", on_plane(P, A) if inside else rf"{on_plane(P, A)}\neq 0")]
    its.append(("ok", rf"إذن $A\in(P)$: المستقيم ${DL}$ محتوى في المستوي $(P)$." if inside else rf"إذن $A\notin(P)$: المستقيم ${DL}$ يوازي المستوي $(P)$ ولا يقطعه."))
    s.add("الوضع النسبي", its, "a", rf"بيّن أن المستقيم ${DL}$ " + ("محتوى في المستوي $(P)$." if inside else "يوازي المستوي $(P)$ تمامًا."))
    if not inside:
        t, d = dist_plane(P, A, "A", PP)
        s.add(rf"المسافة بين ${DL}$ و $(P)$", [("text", rf"كل نقط ${DL}$ على المسافة نفسها من $(P)$، فنحسبها من أجل $A$:"), ("result", t)], "b", rf"احسب المسافة بين المستقيم ${DL}$ والمستوي $(P)$.")
        its, Q = plane_eq(n, A, "A", QQ)
        s.add(rf"المستوي الذي يحوي ${DL}$ ويوازي $(P)$", [("text", rf"المستوي $(Q)$ يوازي $(P)$، إذن $\vec{{n}}{co(n)}$ ناظمي له، وهو يشمل $A$.")] + its, "b", rf"اكتب معادلة ديكارتية للمستوي $(Q)$ الذي يحوي ${DL}$ ويوازي $(P)$.")
        s.data.update(d=d, Q=Q)
    s.data["kind"] = "in" if inside else "par"
    s.free = [("الشكل", [("svg", D.space([("plane", flt(P), sheet_near(P, [A], u), SKY, "(P)"), ("line", a, flt(u), GOLD, "(Δ)"), ("pt", a, "A")])), ("text", "شعاع التوجيه والشعاع الناظمي:"), ("math", rows([rf"\vec{{u}}{co(u)}", rf"\vec{{n}}{co(n)}"]))])]
    return s.out()


# ------------------------------------------------------------------ two lines
def analyse_ll(A, u, B, v):
    check_small(A, u, B, v)
    s = Sol(IN + rf"المستقيمين ${DL}$ و ${DL2}$ حيث:", ("math", rf"{DL}:\;" + line_tex(A, u)), ("math", rf"{DL2}:\;" + line_tex(B, v, "s")))
    k, t = collinear(u, v, r"\vec{u}", r"\vec{v}")
    its = [("text", rf"شعاعا التوجيه: $\vec{{u}}{co(u)}$ للمستقيم ${DL}$ و $\vec{{v}}{co(v)}$ للمستقيم ${DL2}$."), ("text", t)]
    a, b = flt(A), flt(B)
    if k is not None:
        form, same_line, _ = __import__("space_engine").on_line(A, u, B)
        its += [("text", rf"إذن ${DL}$ و ${DL2}$ متوازيان. نختبر النقطة $B{co(B)}$ من ${DL2}$ في تمثيل ${DL}$:"), ("math", form)]
        its.append(("ok", rf"$B\in{DL}$، إذن المستقيمان ${DL}$ و ${DL2}$ منطبقان." if same_line else rf"$B\notin{DL}$، إذن المستقيمان ${DL}$ و ${DL2}$ متوازيان تمامًا."))
        s.add("الوضع النسبي", its, "a", rf"ادرس الوضع النسبي للمستقيمين ${DL}$ و ${DL2}$.")
        if not same_line:
            AB = sub(B, A)
            its, n = normal(u, AB, r"\vec{u}", V("AB"))
            e2, P = plane_eq(n, A, "A", PP)
            s.add("المستوي الذي يحويهما", [("text", rf"المستوي $(P)$ يحوي ${DL}$ والنقطة $B$، فهو موجه بالشعاعين $\vec{{u}}$ و ${V('AB')}{co(AB)}$.")] + its + e2, "b", rf"اكتب معادلة ديكارتية للمستوي $(P)$ الذي يحوي المستقيمين ${DL}$ و ${DL2}$.")
            foot(s, A, u, B, DL, "B", "b", more=False, pos=False)
            s.data.update(P=P, d=s.data["dist"])
        s.data["kind"] = "same" if same_line else "par"
        s.free = [("الشكل", [("svg", D.space([("line", a, flt(u), GOLD, "(Δ)"), ("line", b, flt(v), SKY, "(Δ')"), ("pt", a, "A"), ("pt", b, "B")])), ("text", "شعاعا التوجيه:"), ("math", rows([rf"\vec{{u}}{co(u)}", rf"\vec{{v}}{co(v)}"]))])]
        return s.out()
    E = [{q: c for q, c in (("t", u[i]), ("s", -v[i]), ("", A[i] - B[i])) if c} for i in range(3)]
    best = None
    for i, j in ((0, 1), (0, 2), (1, 2)):
        if u[i] * v[j] - u[j] * v[i]:
            its2, z = solve2(E[i], E[j], ("t", "s"), (f"({i + 1})", f"({j + 1})"))
            c = sum(w.rat() is None or w.rat().denominator > 1 for e in z.values() for w in e.values()) * 10 + len(its2)
            if best is None or c < best[0]:
                best = (c, i, j, its2, z)
    _, i, j, its2, z = best
    m = 3 - i - j
    t0, s0 = z["t"].get("", R(0)), z["s"].get("", R(0))
    left, right = A[m] + u[m] * t0, B[m] + v[m] * s0
    sec = left == right
    sys3 = cases([f"{aff({q: c for q, c in (('', A[r]), ('t', u[r])) if c}, ['', 't'])}={aff({q: c for q, c in (('', B[r]), ('s', v[r])) if c}, ['', 's'])}" for r in range(3)], tag=True)
    its += [("text", rf"إذن ${DL}$ و ${DL2}$ غير متوازيين. نبحث عن نقطة مشتركة، أي عن عددين $t$ و $s$ حيث:"), ("math", sys3), ("text", f"نحل الجملة المكونة من $({i + 1})$ و $({j + 1})$:")] + its2
    its.append(("text", f"نعوض في المعادلة $({m + 1})$: الطرف الأول يساوي ${left.tex()}$ والطرف الثاني يساوي ${right.tex()}$."))
    if sec:
        I = addv(A, u, t0)
        its.append(("ok", rf"المعادلة محققة، إذن ${DL}$ و ${DL2}$ متقاطعان، وهما من نفس المستوي."))
        s.add("الوضع النسبي", its, "a", rf"بيّن أن المستقيمين ${DL}$ و ${DL2}$ متقاطعان.")
        s.add("نقطة التقاطع", [("text", f"نعوض $t={t0.tex()}$ في تمثيل ${DL}$:"), ("result", f"I{co(I)}")], "a", "عيّن إحداثيات نقطة تقاطعهما $I$.")
        w = dot(u, v)
        s.add("التعامد", [("math", dot_line(r"\vec{u}\cdot\vec{v}", u, v)), ("ok", rf"إذن ${DL}$ و ${DL2}$ متعامدان." if not w else rf"الجداء غير معدوم، إذن ${DL}$ و ${DL2}$ غير متعامدين.")], "b", rf"هل المستقيمان ${DL}$ و ${DL2}$ متعامدان؟")
        its, n = normal(u, v, r"\vec{u}", r"\vec{v}")
        e2, P = plane_eq(n, A, "A", PP)
        s.add("المستوي الذي يحويهما", its + e2, "b", rf"اكتب معادلة ديكارتية للمستوي $(P)$ الذي يحوي ${DL}$ و ${DL2}$.")
        s.data.update(kind="cut", I=I, P=P, perp=not w)
        pic = [("plane", flt(P), [flt(I), D.add(flt(I), flt(u)), D.add(flt(I), flt(v))], SKY, "(P)"), ("line", a, flt(u), GOLD, "(Δ)"), ("line", b, flt(v), OK, "(Δ')"), ("pt", flt(I), "I")]
        s.free = [("الشكل", [("svg", D.space(pic)), ("text", "شعاعا التوجيه:"), ("math", rows([rf"\vec{{u}}{co(u)}", rf"\vec{{v}}{co(v)}"]))])]
        return s.out()
    its.append(("ok", rf"المعادلة $({m + 1})$ غير محققة، إذن الجملة ليس لها حل: ${DL}$ و ${DL2}$ ليسا من نفس المستوي."))
    s.add("الوضع النسبي", its, "a", rf"بيّن أن المستقيمين ${DL}$ و ${DL2}$ ليسا من نفس المستوي.")
    its, n = normal(u, v, r"\vec{u}", r"\vec{v}")
    e2, P = plane_eq(n, A, "A", PP)
    s.add(rf"المستوي الذي يحوي ${DL}$ ويوازي ${DL2}$", [("text", r"شعاعه الناظمي يعامد $\vec{u}$ و $\vec{v}$، وهو يشمل $A$.")] + its + e2, "b", rf"اكتب معادلة ديكارتية للمستوي $(P)$ الذي يحوي ${DL}$ ويوازي ${DL2}$.")
    t, d = dist_plane(P, B, "B", PP)
    s.add("المسافة بين المستقيمين", [("text", rf"${DL2}$ يوازي $(P)$، فكل نقاطه على المسافة نفسها من $(P)$. نحسبها من أجل $B$:"), ("result", t)], "b", rf"استنتج المسافة بين النقطة $B$ والمستوي $(P)$.")
    s.data.update(kind="skew", P=P, d=d)
    s.free = [("الشكل", [("svg", D.space([("line", a, flt(u), GOLD, "(Δ)"), ("line", b, flt(v), OK, "(Δ')"), ("pt", a, "A"), ("pt", b, "B")])), ("text", "شعاعا التوجيه:"), ("math", rows([rf"\vec{{u}}{co(u)}", rf"\vec{{v}}{co(v)}"]))])]
    return s.out()


# ------------------------------------------------------------------ two planes
def analyse_pp(P, Q, M=None):
    check_small(P, Q, *([M] if M else []))
    n, m = P[:3], Q[:3]
    s = Sol(IN + "المستويين:", ("math", rows([rf"(P):\;{pl(P)}", rf"(Q):\;{pl(Q)}"])), *([("math", f"A{co(M)}")] if M else []))
    k, t = collinear(n, m, r"\vec{n}", r"\vec{n'}")
    its = [("text", rf"$\vec{{n}}{co(n)}$ شعاع ناظمي للمستوي $(P)$، و $\vec{{n'}}{co(m)}$ شعاع ناظمي للمستوي $(Q)$."), ("text", t)]
    if k is not None:
        same_ = mulv(k, P) == Q
        its.append(("ok", "الشعاعان الناظميان مرتبطان خطيًا، والمعادلتان متناسبتان: المستويان منطبقان." if same_ else "الشعاعان الناظميان مرتبطان خطيًا، والمعادلتان غير متناسبتين: المستويان متوازيان تمامًا."))
        s.add("الوضع النسبي", its, "a", "ادرس الوضع النسبي للمستويين $(P)$ و $(Q)$.")
        if not same_:
            i = next(i for i in range(3) if m[i])
            B = tuple(-Q[3] / m[i] if r == i else R(0) for r in range(3))
            t, d = dist_plane(P, B, "B", PP)
            s.add("المسافة بين المستويين", [("text", f"النقطة $B{co(B)}$ من $(Q)$ لأن ${on_plane(Q, B)}$، إذن:"), ("result", t)], "b", "احسب المسافة بين المستويين $(P)$ و $(Q)$.")
            s.data["d"] = d
        s.data["kind"] = "same" if same_ else "par"
        O = (0., 0., 0.)
        s.free = [("الشكل", [("svg", D.space([("plane", flt(P), [D.proj(flt(P), O)], SKY, "(P)"), ("plane", flt(Q), [D.proj(flt(Q), O)], OK, "(Q)")] if not same_ else [("plane", flt(P), [D.proj(flt(P), O)], SKY, "(P)")])), ("math", rows([rf"\vec{{n}}{co(n)}", rf"\vec{{n'}}{co(m)}"]))])]
        return s.out()
    its.append(("ok", "الشعاعان الناظميان غير مرتبطين خطيًا، إذن المستويان متقاطعان وفق مستقيم."))
    s.add("الوضع النسبي", its, "a", "بيّن أن المستويين $(P)$ و $(Q)$ متقاطعان.")
    w = dot(n, m)
    s.add("التعامد", [("math", dot_line(r"\vec{n}\cdot\vec{n'}", n, m)), ("ok", "إذن $(P)$ و $(Q)$ متعامدان." if not w else "الجداء غير معدوم، إذن المستويان غير متعامدين.")], "a", "هل المستويان $(P)$ و $(Q)$ متعامدان؟")
    f, S, its, (A, u) = meet(P, Q)
    s.add(rf"المستقيم ${DL}$ تقاطع المستويين", [("text", f"نحل الجملة المكونة من معادلتي المستويين، ونضع ${f}=t$ حيث $t$ عدد حقيقي:"), ("math", cases(S, tag=True))] + its + [("text", f"إذن تمثيل وسيطي للمستقيم ${DL}$ (مع ${f}=t$):"), ("result", line_tex(A, u))], "b", rf"عيّن تمثيلًا وسيطيًا للمستقيم ${DL}$ تقاطع $(P)$ و $(Q)$.")
    a, du = flt(A), flt(u)
    near = [D.add(a, D.unit(du), -2), D.add(a, D.unit(du), 2)]
    if M:
        near.append(flt(M))
        d1, v1 = dist_plane(P, M, "A", PP)
        d2, v2 = dist_plane(Q, M, "A", QQ)
        s.add("المسافة بين $A$ والمستويين", [("math", d1), ("math", d2)], "c", "احسب المسافة بين النقطة $A$ وكل من المستويين $(P)$ و $(Q)$.")
        if not v1 and not v2:
            s.add(rf"المسافة بين $A$ و ${DL}$", [("ok", rf"$A$ تنتمي إلى المستويين، إذن تنتمي إلى مستقيم تقاطعهما ${DL}$، والمسافة بينها وبين ${DL}$ معدومة.")], "c", rf"استنتج المسافة بين النقطة $A$ والمستقيم ${DL}$.")
            dd, H = R(0), M
        elif not w:
            dd = norm(v1 * v1 + v2 * v2)
            s.add(rf"المسافة بين $A$ و ${DL}$", [("text", rf"المستويان متعامدان، فإذا كان $H_1$ و $H_2$ مسقطي $A$ عليهما و $H$ مسقطها على ${DL}$ فإن $AH_1HH_2$ مستطيل، ومنه حسب مبرهنة فيثاغورس:"), ("result", same(rf"d(A;{DL})=\sqrt{{d(A;(P))^2+d(A;(Q))^2}}", rf"\sqrt{{{(v1 * v1 + v2 * v2).tex()}}}", dd.tex()))], "c", rf"استنتج المسافة بين النقطة $A$ والمستقيم ${DL}$.")
            H = addv(A, u, -dot(u, sub(A, M)) / dot(u, u))
        else:
            e1, R_ = plane_eq(simple(u)[0], M, "A", "(R)")
            its, _, H = cut_plane(R_, A, u, "(R)")
            AH = sub(H, M)
            dd = norm(AH)
            s.add(rf"المسافة بين $A$ و ${DL}$", [("text", rf"المستوي $(R)$ الذي يشمل $A$ ويعامد ${DL}$ شعاعه الناظمي شعاع توجيه ${DL}$.")] + e1 + [("text", rf"المسقط العمودي $H$ للنقطة $A$ على ${DL}$ هو تقاطع ${DL}$ و $(R)$:")] + its + [("math", f"H{co(H)}"), ("result", rf"d(A;{DL})=" + length("AH", AH))], "c", rf"احسب المسافة بين النقطة $A$ والمستقيم ${DL}$.")
        s.data.update(dA=dd, H=H)
    s.data.update(kind="cut", A=A, u=u, perp=not w)
    pic = [("plane", flt(P), near, SKY, "(P)", du), ("plane", flt(Q), near, OK, "(Q)", du), ("line", a, du, GOLD, "(Δ)")]
    if M:
        h = flt(s.data["H"])
        pic += [("seg", flt(M), h, OK), ("pt", flt(M), "A"), ("pt", h, "H", OK)]
    s.free = [("الشكل", [("svg", D.space(pic)), ("text", "الشعاعان الناظميان:"), ("math", rows([rf"\vec{{n}}{co(n)}", rf"\vec{{n'}}{co(m)}"]))])]
    return s.out()


# ------------------------------------------------------------------ three planes
def analyse_ppp(P, Q, S):
    check_small(P, Q, S)
    L = [("(P_1)", P), ("(P_2)", Q), ("(P_3)", S)]
    s = Sol(IN + "المستويات الثلاثة:", ("math", rows([rf"{n}:\;{pl(p)}" for n, p in L[:2]])), ("math", rf"{L[2][0]}:\;{pl(S)}"))
    pair = next(((i, j) for i, j in ((0, 1), (0, 2), (1, 2)) if ratio(L[i][1][:3], L[j][1][:3]) is None), None)
    if pair is None:
        same_ = [mulv(ratio(P[:3], p[:3]), P) == p for _, p in L[1:]]
        s.add("الوضع النسبي", [("text", "الأشعة الناظمية الثلاثة مرتبطة خطيًا، إذن المستويات الثلاثة متوازية."), ("ok", "المستويات منطبقة: تقاطعها هو المستوي نفسه." if all(same_) else "ليست كلها منطبقة، إذن تقاطع المستويات الثلاثة خالٍ.")], "a", "عيّن تقاطع المستويات الثلاثة.")
        s.free = [("الشكل", [("text", "الأشعة الناظمية مرتبطة خطيًا.")])]
        s.data["kind"] = "plane" if all(same_) else "none"
        return s.out()
    i, j = pair
    k = 3 - i - j
    (ni, pi), (nj, pj), (nk, pk) = L[i], L[j], L[k]
    f, Sy, its, (A, u) = meet(pi, pj, (f"({i + 1})", f"({j + 1})"))
    s.add(f"تقاطع ${ni}$ و ${nj}$", [("text", f"الشعاعان الناظميان للمستويين ${ni}$ و ${nj}$ غير مرتبطين خطيًا، فهما يتقاطعان وفق مستقيم ${DL}$. نضع ${f}=t$:"), ("math", cases([q + rf"\quad{g}" for q, g in zip(Sy, (f"({i + 1})", f"({j + 1})"))]))] + its + [("result", rf"{DL}:\;" + line_tex(A, u))], "a", f"بيّن أن المستويين ${ni}$ و ${nj}$ يتقاطعان وفق مستقيم ${DL}$ يُطلب تعيين تمثيل وسيطي له.")
    c, b = dot(pk, u), at(pk, A)
    its = [("text", rf"نعوض تمثيل ${DL}$ في معادلة ${nk}$:"), ("math", gather([put_in(pk, param(A, u)), aff({q: v for q, v in (("t", c), ("", b)) if v}, ["t", ""]) + "=0"]))]
    a, du = flt(A), flt(u)
    near = [D.add(a, D.unit(du), -2), D.add(a, D.unit(du), 2)]
    if c:
        t0 = -b / c
        I = addv(A, u, t0)
        its += [("text", f"ومنه $t={t0.tex()}$:"), ("result", f"I{co(I)}"), ("ok", f"المستويات الثلاثة تتقاطع في النقطة الوحيدة $I$.")]
        s.data.update(kind="point", I=I)
        q = "عيّن تقاطع المستويات الثلاثة."
    elif not b:
        its.append(("ok", rf"المساواة محققة مهما يكن $t$: ${DL}$ محتوى في ${nk}$، والمستويات الثلاثة تتقاطع وفق المستقيم ${DL}$."))
        s.data["kind"] = "line"
        q = rf"بيّن أن المستويات الثلاثة تتقاطع وفق المستقيم ${DL}$."
    else:
        its.append(("ok", rf"المساواة مستحيلة: ${DL}$ يوازي ${nk}$ تمامًا، إذن تقاطع المستويات الثلاثة خالٍ."))
        s.data["kind"] = "none"
        q = "بيّن أن تقاطع المستويات الثلاثة خالٍ."
    s.add("تقاطع المستويات الثلاثة", its, "b", q)
    pic = [("plane", flt(pi), near, SKY, low(ni), du), ("plane", flt(pj), near, OK, low(nj), du), ("line", a, du, GOLD, "(Δ)")]
    if s.data["kind"] == "point":
        pic.append(("pt", flt(I), "I"))
    s.free = [("الشكل", [("svg", D.space(pic)), ("text", "الأشعة الناظمية:"), ("math", rows([rf"\vec{{n_{r + 1}}}{co(p[:3])}" for r, (_, p) in enumerate(L)]))])]
    return s.out()


# ------------------------------------------------------------------ a point and a plane
def analyse_ptp(A, P, mt=True):
    check_small(A, P)
    n = P[:3]
    s = Sol(IN + f"النقطة $A{co(A)}$ والمستوي $(P)$ ذا المعادلة ${pl(P)}$.")
    v = at(P, A)
    if not v:
        s.add("موقع النقطة $A$", [("text", "نعوض إحداثيات $A$ في معادلة $(P)$:"), ("math", on_plane(P, A)), ("ok", r"إذن $A\in(P)$ والمسافة بينهما $0$.")], "a", "بيّن أن النقطة $A$ تنتمي إلى المستوي $(P)$.")
        s.add(rf"المستقيم العمودي على $(P)$ في $A$", [("text", rf"شعاعه توجيهه هو الشعاع الناظمي $\vec{{n}}{co(n)}$:"), ("result", line_tex(A, n))], "a", rf"اكتب تمثيلًا وسيطيًا للمستقيم ${DL}$ الذي يشمل $A$ ويعامد $(P)$.")
        s.free = [("الشكل", [("svg", D.space([("plane", flt(P), [flt(A)], SKY, "(P)"), ("line", flt(A), flt(n), GOLD, "(Δ)"), ("pt", flt(A), "A")]))])]
        s.data.update(d=R(0), H=A)
        return s.out()
    t, d = dist_plane(P, A, "A", PP)
    s.add("المسافة بين $A$ و $(P)$", [("result", t)], "a", "احسب المسافة بين النقطة $A$ والمستوي $(P)$.")
    s.add(rf"المستقيم ${DL}$ العمودي على $(P)$", [("text", rf"${DL}$ يعامد $(P)$، إذن الشعاع الناظمي $\vec{{n}}{co(n)}$ شعاع توجيه له، وهو يشمل $A$:"), ("result", line_tex(A, n))], "b", rf"اكتب تمثيلًا وسيطيًا للمستقيم ${DL}$ الذي يشمل $A$ ويعامد $(P)$.")
    its, t0, H = cut_plane(P, A, n, "(P)")
    s.add("المسقط العمودي للنقطة $A$", [("text", rf"المسقط العمودي $H$ هو نقطة تقاطع ${DL}$ و $(P)$.")] + its + [("result", f"H{co(H)}"), ("text", "تحقق:"), ("math", length("AH", sub(H, A)))], "b", "عيّن إحداثيات النقطة $H$ المسقط العمودي للنقطة $A$ على $(P)$.")
    A2 = sub(mulv(R(2), H), A)
    s.add("نظيرة $A$ بالنسبة إلى $(P)$", [("text", "$H$ منتصف القطعة $[AA']$، إذن $x_{A'}=2x_H-x_A$، وبالمثل للترتيب والرقم:"), ("result", f"A'{co(A2)}")], "b", "عيّن إحداثيات النقطة $A'$ نظيرة $A$ بالنسبة إلى المستوي $(P)$.")
    its, Q = plane_eq(n, A, "A", QQ)
    s.add("المستوي الذي يشمل $A$ ويوازي $(P)$", [("text", rf"$(Q)$ يوازي $(P)$، إذن $\vec{{n}}{co(n)}$ ناظمي له.")] + its, "c", "اكتب معادلة ديكارتية للمستوي $(Q)$ الذي يشمل $A$ ويوازي $(P)$.")
    a, h = flt(A), flt(H)
    sph = []
    if mt:
        r2 = d * d
        eq = "+".join(f"({q}{term(-c, '', False)})^2" if c else f"{q}^2" for q, c in zip(XYZ, A)) + f"={r2.tex()}"
        s.add("سطح الكرة التي تمس $(P)$ (رياضيات وتقني رياضي)", [("text", f"نصف قطرها هو المسافة بين مركزها $A$ والمستوي $(P)$، أي $r={d.tex()}$:"), ("result", eq), ("ok", "وهي تمس المستوي $(P)$ في النقطة $H$.")], "c", "اكتب معادلة لسطح الكرة $(S)$ التي مركزها $A$ وتمس المستوي $(P)$، وعيّن نقطة التماس.")
        s.data["S"] = (A, r2)
    far = D.add(h, D.frame(flt(n))[0], 1.0)
    s.free = [("الشكل", [("svg", D.space([("plane", flt(P), [a, h], SKY, "(P)"), ("seg", a, h, OK), ("sq", h, a, far), ("pt", a, "A"), ("pt", h, "H", OK)])), ("text", "الشعاع الناظمي:"), ("math", rf"\vec{{n}}{co(n)}")])]
    s.data.update(d=d, H=H, A2=A2, Q=Q)
    return s.out()


# ------------------------------------------------------------------ a point and a line
def analyse_ptl(M, A, u):
    check_small(M, A, u)
    s = Sol(IN + rf"النقطة $A{co(M)}$ والمستقيم ${DL}$ حيث:", ("math", rf"{DL}:\;" + line_tex(A, u)))
    s.add(rf"عناصر المستقيم ${DL}$", [("text", "من التمثيل الوسيطي:"), ("result", rows([f"B{co(A)}", rf"\vec{{u}}{co(u)}"]))], "a", rf"عيّن نقطة $B$ وشعاع توجيه $\vec{{u}}$ للمستقيم ${DL}$.")
    H = foot(s, A, u, M, DL, "A", "a")
    if H != M:
        s.full[3][1].append(("svg", foot_draw(A, u, M, H, "A", "(Δ)")))
    s.free = [("الشكل", [("svg", D.space([("line", flt(A), flt(u), GOLD, "(Δ)"), ("drop", flt(M)), ("pt", flt(M), "A")])), ("text", "شعاع توجيه المستقيم:"), ("math", rf"\vec{{u}}{co(u)}")])]
    return s.out()
