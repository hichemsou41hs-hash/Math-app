# -*- coding: utf-8 -*-
"""Complex numbers: transformations z' = az + b (translation, homothety, rotation, direct similarity), their writing, the canonical analysis and the composition."""
import cmath
import math
from fractions import Fraction as F

import cplx_draw as D
from arith_engine import Sol
from arith_num import Bad, al, rows
from cplx_engine import algebra, arg_items, mod_chain, node, short_ang, small, summed
from cplx_geo import GOLD, MUT, SKY, guard, point
from cplx_num import R, Z, ang, br, cis, coef, eit, ev, expo, plus, root, tex, trig, typed
from integ_tex import chain, width

PLANE = r"في المستوي المركب المنسوب إلى المعلم المتعامد والمتجانس $(O;\vec{u},\vec{v})$ "
NAME = {"t": "انسحاب", "h": "تحاكٍ", "r": "دوران", "s": "تشابه مباشر"}


def img(a, b, v="z"):
    """a v + b"""
    return plus(br(a.tex()) + v if summed(a) else coef(a, v), b.tex() if b else "")


def kind_of(a, b):
    if not a:
        raise Bad("المعامل $a$ يجب أن يكون غير معدوم.")
    if a == Z(1):
        return "t" if b else "id"
    return "h" if not a.y else "r" if a.abs2() == R(1) else "s"


def center(a, b):
    return b / (Z(1) - a)


def where(w):
    """المبدأ O or النقطة Omega(w)"""
    return "المبدأ $O$" if not w else "النقطة " + point(r"\Omega", w)


def angle_tex(a):
    k = a.arg()
    return r"\theta" if k is None else ang(k)


def sentence(a, b, f="f"):
    """full description of z' = az + b"""
    k = kind_of(a, b)
    if k == "id":
        return f"${f}$ هو التحويل المطابق: كل نقطة صورتها هي نفسها"
    if k == "t":
        return f"${f}$ انسحاب شعاعه $\\vec{{w}}$ ذو اللاحقة ${b.tex()}$"
    w = where(center(a, b))
    if k == "h":
        return f"${f}$ تحاكٍ مركزه {w} ونسبته ${a.tex()}$" + (" (أي تناظر بالنسبة إلى هذه النقطة)" if a == Z(-1) else "")
    th = a.arg()
    last = f"وزاويته ${ang(th)}$" if th is not None else (f"وزاويته $\\theta$ حيث $\\cos\\theta={(a.x / r).tex()}$ و $\\sin\\theta={(a.y / r).tex()}$" if (r := a.abs2().sqrt()) is not None else "وزاويته عمدة العدد $a$")
    return f"${f}$ دوران مركزه {w} {last}" if k == "r" else f"${f}$ تشابه مباشر مركزه {w} ونسبته ${root(a.abs2())}$ {last}"


def center_items(a, b):
    """the invariant point, z = az + b"""
    w, c = center(a, b), Z(1) - a
    its = [("text", r"نبحث عن النقطة الصامدة $\Omega(\omega)$، وهي حل المعادلة $z=" + img(a, b) + "$:")] if width(img(a, b)) < 14 else [("text", r"نبحث عن النقطة الصامدة $\Omega(\omega)$، وهي حل المعادلة:"), ("math", "z=" + img(a, b))]
    if not b:
        return its + [("math", f"{coef(c, 'z')}=0"), ("text", r"إذن $\omega=0$: النقطة الصامدة هي المبدأ $O$.")]
    its.append(("math", chain(r"\omega", r"\frac{b}{1-a}", rf"\frac{{{b.tex()}}}{{{c.tex()}}}" if c != Z(1) and "frac" not in b.tex() + c.tex() and not typed(("/", node(b), node(c)), w) else "", w.tex() if not c.y else "")))
    if c.y:
        q = algebra(("/", node(b), node(c)), r"\omega")
        its += q
    return its


def nature_items(a, b, f="f"):
    """items that identify z' = az + b"""
    k = kind_of(a, b)
    if k == "id":
        return [("ok", f"إذن {sentence(a, b, f)}.")]
    if k == "t":
        return [("text", f"الكتابة من الشكل $z'=z+b$ حيث $b={b.tex()}$."), ("ok", f"إذن {sentence(a, b, f)}.")]
    if k == "h":
        its = [("text", f"المعامل $a={a.tex()}$ عدد حقيقي يختلف عن $0$ وعن $1$، إذن ${f}$ تحاكٍ نسبته ${a.tex()}$.")]
    else:
        it, th = arg_items(a, "a")
        its = [("text", "طويلة المعامل $a$ وعمدته:"), ("math", mod_chain(a, "a"))] + it
        if th is not None:
            its.append(("math", chain("a", expo(a.abs2(), th))) if chain("a", expo(a.abs2(), th)) != "a=" + a.tex() else ("text", "هذا هو الشكل الأسي للمعامل."))
        its.append(("text", (f"$|a|=1$ و $a\\neq 1$، إذن ${f}$ دوران." if k == "r" else f"المعامل $a$ غير حقيقي و $|a|\\neq 1$، إذن ${f}$ تشابه مباشر نسبته $|a|$ وزاويته عمدة $a$.")))
    return its + center_items(a, b) + [("ok", f"إذن {sentence(a, b, f)}.")]


def drawing(a, b, M=None, name="A"):
    """a point, its image, the centre and the angle"""
    A, B, k = complex(a), complex(b), kind_of(a, b)
    if k == "id":
        return None
    w = complex(center(a, b)) if k != "t" else 0j
    m = complex(M) if M is not None else w + (1.5 if k != "t" else 0) + (0 if k != "h" else .6j)
    if M is not None and k != "t" and abs(m - w) < 1e-9:
        return D.plane([("pt", w, name)])
    n = name if M is not None else "M"
    p = A * m + B
    if k == "t":
        return D.plane([("vec", m, p), ("pt", m, n, SKY), ("pt", p, n + "'")])
    it = [("seg", w, m, SKY), ("seg", w, p, GOLD)]
    if k != "h":
        t0 = cmath.phase(m - w)
        th = cmath.phase(A)
        q = a.arg()
        it.append(("ang", w, t0, t0 + th, short_ang(q) if q is not None else "θ"))
    return D.plane(it + [("pt", w, "Ω" if abs(w) > 1e-9 else "", MUT), ("pt", m, n, SKY), ("pt", p, n + "'")])


def _tail(s, a, b, M, f="f", name="A", canon=True):
    """sections after the identification: reduced writing, canonical analysis, effect, image of a point"""
    k = kind_of(a, b)
    if k in ("r", "s", "h"):
        w = center(a, b)
        if k == "s" and canon and a.arg() is not None:
            c, th = where(w), ang(a.arg())
            r = root(a.abs2())
            s.add("التحليل القانوني", [("text", f"$z'-\\omega=a(z-\\omega)$ حيث $a={expo(a.abs2(), a.arg())}$، أي جداء العدد الحقيقي الموجب ${r}$ والعدد ${eit(a.arg())}$."),
                                       ("ok", f"إذن ${f}=h\\circ r=r\\circ h$ حيث $r$ الدوران الذي مركزه {c} وزاويته ${th}$، و $h$ التحاكي الذي له نفس المركز ونسبته ${r}$.")], "b", f"أعط التحليل القانوني للتشابه ${f}$.")
        if k in ("s", "h"):
            r2 = a.abs2()
            r = root(r2)
            s.add("الأثر على الأطوال والمساحات", [("text", f"التحويل ${f}$ يضرب الأطوال في ${r}$ والمساحات في ${r2.tex()}$." if r != "1" else f"التحويل ${f}$ يحافظ على الأطوال والمساحات."), ("text", f"مثلًا صورة دائرة نصف قطرها $2$ هي دائرة نصف قطرها ${root(r2 * 4)}$.")], "b", f"كيف يؤثر ${f}$ على الأطوال والمساحات؟")
    if M is not None:
        p = a * M + b
        guard(p)
        m = br(M.tex())
        t = (br(a.tex(), False) + ("" if summed(M) else r"\times ") + m if a != Z(1) else M.tex())
        its = [("result", chain(f"z_{{{name}'}}", plus(t, b.tex() if b else ""), p.tex()))]
        if k in ("r", "s") and M != center(a, b):
            w = r"\Omega" if center(a, b) else "O"
            th = a.arg()
            if k == "r" and th is not None:
                n = "متقايس الأضلاع" if abs(th) == F(1, 3) else f"قائم في ${w}$ ومتساوي الساقين" if abs(th) == F(1, 2) else f"متساوي الساقين رأسه ${w}$"
                its.append(("ok", f"لدينا ${w} {name}'={w} {name}$ والزاوية $(\\overrightarrow{{{w} {name}}};\\overrightarrow{{{w} {name}'}})={ang(th)}+2k\\pi$: المثلث ${w} {name}{name}'$ {n}."))
            elif k == "s" and th is not None and abs(th) == F(1, 2):
                its.append(("ok", f"الزاوية قائمة: المثلث ${w} {name}{name}'$ قائم في ${w}$."))
            elif k == "s" and a.x == R(1) and abs(a.y) == R(1):
                its.append(("ok", f"لدينا $a-1={(a - Z(1)).tex()}$، إذن المثلث ${w} {name}{name}'$ قائم في ${name}$ ومتساوي الساقين."))
        elif M == center(a, b) if k in ("r", "s", "h") else False:
            its.append(("text", f"النقطة ${name}$ هي المركز، فهي صامدة."))
        s.add(f"صورة النقطة ${name}$", its, "c", f"عيّن لاحقة النقطة ${name}'$ صورة ${name}$ بالتحويل ${f}$.")
        s.data["img"] = complex(p)


def _free(s, a, b, M=None, f="f", name="A"):
    g = drawing(a, b, M, name)
    k = kind_of(a, b)
    s.free = [("طبيعة التحويل", [("text", f"${f}$ {NAME.get(k, 'التحويل المطابق')}" + (":" if g else "."))] + ([("svg", g), ("text", "النقطة بالأزرق وصورتها بالذهبي.")] if g else []))]
    s.data.update(kind=k, a=complex(a), b=complex(b), w=complex(center(a, b)) if k not in ("t", "id") else None)


def analyse_trans(na, nb, M=None):
    """z' = az + b -> nature and elements"""
    a, b = ev(na), ev(nb)
    m = ev(M) if M is not None else None
    guard(a, b, *([m] if m is not None else []))
    kind_of(a, b)
    ta, tb = tex(na), tex(nb)
    wr = plus("z" if a == Z(1) else (br(ta, False) if ta != "-1" else "-") + "z", tb if b else "")
    s = Sol(PLANE + "نعتبر التحويل النقطي $f$ الذي يرفق بكل نقطة $M(z)$ النقطة $M'(z')$ حيث:", ("math", "z'=" + wr), *([f"ونعتبر النقطة $A$ ذات اللاحقة ${m.tex()}$."] if m is not None else []))
    pre = []
    for nd, v, n in ((na, a, "a"), (nb, b, "b")):
        if v and not typed(nd, v):
            pre += algebra(nd, n)
    s.add("طبيعة التحويل وعناصره المميزة", pre + nature_items(a, b), "a", "عيّن طبيعة التحويل $f$ وعناصره المميزة.")
    _tail(s, a, b, m)
    _free(s, a, b, m)
    return s.out()


def _write_items(a, b, w, at, f):
    """z' - w = a (z - w) developed"""
    W = f"({plus('z', (-w).tex())})" if w else "z"
    if "frac" in W:
        W = rf"\left({plus('z', (-w).tex())}\right)"
    first = (plus("z'", (-w).tex()) if w else "z'") + "=" + (at if at in ("", "-") else br(at)) + W
    its = [("text", (f"مركزه $\\Omega$ ذات اللاحقة ${w.tex()}$" if w else "مركزه المبدأ $O$") + "، إذن:"), ("math", first if width(first) < 27 else al([f"&{plus(chr(122) + chr(39), (-w).tex())}", f"&={(at if at in ('', '-') else br(at)) + W}"]))]
    if at != a.tex():
        its += [("text", "حيث:"), ("math", chain(at, trig(a.abs2(), a.arg()), a.tex()))]
    return its + [("text", "وبعد النشر والاختزال:"), ("result", "z'=" + img(a, b))]


def analyse_elem(kind, w, k=None, th=None, M=None):
    """from the elements to z' = az + b: kind t (w = vector), h, r, s"""
    vw = ev(w)
    m = ev(M) if M is not None else None
    guard(vw, *([m] if m is not None else []))
    if kind == "t":
        if not vw:
            raise Bad("شعاع الانسحاب يجب أن يكون غير معدوم.")
        a, b = Z(1), vw
        what = f"الانسحاب الذي شعاعه $\\vec{{w}}$ ذو اللاحقة ${vw.tex()}$"
    else:
        if kind in ("h", "s"):
            if k.y or not k or k == Z(1) and kind == "h":
                raise Bad("نسبة التحاكي عدد حقيقي يختلف عن $0$ وعن $1$." if kind == "h" else "نسبة التشابه عدد حقيقي موجب تمامًا.")
            if kind == "s" and k.x.sign() < 0:
                raise Bad("نسبة التشابه عدد حقيقي موجب تمامًا.")
        if kind == "h":
            a, at = k, k.tex()
        else:
            u = cis(th)
            if u is None:
                raise Bad("هذه الزاوية ليس لها قيم مضبوطة بسيطة: خذ مضاعفات $\\frac{\\pi}{12}$.")
            a = u * k if kind == "s" else u
            if not a.y and (kind == "r" and a == Z(1)):
                raise Bad("هذه الزاوية مضاعف لـ $2\\pi$: التحويل مطابق.")
            at = expo(a.abs2(), th)
            if a == Z(1):
                raise Bad("هذا التحويل مطابق: كل نقطة صامدة.")
        b = vw - a * vw
        guard(a, b)
        c = "المبدأ $O$" if not vw else "النقطة " + point(r"\Omega", vw)
        what = {"h": f"التحاكي الذي مركزه {c} ونسبته ${k.tex() if k is not None else ''}$", "r": f"الدوران الذي مركزه {c} وزاويته ${ang(th) if th is not None else ''}$", "s": f"التشابه المباشر الذي مركزه {c} ونسبته ${k.tex() if k is not None else ''}$ وزاويته ${ang(th) if th is not None else ''}$"}[kind]
    s = Sol(PLANE + f"نعتبر $f$ {what}" + (f"، والنقطة $A$ ذات اللاحقة ${m.tex()}$." if m is not None else "."))
    if kind == "t":
        its = [("text", r"لدينا $\overrightarrow{MM'}=\vec{w}$، أي $z'-z=" + b.tex() + "$:"), ("result", "z'=" + img(a, b))]
    else:
        its = _write_items(a, b, vw, at, "f")
    s.add("الكتابة المركبة", its, "a", "اكتب الكتابة المركبة للتحويل $f$.")
    if kind_of(a, b) == "t" or kind != "t":
        _tail(s, a, b, m, canon=kind == "s")
    _free(s, a, b, m)
    s.free[0][1][0] = ("text", f"$f$ هو {what}:")
    return s.out()


def analyse_two(A, A1, B=None, B1=None, w=None):
    """similarity A -> A', B -> B';  or of centre w with A -> A'"""
    L = [(n, q, ev(q)) for n, q in ((r"\Omega", w), ("A", A), ("B" if w is None else "A'", B if w is None else A1), ("A'", A1 if w is None else None), ("B'", B1)) if q is not None]
    V = {n: v for n, _, v in L}
    guard(*V.values())
    sub = lambda n: f"z_{{{n}}}" if len(n) > 1 else f"z_{n}"
    names = " و ".join(f"${n}$" for n, _, _ in L)
    st = ("math", rows([f"{sub(n)}={tex(q)}" for n, q, _ in L]))
    pre = []
    for n, q, v in L:
        if not typed(q, v):
            pre += algebra(q, sub(n))
    if w is None:
        if V["A"] == V["B"]:
            raise Bad("النقطتان $A$ و $B$ يجب أن تكونا متمايزتين.")
        if V["A'"] == V["B'"]:
            raise Bad("الصورتان $A'$ و $B'$ يجب أن تكونا متمايزتين.")
        n_, d_ = V["B'"] - V["A'"], V["B"] - V["A"]
        a = n_ / d_
        b = V["A'"] - a * V["A"]
        guard(a, b)
        s = Sol(PLANE + f"نعتبر النقط {names} التي لواحقها على الترتيب:", st, "نعتبر $f$ التحويل النقطي ذا الكتابة $z'=az+b$ الذي يحول $A$ إلى $A'$ ويحول $B$ إلى $B'$.")
        nm = r"\frac{z_{B'}-z_{A'}}{z_B-z_A}"
        its = pre + [("math", r"\begin{cases}z_{A'}=az_A+b\\ z_{B'}=az_B+b\end{cases}"), ("text", "بالطرح طرفًا لطرف: $z_{B'}-z_{A'}=a(z_B-z_A)$، إذن:"),
                     ("math", chain("a", nm, n_.tex() if d_ == Z(1) else rf"\frac{{{n_.tex()}}}{{{d_.tex()}}}" if "frac" not in n_.tex() + d_.tex() else ""))]
        its += algebra(("/", node(n_), node(d_)), "a") if d_ != Z(1) and (d_.y or a.tex() != rf"\frac{{{n_.tex()}}}{{{d_.tex()}}}") else []
        its += [("text", "ثم:"), ("math", chain("b", "z_{A'}-az_A", b.tex())), ("result", "z'=" + img(a, b))]
    else:
        if V["A"] == V[r"\Omega"]:
            raise Bad("النقطة $A$ يجب أن تختلف عن المركز.")
        if V["A'"] == V[r"\Omega"]:
            raise Bad("الصورة $A'$ يجب أن تختلف عن المركز.")
        c = V[r"\Omega"]
        n_, d_ = V["A'"] - c, V["A"] - c
        a = n_ / d_
        b = c - a * c
        guard(a, b)
        s = Sol(PLANE + f"نعتبر النقط {names} التي لواحقها على الترتيب:", st, r"نعتبر $f$ التشابه المباشر الذي مركزه $\Omega$ ويحول $A$ إلى $A'$.")
        its = pre + [("text", r"من الكتابة $z'-z_{\Omega}=a(z-z_{\Omega})$ مع $f(A)=A'$ نجد:"), ("math", chain("a", r"\frac{z_{A'}-z_{\Omega}}{z_A-z_{\Omega}}", n_.tex() if d_ == Z(1) else rf"\frac{{{n_.tex()}}}{{{d_.tex()}}}" if "frac" not in n_.tex() + d_.tex() else ""))]
        its += algebra(("/", node(n_), node(d_)), "a") if d_ != Z(1) and (d_.y or a.tex() != rf"\frac{{{n_.tex()}}}{{{d_.tex()}}}") else []
        its += [("text", "ثم:"), ("math", chain("b", r"z_{\Omega}-az_{\Omega}", b.tex())), ("result", "z'=" + img(a, b))]
    k = kind_of(a, b)
    s.add("الكتابة المركبة", its, "a", "عيّن العددين $a$ و $b$، ثم اكتب الكتابة المركبة للتحويل $f$.")
    s.add("طبيعة التحويل وعناصره المميزة", nature_items(a, b), "a", "عيّن طبيعة التحويل $f$ وعناصره المميزة.")
    _tail(s, a, b, None)
    if k == "id":
        s.free = [("طبيعة التحويل", [("text", "$f$ هو التحويل المطابق.")])]
        s.data.update(kind=k, a=complex(a), b=complex(b), w=None)
        return s.out()
    ce = complex(center(a, b)) if k != "t" else None
    P = {n: complex(v) for n, v in V.items()}
    it = [("seg", P["A"], P["B"], SKY), ("seg", P["A'"], P["B'"], GOLD)] if w is None else [("seg", ce, P["A"], SKY), ("seg", ce, P["A'"], GOLD)]
    if ce is not None and w is not None and k != "h":
        t0 = cmath.phase(P["A"] - ce)
        it.append(("ang", ce, t0, t0 + cmath.phase(complex(a)), short_ang(a.arg()) if a.arg() is not None else "θ"))
    pts = [("pt", P[n], n, SKY if "'" not in n else GOLD) for n in P if n != r"\Omega"]
    if ce is not None and all(abs(ce - z) > 1e-9 for n, z in P.items() if n != r"\Omega"):
        pts.append(("pt", ce, "Ω", MUT))
    s.free = [("الشكل", [("text", f"$f$ {NAME[k]}:"), ("svg", D.plane(it + pts)), ("text", "النقط بالأزرق وصورها بالذهبي.")])]
    s.data.update(kind=k, a=complex(a), b=complex(b), w=ce)
    return s.out()


def analyse_comp(na, nb, nc, nd):
    """f: z' = az + b, g: z' = cz + d -> g o f"""
    a, b, c, d = (ev(q) for q in (na, nb, nc, nd))
    guard(a, b, c, d)
    for q in (a, c):
        if not q:
            raise Bad("معامل $z$ يجب أن يكون غير معدوم.")
    if kind_of(a, b) == "id" or kind_of(c, d) == "id":
        raise Bad("أحد التحويلين مطابق: غيّر المعطيات.")
    e, h = c * a, c * b + d
    guard(e, h)
    s = Sol(PLANE + "نعتبر التحويلين النقطيين $f$ و $g$ اللذين كتابتاهما المركبتان على الترتيب:", ("math", "z'=" + img(a, b)), ("math", "z'=" + img(c, d)))
    pre = []
    s.add("طبيعة التحويل $f$", nature_items(a, b, "f"), "a", "عيّن طبيعة كل من $f$ و $g$ وعناصرهما المميزة.")
    s.add("طبيعة التحويل $g$", nature_items(c, d, "g"), "a")
    inn = img(a, b)
    out = plus((("-" if c == Z(-1) else br(c.tex())) if c != Z(1) else "") + (f"({inn})" if "frac" not in inn else rf"\left({inn}\right)") if c != Z(1) else inn, d.tex() if d else "")
    its = pre + [("text", r"لتكن $M_1(z_1)=f(M)$ و $M'(z')=g(M_1)$، إذن $z_1=" + inn + "$ و:") if width(inn) < 12 else ("text", "لتكن $M_1(z_1)=f(M)$ و $M'(z')=g(M_1)$، إذن:")]
    its += [("math", chain("z'", img(c, d, "z_1"), out, img(e, h)))]
    its[-1] = ("result", its[-1][1])
    s.add(r"الكتابة المركبة للتركيب $g\circ f$", its, "b", r"اكتب الكتابة المركبة للتحويل $g\circ f$.")
    s.add(r"طبيعة التركيب $g\circ f$", nature_items(e, h, r"g\circ f"), "b", r"استنتج طبيعة التحويل $g\circ f$ وعناصره المميزة.")
    A, B, C, G = complex(a), complex(b), complex(c), complex(d)
    ce = complex(center(a, b)) if a != Z(1) else 0j
    m = ce + 1
    p = A * m + B
    q = C * p + G
    s.free = [("طبيعة التحويلين", [("text", f"$f$ {NAME[kind_of(a, b)]} و $g$ {NAME[kind_of(c, d)]}."), ("svg", D.plane([("seg", m, p, SKY, True), ("seg", p, q, GOLD, True), ("pt", m, "M", SKY), ("pt", p, "M₁", "#9BE7C0"), ("pt", q, "M'")])), ("text", "$f$ يحول $M$ إلى $M_1$، ثم $g$ يحول $M_1$ إلى $M'$.")])]
    k = kind_of(e, h)
    s.data.update(kind=k, a=complex(e), b=complex(h), w=complex(center(e, h)) if k not in ("t", "id") else None)
    return s.out()
