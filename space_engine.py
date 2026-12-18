# -*- coding: utf-8 -*-
"""Space geometry page: points and planes, lines and their representations -> detailed solutions (methods of the teacher's summary: normal vector by a system, no vector product)."""
import math
from fractions import Fraction as F

import space_draw as D
from arith_engine import Sol as _Sol
from integ_tex import _cut, chain, width
from arith_num import Bad, rows
from cplx_num import R
from space_num import (SP, V, XYZ, add, addv, aff, at, cases, co, dot, eqt, flt, kernel, lin3, line_tex, mulv, norm, par, param, pl, plane_tex, ratio, simple, solve2, sub,
                       sumvals, term, times)

SKY, GOLD, MUT, OK = D.SKY, D.GOLD, D.MUT, D.OK
IN = r"في الفضاء المنسوب إلى المعلم المتعامد والمتجانس $(O;\vec{i},\vec{j},\vec{k})$ نعتبر "
DL, PP, QQ = r"(\Delta)", "(P)", "(Q)"


# ------------------------------------------------------------------ formulas cut to fit a phone
def eqsides(t):
    """split at the '=' outside the braces"""
    out, d, b = [], 0, 0
    for i, ch in enumerate(t):
        d += {"{": 1, "}": -1}.get(ch, 0)
        if ch == "=" and not d:
            out.append(t[b:i])
            b = i + 1
    return out + [t[b:]]


def fitm(t):
    """a chain a = b = c too wide for a phone -> one equality a line (lessonui writes up to 37 digits smaller)"""
    if r"\begin{gathered}" in t and t.endswith(r"\end{gathered}") and t.count(r"\begin") == 1:
        L = [fitm(q) for q in t[len(r"\begin{gathered}"):-len(r"\end{gathered}")].split(r"\\[5pt] ")]
        return r"\begin{gathered}" + r"\\[5pt] ".join(L) + r"\end{gathered}"
    if "&" in t or r"\\" in t or "cases" in t or width(t) <= 30:
        return t
    p = eqsides(t)
    if len(p) == 2 and width(p[0]) > 30 and width(p[1]) < 8:        # a long left side = a short number: the left side on two or three lines
        L, cur = [], ""
        for q in _cut(p[0]):
            if cur and width(cur + q) > 28:
                L.append(cur)
                cur = q
            else:
                cur += q
        L = ["&" + q if not i else r"&\quad " + q for i, q in enumerate(L + [cur])]
        L[-1] += "=" + p[1]
        return r"\begin{aligned}" + r"\\[5pt] ".join(L) + r"\end{aligned}"
    return chain(p[0], *p[1:]) if len(p) > 1 else t


def _fit(its):
    return [(k, fitm(c)) if k in ("math", "result") else (k, c) for k, c in its]


class Sol(_Sol):
    def add(s, title, its, *a, **k):
        super().add(title, _fit(its), *a, **k)

    def out(s):
        s.free = [(t, _fit(its)) for t, its in s.free]
        return super().out()


# ------------------------------------------------------------------ pieces of solutions
def pts(names, L):
    """A(1;2;3) ; B(...) side by side"""
    return rows([f"{n}{co(p)}" for n, p in zip(names, L)])


def vecs(*L):
    """coordinates of vectors: (name, value)"""
    return rows([f"{V(n)}{co(v)}" for n, v in L])


def uniq(L):
    return [q for i, q in enumerate(L) if q not in L[:i]]


def same(*L):
    """a = b = c without repeating the same writing"""
    return "=".join(uniq(L))


def gather(L):
    L = uniq(L)
    return L[0] if len(L) == 1 else r"\begin{gathered}" + r"\\[5pt] ".join(L) + r"\end{gathered}"


def dots(u, v):
    """u.v with the numbers: 2 x (-1) + 3 x 4 + 0 x 1"""
    return "+".join(rf"{par(a) if i else a.tex()}\times {par(b)}" for i, (a, b) in enumerate(zip(u, v)))


def dot_line(n, u, v):
    return f"{n}={dots(u, v)}={dot(u, v).tex()}"


def sq(c):
    t = c.tex()
    return (rf"\left({t}\right)" if r"\frac" in t else f"({t})" if t[0] == "-" or len(c.t) > 1 else t) + "^2"


def sqs(v):
    return "+".join(sq(c) for c in v)


def root_tex(v2):
    r = norm(v2)
    return same(rf"\sqrt{{{v2.tex()}}}", r.tex())


def length(n, v):
    return rf"{n}=\sqrt{{{sqs(v)}}}={root_tex(dot(v, v))}"


def clear(P):
    """the same plane with whole coefficients -> (plane, sentence or '')"""
    Q, k = simple(P)
    if (k.sign() < 0) != (next(c for c in Q if c).sign() < 0):
        Q, k = mulv(R(-1), Q), -k
    if k == R(1) or any(q.rat() is None for q in Q):
        return P, ""
    return Q, f"بالضرب في ${k.tex()}$"


def put_pt(P, M):
    """2(1)-(-3)+5(0)+4: the coordinates put in the equation, the constant left out when P has three numbers"""
    o = ""
    if not any(M[:3]):                  # the origin: only the constant is left
        return "+".join("0" for a in P[:3] if a) + (term(P[3], "", False) if len(P) > 3 and P[3] else "")
    for a, b in zip(P, M):
        if a:
            s = "" if not o and a == R(1) else "+" if a == R(1) else "-" if a == R(-1) else term(a, "", not o)
            t = b.tex()
            o += s + (f"({t})" if t[0] == "-" or abs(a) != R(1) or len(b.t) > 1 else t)
    return o + (term(P[3], "", not o) if len(P) > 3 and P[3] else "")


def on_plane(P, M):
    """the numbers of M in the equation of P, with the value"""
    return same(put_pt(P, M), at(P, M).tex())


def plane_eq(n, M, m, who):
    """equation of the plane of normal n through M -> items, plane"""
    d = -dot(n, M)
    its = [("text", f"معادلة ديكارتية للمستوي ${who}$ من الشكل: ${lin3(n)}+d=0$."),
           ("text", f"والنقطة ${m}$ تنتمي إلى ${who}$، إذن: ${put_pt(n, M)}+d=0$، ومنه $d={d.tex()}$.")]
    P, how = clear((*n, d))
    if how:
        its.append(("text", f"المعادلة هي ${pl((*n, d))}$، و{how}:"))
    its.append(("result", rf"{who}:\;{pl(P)}"))
    return its, P


def put_in(P, e):
    """a(x0 + u t) + ... = 0: the representation put in the equation"""
    o = ""
    for a, q in zip(P, e):
        if a and q:
            o += times(a, q, not o)
    return o + (term(P[3], "", not o) if P[3] else "") + "=0"


def affine(k, c, t="t"):
    return {a: b for a, b in ((t, k), ("", c)) if b}


def cut_plane(P, A, u, who, t="t"):
    """line (A, u) and the plane P -> items, value of t, point"""
    k, c = dot(P, u), at(P, A)
    v = -c / k
    H = addv(A, u, v)
    return [("text", f"نعوض $x$ و $y$ و $z$ بدلالة ${t}$ في معادلة ${who}$:"), ("math", gather([put_in(P, param(A, u, t)), aff(affine(k, c, t), [t, ""]) + "=0"])),
            ("text", f"ومنه ${t}={v.tex()}$، وبالتعويض في التمثيل الوسيطي نجد: $x={H[0].tex()}$ و $y={H[1].tex()}$ و $z={H[2].tex()}$.")], v, H


def on_line(A, u, M, t="t"):
    """is M on the line -> formula, bool, value of the parameter"""
    L, val = [], []
    for a, b, m in zip(A, u, M):
        if b:
            v = (m - a) / b
            val.append(v)
            L.append(f"{aff(affine(b, a, t))}={m.tex()}" + (rf"\;,\;{t}={v.tex()}" if a or b != R(1) else ""))
        else:
            val.append(None if a == m else "no")
            L.append(f"{a.tex()}={m.tex()}" if a == m else rf"{a.tex()}\neq {m.tex()}")
    T = [v for v in val if isinstance(v, R)]
    ok = not any(isinstance(v, str) for v in val) and all(v == T[0] for v in T)
    return cases(L), ok, T[0] if ok else None


def dist_plane(P, M, m, who):
    """distance of a point to a plane -> formula, value"""
    n2 = dot(P, P)
    r, v = norm(n2), abs(at(P, M))
    d = v / r
    low = r.tex() if r.rat() else rf"\sqrt{{{n2.tex()}}}"
    if not v:
        return rf"d({m};{who})=\frac{{\left|{put_pt(P, M)}\right|}}{{\sqrt{{{sqs([c for c in P[:3] if c])}}}}}=0", R(0)
    return same(rf"d({m};{who})=\frac{{\left|{put_pt(P, M)}\right|}}{{\sqrt{{{sqs([c for c in P[:3] if c])}}}}}", v.tex() if r == R(1) else rf"\frac{{{v.tex()}}}{{{low}}}", d.tex()), d


def normal(u, v, nu, nv):
    """normal vector of the plane of two vectors, by the system -> items, n"""
    E = [{k: c for k, c in zip("abc", w) if c} for w in (u, v)]
    its, n = kernel(u, v)
    return [("text", rf"ليكن $\vec{{n}}(a;b;c)$ شعاعًا ناظميًا. إذن $\vec{{n}}\cdot {nu}=0$ و $\vec{{n}}\cdot {nv}=0$، أي:"), ("math", cases([eqt(e, ("a", "b", "c")) for e in E], tag=True))] + its + [("result", rf"\vec{{n}}{co(n)}")], n


def check_small(*L):
    for p in L:
        for c in p:
            if any(abs(q.numerator) > 10 ** 4 or q.denominator > 10 ** 4 for q in c.t.values()):
                raise Bad("خذ أعدادًا أصغر.")


def collinear(u, v, nu, nv):
    """(k, sentence); k = None when the vectors are not parallel"""
    k = ratio(u, v)
    if k is not None:
        return k, rf"نلاحظ أن ${nv}={'' if k == R(1) else '-' if k == R(-1) else k.tex()}{nu}$، إذن الشعاعان ${nu}$ و ${nv}$ مرتبطان خطيًا."
    q = []
    for a, b in zip(u, v):
        if a and b:
            q.append((b / a, rf"\frac{{{b.tex()}}}{{{a.tex()}}}"))
        elif a or b:
            return None, rf"إحداثية معدومة في أحد الشعاعين وغير معدومة في الآخر، إذن الإحداثيات غير متناسبة والشعاعان ${nu}$ و ${nv}$ غير مرتبطين خطيًا."
    a, b = next((a, b) for i, b in enumerate(q) for a in q[:i] if a[0] != b[0])
    return None, rf"لدينا ${a[1]}\neq {b[1]}$، إذن الإحداثيات غير متناسبة والشعاعان ${nu}$ و ${nv}$ غير مرتبطين خطيًا."


def direction(u, who, what="توجيه"):
    """whole direction vector of a line, with a sentence when it changes"""
    w, k = simple(u)
    return w, "" if k == R(1) else rf"ونأخذ الشعاع $\vec{{u'}}{co(w)}$ المرتبط به خطيًا"


# ------------------------------------------------------------------ triangle
def nature(P, N="ABC"):
    """lengths and nature of a triangle -> (kind, vertex, items)"""
    A, B, C = P
    S = {N[0] + N[1]: sub(B, A), N[0] + N[2]: sub(C, A), N[1] + N[2]: sub(C, B)}
    L2 = {k: dot(v, v) for k, v in S.items()}
    its = [("math", length(k, v)) for k, v in S.items()]
    E = list(S)
    eq = [(a, b) for i, a in enumerate(E) for b in E[i + 1:] if L2[a] == L2[b]]
    if len(eq) == 3:
        return "equi", None, its + [("ok", f"الأطوال الثلاثة متساوية، إذن المثلث ${N}$ متقايس الأضلاع.")]
    big = max(E, key=lambda e: float(L2[e]))
    v = next(c for c in N if c not in big)
    o = [c for c in N if c != v]
    pt = dict(zip(N, P))
    u, w = sub(pt[o[0]], pt[v]), sub(pt[o[1]], pt[v])
    if eq:
        its.append(("text", f"لدينا ${eq[0][0]}={eq[0][1]}$، إذن المثلث ${N}$ متساوي الساقين رأسه ${next(c for c in eq[0][0] if c in eq[0][1])}$."))
    its.append(("math", dot_line(rf"{V(v + o[0])}\cdot {V(v + o[1])}", u, w)))
    if not dot(u, w):
        its.append(("ok", f"الشعاعان ${V(v + o[0])}$ و ${V(v + o[1])}$ متعامدان، إذن المثلث ${N}$ قائم في ${v}$" + (" ومتساوي الساقين." if eq else ".")))
        return "right", v, its
    its.append(("ok", f"الجداء السلمي غير معدوم في الرأس ${v}$ المقابل لأطول ضلع، إذن المثلث ${N}$ ليس قائمًا" + (": هو متساوي الساقين فقط." if eq else "، وأضلاعه مختلفة: هو مثلث كيفي.")))
    return "iso" if eq else "any", v, its


def area(P, kind, v, N="ABC"):
    """area of the triangle -> items, value"""
    pt = dict(zip(N, P))
    if kind == "equi":
        a2 = dot(sub(P[1], P[0]), sub(P[1], P[0]))
        S = R({3: F(1, 4)}) * a2
        return [("text", r"مساحة مثلث متقايس الأضلاع طول ضلعه $a$ هي $\frac{\sqrt{3}}{4}a^2$:"), ("result", same(rf"S_{{{N}}}=\frac{{\sqrt{{3}}}}{{4}}\times {a2.tex()}", S.tex()))], S
    o = [c for c in N if c != v]
    u, w = sub(pt[o[0]], pt[v]), sub(pt[o[1]], pt[v])
    a, b, c = norm(u), norm(w), dot(u, w)
    m2 = dot(u, u) * dot(w, w)
    S = norm(m2 - c * c) / R(2)
    if kind == "right":
        return [("text", f"المثلث قائم في ${v}$:"), ("result", same(rf"S_{{{N}}}=\frac{{1}}{{2}}\times {v}{o[0]}\times {v}{o[1]}", rf"\frac{{1}}{{2}}\times {a.tex()}\times {b.tex()}", S.tex()))], S
    h = rf"\widehat{{{o[0]}{v}{o[1]}}}"
    return [("math", rf"\cos {h}=\frac{{{V(v + o[0])}\cdot {V(v + o[1])}}}{{{v}{o[0]}\times {v}{o[1]}}}=\frac{{{c.tex()}}}{{{a.tex()}\times {b.tex()}}}"),
            ("math", rf"\sin^2 {h}=1-\cos^2 {h}=1-\frac{{{(c * c).tex()}}}{{{m2.tex()}}}={(R(1) - c * c / m2).tex()}"),
            ("text", "ومنه المساحة:"), ("result", same(rf"S_{{{N}}}=\frac{{1}}{{2}}\times {v}{o[0]}\times {v}{o[1]}\times\sin {h}", S.tex()))], S


def distinct(L):
    for i, (a, p) in enumerate(L):
        for b, q in L[:i]:
            if p == q:
                raise Bad(f"النقطتان ${b}$ و ${a}$ متطابقتان: غيّر الإحداثيات.")
    check_small(*[p for _, p in L])


def three(s, A, B, C):
    """first sections common to three and four points: not on a line, equation of (ABC)"""
    AB, AC = sub(B, A), sub(C, A)
    k, t = collinear(AB, AC, V("AB"), V("AC"))
    its = [("math", vecs(("AB", AB), ("AC", AC))), ("text", t)]
    if k is not None:
        return AB, AC, k, its, None
    s.add("النقط $A$ و $B$ و $C$ تعيّن مستويًا", its + [("ok", "إذن النقط $A$ و $B$ و $C$ ليست في استقامية، فهي تعيّن مستويًا $(ABC)$.")], "a", "بيّن أن النقط $A$ و $B$ و $C$ تعيّن مستويًا.")
    its, n = normal(AB, AC, V("AB"), V("AC"))
    s.add("شعاع ناظمي للمستوي $(ABC)$", its, "a", r"عيّن شعاعًا ناظميًا $\vec{n}$ للمستوي $(ABC)$.")
    its, P = plane_eq(n, A, "A", "(ABC)")
    its += [("text", "تحقق من أجل النقطتين $B$ و $C$:"), ("math", gather([on_plane(P, B), on_plane(P, C)]))]
    s.add("معادلة ديكارتية للمستوي $(ABC)$", its, "a", "استنتج معادلة ديكارتية للمستوي $(ABC)$.")
    s.data.update(n=n, P=P)
    return AB, AC, None, its, P


def analyse_tri(A, B, C):
    distinct([("A", A), ("B", B), ("C", C)])
    s = Sol(IN + "النقط:", ("math", pts("ABC", (A, B, C))))
    AB, AC, k, its, P = three(s, A, B, C)
    BC = sub(C, B)
    a, b, c = flt(A), flt(B), flt(C)
    named = [("drop", p) for p in (a, b, c)] + [("pt", a, "A"), ("pt", b, "B"), ("pt", c, "C")]
    free = [("text", "الأشعة:"), ("math", vecs(("AB", AB), ("AC", AC), ("BC", BC)))]
    if k is not None:
        s.add("استقامية النقط", its + [("ok", "إذن النقط $A$ و $B$ و $C$ في استقامية: لا تعيّن مستويًا وحيدًا.")], "a", "بيّن أن النقط $A$ و $B$ و $C$ في استقامية.")
        its, u = line_items(A, AB, "(AB)", "A", V("AB"))
        s.add("تمثيل وسيطي للمستقيم $(AB)$", its, "b", "اكتب تمثيلًا وسيطيًا للمستقيم $(AB)$ الذي يشمل النقط الثلاث.")
        s.free = [("الشكل", [("svg", D.space([("line", a, flt(AB), GOLD)] + named))] + free)]
        s.data.update(kind="line", u=u)
        return s.out()
    s.add("تمثيل وسيطي للمستوي $(ABC)$", [("text", rf"$M(x;y;z)\in(ABC)$ معناه يوجد عددان حقيقيان $t$ و $s$ حيث ${V('AM')}=t{V('AB')}+s{V('AC')}$:"), ("result", plane_tex(A, AB, AC))], "a", "اكتب تمثيلًا وسيطيًا للمستوي $(ABC)$.")
    kind, v, its = nature((A, B, C))
    s.add("الأطوال وطبيعة المثلث $ABC$", its, "b", "احسب الأطوال $AB$ و $AC$ و $BC$، ثم عيّن طبيعة المثلث $ABC$.")
    its, S = area((A, B, C), kind, v)
    s.add("مساحة المثلث $ABC$", its, "b", "احسب مساحة المثلث $ABC$.")
    G = mulv(R(F(1, 3)), addv(addv(A, B), C))
    s.add("مركز ثقل المثلث $ABC$", [("math", r"x_G=\frac{x_A+x_B+x_C}{3}" + f"=\\frac{{{sumvals([A[0], B[0], C[0]])}}}{{3}}={G[0].tex()}"), ("text", "وبالمثل من أجل الترتيب والرقم:"), ("result", f"G{co(G)}")], "b", "عيّن إحداثيات النقطة $G$ مركز ثقل المثلث $ABC$.")
    w, how = direction(BC, "(BC)")
    its, Q = plane_eq(w, A, "A", QQ)
    s.add("المستوي العمودي على $(BC)$", [("text", rf"المستوي $(Q)$ يعامد $(BC)$، إذن الشعاع ${V('BC')}{co(BC)}$ ناظمي له" + (f"، {how}" if how else "") + ".")] + its, "c", "اكتب معادلة ديكارتية للمستوي $(Q)$ الذي يشمل $A$ ويعامد المستقيم $(BC)$.")
    s.free = [("الشكل", [("svg", D.space([("poly", [a, b, c]), ("seg", a, b), ("seg", b, c), ("seg", a, c)] + named))] + free)]
    s.data.update(kind=kind, v=v, S=S, G=G, Q=Q)
    return s.out()


def line_items(A, u, who, m, nu=r"\vec{u}", t="t"):
    """representation of the line through A -> items, whole direction vector"""
    w, how = direction(u, who)
    return [("text", rf"${who}$ يشمل النقطة ${m}{co(A)}$، والشعاع ${nu}{co(u)}$ شعاع توجيه له" + (f"، {how}" if how else "") + ":"), ("result", line_tex(A, w, t))], w


# ------------------------------------------------------------------ four points
def analyse_tetra(A, B, C, E):
    distinct([("A", A), ("B", B), ("C", C), ("D", E)])
    s = Sol(IN + "النقط:", ("math", pts("ABCD", (A, B, C, E))))
    AB, AC, k, its, P = three(s, A, B, C)
    if k is not None:
        raise Bad("النقط $A$ و $B$ و $C$ في استقامية: غيّر واحدة منها حتى تعيّن مستويًا.")
    n, AD = s.data["n"], sub(E, A)
    a, b, c, d = map(flt, (A, B, C, E))
    edges = [("seg", a, b), ("seg", b, c), ("seg", a, c)]
    named = [("pt", a, "A"), ("pt", b, "B"), ("pt", c, "C"), ("pt", d, "D")]
    free = [("text", "الأشعة:"), ("math", vecs(("AB", AB), ("AC", AC), ("AD", AD)))]
    if not at(P, E):
        i, j = next((i, j) for i, j in ((0, 1), (0, 2), (1, 2)) if AB[i] * AC[j] - AB[j] * AC[i])
        eqs = [{k_: q for k_, q in (("x", AB[r]), ("y", AC[r]), ("", -AD[r])) if q} for r in range(3)]
        its, z = solve2(eqs[i], eqs[j], ("x", "y"))
        x, y = z["x"].get("", R(0)), z["y"].get("", R(0))
        m = 3 - i - j
        s.add("النقط من نفس المستوي", [("text", "نعوض إحداثيات $D$ في معادلة $(ABC)$:"), ("math", on_plane(P, E)), ("ok", r"إذن $D\in(ABC)$: النقط $A$ و $B$ و $C$ و $D$ من نفس المستوي.")], "b", "بيّن أن النقط $A$ و $B$ و $C$ و $D$ من نفس المستوي.")
        s.add("الارتباط الخطي للأشعة", [("text", rf"نبحث عن عددين حقيقيين $x$ و $y$ حيث ${V('AD')}=x{V('AB')}+y{V('AC')}$. نبدأ بإحداثيتين:"), ("math", cases([eqt(eqs[i], ("x", "y")), eqt(eqs[j], ("x", "y"))], tag=True))] + its
              + [("text", f"والإحداثية الباقية محققة: ${dots((AB[m], AC[m]), (x, y))}={AD[m].tex()}$."), ("result", f"{V('AD')}=" + (term(x, V("AB"), True) + term(y, V("AC"), not x)))],
              "b", rf"عيّن العددين الحقيقيين $x$ و $y$ حيث ${V('AD')}=x{V('AB')}+y{V('AC')}$.")
        s.free = [("الشكل", [("svg", D.space([("plane", flt(P), [a, b, c, d], SKY, "(ABC)")] + edges + [("seg", a, d, GOLD), *named]))] + free)]
        s.data.update(flat=True, x=x, y=y)
        return s.out()
    s.add("النقط ليست من نفس المستوي", [("text", "نعوض إحداثيات $D$ في معادلة $(ABC)$:"), ("math", rf"{on_plane(P, E)}\neq 0"), ("ok", r"إذن $D\notin(ABC)$: النقط $A$ و $B$ و $C$ و $D$ ليست من نفس المستوي، و $ABCD$ رباعي وجوه.")], "b", "بيّن أن النقط $A$ و $B$ و $C$ و $D$ ليست من نفس المستوي.")
    t, h = dist_plane(P, E, "D", "(ABC)")
    s.add("المسافة بين $D$ و $(ABC)$", [("result", t)], "b", "احسب المسافة بين النقطة $D$ والمستوي $(ABC)$.")
    s.add("المستقيم العمودي على $(ABC)$", [("text", rf"المستقيم ${DL}$ يعامد $(ABC)$، إذن الشعاع الناظمي $\vec{{n}}{co(n)}$ شعاع توجيه له، وهو يشمل $D$:"), ("result", line_tex(E, n))], "c", rf"اكتب تمثيلًا وسيطيًا للمستقيم ${DL}$ الذي يشمل $D$ ويعامد المستوي $(ABC)$.")
    its, _, H = cut_plane(P, E, n, "(ABC)")
    w = flt(H)
    on = next((m for m, q in zip("ABC", (A, B, C)) if q == H), "")
    far = max((a, b, c), key=lambda p: math.dist(p, w))
    pic = D.space([("plane", flt(P), [a, b, c, w], SKY, "(ABC)"), ("poly", [a, b, c])] + edges + [("seg", a, d), ("seg", b, d), ("seg", c, d), ("seg", d, w, OK), ("sq", w, d, far)] + named + ([] if on else [("pt", w, "H", OK)]))
    s.add("المسقط العمودي للنقطة $D$", [("text", rf"$H$ هي نقطة تقاطع ${DL}$ مع $(ABC)$.")] + its + [("result", f"H{co(H)}")] + ([("ok", f"النقطة $H$ هي النقطة ${on}$ نفسها.")] if on else [])
          + [("text", "تحقق (المسافة نفسها):"), ("math", length("DH", sub(H, E))), ("svg", pic)], "c", "عيّن إحداثيات النقطة $H$ المسقط العمودي للنقطة $D$ على المستوي $(ABC)$.")
    role = None
    if not on:
        q = [dot(sub(m, H), sub(m, H)) for m in (A, B, C)]
        if q[0] == q[1] == q[2]:
            role = ("مركز الدائرة المحيطة بالمثلث $ABC$", [("math", f"HA^2=HB^2=HC^2={q[0].tex()}"), ("ok", "النقطة $H$ من المستوي $(ABC)$ ومتساوية المسافة عن $A$ و $B$ و $C$، إذن هي مركز الدائرة المحيطة بالمثلث $ABC$.")])
        elif not dot(sub(H, A), sub(C, B)) and not dot(sub(H, B), AC):
            role = ("نقطة تلاقي ارتفاعات المثلث $ABC$", [("math", dot_line(rf"{V('AH')}\cdot {V('BC')}", sub(H, A), sub(C, B))), ("math", dot_line(rf"{V('BH')}\cdot {V('AC')}", sub(H, B), AC)), ("ok", "إذن $(AH)$ و $(BH)$ ارتفاعان في المثلث $ABC$، والنقطة $H$ هي نقطة تلاقي ارتفاعاته.")])
        elif mulv(R(3), H) == addv(addv(A, B), C):
            role = ("مركز ثقل المثلث $ABC$", [("text", "نحسب مجموع الأشعة:"), ("math", rf"{V('HA')}+{V('HB')}+{V('HC')}=\vec{{0}}"), ("ok", "إذن $H$ مركز ثقل المثلث $ABC$.")])
        if role:
            s.add("خاصية النقطة $H$", role[1], "c", f"بيّن أن $H$ هي {role[0]}.")
    kind, vx, its = nature((A, B, C))
    s.add("الأطوال وطبيعة المثلث $ABC$", its, "d", "احسب الأطوال $AB$ و $AC$ و $BC$، ثم عيّن طبيعة المثلث $ABC$.")
    its, S = area((A, B, C), kind, vx)
    s.add("مساحة المثلث $ABC$", its, "d", "احسب مساحة المثلث $ABC$.")
    vol = S * h / R(3)
    s.add("حجم رباعي الوجوه $ABCD$", [("text", "القاعدة هي المثلث $ABC$ والارتفاع هو $DH$:"), ("result", same(r"V=\frac{1}{3}\times S_{ABC}\times DH", rf"\frac{{1}}{{3}}\times {S.tex()}\times {h.tex()}", vol.tex()))], "d", "احسب حجم رباعي الوجوه $ABCD$.")
    s.free = [("الشكل", [("svg", D.space([("poly", [a, b, c]), ("drop", d)] + edges + [("seg", a, d, GOLD), ("seg", b, d, GOLD), ("seg", c, d, GOLD), *named]))] + free)]
    s.data.update(H=H, h=h, S=S, vol=vol, kind=kind, role=role and role[0])
    return s.out()


# ------------------------------------------------------------------ a point and a line
def foot(s, A, u, C, who, m, key, t="t", more=True, pos=True):
    """position, projection, distance, study of CM^2, perpendicular plane: sections added to s -> H"""
    form, ok, t0 = on_line(A, u, C, t)
    its = [("text", f"نعوض إحداثيات ${m}$ في التمثيل الوسيطي:"), ("math", form)]
    if ok:
        s.add(f"موقع النقطة ${m}$", its + [("ok", rf"نجد القيمة نفسها $t={t0.tex()}$، إذن ${m}\in{who}$ والمسافة بينهما $0$.")], key, f"هل تنتمي النقطة ${m}$ إلى المستقيم ${who}$؟")
        s.data.update(H=C, dist=R(0), t0=t0)
        return C
    if pos:
        s.add(f"موقع النقطة ${m}$", its + [("ok", rf"لا توجد قيمة واحدة للوسيط ${t}$ تحقق المعادلات الثلاث، إذن ${m}\notin{who}$.")], key, f"بيّن أن النقطة ${m}$ لا تنتمي إلى المستقيم ${who}$.")
    w = sub(A, C)                                                # CM = w + t u
    e = param(w, u, t)
    k, q = dot(u, u), dot(u, w)
    v = -q / k
    H = addv(A, u, v)
    CH = sub(H, C)
    s.add(f"المسقط العمودي للنقطة ${m}$", [("text", f"$H$ نقطة من ${who}$، إذن يوجد ${t}$ حيث $H({SP.join(aff(x) for x in param(A, u, t))})$، ومنه:"), ("math", f"{V(m + 'H')}({SP.join(aff(x) for x in e)})"),
                                           ("text", rf"والمستقيم $({m}H)$ يعامد ${who}$، إذن ${V(m + 'H')}\cdot\vec{{u}}=0$ حيث $\vec{{u}}{co(u)}$ شعاع توجيه ${who}$:"), ("math", gather([put_in((*u, R(0)), e), aff(affine(k, q, t), [t, ""]) + "=0"])),
                                           ("text", f"ومنه ${t}={v.tex()}$، وبالتعويض:"), ("result", f"H{co(H)}")], key, f"عيّن إحداثيات النقطة $H$ المسقط العمودي للنقطة ${m}$ على المستقيم ${who}$.")
    d = norm(CH)
    s.add(f"المسافة بين ${m}$ و ${who}$", [("math", f"{V(m + 'H')}{co(CH)}"), ("result", rf"d({m};{who})=" + length(m + "H", CH))], key, f"استنتج المسافة بين النقطة ${m}$ والمستقيم ${who}$.")
    s.data.update(H=H, dist=d, t0=v)
    if not more:
        return H
    c0 = dot(w, w)
    power = [(t + "^2", k), (t, q * 2), ("", c0)]
    f = "".join(term(b, a, not i) for i, (a, b) in enumerate(power) if b)
    squares = "+".join(f"{z}^2" if z.isalnum() else f"({z})^2" for z in (aff(x) for x in e if x))
    s.add(rf"دراسة الدالة $h({t})={m}M^2$", [("text", rf"من أجل كل نقطة $M$ من ${who}$ وسيطها ${t}$:"), ("math", gather([rf"h({t})={squares}", f"h({t})={f}", f"h'({t})={aff(affine(k * 2, q * 2, t), [t, ''])}"])),
                                             ("text", f"المشتقة تنعدم عند ${t}={v.tex()}$، وهي سالبة قبل هذه القيمة وموجبة بعدها، إذن $h$ متناقصة ثم متزايدة."), ("ok", f"المسافة ${m}M$ أصغر ما يمكن عندما ${t}={v.tex()}$، أي عندما تنطبق $M$ على $H$، وقيمتها ${d.tex()}$.")], key + "h",
          rf"$M$ نقطة من ${who}$ وسيطها ${t}$. ادرس تغيرات الدالة $h$ حيث $h({t})={m}M^2$، ثم استنتج أصغر قيمة للمسافة ${m}M$.")
    its, P = plane_eq(simple(u)[0], C, m, PP)
    s.add(f"المستوي العمودي على ${who}$", [("text", rf"المستوي $(P)$ يعامد ${who}$، إذن شعاع توجيهه $\vec{{u}}{co(simple(u)[0])}$ ناظمي له.")] + its + [("text", "ونعوض إحداثيات $H$ في معادلته:"), ("math", on_plane(P, H)), ("ok", f"إذن $H$ هي نقطة تقاطع $(P)$ و ${who}$.")], key + "h",
          f"اكتب معادلة ديكارتية للمستوي $(P)$ الذي يشمل ${m}$ ويعامد ${who}$، وبيّن أن $H$ تنتمي إليه.")
    s.data.update(H=H, dist=d, t0=v, Pp=P)
    return H


def foot_draw(A, u, C, H, m, name, more=()):
    a, c, h = flt(A), flt(C), flt(H)
    L = [("line", a, flt(u), GOLD, name)]
    if H != C:
        L += [("seg", c, h, OK), ("sq", h, c, a if math.dist(a, h) > 1e-9 else D.add(a, flt(u)))]
        if not any(math.dist(h, p[1]) < 1e-9 for p in more):
            L.append(("pt", h, "H", OK))
    return D.space(L + [*more, ("pt", c, m)])


def analyse_two(A, B, C=None):
    distinct([("A", A), ("B", B)] + ([("C", C)] if C else []))
    AB = sub(B, A)
    N, L = ("ABC", (A, B, C)) if C else ("AB", (A, B))
    s = Sol(IN + ("النقط:" if C else "النقطتين:"), ("math", pts(N, L)))
    its, u = line_items(A, AB, "(AB)", "A", V("AB"))
    s.add("تمثيل وسيطي للمستقيم $(AB)$", its, "a", "اكتب تمثيلًا وسيطيًا للمستقيم $(AB)$.")
    pic = [("pt", flt(A), "A"), ("pt", flt(B), "B")]
    first = [("line", flt(A), flt(u), GOLD, "(AB)"), *[("drop", flt(p)) for p in L], *pic]
    if C:
        H = foot(s, A, u, C, "(AB)", "C", "b")
        if H != C:
            AC = sub(C, A)
            its, n = normal(AB, AC, V("AB"), V("AC"))
            e2, P = plane_eq(n, A, "A", "(ABC)")
            s.add("معادلة المستوي $(ABC)$", its + e2, "c", "اكتب معادلة ديكارتية للمستوي $(ABC)$ الذي يشمل المستقيم $(AB)$ والنقطة $C$.")
            s.data["P"] = P
            s.full[2][1].append(("svg", foot_draw(A, u, C, H, "C", "(AB)", pic)))
        first.append(("pt", flt(C), "C"))
    else:
        for n, i, nm in (("z", 2, r"(O;\vec{i},\vec{j})"), ("x", 0, r"(O;\vec{j},\vec{k})")):
            if u[i]:
                v = -A[i] / u[i]
                K = addv(A, u, v)
                s.add(f"التقاطع مع المستوي ${nm}$", [("text", f"معادلة المستوي ${nm}$ هي ${n}=0$:"), ("math", f"{aff(param(A, u)[i])}=0"), ("text", f"ومنه $t={v.tex()}$:"), ("result", f"{'K' if i == 2 else 'L'}{co(K)}")], "b", f"عيّن نقطة تقاطع المستقيم $(AB)$ مع المستوي ${nm}$.")
            else:
                s.add(f"الوضع النسبي مع المستوي ${nm}$", [("text", f"على المستقيم $(AB)$ لدينا ${n}={A[i].tex()}$ مهما يكن $t$، ومعادلة المستوي هي ${n}=0$."), ("ok", "إذن المستقيم $(AB)$ محتوى في هذا المستوي." if not A[i] else "إذن المستقيم $(AB)$ يوازي هذا المستوي ولا يقطعه.")], "b", f"عيّن الوضع النسبي للمستقيم $(AB)$ والمستوي ${nm}$.")
    s.free = [("الشكل", [("svg", D.space(first)), ("text", "شعاع توجيه:"), ("math", vecs(("AB", AB)))])]
    s.data["u"] = u
    return s.out()


# ------------------------------------------------------------------ from one representation to another
def lead_pos(P):
    """first coefficient positive, whole numbers"""
    P = simple(P)[0]
    return mulv(R(-1), P) if next(c for c in P if c).sign() < 0 else P


def analyse_pcart(A, u, v):
    """plane given by two parameters -> equation"""
    check_small(A, u, v)
    s = Sol(IN + "المستوي $(P)$ المعرّف بالتمثيل الوسيطي:", ("math", plane_tex(A, u, v)))
    s.add("عناصر المستوي $(P)$", [("text", "من أجل $t=0$ و $s=0$ نجد نقطة من $(P)$، ومعاملات $t$ ومعاملات $s$ هي إحداثيات شعاعي التوجيه:"), ("result", rows([f"A{co(A)}", rf"\vec{{u}}{co(u)}", rf"\vec{{v}}{co(v)}"])), ("text", collinear(u, v, r"\vec{u}", r"\vec{v}")[1]), ("ok", "إذن $(P)$ مستوٍ فعلًا.")], "a", r"عيّن نقطة $A$ من $(P)$ وشعاعي توجيه $\vec{u}$ و $\vec{v}$ له.")
    E = [{k: c for k, c in (("t", u[i]), ("s", v[i]), ("", A[i]), (XYZ[i], R(-1))) if c} for i in range(3)]
    best = None
    for i, j in ((0, 1), (0, 2), (1, 2)):
        if u[i] * v[j] - u[j] * v[i]:
            its, z = solve2(E[i], E[j], ("t", "s"), (f"({i + 1})", f"({j + 1})"))
            c = sum(w.rat() is None or w.rat().denominator > 1 for e in z.values() for w in e.values()) * 10 + len(its) + sum(len(e) for e in z.values())
            if best is None or c < best[0]:
                best = (c, i, j, its, z)
    _, i, j, its, z = best
    m = 3 - i - j
    e = add(add({"": A[m], XYZ[m]: R(-1)}, z["t"], u[m]), z["s"], v[m])
    P = lead_pos(tuple(e.get(k, R(0)) for k in (*XYZ, "")))
    o = A[m].tex() if A[m] else ""
    for k, q in (("t", u[m]), ("s", v[m])):
        if q and z[k]:
            o += times(q, z[k], not o)
    s.add("حذف الوسيطين", [("text", "نكتب المعادلات الثلاث:"), ("math", cases([f"{XYZ[k]}={aff({a: b for a, b in (('', A[k]), ('t', u[k]), ('s', v[k])) if b}, ['', 't', 's'])}" for k in range(3)], tag=True)), ("text", f"نعيّن $t$ و $s$ من المعادلتين $({i + 1})$ و $({j + 1})$:")] + its
          + [("text", f"نعوض في المعادلة $({m + 1})$:" if u[m] or v[m] else f"المعادلة $({m + 1})$ لا تحتوي على $t$ ولا على $s$:"), ("math", gather([f"{XYZ[m]}={o or 0}", f"{XYZ[m]}={aff({k: c for k, c in e.items() if k != XYZ[m]})}"])), ("text", "ومنه معادلة ديكارتية للمستوي $(P)$:"), ("result", rf"(P):\;{pl(P)}")], "b", "بحذف الوسيطين $t$ و $s$، اكتب معادلة ديكارتية للمستوي $(P)$.")
    n = P[:3]
    s.add("التحقق بالشعاع الناظمي", [("text", rf"من المعادلة: $\vec{{n}}{co(n)}$ شعاع ناظمي للمستوي $(P)$."), ("math", dot_line(r"\vec{n}\cdot\vec{u}", n, u)), ("math", dot_line(r"\vec{n}\cdot\vec{v}", n, v)), ("text", "والنقطة $A$ تحقق المعادلة:"), ("math", on_plane(P, A)), ("ok", "النتيجة صحيحة.")], "b", r"تحقق من النتيجة باستعمال شعاع ناظمي للمستوي $(P)$.")
    a = flt(A)
    b, c = D.add(a, flt(u)), D.add(a, flt(v))
    s.free = [("الشكل", [("svg", D.space([("plane", flt(P), [a, b, c], SKY, "(P)"), ("vec", a, b, GOLD, "u"), ("vec", a, c, OK, "v"), ("pt", a, "A")])), ("text", "نقطة وشعاعا توجيه:"), ("math", rows([f"A{co(A)}", rf"\vec{{u}}{co(u)}", rf"\vec{{v}}{co(v)}"]))])]
    s.data.update(P=P)
    return s.out()


def easiest(c):
    """the unknown written with the others: coefficient 1 or -1 first, no fraction if possible"""
    return min((i for i in range(3) if c[i]), key=lambda i: (abs(c[i]) != R(1), sum((q / c[i]).rat() is None or (q / c[i]).rat().denominator > 1 for q in c), i))


def analyse_pparam(P):
    """equation of a plane -> two parameters"""
    check_small(P)
    n, O = P[:3], (R(0),) * 3
    s = Sol(IN + f"المستوي $(P)$ ذا المعادلة ${pl(P)}$.")
    s.add("شعاع ناظمي للمستوي $(P)$", [("text", "معاملات $x$ و $y$ و $z$ هي إحداثيات شعاع ناظمي:"), ("result", rf"\vec{{n}}{co(n)}")], "a", "عيّن شعاعًا ناظميًا للمستوي $(P)$.")
    i = easiest(n)
    j, k = (q for q in range(3) if q != i)
    e = {a: b for a, b in (("", -P[3] / n[i]), (XYZ[j], -n[j] / n[i]), (XYZ[k], -n[k] / n[i])) if b}
    A, u, v = (tuple(e.get(key, R(0)) if q == i else R(1) if q == one else R(0) for q in range(3)) for key, one in (("", -1), (XYZ[j], j), (XYZ[k], k)))
    s.add("تمثيل وسيطي للمستوي $(P)$", [("text", f"نكتب ${XYZ[i]}$ بدلالة المجهولين الآخرين:"), ("math", f"{XYZ[i]}={aff(e, ['', XYZ[j], XYZ[k]])}"), ("text", f"نضع ${XYZ[j]}=t$ و ${XYZ[k]}=s$ حيث $t$ و $s$ عددان حقيقيان:"), ("result", plane_tex(A, u, v))], "b", "اكتب تمثيلًا وسيطيًا للمستوي $(P)$.")
    B, C = addv(A, u), addv(A, v)
    s.add("ثلاث نقط من $(P)$ وشعاعا توجيه", [("text", "نعطي للوسيطين $(t;s)$ القيم $(0;0)$ ثم $(1;0)$ ثم $(0;1)$:"), ("math", pts("ABC", (A, B, C))), ("text", "ومعاملات $t$ ومعاملات $s$ هي إحداثيات شعاعي التوجيه:"), ("result", rows([rf"\vec{{u}}{co(u)}", rf"\vec{{v}}{co(v)}"])), ("text", "تحقق:"), ("math", dot_line(r"\vec{n}\cdot\vec{u}", n, u)), ("math", dot_line(r"\vec{n}\cdot\vec{v}", n, v))], "b", "استنتج ثلاث نقط من المستوي $(P)$ ليست في استقامية، وشعاعي توجيه له.")
    cut = [(q, tuple(-P[3] / n[q] if r == q else R(0) for r in range(3))) for q in range(3) if n[q]] if P[3] else []
    if cut:
        AX = ("محور الفواصل", "محور التراتيب", "محور الرواقم")
        its = []
        for nm, (q, K) in zip("IJK", cut):
            zero = " و ".join(f"${XYZ[r]}=0$" for r in range(3) if r != q)
            its += [("text", f"على {AX[q]}: {zero}، إذن ${term(n[q], XYZ[q], True)}{term(P[3], '', False)}=0$، أي ${XYZ[q]}={K[q].tex()}$.")]
        its.append(("result", pts("IJK", [K for _, K in cut])))
        its += [("text", f"معامل ${XYZ[q]}$ معدوم، إذن $(P)$ يوازي {AX[q]}.") for q in range(3) if not n[q]]
        s.add("نقط التقاطع مع محاور المعلم", its, "c", "عيّن نقط تقاطع المستوي $(P)$ مع محاور المعلم.")
    t, d = dist_plane(P, O, "O", PP)
    s.add("المسافة بين المبدأ والمستوي $(P)$", [("result", t)], "c", "احسب المسافة بين المبدأ $O$ والمستوي $(P)$.")
    near = [flt(K) for _, K in cut] if len(cut) > 1 else [flt(q) for q in (A, B, C)]
    s.free = [("الشكل", [("svg", D.space([("plane", flt(P), near, SKY, "(P)")] + ([("poly", near)] if len(cut) == 3 else []) + [("pt", flt(K), q) for q, (_, K) in zip("IJK", cut)])), ("text", "شعاع ناظمي:"), ("math", rf"\vec{{n}}{co(n)}")])]
    s.data.update(A=A, u=u, v=v, cut=[K for _, K in cut], d=d)
    return s.out()


def analyse_lsys(A, u):
    """line given by a parameter -> two planes"""
    check_small(A, u)
    s = Sol(IN + rf"المستقيم ${DL}$ المعرّف بالتمثيل الوسيطي:", ("math", line_tex(A, u)))
    s.add(rf"عناصر المستقيم ${DL}$", [("text", "من أجل $t=0$ نجد نقطة منه، ومعاملات $t$ هي إحداثيات شعاع توجيه:"), ("result", rows([f"A{co(A)}", rf"\vec{{u}}{co(u)}"]))], "a", rf"عيّن نقطة وشعاع توجيه للمستقيم ${DL}$.")
    i = easiest(u)
    e = {k: c for k, c in ((XYZ[i], u[i].inv()), ("", -A[i] / u[i])) if c}
    its, Q = [("text", f"من عبارة ${XYZ[i]}$ نجد: $t={aff(e, [XYZ[i], ''])}$.")], []
    for k in range(3):
        if k == i:
            continue
        if not u[k]:
            P = tuple(R(1) if j == k else R(0) for j in range(3)) + (-A[k],)
            its.append(("text", f"العبارة ${XYZ[k]}={A[k].tex()}$ لا تحتوي على $t$، فهي معادلة مستوٍ."))
        else:
            g = add(add({"": A[k]}, e, u[k]), {XYZ[k]: R(-1)})
            P = lead_pos(tuple(g.get(q, R(0)) for q in (*XYZ, "")))
            its.append(("text", f"نعوض في عبارة ${XYZ[k]}$: ${XYZ[k]}={(A[k].tex() if A[k] else '') + times(u[k], e, not A[k])}$، أي ${pl(P)}$."))
        Q.append(P)
    n1, n2 = Q[0][:3], Q[1][:3]
    a, w = flt(A), D.unit(flt(u))
    near = [D.add(a, w, -2), D.add(a, w, 2)]
    pic = D.space([("plane", flt(Q[0]), near, SKY, "(P₁)", w), ("plane", flt(Q[1]), near, OK, "(P₂)", w), ("line", a, flt(u), GOLD, "(Δ)"), ("pt", a, "A")])
    s.add(rf"${DL}$ تقاطع مستويين", its + [("text", rf"إذن ${DL}$ هو تقاطع المستويين $(P_1)$ و $(P_2)$:"), ("result", cases([pl(q) for q in Q])), ("svg", pic)], "b", rf"اكتب ${DL}$ على شكل جملة معادلتين ديكارتيتين لمستويين $(P_1)$ و $(P_2)$ يتقاطعان وفقه.")
    s.add("التحقق", [("text", "الشعاعان الناظميان للمستويين:"), ("math", rows([rf"\vec{{n_1}}{co(n1)}", rf"\vec{{n_2}}{co(n2)}"])), ("math", dot_line(r"\vec{n_1}\cdot\vec{u}", n1, u)), ("math", dot_line(r"\vec{n_2}\cdot\vec{u}", n2, u)), ("ok", r"الشعاع $\vec{u}$ يعامد الشعاعين الناظميين، إذن النتيجة صحيحة.")], "b", "تحقق من النتيجة باستعمال الشعاعين الناظميين.")
    s.free = [("الشكل", [("svg", D.space([("line", a, flt(u), GOLD, "(Δ)"), ("drop", a), ("vec", a, D.add(a, flt(u)), SKY, "u"), ("pt", a, "A")])), ("text", "نقطة وشعاع توجيه:"), ("math", rows([f"A{co(A)}", rf"\vec{{u}}{co(u)}"]))])]
    s.data.update(Q=Q)
    return s.out()
