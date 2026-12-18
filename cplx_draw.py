# -*- coding: utf-8 -*-
"""Complex numbers page: the complex plane in SVG (points, segments, vectors, circles, lines, angles), framed on what must be seen.

Items:  ("pt", z, name[, colour]) · ("hole", z) excluded point · ("seg", a, b[, colour, dash]) · ("vec", a, b[, colour]) · ("line", a, u[, colour]) · ("ray", a, u[, colour]) ·
("circ", c, r[, colour, dash]) · ("half", c, r, t0, t1[, colour]) arc of circle from the angle t0 to t1 · ("ang", c, t0, t1, text[, colour]) angle mark · ("poly", [z...]) · ("sq", a, b, c) right angle at a.
Points are Python complex numbers; everything stays inside the frame."""
import cmath
import math

from proba_draw import GOLD, INK, MUT, OK, SKY, _t, _w, wrap

RED = "#F2A0A0"


def _box(items):
    P = [0j]
    for it in items:
        k = it[0]
        if k in ("pt", "hole"):
            P.append(it[1])
        elif k in ("seg", "vec"):
            P += [it[1], it[2]]
        elif k == "poly":
            P += it[1]
        elif k in ("circ", "half"):
            c, r = it[1], it[2]
            P += [c + r, c - r, c + 1j * r, c - 1j * r]
        elif k in ("line", "ray"):
            P.append(it[1])
        elif k == "ang":
            P.append(it[1])
    x, y = [p.real for p in P], [p.imag for p in P]
    return min(x), max(x), min(y), max(y)


def _step(v):
    for s in (1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10 ** 4, 10 ** 5, 10 ** 6, 10 ** 7, 10 ** 8, 10 ** 9):
        if v / s <= 13:
            return s
    return v / 10


def _grid_unit(d):
    if d < 1.3:
        return .5
    return _step(d)


def _seg(f, a, b, c, w=2, dash=False, op=1):
    (x, y), (u, v) = f(a), f(b)
    L = math.hypot(u - x, v - y)
    if dash and L > 8:
        n = max(2, round(L / 8))
        d = "".join(f"M{x + (u - x) * i / n:.1f} {y + (v - y) * i / n:.1f}L{x + (u - x) * (i + .55) / n:.1f} {y + (v - y) * (i + .55) / n:.1f}" for i in range(n))
    else:
        d = f"M{x:.1f} {y:.1f}L{u:.1f} {v:.1f}"
    return f'<path d="{d}" stroke="{c}" stroke-width="{w}" fill="none"' + (f' opacity="{op}"' if op != 1 else "") + "/>"


def _curve(f, c, r, t0, t1, col, w=2, dash=False):
    n = max(6, int(abs(t1 - t0) / math.pi * 40))
    P = [f(c + cmath.rect(r, t0 + (t1 - t0) * i / n)) for i in range(n + 1)]
    if dash:
        d = "".join(f"M{P[i][0]:.1f} {P[i][1]:.1f}L{P[i + 1][0]:.1f} {P[i + 1][1]:.1f}" for i in range(0, n, 2))
    else:
        d = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in P)
    return f'<path d="{d}" stroke="{col}" stroke-width="{w}" fill="none"/>'


def _tip(f, a, b, c, s=8.5):
    (x, y), (u, v) = f(a), f(b)
    t = math.atan2(v - y, u - x)
    p = [(u, v), (u - s * math.cos(t - .4), v - s * math.sin(t - .4)), (u - s * math.cos(t + .4), v - s * math.sin(t + .4))]
    return '<path d="M' + "L".join(f"{p1:.1f} {p2:.1f}" for p1, p2 in p) + f'Z" fill="{c}"/>'


def _inside(a, u, b, ray):
    """part of the line a + t u inside the box b -> (t0, t1) or None"""
    t0, t1 = (0 if ray else -1e9), 1e9
    for p, d, lo, hi in ((a.real, u.real, b[0], b[1]), (a.imag, u.imag, b[2], b[3])):
        if abs(d) < 1e-12:
            if not lo - 1e-9 <= p <= hi + 1e-9:
                return None
            continue
        s, e = sorted(((lo - p) / d, (hi - p) / d))
        t0, t1 = max(t0, s), min(t1, e)
    return (t0, t1) if t1 > t0 else None


def plane(items, label="المستوي المركب", W=300, H=290):
    x0, x1, y0, y1 = _box(items)
    d = max(x1 - x0, y1 - y0, 1e-9)
    if d < 1e-6:
        d = 1
    g = _grid_unit(d)
    m = max(.55 * g, d * .09)
    free = any(it[0] in ("line", "ray") for it in items)
    m *= 1.7 if free else 1
    x0, x1, y0, y1 = x0 - m, x1 + m, y0 - m, y1 + m
    r = .62                                                     # neither too flat nor too thin
    if y1 - y0 < r * (x1 - x0):
        e = (r * (x1 - x0) - (y1 - y0)) / 2
        y0, y1 = y0 - e, y1 + e
    if x1 - x0 < r * (y1 - y0):
        e = (r * (y1 - y0) - (x1 - x0)) / 2
        x0, x1 = x0 - e, x1 + e
    s = min((W - 12) / (x1 - x0), (H - 12) / (y1 - y0))
    w, h = (x1 - x0) * s + 12, (y1 - y0) * s + 12
    f = lambda z: (6 + (z.real - x0) * s, 6 + (y1 - z.imag) * s)
    box = (x0, x1, y0, y1)
    o = f'<rect x="1" y="1" width="{w - 2:.1f}" height="{h - 2:.1f}" rx="10" fill="#0F2236" stroke="#2C4A66" stroke-width="1"/>'
    # grid, axes, unit vectors
    gr = ""
    for i in range(math.ceil(x0 / g), math.floor(x1 / g) + 1):
        x = f(complex(i * g, 0))[0]
        gr += f"M{x:.1f} 6V{h - 6:.1f}"
    for i in range(math.ceil(y0 / g), math.floor(y1 / g) + 1):
        y = f(complex(0, i * g))[1]
        gr += f"M6 {y:.1f}H{w - 6:.1f}"
    o += f'<path d="{gr}" stroke="#2C4A66" stroke-width="0.8" opacity="0.75" fill="none"/>'
    ox, oy = f(0j)
    o += f'<path d="M6 {oy:.1f}H{w - 6:.1f}M{ox:.1f} {h - 6:.1f}V6" stroke="{MUT}" stroke-width="1.3" fill="none"/>'
    o += _tip(f, complex(x1 - 1, 0), complex(x1, 0), MUT, 7) + _tip(f, complex(0, y1 - 1), complex(0, y1), MUT, 7)
    busy, segs = [], []                                          # places already taken by a text, lines to keep away from
    segs += [((6, oy), (w - 6, oy), .6), ((ox, 6), (ox, h - 6), .6)]
    fmt = lambda v: (str(int(v)) if v == int(v) else str(v).replace(".", ","))
    every = 1 if s * g > 21 else 2 if s * g > 11 else 5
    pts = [it for it in items if it[0] in ("pt", "hole")]
    near = lambda x, y, r=11: any(abs(f(p[1])[0] - x) < r and abs(f(p[1])[1] - y) < r for p in pts)
    for i in range(math.ceil((x0 + .25 * g) / g), math.floor((x1 - .45 * g) / g) + 1):
        x = f(complex(i * g, 0))[0]
        if i and i % every == 0 and oy + 13 < h - 3 and not near(x, oy + 9, 10):
            o += _t(x, oy + 12.5, fmt(i * g), 9.5, MUT, w=500)
            busy.append((x, oy + 9, 8, 6))
    for i in range(math.ceil((y0 + .25 * g) / g), math.floor((y1 - .45 * g) / g) + 1):
        y = f(complex(0, i * g))[1]
        if i and i % every == 0 and ox - 14 > 3 and not near(ox - 8, y, 10):
            o += _t(ox - 5, y + 3.4, fmt(i * g), 9.5, MUT, "end", 500)
            busy.append((ox - 10, y, 8, 6))
    if not near(ox - 7, oy + 9, 8):
        o += _t(ox - 4, oy + 12, "O", 11, MUT, "end", 700)
    busy.append((ox - 8, oy + 8, 6, 6))
    # drawing
    texts = []
    for it in items:
        k = it[0]
        if k == "poly":
            P = [f(z) for z in it[1]]
            o += '<path d="M' + "L".join(f"{x:.1f} {y:.1f}" for x, y in P) + f'Z" fill="{it[2] if len(it) > 2 else SKY}" fill-opacity="0.16"/>'
    for it in items:
        k = it[0]
        a = lambda i, v: it[i] if len(it) > i and it[i] is not None else v
        if k == "seg":
            o += _seg(f, it[1], it[2], a(3, SKY), 2, a(4, False))
            segs.append((f(it[1]), f(it[2]), 1))
        elif k == "vec":
            o += _seg(f, it[1], it[2], a(3, SKY), 2) + _tip(f, it[1], it[2], a(3, SKY))
            segs.append((f(it[1]), f(it[2]), 1))
        elif k in ("line", "ray"):
            u = it[2] / abs(it[2])
            q = _inside(it[1], u, box, k == "ray")
            if q:
                A, B = it[1] + q[0] * u, it[1] + q[1] * u
                o += _seg(f, A, B, a(3, GOLD), 2.4 if a(3, GOLD) == GOLD else 1.8, a(4, False))
                segs.append((f(A), f(B), 1))
        elif k == "circ":
            o += _curve(f, it[1], it[2], 0, 2 * math.pi, a(3, GOLD), 2.4 if a(3, GOLD) == GOLD else 1.8, a(4, False))
            P = [f(it[1] + cmath.rect(it[2], j * math.pi / 12)) for j in range(25)]
            segs += [(P[j], P[j + 1], 1) for j in range(24)]
        elif k == "half":
            o += _curve(f, it[1], it[2], it[3], it[4], a(5, GOLD), 2.4)
            P = [f(it[1] + cmath.rect(it[2], it[3] + (it[4] - it[3]) * j / 12)) for j in range(13)]
            segs += [(P[j], P[j + 1], 1) for j in range(12)]
        elif k == "sq":
            A, u, v = it[1], (it[2] - it[1]) / abs(it[2] - it[1]), (it[3] - it[1]) / abs(it[3] - it[1])
            q = min(11 / s, .3 * abs(it[2] - it[1]), .3 * abs(it[3] - it[1]))
            P = [f(A + q * u), f(A + q * u + q * v), f(A + q * v)]
            o += '<path d="M' + "L".join(f"{x:.1f} {y:.1f}" for x, y in P) + f'" stroke="{RED}" stroke-width="1.6" fill="none"/>'
        elif k == "ang":
            c, t0, t1, t = it[1:5]
            R = (it[6] if len(it) > 6 else 24) / s
            col = a(5, GOLD)
            o += _curve(f, c, R, t0, t1, col, 1.9)
            if abs(t1 - t0) > .12:
                e = .25 if t1 > t0 else -.25
                x, y = f(c + cmath.rect(R, t1))
                q = -t1 - math.pi / 2 if t1 > t0 else -t1 + math.pi / 2          # direction of the movement on the screen
                q += e * .9
                P = [(x, y), (x - 7 * math.cos(q - .42), y - 7 * math.sin(q - .42)), (x - 7 * math.cos(q + .42), y - 7 * math.sin(q + .42))]
                o += '<path d="M' + "L".join(f"{u:.1f} {v:.1f}" for u, v in P) + f'Z" fill="{col}"/>'
            if t:
                q = (t0 + t1) / 2 if abs(t1 - t0) > .6 else t0 - math.copysign(.42, t1 - t0)         # a small angle: its name on the other side of the first line
                x, y = f(c + cmath.rect(R + (8 + _w(t, 12) / 2) / s, q))
                texts.append((x, y, t, 12, col))
                busy.append((x, y, _w(t, 12) / 2 + 2, 8))
    for x, y, t, z, c in texts:
        o += _t(min(max(x, 4 + _w(t, z) / 2), w - 4 - _w(t, z) / 2), y + 4, t, z, c)
    for it in pts:
        x, y = f(it[1])
        if it[0] == "hole":
            o += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.2" fill="#0F2236" stroke="{RED}" stroke-width="2"/>'
        else:
            c = it[3] if len(it) > 3 and it[3] else GOLD
            o += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.8" fill="{c}" stroke="{INK}" stroke-width="0.8"/>'
        busy.append((x, y, 5, 5))
    for it in pts:
        t = it[2] if len(it) > 2 else ""
        if not t:
            continue
        x, y = f(it[1])
        z = 14
        hw = _w(t, z) / 2
        best = None
        for j in range(16):
            q = j * math.pi / 8
            for R in (13, 18, 25):
                cx, cy = x + (R - 4 + hw) * math.cos(q), y - R * math.sin(q)
                if not (hw + 4 < cx < w - hw - 4 and 10 < cy < h - 10):
                    continue
                v = (R - 13) * .4 + (0 if j in (2, 6, 10, 14) else .3)
                v += sum(40 for bx, by, bw, bh in busy if abs(bx - cx) < bw + hw and abs(by - cy) < bh + 6)
                for (ax, ay), (ux, uy), k in segs:
                    L2 = (ux - ax) ** 2 + (uy - ay) ** 2 or 1
                    r = max(0, min(1, ((cx - ax) * (ux - ax) + (cy - ay) * (uy - ay)) / L2))
                    D = math.hypot(ax + r * (ux - ax) - cx, ay + r * (uy - ay) - cy)
                    v += k * max(0, 10 + hw * .4 - D) * 1.6
                if best is None or v < best[0]:
                    best = (v, cx, cy)
        if best:
            _, cx, cy = best
            o += _t(cx, cy + 5, t, z, INK if it[0] == "pt" else RED, "middle", 800)
            busy.append((cx, cy, hw, 7))
    return wrap(w, h, o, label)
