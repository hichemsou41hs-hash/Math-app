# -*- coding: utf-8 -*-
"""Curves for the PDF of a lesson page, in millimetres on white paper: (width, height, elements) with the elements of lessonpdf.Paper.svg."""
import math

INK, GRID, SKY, GOLD, GREEN, GREY, DARK = (25, 28, 34), (217, 226, 236), (31, 111, 163), (176, 106, 0), (21, 128, 61), (95, 108, 124), (23, 50, 92)
AREA = [(168, 212, 240), (250, 205, 160), (203, 190, 240), (176, 226, 192), (245, 190, 215)]


def step(span, m):
    r = span / m
    p = 10 ** math.floor(math.log10(r))
    f = r / p
    return (1 if f < 1.5 else 2 if f < 3.5 else 5 if f < 7.5 else 10) * p


def tex(v, d):
    s = f"{v:.{d}f}".rstrip("0").rstrip(".") if d else f"{v:.0f}"
    return "0" if s in ("-0", "0") else s.replace(".", "{,}")


class Fig:
    def __init__(self, win, ywin, w=92.0, h=None, top=8.0):
        self.x0, self.x1 = win
        self.y0, self.y1 = ywin
        h = h or w
        self.L, self.T, self.w, self.h = 7.0, top, w, h          # margins: labels of the axes
        self.W, self.H = w + 14, h + top + 11
        self.e, self.low = [], 5.0                                # low: room under the x axis for the labels

    def X(self, v):
        return self.L + (v - self.x0) / (self.x1 - self.x0) * self.w

    def Y(self, v):
        return self.T + self.h - (v - self.y0) / (self.y1 - self.y0) * self.h

    def line(self, pts, c, lw=.35, dash=None):
        self.e.append(("p", [("m" if not i else "l", x, y) for i, (x, y) in enumerate(pts)], None, c, lw, dash))

    def math(self, x, y, t, size=3.4, c=INK, a="middle"):
        self.e.append(("m", x, y, t, size, c, a))

    def word(self, x, y, t, size=3.7, c=INK, a="middle"):
        self.e.append(("t", x, y, t, size, c, a))

    def axes(self, below=True):
        xs, ys = step(self.x1 - self.x0, 7), step(self.y1 - self.y0, 7)
        a, b, c, d = self.L, self.L + self.w, self.T, self.T + self.h
        self.ox, self.oy = min(max(self.X(0), a), b), min(max(self.Y(0), c), d)
        ks = [k for k in range(math.ceil(self.x0 / xs - 1e-9), math.floor(self.x1 / xs + 1e-9) + 1)]
        js = [k for k in range(math.ceil(self.y0 / ys - 1e-9), math.floor(self.y1 / ys + 1e-9) + 1)]
        G = [((self.X(k * xs), c), (self.X(k * xs), d)) for k in ks] + [((a, self.Y(k * ys)), (b, self.Y(k * ys))) for k in js]
        for p in G:
            self.line(p, GRID, .15)
        self._arrow(a, self.oy, b + 4, self.oy)
        self._arrow(self.ox, d, self.ox, c - 3)
        dx, dy = max(0, -math.floor(math.log10(xs))), max(0, -math.floor(math.log10(ys)))
        for k in ks:
            if k and abs(self.X(k * xs) - self.ox) > 2.5:
                self.math(self.X(k * xs), self.oy + 3.7, tex(k * xs, dx), 2.9, GREY)
        for k in js:
            if k and abs(self.Y(k * ys) - self.oy) > 2.5:
                self.math(self.ox - 1.2, self.Y(k * ys) + 1, tex(k * ys, dy), 2.9, GREY, "end")
        if a < self.ox < b and c < self.oy < d or (self.x0 <= 0 <= self.x1 and self.y0 <= 0 <= self.y1):
            self.math(self.ox - 1.2, self.oy + 3.7, "O", 2.9, GREY, "end")

    def _arrow(self, x, y, u, v):
        self.line(((x, y), (u, v)), INK, .28)
        s = 1.5
        P = [("m", u, v), ("l", u - s * 1.5, v - s * .5), ("l", u - s * 1.5, v + s * .5), ("h",)] if y == v else [("m", u, v), ("l", u - s * .5, v + s * 1.5), ("l", u + s * .5, v + s * 1.5), ("h",)]
        self.e.append(("p", P, INK, None, .1, None))

    def curve(self, pts, c, lw=.55, dash=None):
        """samples [x, y or None], cut at the edges of the window"""
        run, prev = [], None
        lo, hi = self.y0, self.y1

        def flush():
            if len(run) > 1:
                self.line([(self.X(p), self.Y(q)) for p, q in run], c, lw, dash)
            run.clear()
        for x, y in pts:
            ok = y is not None and self.x0 - 1e-9 <= x <= self.x1 + 1e-9
            if not ok:
                flush()
                prev = None
                continue
            inn = lo <= y <= hi
            if prev is not None:
                was = lo <= prev[1] <= hi
                if inn != was and abs(y - prev[1]) < 40 * (hi - lo):
                    z = (hi if max(y, prev[1]) > hi else lo)
                    t = (z - prev[1]) / (y - prev[1])
                    run.append((prev[0] + t * (x - prev[0]), z))
                    if was:
                        flush()
            if inn:
                run.append((x, y))
            else:
                flush()
            prev = (x, y)
        flush()

    def region(self, f, g, a, b, c):
        """between two functions (numbers), cut at the window"""
        N = 160
        cl = lambda v: min(max(v, self.y0), self.y1)
        X = [a + (b - a) * i / N for i in range(N + 1)]
        up = [(self.X(x), self.Y(cl(f(x)))) for x in X if f(x) is not None and g(x) is not None]
        dn = [(self.X(x), self.Y(cl(g(x)))) for x in X if f(x) is not None and g(x) is not None]
        P = up + dn[::-1]
        if len(P) > 4:
            self.e.append(("p", [("m" if not i else "l", *p) for i, p in enumerate(P)] + [("h",)], c, None, .1, None))

    def dot(self, x, y, r=.8, c=GOLD):
        self.e.append(("r", x - r, y - r, 2 * r, 2 * r, r, c, None, .1))

    def legend(self, L):
        """[(colour, dash or None or 'area', LaTeX or word)] over the figure"""
        n = [max(6, len(t.replace("\\", "").replace("{", "").replace("}", "")) * 1.9) for _, _, t in L]
        x = (self.W - sum(n) - 11 * len(L)) / 2
        for (c, k, t), m in zip(L, n):
            if k == "area":
                self.e.append(("r", x, .6, 4.4, 3.2, .5, c, None, .1))
                self.word(x + 6, 3.5, t, 3.9, INK, "start")
            else:
                self.line(((x, 2.2), (x + 7, 2.2)), c, .55, k)
                self.math(x + 8.5, 3.3, t, 3.7, c, "start")
            x += m + 11

    def out(self):
        return self.W, max(self.T + self.h + 1, self.oy + self.low), self.e


DASH = (1.6, 1.1)


def at(c):
    """value of a sampled curve; c None: 0"""
    if not c:
        return lambda x: 0.0
    h = c[1][0] - c[0][0]

    def f(x):
        i = max(0, min(len(c) - 2, math.floor((x - c[0][0]) / h)))
        (a, p), (_, q) = c[i], c[i + 1]
        return q if p is None else p if q is None else p + (q - p) * (x - a) / h
    return f


# ------------------------------------------------------------------ u_{n+1} = f(u_n)
def staircase(d, terms=0, w=92.0):
    """curve of f and the line y = x; terms: how many steps of the staircase are drawn"""
    F = Fig(d["win"], d["win"], w)
    F.axes()
    F.curve([[v, v] for v in d["win"]], GREEN, .45, DASH)
    F.curve(d["curve"], SKY, .6)
    T, base = d["terms"], F.oy
    if terms:
        P = [(F.X(T[0]), base)]
        for i in range(terms):
            P += [(F.X(T[i]), F.Y(T[i + 1])), (F.X(T[i + 1]), F.Y(T[i + 1]))]
        for i in range(1, terms + 1):
            F.line(((F.X(T[i]), F.Y(T[i])), (F.X(T[i]), base)), GOLD, .22, (.8, .8))
        F.line(P, GOLD, .42)
        used = []
        for i in range(terms + 1):
            x = F.X(T[i])
            F.dot(x, base, .75)
            if all(abs(x - u) > 4.6 for u in used):
                used.append(x)
                down = F.Y(T[i + 1] if i < terms else T[i]) > base + .5      # the construction lines go down: the name is above the axis
                if not down:
                    F.low = 10.0
                F.math(x, base - 2 if down else base + 8, rf"u_{{{d['p0'] + i}}}", 3.9, GOLD)
    F.legend([(SKY, None, "(C_f)"), (GREEN, DASH, r"(\Delta):\;y=x")])
    return F.out()


def steps_seen(d, most=4):
    """number of steps of the staircase that stay in the window"""
    a, b = d["win"]
    k = 0
    while k < most and k + 1 < len(d["terms"]) and all(a <= v <= b for v in d["terms"][:k + 2]):
        k += 1
    return k


# ------------------------------------------------------------------ areas
def area(p, word, w=100.0, h=72.0, mean=False):
    f, g = at(p["f"]), at(p.get("g"))
    F = Fig(p["win"], p["ywin"], w, h)
    a, b = p["area"]
    cut = [a, *[c for c in p.get("cuts") or [] if a + 1e-9 < c < b - 1e-9], b]
    for i, (u, v) in enumerate(zip(cut, cut[1:])):
        F.region(f, g, u, v, AREA[i % 5])
    F.axes()
    line = p.get("g") and p["names"][1] == "Δ"
    if p.get("g"):
        F.curve(p["g"], GREEN, .5, DASH if line else None)
    F.curve(p["f"], SKY, .6)
    for v in (a, b):
        y = [t for t in (f(v), g(v), 0.0) if t is not None]
        lo, hi = (min(max(t, F.y0), F.y1) for t in (min(y), max(y)))
        F.line(((F.X(v), F.Y(lo)), (F.X(v), F.Y(hi))), GOLD, .4, (1.1, .8))
    if len(cut) > 2:
        for i, (u, v) in enumerate(zip(cut, cut[1:]), 1):
            m = (u + v) / 2
            y = (F.Y(min(max(f(m), F.y0), F.y1)) + F.Y(min(max(g(m), F.y0), F.y1))) / 2
            if F.X(v) - F.X(u) > 8 and abs(F.Y(f(m)) - F.Y(g(m))) > 6:
                F.math((F.X(u) + F.X(v)) / 2, y + 1.3, rf"\mathcal{{A}}_{{{i}}}", 4.0, DARK)
    if p.get("lam"):
        v = a if p["lam"]["left"] else b
        F.math(F.X(v), F.oy + 7.6 if F.oy + 7.6 < F.H else F.oy - 2, r"\lambda", 4.2, GOLD)
    if mean and p.get("mean") is not None:
        y = F.Y(p["mean"])
        F.line(((F.X(a), F.oy), (F.X(a), y), (F.X(b), y), (F.X(b), F.oy)), GOLD, .45, (1.6, 1.0))
        F.math(F.X(b) + 1.2, y + 1, "m", 4.0, GOLD, "start")
    L = [(SKY, None, "(C_f)")]
    if p.get("g"):
        L.append((GREEN, DASH if line else None, r"(\Delta)" if line else "(C_g)"))
    F.legend(L + [(AREA[0], "area", word)])
    return F.out()
