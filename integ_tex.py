# -*- coding: utf-8 -*-
"""Writing the solution of an antiderivative (integ_prim.Node) the way the teacher's summary does it, lines short enough for a phone."""
import re

import sympy as sp

import suites_engine as E
from integ_prim import H, LAM, Node, prim, signof
from suites_engine import dec, lin, short, x
from suites_pair import _one

T = sp.Symbol("t", real=True)
MAX = 30         # width of a line on a phone, in digits


def L(e):
    e = sp.sympify(e)
    if e.is_number and e.has(sp.E, sp.exp):      # e^2 - 8e + 17, not -8e + e^2 + 17
        q = sp.Symbol("e", positive=True)
        e = e.replace(lambda t: t.func == sp.exp and t.args[0].is_number, lambda t: q ** t.args[0] if t.args[0].is_Integer else sp.Symbol("e^{" + E.L(t.args[0]) + "}", positive=True)).subs(sp.E, q)
    if e.is_Add:                                  # -(x+3) e^{-x} instead of (-x-3) e^{-x}
        e = sp.Add(*[_neg(q) for q in e.args])
    else:
        e = _neg(e)
    return _one(E.L(e)).replace("lambda", r"\lambda").replace(r"\\lambda", r"\lambda")


def _neg(e):
    if e.is_Mul:
        a = list(e.args)
        for i, q in enumerate(a):
            if q.is_Add and all(t.could_extract_minus_sign() for t in q.args):
                a[i] = -q
                return sp.Mul(-1, *a)
    return e


# ------------------------------------------------------------------ width of a formula, cutting long lines
def _arg(s, k):
    """s[k] == '{' -> index after the matching '}'"""
    d = 0
    for i in range(k, len(s)):
        d += {"{": 1, "}": -1}.get(s[i], 0)
        if d == 0:
            return i + 1
    return len(s)


def width(s, lv=0):
    """width in digits; the weights are fitted on 1200 formulas measured in a browser (lv > 0: inside a fraction)"""
    w, k = 0.0, 0
    while k < len(s):
        c = s[k]
        if s.startswith((r"\frac", r"\dfrac", r"\tfrac"), k):
            k = s.index("{", k)
            e = _arg(s, k)
            a, k = width(s[k + 1:e - 1], lv + 1), e
            if k < len(s) and s[k] == "{":
                e = _arg(s, k)
                a, k = max(a, width(s[k + 1:e - 1], lv + 1)), e
            w += a * (1 if lv == 0 else .72) + .6
        elif c in "^_":
            t = 0                                             # index and exponent: one above the other
            while k + 1 < len(s) and s[k] in "^_":
                e = _arg(s, k + 1) if s[k + 1] == "{" else k + 2
                t, k = max(t, .72 * width(s[k + 1:e].strip("{}") if s[k + 1] != "{" else s[k + 2:e - 1], lv)), e
            w += t
        elif c == "\\":
            m = re.match(r"\\([a-zA-Z]+|.)", s[k:])
            k += m.end()
            n = m[1]
            if n == "left" and r"\frac" in s[k:(s + r"\right").index(r"\right", k)]:
                w += 1.8                                      # the two tall brackets
            w += {"left": -.1, "right": -.1, "quad": 2.2, "qquad": 4, ",": .3, ";": .5, "ln": 1.9, "sin": 2.6, "cos": 2.8, "int": 1.2, "lim": 2.8, "sqrt": 1.4, "times": 2, "Big": 0, "big": 0,
                  "color": 0, "mathrm": 0, "infty": 2, "cap": 1.9, "cup": 1.9, "approx": 2, "leqslant": 2, "to": 2, "displaystyle": 0}.get(n, 1.2)
        elif c in "{} &":
            k += 1
        else:
            w += 1.9 if c in "+-=<>" else 1.4 if "A" <= c <= "Z" else .7 if c in "().,;|[]" else 1.05
            k += 1
    return w


def _cut(s, par=False):
    """top-level terms of a formula: 'a + b - c' -> ['a', '+b', '-c'] (par: also inside the round brackets)"""
    out, d, b, k, bar = [], 0, 0, 0, False
    while k < len(s):
        if s.startswith(r"\left", k) and not s.startswith(r"\left.", k) or s.startswith(r"\Big[", k):
            b += 1
            k += 5
            continue
        if s.startswith(r"\right", k) or s.startswith(r"\Big]", k):
            b -= 1
            k += 6 if s[k + 1] == "r" else 5
            continue
        c = s[k]
        d += {"{": 1, "}": -1}.get(c, 0)
        if not par:
            b += {"(": 1, ")": -1}.get(c, 0)
        if c == "|" and not s[:k].endswith((r"\left", r"\right")):      # |1+i| stays in one piece
            bar = not bar
        if c in "+-" and not bar and d == 0 and b == 0 and k > 0 and s[:k].strip() and s[:k].rstrip()[-1] not in "=(&{" and not s[:k].rstrip().endswith((r"\times", r"\approx")) and not re.search(r"\\int_\{[^ ]*\}\^\{[^ ]*\}$|\\int_\S+$", s[:k].rstrip()):
            out.append(s[:k])
            s, k = s[k:], 0
        k += 1
    return out + [s]


def chain(lhs, *rhs, last=""):
    """lhs = r1 = r2..., one equality a line when it is too long; a long member is cut at its + and - signs"""
    rhs = [r for i, r in enumerate(rhs) if r and (i == 0 or r != rhs[i - 1])]
    sg = [r"\approx " if r.startswith("~") else "=" for r in rhs]
    rhs = [r.lstrip("~") for r in rhs]
    one = lhs + "".join(a + b for a, b in zip(sg, rhs)) + last
    if width(one) <= MAX:
        return one
    rows, wl = [], width(lhs)
    long = wl > 11 or any(width(r) > MAX - 2 - wl and len(_cut(r)) == 1 for r in rhs)    # a wide fraction: the left side alone on its line
    if long:
        rows.append("&" + lhs)
    for i, (a, r) in enumerate(zip(sg, rhs)):
        lead = (lhs + " &" if i == 0 and not long else "&") + a
        room, cur = MAX - 2 - (0 if long else wl), ""
        for p in [q for t in _cut(r) for q in ([t] if width(t) <= room else _cut(t, True))]:
            if cur and width(cur + p) > room:
                rows.append(lead + cur)
                lead, cur = r"&\quad ", p
                room = MAX - 4 - (0 if long else wl)
            else:
                cur += p
        rows.append(lead + cur)
    if last:
        rows[-1] += last
    return r"\begin{aligned}" + (r"\\[9pt] " if sum(r"\int" in r for r in rows) > 1 else r"\\[5pt] ").join(rows) + r"\end{aligned}"


def stack(*ls):
    """two formulas on one line, or one under the other"""
    s = r"\quad;\quad ".join(ls)
    return s if width(s) <= MAX else r"\begin{gathered}" + r"\\[5pt] ".join(ls) + r"\end{gathered}"


# ------------------------------------------------------------------ the steps
class Ctx:
    """lo, hi: LaTeX of the bounds; hi None: F(x) = integral from lo to x (variable t)"""
    def __init__(self, lo="a", hi=None, I="", p=1):
        self.lo, self.hi, self.I, self.p = lo, hi or "x", I, p
        self.v = x if hi else T
        self.n2 = 0

    def e(self, f):
        return L(sp.sympify(f).subs(x, self.v))

    def int(self, f):
        f = sp.sympify(f)
        c, g = f.as_independent(x, as_Add=False)
        neg = ""
        if c.is_number and c != 1 and g != 1:
            neg, f = ("-" if c == -1 else L(c) + r"\times "), g
        s = self.e(f)
        if f.is_Add:
            s = rf"\left({s}\right)"
        return rf"{neg}\int_{{{self.lo}}}^{{{self.hi}}} {s}\,\mathrm{{d}}{self.v.name}"

    def br(self, F):
        return rf"\left[{self.e(F)}\right]_{{{self.lo}}}^{{{self.hi}}}"


def shape(q):
    """LaTeX of the recognised form: 2 x u'/u"""
    phi, k = q.k["phi"], q.k["coef"]
    s = {"e": "u'e^{u}", "sin": r"u'\sin u", "cos": r"u'\cos u"}.get(phi) if isinstance(phi, str) else \
        r"\frac{u'}{u}" if phi == -1 else r"\frac{u'}{\sqrt{u}}" if phi == -H else r"u'\sqrt{u}" if phi == H else "u'u" if phi == 1 else \
        rf"\frac{{u'}}{{u^{{{-phi}}}}}" if phi < 0 and phi.is_Integer else rf"u'u^{{{L(phi)}}}"
    f = {"e": "e^{u}", "sin": r"-\cos u", "cos": r"\sin u"}.get(phi) if isinstance(phi, str) else \
        (r"\ln u" if q.k["s"] > 0 else r"\ln(-u)") if phi == -1 else r"2\sqrt{u}" if phi == -H else r"\frac{2}{3}u\sqrt{u}" if phi == H else r"\frac{u^{2}}{2}" if phi == 1 else \
        rf"\frac{{-1}}{{{'' if phi == -2 else L(-phi - 1)}u{'' if phi == -2 else '^{' + L(-phi - 1) + '}'}}}" if phi < 0 and phi.is_Integer else \
        rf"{L(1 / (phi + 1))}u^{{{L(phi + 1)}}}" if not phi.is_Integer else rf"\frac{{u^{{{L(phi + 1)}}}}}{{{L(phi + 1)}}}"
    c = "" if k == 1 else "-" if k == -1 else (L(k) if not k.is_Add else rf"\left({L(k)}\right)") + r"\times "
    return c + s, f, s


TAB = {"e^{ax+b}": r"\frac{1}{a}e^{ax+b}", r"\sin(ax+b)": r"-\frac{1}{a}\cos(ax+b)", r"\cos(ax+b)": r"\frac{1}{a}\sin(ax+b)", r"\frac{1}{x}": r"\ln x",
       r"\frac{1}{\sqrt{x}}": r"2\sqrt{x}", r"\frac{1}{x^{n}}": r"\frac{-1}{(n-1)x^{n-1}}", "x^{r}": r"\frac{x^{r+1}}{r+1}"}


def simple(q):
    return q.kind in ("table", "form")


_MERGE = ("", "expand", "apart", "exp")


def _flat(q):
    """sum of sums -> one sum"""
    if q.kind != "sum":
        return [q]
    out = []
    for s in q.k["sub"]:
        out += _flat(s) if s.kind == "sum" and s.k["why"] in _MERGE and q.k["why"] in _MERGE else [s]
    tb = [s for s in out if s.kind == "table"]            # x - 1 + 1 -> x
    if len(tb) > 1 and all(s.f.is_polynomial(x) for s in tb):
        a = sp.expand(sp.Add(*[s.f for s in tb]))
        one = [Node("table", a, sp.integrate(a, x), shape="")] if a != 0 else []
        out = one + [s for s in out if s.kind != "table"]
    return out


def _why_flat(q):
    w = [q.k["why"]] + [s.k["why"] for s in q.k["sub"] if s.kind == "sum"]
    return next((k for k in w if k), "")


WHY = {"apart": "نكتب العبارة على شكل مجموع كسور بسيطة:", "exp": "نكتب العبارة على شكل مجموع يظهر فيه الشكل $\\frac{u'}{u}$:", "expand": "ننشر العبارة:",
       "root": "نكتب العبارة على شكل مجموع قوى:", "trig": "نستعمل الدساتير المثلثية (الخطية):", "trick": "نكتب العبارة على شكل يظهر فيه $\\frac{u'}{u}$:"}


def join(ts):
    s = ""
    for t in ts:
        a = L(t)
        s += a if not s or a.lstrip().startswith("-") else "+" + a
    return s


def steps(q, c, f="f", F="F", lone=True):
    """items for one node; f, F: names of the function and of its antiderivative"""
    v = c.v.name
    k = q.kind
    if k == "table":
        sh = q.k["shape"]
        t = f"من جدول الدوال الأصلية ($x\\mapsto {sh}$ دالتها الأصلية $x\\mapsto {TAB[sh]}$):" if sh in TAB else "من جدول الدوال الأصلية:"
        if sh == r"\frac{1}{x}" and q.F.has(sp.log(-x)):
            t = f"$x<0$ على $I$، فالدالة $x\\mapsto\\frac{{1}}{{x}}$ دالتها الأصلية $x\\mapsto\\ln(-x)$:"
        return [("text", t), ("math", chain(f"{F}(x)", L(q.F)))]
    if k == "form":
        s, Fu, _ = shape(q)
        if not lone and sp.sympify(q.k["du"]).is_number:
            sg = "" if q.k["phi"] != -1 else f"، ${'x'}$ من $I$: $u(x){'>' if q.k['s'] > 0 else '<'}0$"
            return [("text", f"من الشكل ${s}$ حيث $u(x)={L(q.k['u'])}$" + (f" و $u'(x)={L(q.k['du'])}$" if q.k["du"] != 1 else "") + sg.replace("، $x$ من $I$:", " و") + ":"), ("math", chain(f"{F}(x)", L(q.F)))]
        out = [("text", "نضع:"), ("math", stack(f"u(x)={L(q.k['u'])}", f"u'(x)={L(sp.expand(q.k['du']) if q.k['du'].is_polynomial(x) else q.k['du'])}"))]
        sg = ""
        if q.k["phi"] == -1:
            sg = f"، و $u(x){'>' if q.k['s'] > 0 else '<'}0$ على $I$"
        elif q.k["phi"] in (H, -H):
            sg = "، و $u(x)>0$ على $I$"
        out += [("text", f"إذن ${f}(x)$ من الشكل ${s}${sg}، ودالتها الأصلية من الشكل ${shape_F(q.k['coef'], Fu)}$:"), ("math", chain(f"{F}(x)", L(q.F)))]
        return out
    if k == "rewrite":
        g = q.k["sub"][0]
        why = {"logs": "نبسّط باستعمال خواص اللوغاريتم ($I$ مجال الدراسة):", "expand": "ننشر العبارة:", "trick": f"نضرب البسط والمقام في ${L(sp.exp(q.k.get('s', x)))}$:"}[q.k["why"]]
        return [("text", why), ("math", chain(f"{f}(x)", L(q.k["to"])))] + steps(g, c, f, F, lone)
    if k == "sum":
        sub = _flat(q)
        if len(sub) == 1:
            return steps(sub[0], c, f, F, lone)
        why, out = _why_flat(q), []
        if why == "trick":
            out += [("text", f"نضرب البسط والمقام في ${L(sp.exp(q.k['s']))}$ ثم نكتب العبارة على شكل مجموع:")]
        elif why:
            out += [("text", WHY[why])]
        if why or len(sub) > 2:
            out.append(("math", chain(f"{f}(x)", join([s.f for s in sub]))))
        if all(s.kind == "table" for s in sub):
            return out + [("text", "من جدول الدوال الأصلية، حدًّا حدًّا:"), ("math", chain(f"{F}(x)", L(q.F)))]
        tb = [s for s in sub if s.kind == "table"]
        rest = [s for s in sub if s.kind != "table"]
        pre, i = f[1:].strip("_{}"), 0
        names = []
        if tb:
            i += 1
            a, b = sp.Add(*[s.f for s in tb]), sp.Add(*[s.F for s in tb])
            names.append(i)
            out += [("text", "من جدول الدوال الأصلية:"), ("math", stack(f"f_{{{pre}{i}}}(x)={join([s.f for s in tb])}", f"F_{{{pre}{i}}}(x)={L(b)}"))]
        for s in rest:
            i += 1
            names.append(i)
            fi, Fi = f"f_{{{pre}{i}}}", f"F_{{{pre}{i}}}"
            out += [("text", f"الدالة ${fi}(x)={L(s.f)}$"), *steps(s, c, fi, Fi, False)]
        out += [("text", "وبالتالي، بالجمع:"), ("math", chain(f"{F}(x)", L(q.F)))]
        return out
    if k == "parts":
        c.n2 += 1
        co, u, dv, du, w, rest, G = (q.k[i] for i in ("coef", "u", "dv", "du", "v", "rest", "sub"))
        G = G[0]
        out = [("text", "نستعمل التكامل بالتجزئة، نضع:" if c.n2 == 1 else "نستعمل التكامل بالتجزئة مرة أخرى، نضع:"),
               ("math", r"\begin{array}{ll}" + (f"u({v})={c.e(u)} & v'({v})={c.e(dv)}" + r"\\[10pt] " + f"u'({v})={c.e(du)} & v({v})={c.e(w)}").replace(r"\frac", r"\dfrac") + r"\end{array}")]
        if max(width(c.e(u)) + width(c.e(dv)), width(c.e(du)) + width(c.e(w))) > MAX - 13:
            out[1] = ("math", r"\begin{aligned}" + r"\\[5pt] ".join([f"u({v})&={c.e(u)}", f"u'({v})&={c.e(du)}", f"v'({v})&={c.e(dv)}", f"v({v})&={c.e(w)}"]) + r"\end{aligned}")
        if q.k.get("shift"):
            out.insert(1, ("text", f"(نختار $v$ التي تنعدم عند ${L(sp.solve(w, x)[0] if w.is_polynomial(x) else 0)}$ ليتبسط الكسر $u'v$)"))
        m = "" if co == 1 else "-" if co == -1 else (L(co) if not co.is_Add else rf"\left({L(co)}\right)") + r"\times "
        body = c.br(u * w)
        r2 = rest
        i2 = c.int(r2)
        i2 = "+" + i2[1:] if i2.startswith("-") else "-" + i2
        if m:
            out.insert(0, ("text", f"العامل الثابت ${L(co)}$ نضرب فيه في الأخير."))
        out.append(("math", chain(c.int(u * dv), body + i2)))
        # the second integral
        if G.kind in ("table", "form") or G.kind == "rewrite" and simple(G.k["sub"][0]) or G.kind == "sum" and all(s.kind == "table" for s in _flat(G)):
            if G.kind == "sum" and _why_flat(G):
                out += [("text", WHY[_why_flat(G)]), ("math", chain(c.e(rest), join([s.f for s in _flat(G)]).replace("x", v) if v != "x" else join([s.f for s in _flat(G)])))]
            if G.kind == "form":
                s_, _, _ = shape(G)
                out.append(("text", f"الدالة ${'x'}\\mapsto {L(rest)}$ من الشكل ${s_}$ حيث $u(x)={L(G.k['u'])}$، دالتها الأصلية $x\\mapsto {L(G.F)}$."))
            else:
                out.append(("text", f"الدالة $x\\mapsto {L(rest)}$ دالتها الأصلية $x\\mapsto {L(G.F)}$."))
        else:
            i = f"{c.n2}"
            out += [("text", f"نبحث عن دالة أصلية $G_{{{i}}}$ للدالة $g_{{{i}}}(x)={L(rest)}$:"), *steps(G, c, f"g_{{{i}}}", f"G_{{{i}}}", False)]
        raw = join([t for t in (co * u * w, sp.expand(-co * G.F) if G.F.is_Add else -co * G.F)])
        out += [("text", ("ومنه دالة أصلية:" if not lone else "ومنه الدالة الأصلية:") if not m else f"بالضرب في ${L(co)}$ نجد دالة أصلية:"), ("math", chain(f"{F}(x)", raw, L(q.F) if L(q.F).replace(" ", "") != raw.replace(" ", "") and len(L(q.F)) < len(raw) - 3 else ""))]
        return out
    # guess
    out = [("text", "نبحث عن دالة أصلية من الشكل:"), ("math", f"{F}(x)=" + r"\left(ax+b+c\ln x\right)" + L(next(iter(q.F.atoms(sp.exp)))))] if q.k["why"] == "ansatz" and _is_abc(q.F) else []
    out += [("text", "بالاشتقاق والمطابقة نجد:" if out else "نقترح الدالة الأصلية:"), ("math", chain(f"{F}(x)", L(q.F)))]
    return out


def _is_abc(F):
    e = [q for q in F.atoms(sp.exp)]
    if len(e) != 1:
        return False
    r = sp.expand(sp.simplify(F / e[0]))
    c = r.coeff(sp.log(x), 1)
    return not c.has(x) and r.coeff(sp.log(x), 0).is_polynomial(x) and sp.degree(r.coeff(sp.log(x), 0) + x ** 9, x) == 9 and sp.diff(r.coeff(sp.log(x), 0), x, 2) == 0


def shape_F(k, F):
    if k == 1:
        return F
    if k == -1:
        return F[1:] if F.startswith("-") else "-" + F
    a = L(k) if not k.is_Add else rf"\left({L(k)}\right)"
    return a + r"\times " + (rf"\left({F}\right)" if F.startswith("-") else F)
