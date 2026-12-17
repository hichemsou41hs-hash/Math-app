# -*- coding: utf-8 -*-
"""Arithmetic page: drawings in SVG (whole solutions on a line, wheel of the remainders, prime factors, digits of a number)."""
import math

from proba_draw import GOLD, INK, MUT, OK, SKY, _t, _w, wrap


def line(P, Q, x0, y0, labels=False):
    """the points (P k + x0, Q k + y0) of the line, for five values of k"""
    ks = range(-2, 3)
    X, Y = [P * k + x0 for k in ks], [Q * k + y0 for k in ks]
    w, h, m = 300, 210, 34
    lox, hix, loy, hiy = min(X + [0]), max(X + [0]), min(Y + [0]), max(Y + [0])
    fx = lambda v: m + (v - lox) / ((hix - lox) or 1) * (w - 2 * m)
    fy = lambda v: h - m - (v - loy) / ((hiy - loy) or 1) * (h - 2 * m)
    o = f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="10" fill="#0F2236" stroke="#2C4A66" stroke-width="1"/>'
    o += f'<path d="M10 {fy(0):.1f}H{w - 8}" stroke="{MUT}" stroke-width="1.1"/><path d="M{fx(0):.1f} {h - 8}V10" stroke="{MUT}" stroke-width="1.1"/>'
    o += _t(w - 14, fy(0) - 6, "x", 13, MUT) + _t(fx(0) + 10, 20, "y", 13, MUT)
    o += f'<path d="M{fx(X[0]):.1f} {fy(Y[0]):.1f}L{fx(X[-1]):.1f} {fy(Y[-1]):.1f}" stroke="{SKY}" stroke-width="2"/>'
    for x, y in zip(X, Y):
        px, py = fx(x), fy(y)
        o += f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.6" fill="{GOLD}" stroke="{INK}" stroke-width="1"/>'
        if labels:
            s = f"({x} ; {y})"
            r = px + 8 + _w(s, 11.5) > w - 14            # no room on the right
            up = (Q > 0) == (not r)                     # the label on the side away from the line
            o += _t(px + (-8 if r else 8), py + (14 if up else -6), s, 11.5, INK, "end" if r else "start")
    return wrap(w, h, o, "الحلول الصحيحة على المستقيم")


def _head(x, y, a, c=SKY):
    p = [(x, y), (x - 8 * math.cos(a - .42), y - 8 * math.sin(a - .42)), (x - 8 * math.cos(a + .42), y - 8 * math.sin(a + .42))]
    return '<path d="M' + "L".join(f"{u:.1f} {v:.1f}" for u, v in p) + f'Z" fill="{c}"/>'


def wheel(vals, t, mul):
    """remainders of r^n: vals[i] = r^i ; the cycle begins at the rank t"""
    cyc = vals[t:]
    n = len(cyc)
    R = 62 if n < 7 else 78 if n < 11 else 98
    w, h = 2 * R + 108 + 46 * t, 2 * R + 60
    cx, cy, r, o = w - R - 54, h / 2, 15, ""
    pos = [(cx + R * math.cos(-math.pi + 2 * math.pi * i / n), cy + R * math.sin(-math.pi + 2 * math.pi * i / n)) for i in range(n)]
    if n == 1:
        pos = [(cx, cy)]
        o += f'<path d="M{cx + 13:.1f} {cy - 8:.1f}C{cx + 58:.1f} {cy - 40:.1f} {cx + 58:.1f} {cy + 40:.1f} {cx + 16:.1f} {cy + 11:.1f}" stroke="{SKY}" stroke-width="1.8" fill="none"/>' + _head(cx + 16, cy + 11, math.pi * 1.14)
    for i in range(n if n > 1 else 0):
        a, b = -math.pi + 2 * math.pi * i / n, -math.pi + 2 * math.pi * (i + 1) / n
        g = (r + 3) / R
        pts = [(cx + R * math.cos(a + g + (b - a - 2 * g) * q / 8), cy + R * math.sin(a + g + (b - a - 2 * g) * q / 8)) for q in range(9)]
        o += '<path d="M' + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + f'" stroke="{SKY}" stroke-width="1.8" fill="none"/>'
        o += _head(*pts[-1], b - g + math.pi / 2)
    xs = [(pos[0][0] - 46 * (t - i), cy) for i in range(t)]
    for x, y in xs:
        o += f'<path d="M{x + r + 2:.1f} {y:.1f}H{x + 46 - r - 4:.1f}" stroke="{MUT}" stroke-width="1.8"/>' + _head(x + 46 - r - 2, y, 0, MUT)
    for i, (x, y) in enumerate(xs + pos):
        o += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#14293F" stroke="{MUT if i < t else GOLD}" stroke-width="2"/>' + _t(x, y + 5, vals[i], 13.5 if vals[i] < 100 else 11.5, INK, "middle", 800)
        dx, dy = (0, -1) if i < t or n == 1 else ((x - cx) / R, (y - cy) / R)
        if i == t and t and n > 1:
            dx, dy = -.25, -1                                     # an arrow comes in from the left
        o += _t(x + dx * (25 + 8 * abs(dx)), y + dy * 25 + 4, f"n={i}", 10.5, MUT)
    if n > 2:
        o += _t(cx, cy + 5, f"× {mul}", 15, SKY, "middle", 800)
    return wrap(w, h, o, "دورة البواقي")


def factors(a, b, fa, fb):
    """prime factors of a and b: the common ones in the middle"""
    L, M, R = [], [], []
    for p in sorted(set(fa) | set(fb)):
        c = min(fa.get(p, 0), fb.get(p, 0))
        M += [p] * c
        L += [p] * (fa.get(p, 0) - c)
        R += [p] * (fb.get(p, 0) - c)
    big = max(map(len, (L, M, R)))
    rows = -(-big // 2) if big > 4 else max(1, big)
    r = max(62, 14 * rows + 26)
    w, h = 3.1 * r + 8, 2 * r + 34
    cy, c1, c2 = 24 + r, 4 + r, w - 4 - r
    o = "".join(f'<circle cx="{c:.1f}" cy="{cy}" r="{r}" fill="{k}" fill-opacity="0.12" stroke="{k}" stroke-width="2"/>' for c, k in ((c1, SKY), (c2, GOLD)))
    o += _t(c1 - r * .3, 16, a, 15, SKY, "middle", 800) + _t(c2 + r * .3, 16, b, 15, GOLD, "middle", 800)
    for ls, x in ((L, (4 + c2 - r) / 2), (M, w / 2), (R, (c1 + r + w - 4) / 2)):
        col = 2 if len(ls) > 4 else 1
        n = -(-len(ls) // col)
        for i, p in enumerate(ls):
            dx = 0 if col == 1 else -13 if i % 2 == 0 else 13
            o += _t(x + dx, cy + 5 + (i // col - (n - 1) / 2) * 24, p, 14 if p < 1000 else 11.5, OK if ls is M else INK, "middle", 800)
        if not ls:
            o += _t(x, cy + 5, 1, 14, OK if ls is M else MUT, "middle", 800)
    return wrap(w, h, o, "العوامل الأولية")


def digits(ds, base):
    """a number in base b: each digit over its weight; ds = texts from left to right"""
    n, c = len(ds), min(46, 300 / len(ds))
    o = ""
    for i, d in enumerate(ds):
        x = 6 + i * c
        o += f'<rect x="{x + 2:.1f}" y="6" width="{c - 4:.1f}" height="42" rx="8" fill="#14293F" stroke="{GOLD}" stroke-width="1.6"/>' + _t(x + c / 2, 33, d, 18, INK, "middle", 800)
        o += _t(x + c / 2 - 3, 70, base, 14, SKY, "middle", 800) + _t(x + c / 2 - 2 + _w(base, 14) / 2, 63, n - 1 - i, 10, SKY, "start", 800)
    return wrap(n * c + 12, 84, o, "منازل الأرقام")
