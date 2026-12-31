# -*- coding: utf-8 -*-
"""How an indeterminate form is removed, written as in class: the form, the new writing of f(x), the known limits, the result.
Every new writing is compared with f on numbers near the point, and the result with the limit already found: nothing is said when they differ."""
import sympy as sp

OO = (sp.oo, -sp.oo)
KNOWN = "حسب النهايات الشهيرة (التزايد المقارن):"


class Remover:
    def __init__(self, f, x, v, limit, tex, arrow):
        """limit(e) -> SymPy limit at v on the good side; tex(e) -> LaTeX; arrow = «x \\to +\\infty»"""
        self.f, self.x, self.v, self.lim, self.t, self.arrow = f, x, v, limit, tex, arrow
        self.memo = {}

    def L(self, e):
        if not e.has(self.x):
            return e
        if e not in self.memo:
            self.memo[e] = self.lim(e)
        return self.memo[e]

    # ---- is the limit read directly?
    def direct(self, e):
        if not e.has(self.x) or e == self.x:
            return True
        if not all(self.direct(a) for a in e.args):
            return False
        ls = [self.L(a) for a in e.args]
        if e.is_Add:
            return not (sp.oo in ls and -sp.oo in ls)
        if e.is_Mul:
            return not (any(l == 0 for l in ls) and any(l in OO or l == sp.zoo for l in ls))
        return True

    def known(self, e):
        """c x^a (ln x)^k e^(bx): the limits given in the lesson"""
        x, logs, exps, pows = self.x, 0, 0, 0
        for g in sp.Mul.make_args(e):
            if not g.has(x):
                continue
            b, p = g.as_base_exp()
            if isinstance(g, sp.exp) or b == sp.E:
                q = sp.Poly(p, x) if p.is_polynomial(x) else None
                if q is None or q.degree() != 1:
                    return False
                exps += 1
            elif b == sp.log(x) and p.is_positive:
                logs += 1
            elif b == x and p.is_number:
                pows += 1
            else:
                return False
        return pows == 1 and exps + logs == 1

    def fine(self, terms):
        return all(self.direct(a) or self.known(a) for a in terms)

    # ---- lines
    def line(self, e):
        r = self.L(e)
        return rf"\lim_{{{self.arrow}}} {self.br(e)} = {self.val(r)}"

    def br(self, e):
        s = self.t(e)
        return rf"\left({s}\right)" if e.is_Add or s.lstrip().startswith("-") else s

    def val(self, r):
        return r"+\infty" if r == sp.oo else r"-\infty" if r == -sp.oo else self.t(r)

    def lines(self, terms):
        kn, seen, out = [], set(), []
        for a in terms:
            c, b = a.as_independent(self.x, as_Add=False)
            if a.has(self.x) and b not in seen:
                seen.add(b)
                (out if self.direct(b) else kn).append(("math", self.line(b)))
        return ([("text", KNOWN)] + kn if kn else []) + ([("text", "ولدينا:" if kn else "حيث:")] + out if out else [])

    def same(self, g):
        n, tot = 0, 0
        for k in (3, 7, 12, 25):
            p = {sp.oo: sp.Rational(k), -sp.oo: -sp.Rational(k)}.get(self.v)
            for q in ([p] if p is not None else [self.v + sp.Rational(1, 7 * k), self.v - sp.Rational(1, 7 * k)]):
                a, b = (sp.N(w.subs(self.x, q), 25) for w in (self.f, g))
                if a.is_real and a.is_finite:
                    if not (b.is_number and abs(sp.N(b - a)) < 1e-9 * (1 + abs(a))):
                        return False
                    n += 1
        return n >= 2

    def end(self, items, g):
        """the result must be the limit already found"""
        want = self.L(self.f)
        try:
            ok = self.same(g)
        except Exception:
            ok = False
        return items + [("math", rf"\lim_{{{self.arrow}}} f(x) = {self.val(want)}")] if ok else None

    # ---- quotient of a term by another one; the root of a polynomial of degree 2 divided by x
    def over(self, o, T):
        x = self.x
        for g in sp.Mul.make_args(o):
            b, p = g.as_base_exp()
            if p == sp.S.Half and b.is_polynomial(x) and b.has(x) and self.v in OO:
                a = T / x
                if a.has(x) or sp.degree(b, x) != 2 or (o / g).has(x):
                    return None
                s = 1 if self.v == sp.oo else -1
                return s * (o / g) / a * sp.sqrt(sp.expand(b / x ** 2))
        return sp.expand(sp.powsimp(sp.expand(o / T)))

    def factor(self, terms):
        """T (1 + a + b…): (T, [a, b…]) with finite limits whose sum is not 0"""
        best = None
        for T in terms:
            if self.L(T) not in OO or not (self.direct(T) or self.known(T)):
                continue
            rs = [self.over(o, T) for o in terms if o is not T]
            if any(r is None for r in rs):
                continue
            rs = [q for r in rs for q in sp.Add.make_args(r)]
            if not self.fine(rs):
                continue
            ls = [self.L(r) for r in rs]
            if any(not l.is_finite for l in ls) or sp.simplify(1 + sum(ls)) == 0:
                continue
            c, b = T.as_independent(self.x, as_Add=False)
            z = sum(l == 0 for l in ls)
            if best is None or z > best[0]:
                best = (z, b, [c] + [c * r for r in rs])
        return best and best[1:]

    def sum_tex(self, terms):
        s = ""
        for a in terms:
            q = self.t(a).strip()
            s += q if not s else (" - " + q[1:].lstrip() if q.startswith("-") else " + " + q)
        return s

    def product(self, T, rs):
        return rf"f(x) = {self.t(T)}\left({self.sum_tex(rs)}\right)"

    def form(self, s):
        return [("text", "حالة عدم تعيين من الشكل:"), ("math", s)]

    def order(self, terms):
        return list(sp.Add.make_args(sum(terms))) and sorted(terms, key=lambda a: self.t(a).lstrip().startswith("-"))

    # ---- the cases
    def run(self):
        f, x, v = self.f, self.x, self.v
        if self.direct(f) or f.has(sp.sin, sp.cos, sp.tan, sp.Abs, sp.Piecewise):
            return None
        num, den = sp.fraction(sp.together(f)) if f.is_rational_function(x) else sp.fraction(f)
        if v in OO and f.is_polynomial(x):
            T = sp.LT(sp.expand(f), x)
            return self.form(r"+\infty-\infty") + [("text", "نهاية كثير الحدود عند اللانهاية هي نهاية حدّه الأعلى درجة:"),
                    ("math", rf"\lim_{{{self.arrow}}} f(x) = \lim_{{{self.arrow}}} {self.br(T)} = {self.val(self.L(f))}")]
        if den.has(x):
            return self.quotient(num, den)
        terms = list(sp.Add.make_args(f))
        out = [a for a in terms if not self.direct(a)]
        big = {self.L(a) for a in terms} >= set(OO)
        head = self.form(r"+\infty-\infty" if big else r"0\times\infty")
        E = list(sp.Add.make_args(sp.expand(f)))
        cl = {self.L(a) for a in E} >= set(OO)
        if out and not cl and self.fine(E):
            if len(E) == 1:
                return self.end(head + self.lines(E), E[0])
            new = [] if set(E) == set(terms) else [("text", "ننشر عبارة الدالة:"), ("math", f"f(x) = {self.sum_tex(self.order(E))}")]
            return self.end(head + new + self.lines(E), sp.Add(*E))
        for S in (terms, E):
            r = self.factor(S) if len(S) > 1 else None
            if r:
                return self.end(head + [("text", "نأخذ عاملًا مشتركًا:"), ("math", self.product(*r))] + self.lines([r[0]] + r[1]), r[0] * sum(r[1]))
        return self.logs(terms, head) or self.root(terms, head)

    def quotient(self, num, den):
        x, v = self.x, self.v
        a, b = self.L(num), self.L(den)
        if a == 0 and b == 0:
            head = self.form(r"\frac{0}{0}")
            if num.is_polynomial(x) and den.is_polynomial(x):
                g = sp.cancel(num / den)
                return self.end(head + [("text", "نحلل البسط والمقام ثم نختزل:"), ("math", rf"f(x) = \frac{{{self.t(sp.factor(num))}}}{{{self.t(sp.factor(den))}}} = {self.t(sp.factor(g))}")], g)
            c = sp.cancel(den / (x - v))
            if v not in OO and not c.has(x) and num.subs(x, v) == 0:
                d = sp.diff(num, x)
                w = sp.simplify(d.subs(x, v))
                if w.is_finite and sp.simplify(w / c - self.L(self.f)) == 0:
                    k = "" if c == 1 else rf"\frac{{1}}{{{self.t(c)}}}\times "
                    return head + [("text", "نستعمل تعريف العدد المشتق، حيث g هي دالة البسط:"), ("math", f"g(x) = {self.t(num)} \\quad ; \\quad g({self.t(v)}) = 0"),
                                   ("math", rf"\lim_{{{self.arrow}}} f(x) = {k}g'({self.t(v)}) = {self.val(self.L(self.f))}")]
            return None
        if a not in OO or b not in OO:
            return None
        head = self.form(r"\frac{\infty}{\infty}")
        if num.is_polynomial(x) and den.is_polynomial(x) and v in OO:
            q = [sp.LT(sp.expand(e), x) for e in (num, den)]
            return head + [("text", "نهاية الدالة الناطقة عند اللانهاية هي نهاية حاصل قسمة الحدين الأعلى درجة:"),
                           ("math", rf"\lim_{{{self.arrow}}} f(x) = \lim_{{{self.arrow}}} \frac{{{self.t(q[0])}}}{{{self.t(q[1])}}} = {self.val(self.L(self.f))}")]
        N, D = (list(sp.Add.make_args(sp.expand(e))) for e in (num, den))
        if len(D) == 1:                                     # (5 + ln x)/(4x), (x^2 - x + 1)/e^x: term by term
            Q = [sp.powsimp(a / D[0]) for a in N]
            ls = {self.L(q) for q in Q}
            if self.fine(Q) and not ls >= set(OO):
                if len(Q) == 1:
                    return self.end(head + self.lines(Q), Q[0])
                return self.end(head + [("text", "نقسم كل حد من البسط على المقام:"), ("math", f"f(x) = {self.sum_tex(self.order(Q))}")] + self.lines(Q), sp.Add(*Q))
        fd = self.factor(D) if len(D) > 1 else (D[0], [sp.Integer(1)])
        fn = self.factor(N) if len(N) > 1 else (N[0], [sp.Integer(1)])
        if not fd or not fn:
            return None
        q = sp.powsimp(fn[0] / fd[0])
        if q.has(x) and not (self.direct(q) or self.known(q)):
            return None
        k = "" if q == 1 else self.t(q) + r"\times "
        s = [self.sum_tex(fn[1]), self.sum_tex(fd[1])]
        w = rf"\frac{{{s[0]}}}{{{s[1]}}}" if s[1] != "1" else rf"\left({s[0]}\right)"
        w = self.t(q) if s == ["1", "1"] else k + w
        return self.end(head + [("text", "نأخذ الحد الأقوى عاملًا مشتركًا في البسط وفي المقام ثم نختزل:"), ("math", f"f(x) = {w}")] + self.lines(([q] if q.has(x) else []) + fn[1] + fd[1]),
                        q * sum(fn[1]) / sum(fd[1]))

    def logs(self, terms, head):
        """ln u - ln w = ln(u/w)"""
        P = [a for a in terms if self.L(a) in OO]
        if len(P) != 2:
            return None
        (c1, l1), (c2, l2) = (a.as_independent(self.x, as_Add=False) for a in P)
        rest = [a for a in terms if a not in P]
        if isinstance(l1, sp.log) and l2 == self.x:
            (c1, l1), (c2, l2) = (c2, l2), (c1, l1)
        if l1 == self.x and isinstance(l2, sp.log) and l2.has(sp.exp):          # x - ln(e^x + 1) = -ln(1 + e^(-x))
            q = sp.expand(l2.args[0] * sp.exp(c1 / c2 * self.x))
            if not self.L(q).is_finite or not self.fine(rest):
                return None
            g = c2 * sp.log(q)
            k = self.t(sp.exp(abs(c1) * self.x))
            return self.end(head + [("text", "نستعمل خواص اللوغاريتم:"), ("math", rf"{self.t(abs(c1) * self.x)} = \ln({k})"), ("math", f"f(x) = {self.sum_tex(rest + [g])}"),
                                    ("text", "حيث:"), ("math", rf"\lim_{{{self.arrow}}} {self.br(q)} = {self.val(self.L(q))}")], sp.Add(g, *rest))
        if not (isinstance(l1, sp.log) and isinstance(l2, sp.log) and c1 == -c2):
            return None
        if c1 < 0:
            c1, l1, l2 = c2, l2, l1
        q = sp.cancel(l1.args[0] / l2.args[0])
        g = c1 * sp.log(q)
        if not self.L(q).is_finite or not self.fine(rest):
            return None
        return self.end(head + [("text", "نستعمل خواص اللوغاريتم:"), ("math", f"f(x) = {self.sum_tex(rest + [g])}"), ("text", "حيث:"), ("math", rf"\lim_{{{self.arrow}}} {self.t(q)} = {self.val(self.L(q))}")], sp.Add(g, *rest))

    def root(self, terms, head):
        """a x + b - sqrt(P): multiplied by its conjugate"""
        R = [a for a in terms if any(g.is_Pow and g.exp == sp.S.Half and g.has(self.x) for g in sp.Mul.make_args(a))]
        if len(R) != 1 or self.v not in OO:
            return None
        r, A = R[0], sp.Add(*[a for a in terms if a is not R[0]])
        if not A.is_polynomial(self.x):
            return None
        n, d = sp.expand(A ** 2 - r ** 2), sp.Add(A, -r)
        it = head + [("text", "نضرب ونقسم على المرافق:"), ("math", rf"f(x) = \frac{{{self.t(n)}}}{{{self.t(d)}}}")]
        if not n.has(self.x):
            return self.end(it + [("text", "حيث:"), ("math", self.line(d))], n / d) if self.L(d) in OO else None
        x = self.x
        N = [sp.expand(a / x) for a in sp.Add.make_args(n)]
        D = [self.over(a, x) for a in sp.Add.make_args(d)]
        if None in D or sp.degree(n, x) != 1 or sp.simplify(sum(self.L(a) for a in D)) == 0:
            return None
        return self.end(it + [("text", "ثم نختزل على المتغير:"), ("math", rf"f(x) = \frac{{{self.sum_tex(self.order(N))}}}{{{self.sum_tex(self.order(D))}}}"), ("text", "حيث:")] + [("math", self.line(a)) for a in N + D if a.has(x)], sum(N) / sum(D))


def remove(f, x, v, limit, tex, arrow):
    try:
        return Remover(f, x, v, limit, tex, arrow).run()
    except Exception:
        return None
