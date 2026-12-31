# -*- coding: utf-8 -*-
"""Extrema of f_m by the values of m.  For one m, the sign changes of f'_m are counted on the values themselves, inside the domain;
the values of m where the count changes are found by going through m, then written exactly when they have an exact form.
(2026-12-31: the first version solved f'_m = 0 only: it kept extrema outside the domain, x - m ln x for m < 0, and missed m = 0 for e^x - mx.)"""
import numpy as np
import sympy as sp

import realcalc

X = np.unique(np.concatenate([np.linspace(-40, 40, 24001) + 1.37e-5] + [s * np.logspace(-7, 5, 3000) for s in (1, -1)]))
LOGX = np.unique(np.concatenate([X] + [s * np.logspace(5, 150, 3000) for s in (1, -1)] + [s * np.logspace(-150, -7, 3000) for s in (1, -1)]))      # with ln the extremum e^(1/m) goes very far
EMPTY, CONST, MANY = "empty", "const", "many"


def _real(v, X):
    v = np.asarray(v, dtype=complex) * np.ones_like(X)
    return np.where((np.abs(v.imag) < 1e-12) & np.isfinite(v), v.real, np.nan)


class Family:
    def __init__(self, fm, x, m, lambdify):
        self.f, self.d = lambdify((x, m), fm), lambdify((x, m), realcalc.diff(fm, x))
        self.X = LOGX if fm.has(sp.log) and not fm.has(sp.exp) else X
        self.memo = {}

    def kind(self, v):
        """(maxima, minima, sign of f' when there is none) for m = v, or EMPTY / CONST / MANY"""
        v, X = float(v), self.X
        if v in self.memo:
            return self.memo[v]
        with np.errstate(all="ignore"):
            y, d = _real(self.f(X, np.float64(v)), X), _real(self.d(X, np.float64(v)), X)
        fine = np.isfinite(y) & np.isfinite(d)
        r = EMPTY
        if fine.sum() > 50:
            s = np.where(np.abs(d) < 1e-12, 0, np.sign(d))
            k = np.nonzero(fine & (s != 0))[0]
            if len(k) < 50:
                r = CONST
            else:
                hole = np.cumsum(~np.isfinite(y))
                a, b = k[:-1], k[1:]
                turn = np.nonzero((s[a] != s[b]) & (hole[a] == hole[b]))[0]
                up = dn = 0
                for t in turn[:60]:
                    i, j = a[t], b[t]
                    if not self.crossed(v, X[i], X[j], s[i], y[i], y[j]):
                        continue
                    if s[i] > 0:
                        up += 1
                    else:
                        dn += 1
                    if up + dn > 9:
                        break
                q = s[k]
                r = MANY if up + dn > 9 else (up, dn, 0 if up + dn else 1 if (q > 0).all() else -1 if (q < 0).all() else 0)
        self.memo[v] = r
        return r

    def crossed(self, v, a, b, sa, ya, yb):
        """is the sign change of f' between a and b a true extremum?  Not when f is undefined there or goes to infinity (1/x^2, ln x^2)"""
        one = np.empty(1)
        size = .2 + .05 * min(abs(ya), abs(yb))
        with np.errstate(all="ignore"):
            for _ in range(70):
                c = (a + b) / 2
                if not a < c < b:
                    break
                one[0] = c
                y, d = _real(self.f(one, np.float64(v)), one)[0], _real(self.d(one, np.float64(v)), one)[0]
                if not np.isfinite(y):
                    return False
                if min(abs(y - ya), abs(y - yb)) > size + abs(ya - yb):
                    return False
                if not np.isfinite(d) or abs(d) < 1e-13:       # a corner such as |x|, or the zero itself
                    return True
                if np.sign(d) == sa:
                    a = c
                else:
                    b = c
            one[0] = a
            u = _real(self.f(one, np.float64(v)), one)[0]
            one[0] = b
            return bool(abs(u - _real(self.f(one, np.float64(v)), one)[0]) < size)


def words(r):
    if r == EMPTY:
        return "الدالة غير معرّفة"
    if r == CONST:
        return "الدالة ثابتة على مجالات تعريفها (لا توجد قيم حدية)"
    if r == MANY:
        return "تتغير رتابة الدالة عددًا كبيرًا من المرات (دالة دورية)"
    up, dn, s = r
    if not up and not dn:
        return ("لا توجد قيم حدية (الدالة متزايدة تماماً على كل مجال من مجموعة تعريفها)" if s > 0 else
                "لا توجد قيم حدية (الدالة متناقصة تماماً على كل مجال من مجموعة تعريفها)" if s < 0 else "لا توجد قيم حدية محلية")
    if up == dn == 1:
        return "تقبل الدالة قيمتين حديتين محليتين (قيمة حدية عظمى وقيمة حدية صغرى)"
    n = {3: "ثلاث", 4: "أربع", 5: "خمس", 6: "ست", 7: "سبع", 8: "ثماني", 9: "تسع"}

    def part(k, one, two, many):
        return [] if not k else [f"قيمة حدية {one} وحيدة"] if k == 1 else [f"قيمتين حديتين {two}"] if k == 2 else [f"{n[k]} قيم حدية {many}"]
    return "تقبل الدالة " + " و ".join(part(up, "عظمى", "عظميين", "عظمى") + part(dn, "صغرى", "صغريين", "صغرى"))


def _exact(v, crits):
    for c in crits:
        if abs(float(c) - v) < 2e-3:
            c = sp.sympify(c)
            if not c.has(sp.Float):
                return c
    if abs(v) < 4e-3:                     # sqrt(x) - mx: for a very small m the extremum is farther than the last value looked at
        return sp.Integer(0)
    for q in range(1, 13):
        if abs(v * q - round(v * q)) < 1e-3 * q:
            return sp.Rational(int(round(v * q)), q)
    for c in (sp.E, 1 / sp.E, sp.E ** 2, sp.E ** -2, 2 * sp.E, sp.E / 2, sp.sqrt(2), sp.sqrt(3), sp.log(2), sp.pi, sp.exp(-sp.Rational(3, 2)), sp.exp(-sp.Rational(1, 2))):
        for s in (1, -1):
            if abs(float(s * c) - v) < 1e-3 * abs(v):
                return s * c
    return None


def rows(fm, x, m, crits, lambdify, check=lambda: None):
    """[(L, H, L closed, H closed, words)], {float: exact or None}"""
    F = Family(fm, x, m, lambdify)
    crits = [c for c in crits if np.isfinite(float(c))]
    cf = sorted({float(c) for c in crits})
    top = max([10.0] + [abs(c) + 4 for c in cf])
    grid = sorted({round(k * .25 + .0137, 4) for k in range(-int(4 * min(top, 40)), int(4 * min(top, 40)) + 1)} | {c + e for c in cf for e in (-.01, .01)} | {-top, top})
    cut = {}
    prev = None
    for v in grid:
        check()
        k = F.kind(v)
        if prev is not None and k != prev[1]:
            a, b, ka = prev[0], v, prev[1]
            for _ in range(30):
                c = (a + b) / 2
                if F.kind(c) == ka:
                    a = c
                else:
                    b = c
            e = _exact((a + b) / 2, crits)
            w = float(e) if e is not None else (a + b) / 2
            if not any(abs(w - q) < 1e-6 for q in cut):
                cut[w] = e
        prev = (v, k)
    for c in crits:                       # one isolated value of m between two equal pieces: x^3 - 3mx^2 + 3m^2 x ...
        v = float(c)
        if abs(v) <= top and not any(abs(v - q) < 1e-6 for q in cut) and F.kind(v) != F.kind(v + .01):
            cut[v] = _exact(v, crits)
    for v in range(-3, 4):
        if not any(abs(v - q) < 1e-6 for q in cut) and F.kind(v) != F.kind(v + .0137):
            cut[float(v)] = sp.Integer(v)
    xs, out = sorted(cut), []

    def put(L, H, closed, k):
        w = words(k)
        if out and out[-1][4] == w:
            out[-1][1], out[-1][3] = H, closed
        else:
            out.append([L, H, closed, closed, w])
    for i in range(len(xs) + 1):
        a, b = xs[i - 1] if i else -np.inf, xs[i] if i < len(xs) else np.inf
        put(a, b, False, F.kind(1.0137 if a == -np.inf and b == np.inf else b - 1.0137 if a == -np.inf else a + 1.0137 if b == np.inf else a + (b - a) * .4871))
        if i < len(xs):
            put(b, b, True, F.kind(b))
    return [tuple(r) for r in out], cut
