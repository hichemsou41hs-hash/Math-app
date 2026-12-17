# -*- coding: utf-8 -*-
"""Space geometry page: a drawing of space in SVG, as on the board: the frame (O ; i, j, k), points, planes, lines (dashed behind a plane), projections, spheres. The point of view is chosen by the computer so that nothing is hidden.

Items (points and vectors are triples of floats):
("pt", A, name[, colour]) · ("seg", A, B[, colour, dash]) · ("vec", A, B[, colour, name]) · ("line", A, u[, colour, name]) · ("plane", (a, b, c, d), [points near it][, colour, name]) · ("poly", [A...][, colour]) ·
("sq", A, B, C) right angle at A · ("sphere", C, r[, colour]) · ("circ", C, r, n[, colour]) circle of centre C in the plane of normal n · ("drop", A) dashed coordinates of a point."""
import math

from cplx_draw import RED, _tip
from proba_draw import GOLD, INK, MUT, OK, SKY, _t, _w, wrap

BG, LINE = "#0F2236", "#2C4A66"


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def add(a, b, k=1.0):
    return (a[0] + k * b[0], a[1] + k * b[1], a[2] + k * b[2])


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def unit(a):
    n = math.sqrt(dot(a, a))
    return (a[0] / n, a[1] / n, a[2] / n)


def proj(P, M):
    """orthogonal projection of M on the plane P"""
    return add(M, P[:3], -(dot(P, M) + P[3]) / dot(P, P))


def frame(n):
    """two perpendicular unit vectors of a plane of normal n, the first one horizontal when it is possible"""
    n = unit(n)
    u = unit((-n[1], n[0], 0)) if abs(n[0]) + abs(n[1]) > 1e-9 else (1.0, 0.0, 0.0)
    return u, cross(n, u)


def _sheet(P, near, pad):
    """the four corners of the piece of plane that is drawn"""
    u, v = frame(P)
    Q = [proj(P, M) for M in near] or [proj(P, (0., 0., 0.))]
    x, y = [dot(M, u) for M in Q], [dot(M, v) for M in Q]
    x0, x1, y0, y1 = min(x), max(x), min(y), max(y)
    c = proj(P, (0., 0., 0.))
    cx, cy = dot(c, u), dot(c, v)
    hx, hy = (x1 - x0) / 2 + pad, (y1 - y0) / 2 + pad
    hx, hy = max(hx, hy * .75), max(hy, hx * .62)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    at = lambda a, b: add(add(c, u, a - cx), v, b - cy)
    return [at(mx - hx, my - hy), at(mx + hx, my - hy), at(mx + hx, my + hy), at(mx - hx, my + hy)]


def _area(P):
    return abs(sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(len(P)))) / 2


def _in(P, x, y):
    c = False
    for i in range(len(P)):
        (a, b), (u, v) = P[i - 1], P[i]
        if (b > y) != (v > y) and x < (u - a) * (y - b) / (v - b) + a:
            c = not c
    return c


def _away(p, a, b):
    """distance of a point to a segment (screen)"""
    L = (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2 or 1e-9
    r = max(0, min(1, ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / L))
    return math.hypot(a[0] + r * (b[0] - a[0]) - p[0], a[1] + r * (b[1] - a[1]) - p[1])


def space(items, label="رسم في الفضاء", W=310, H=285, axes=True):
    P3 = []                                                     # what must be seen
    for it in items:
        k = it[0]
        if k in ("pt", "drop"):
            P3.append(it[1])
        elif k in ("seg", "vec"):
            P3 += [it[1], it[2]]
        elif k == "poly":
            P3 += it[1]
        elif k == "plane":
            P3 += [proj(it[1], M) for M in it[2]]
        elif k in ("sphere", "circ"):
            P3 += [add(it[1], e, s * it[2]) for e in ((1, 0, 0), (0, 1, 0), (0, 0, 1)) for s in (1, -1)]
    O = (0., 0., 0.)
    P3 = P3 or [(1., 1., 1.)]
    span = max(max(p[i] for p in P3) - min(p[i] for p in P3) for i in range(3)) or 1.0
    far = min(math.dist(O, p) for p in P3)
    frm = axes and far <= 2.2 * span + 2                          # the frame is drawn only when it is not too far away
    if frm:
        P3.append(O)
        span = max(max(p[i] for p in P3) - min(p[i] for p in P3) for i in range(3)) or 1.0
    pad = .2 * span
    sheets = {i: _sheet(it[1], it[2], pad) for i, it in enumerate(items) if it[0] == "plane"}
    ax = [(max(max(p[i] for p in P3), 0) + .16 * span + (.25 if span < 4 else 0), min(min(p[i] for p in P3), 0)) for i in range(3)] if frm else []
    box = [(min(p[i] for p in P3) - .24 * span, max(p[i] for p in P3) + .24 * span) for i in range(3)]
    lines = {}
    for i, it in enumerate(items):
        if it[0] == "line":                                     # a line is drawn a little outside the points
            t0, t1 = -1e9, 1e9
            for p, d, (lo, hi) in zip(it[1], it[2], box):
                if abs(d) > 1e-9:
                    a, b = sorted(((lo - p) / d, (hi - p) / d))
                    t0, t1 = max(t0, a), min(t1, b)
            n = math.sqrt(dot(it[2], it[2]))
            if not t1 - t0 > .5 * span / n:
                m = max(min((t0 + t1) / 2, 1e6), -1e6)
                t0, t1 = m - .5 * span / n, m + .5 * span / n
            lines[i] = (add(it[1], it[2], t0), add(it[1], it[2], t1))
    P3 += [q for it in items if it[0] == "drop" for x, y, _ in [it[1]] for q in ((x, y, 0.), (x, 0., 0.), (0., y, 0.))] if frm else []
    allp = P3 + [c for s in sheets.values() for c in s] + [p for s in lines.values() for p in s] + [tuple(ax[i][z] if j == i else 0. for j in range(3)) for i in range(len(ax)) for z in (0, 1)]

    def view(a, e):
        """screen axes (right, up) and the direction towards the eye"""
        s, c, S, C = math.sin(a), math.cos(a), math.sin(e), math.cos(e)
        return (-s, c, 0.), (-c * S, -s * S, C), (c * C, s * C, S)
    key = [it[1] for it in items if it[0] == "pt"]
    segs3 = [(it[1], it[2]) for it in items if it[0] in ("seg", "vec") and math.dist(it[1], it[2]) > 1e-9] + list(lines.values())
    best = None
    for a in range(14, 80, 6):                                   # the best point of view
        for e in (14, 20, 26, 33):
            r, u, w = view(math.radians(a), math.radians(e))
            f = lambda M: (dot(M, r), dot(M, u))
            Q = [f(M) for M in allp]
            s = min(W / (max(q[0] for q in Q) - min(q[0] for q in Q) + 1e-9), H / (max(q[1] for q in Q) - min(q[1] for q in Q) + 1e-9))
            v = -.06 * abs(a - 32) - .05 * abs(e - 22) + min(s * span / 10, 22)
            for c in sheets.values():                           # a plane is not seen from its edge
                v -= 70 * max(0, .36 - abs(dot(unit(cross(add(c[1], c[0], -1), add(c[3], c[0], -1))), w)))
            K = [f(M) for M in key]
            for i in range(len(K)):
                for j in range(i):
                    if math.dist(key[i], key[j]) > 1e-9:
                        v -= .5 * max(0, 30 - s * math.dist(K[i], K[j]))
                for A, B in segs3:                               # a point is not seen on a line that does not go through it
                    if _away3(key[i], A, B) > 1e-6 * span:
                        v -= .22 * max(0, 13 - s * _away(K[i], f(A), f(B)))
            for it in items:
                if it[0] == "poly" and len(it[1]) == 3:
                    v -= max(0, 14 - 100 * _area([f(M) for M in it[1]]) * s * s / (W * H))
            for i in range(len(segs3)):                          # two lines are not seen as one
                d = unit(add(segs3[i][1], segs3[i][0], -1))
                v -= 9 * max(0, .5 - math.hypot(*f(d)))
            if best is None or v > best[0]:
                best = (v, r, u, w, s)
    _, r, u, w, _ = best
    Q = [(dot(M, r), dot(M, u)) for M in allp]
    x0, x1, y0, y1 = min(q[0] for q in Q), max(q[0] for q in Q), min(q[1] for q in Q), max(q[1] for q in Q)
    m = 17
    s = min((W - 2 * m) / (x1 - x0), (H - 2 * m) / (y1 - y0))
    w_, h_ = max((x1 - x0) * s + 2 * m, 190), max((y1 - y0) * s + 2 * m, 150)
    ox, oy = (w_ - (x1 - x0) * s) / 2, (h_ - (y1 - y0) * s) / 2
    f = lambda M: (ox + (dot(M, r) - x0) * s, h_ - oy - (dot(M, u) - y0) * s)
    o = f'<rect x="1" y="1" width="{w_ - 2:.1f}" height="{h_ - 2:.1f}" rx="10" fill="{BG}" stroke="{LINE}" stroke-width="1"/>'
    busy, segs, names = [], [], []
    cov = [(it[1], [f(c) for c in sheets[i]]) for i, it in enumerate(items) if it[0] == "plane"]

    def stroke(A, B, c, wd=2.0, dash=False, hide=True):
        """a segment, dashed where it is behind a plane"""
        nonlocal o
        a, b = f(A), f(B)
        L = math.dist(a, b)
        if L < .5:
            return
        n = max(2, int(L / 2.2))
        d, run = "", None
        for i in range(n):
            t = (i + .5) / n
            M = add(A, add(B, A, -1), t)
            q = f(M)
            hid = dash or hide and any(_in(S, *q) and (dot(P, M) + P[3]) * dot(P, w) < -1e-7 * (1 + abs(P[3])) * math.sqrt(dot(P, P)) for P, S in cov)
            on = not hid or i % 4 < 2
            if on and run is None:
                run = i
            if run is not None and (not on or i == n - 1):
                j = i + 1 if on else i
                p, q = (tuple(a[k] + (b[k] - a[k]) * z / n for k in (0, 1)) for z in (run, j))
                d += f"M{p[0]:.1f} {p[1]:.1f}L{q[0]:.1f} {q[1]:.1f}"
                run = None
        o += f'<path d="{d}" stroke="{c}" stroke-width="{wd}" fill="none"/>'
        segs.append((a, b))

    def loop(C, R, n, c, wd=2.0):
        """a circle of space: the side away from the eye is dashed"""
        nonlocal o
        a, b = frame(n)
        M = [add(add(C, a, R * math.cos(i * math.pi / 36)), b, R * math.sin(i * math.pi / 36)) for i in range(73)]
        d = ""
        for i in range(72):
            back = dot(add(M[i], C, -1), w) < -1e-9 * R
            if not back or i % 2:
                p, q = f(M[i]), f(M[i + 1])
                d += f"M{p[0]:.1f} {p[1]:.1f}L{q[0]:.1f} {q[1]:.1f}"
            if not i % 3:
                segs.append((f(M[i]), f(M[min(i + 3, 72)])))
        o += f'<path d="{d}" stroke="{c}" stroke-width="{wd}" fill="none"/>'
    col = lambda it, i, v: it[i] if len(it) > i and it[i] else v
    for i, it in enumerate(items):
        if it[0] == "plane":
            c = col(it, 3, SKY)
            q = [f(M) for M in sheets[i]]
            o += '<path d="M' + "L".join(f"{x:.1f} {y:.1f}" for x, y in q) + f'Z" fill="{c}" fill-opacity="0.15" stroke="{c}" stroke-width="1.1"/>'
            if len(it) > 4 and it[4]:
                names.append(("corner", q, it[4], c))
        elif it[0] == "sphere":
            c = col(it, 3, SKY)
            x, y = f(it[1])
            R = it[2] * s
            o += f'<path d="M' + "L".join(f"{x + R * math.cos(t * math.pi / 30):.1f} {y + R * math.sin(t * math.pi / 30):.1f}" for t in range(60)) + f'Z" fill="{c}" fill-opacity="0.12" stroke="{c}" stroke-width="1.8"/>'
            segs += [((x + R * math.cos(t * math.pi / 12), y + R * math.sin(t * math.pi / 12)), (x + R * math.cos((t + 1) * math.pi / 12), y + R * math.sin((t + 1) * math.pi / 12))) for t in range(24)]
            loop(it[1], it[2], (0., 0., 1.), c, 1)
    if frm:                                                      # the frame
        for i, n in enumerate("xyz"):
            a, b = (tuple(v if j == i else 0. for j in range(3)) for v in (ax[i][1], ax[i][0]))
            if ax[i][1] < -1e-9:
                stroke(a, O, MUT, 1)
            stroke(O, b, MUT, 1.2)
            o += _tip(lambda z: f(z), add(b, unit(b), -.2), b, MUT, 6.5)
            names.append(("end", f(b), n, MUT, (f(b)[0] - f(O)[0], f(b)[1] - f(O)[1])))
            if s > 9:
                d = ""
                q = f(unit(b))
                ux, uy = q[0] - f(O)[0], q[1] - f(O)[1]
                L = math.hypot(ux, uy) or 1
                for j in range(math.ceil(ax[i][1]), math.floor(ax[i][0] - 8 / s) + 1):
                    if j and abs(j) < 40:
                        p = f(tuple(float(j) if z == i else 0. for z in range(3)))
                        d += f"M{p[0] - 2.4 * uy / L:.1f} {p[1] + 2.4 * ux / L:.1f}L{p[0] + 2.4 * uy / L:.1f} {p[1] - 2.4 * ux / L:.1f}"
                if d:
                    o += f'<path d="{d}" stroke="{MUT}" stroke-width="1" fill="none"/>'
        names.append(("near", f(O), "O", MUT))
    for it in items:
        if it[0] == "poly":
            o += '<path d="M' + "L".join("{:.1f} {:.1f}".format(*f(M)) for M in it[1]) + f'Z" fill="{col(it, 2, GOLD)}" fill-opacity="0.20"/>'
    if frm:
        for it in items:
            if it[0] == "drop" and any(it[1]):                   # M -> its foot in (xOy) -> the axes
                x, y, z = it[1]
                for a, b in (((x, y, z), (x, y, 0.)), ((x, y, 0.), (x, 0., 0.)), ((x, y, 0.), (0., y, 0.))):
                    if math.dist(a, b) > 1e-9:
                        stroke(a, b, MUT, .9, True)
                        segs.pop()
    for i, it in enumerate(items):
        k = it[0]
        if k == "seg":
            stroke(it[1], it[2], col(it, 3, SKY), 1.8, len(it) > 4 and it[4])
        elif k == "vec":
            c = col(it, 3, GOLD)
            stroke(it[1], it[2], c, 2.2)
            o += _tip(f, it[1], it[2], c, 8)
            if len(it) > 4 and it[4]:
                a, b = f(it[1]), f(it[2])
                names.append(("mid", ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), it[4], c))
        elif k == "line":
            c = col(it, 3, GOLD)
            stroke(*lines[i], c, 2.1)
            if len(it) > 4 and it[4]:
                names.append(("tail", (f(lines[i][0]), f(lines[i][1])), it[4], c))
        elif k == "circ":
            loop(it[1], it[2], it[3], col(it, 4, GOLD), 2.2)
        elif k == "sq":
            a, b = unit(add(it[2], it[1], -1)), unit(add(it[3], it[1], -1))
            q = min(10 / s, .3 * math.dist(it[1], it[2]), .3 * math.dist(it[1], it[3]))
            M = [f(add(it[1], a, q)), f(add(add(it[1], a, q), b, q)), f(add(it[1], b, q))]
            o += '<path d="M' + "L".join(f"{x:.1f} {y:.1f}" for x, y in M) + f'" stroke="{RED}" stroke-width="1.5" fill="none"/>'
    for it in items:
        if it[0] == "pt":
            x, y = f(it[1])
            o += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.6" fill="{col(it, 3, GOLD)}" stroke="{INK}" stroke-width="0.8"/>'
            busy.append((x, y, 5, 5))

    def put(cands, t, z, c, hw, sharp=1.0):
        """the free place nearest to what is named"""
        nonlocal o
        b = None
        for v, x, y in cands:
            if not (hw + 5 < x < w_ - hw - 5 and 11 < y < h_ - 11):
                v += 60
                x, y = min(max(x, hw + 5), w_ - hw - 5), min(max(y, 11), h_ - 11)
            v += sum(45 for bx, by, bw, bh in busy if abs(bx - x) < bw + hw and abs(by - y) < bh + 7)
            v += sharp * sum(max(0, 8.5 + hw * .45 - _away((x, y), A, B)) * 1.5 for A, B in segs)
            if b is None or v < b[0]:
                b = (v, x, y)
        o += _t(b[1], b[2] + 4.5, t, z, c, "middle", 800)
        busy.append((b[1], b[2], hw, 7))
    ring = lambda x, y, hw, R=(13, 18, 24): [((q - 13) * .5, x + (q - 4 + hw) * math.cos(j * math.pi / 8), y - q * math.sin(j * math.pi / 8)) for j in range(16) for q in R]
    for it in items:
        if it[0] == "pt" and it[2]:
            hw = _w(it[2], 14) / 2
            put(ring(*f(it[1]), hw), it[2], 14, INK, hw)
    for n in names:
        hw = _w(n[2], 12.5) / 2
        if n[0] == "corner":
            q = n[1]
            g = (sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4)
            L = []
            for p in q:
                d = math.dist(p, g) or 1
                L += [(j * .1, p[0] + (g[0] - p[0]) * j / d, p[1] + (g[1] - p[1]) * j / d) for j in (20, 26, 33, 42)]
            put(L, n[2], 12.5, n[3], hw, .6)
        elif n[0] == "end":
            d = math.hypot(*n[4]) or 1
            x, y = n[1][0] + n[4][0] / d * 9, n[1][1] + n[4][1] / d * 9
            put([(0, x, y), (1, x - n[4][1] / d * 9, y + n[4][0] / d * 9), (1, x + n[4][1] / d * 9, y - n[4][0] / d * 9)], n[2], 12, n[3], 4, .2)
        elif n[0] == "tail":
            L = []
            for p, q in (n[1], n[1][::-1]):
                d = math.dist(p, q) or 1
                a, b = (q[0] - p[0]) / d, (q[1] - p[1]) / d
                L += [(abs(j - 18) * .06, p[0] + a * j + e * b * (9 + hw * abs(b)), p[1] + b * j - e * a * (9 + hw * abs(b))) for j in (6, 12, 18, 26, 36, 50) for e in (1, -1)]
            put(L, n[2], 12.5, n[3], hw)
        else:
            put(ring(*n[1], hw, (12, 16, 22)), n[2], 12.5 if n[0] == "mid" else 11.5, n[3], hw)
    return wrap(w_, h_, o, label)


def _away3(M, A, B):
    u = add(B, A, -1)
    c = cross(u, add(M, A, -1))
    return math.sqrt(dot(c, c) / (dot(u, u) or 1e-9))
