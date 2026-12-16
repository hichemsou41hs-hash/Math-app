# -*- coding: utf-8 -*-
"""Probability page: drawings in SVG (urn, tree, bars, Venn diagram). No library, the text is real text."""
import math
from fractions import Fraction

INK, SKY, GOLD, MUT, OK = "#E9F1F4", "#8FD6E8", "#F2C177", "#9FB3C4", "#4ADE80"
HEX = {}


def _t(x, y, s, size=13, c=INK, a="middle", w=700, extra=""):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{c}" text-anchor="{a}" font-weight="{w}" {extra}>{s}</text>'


def _w(s, size):
    return sum(.33 if ch in "|,.:;()' " else .62 for ch in str(s)) * size


def wrap(w, h, body, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" width="100%" style="max-width:{w * 1.25:.0f}px;display:block;margin:0 auto" role="img" aria-label="{label}" '
            f'font-family="Tajawal, Tahoma, sans-serif">{body}</svg>')


# ------------------------------------------------------------------ one value or a formula made of values
def _size(v, size):
    if v is None:
        return _w("…", size) + 4
    if isinstance(v, str):
        return _w(v, size)
    if v.denominator == 1:
        return _w(v.numerator, size)
    return max(_w(v.numerator, size), _w(v.denominator, size)) + 3


def _val(x, y, v, size, c=INK):
    """value centred at (x, y): fraction, integer, '…' or plain text"""
    if v is None:
        return _t(x, y + size * .3, "…", size + 2, MUT)
    if isinstance(v, str):
        return _t(x, y + size * .35, v, size, c)
    if v.denominator == 1:
        return _t(x, y + size * .35, v.numerator, size, c)
    w = _size(v, size)
    return (_t(x, y - size * .22, v.numerator, size, c) + f'<path d="M{x - w / 2:.1f} {y:.1f}h{w:.1f}" stroke="{c}" stroke-width="1.2"/>' + _t(x, y + size * .98, v.denominator, size, c))


def _line(x, y, parts, size, c=INK):
    """parts side by side from x: values and signs"""
    out = ""
    for p in parts:
        w = _size(p, size)
        out += _val(x + w / 2, y, p, size, GOLD if p is parts[-1] and len(parts) > 1 else c)
        x += w + 4
    return out, x


def _name(x, y, s, r, hexa):
    """node: circle (or pill) with its letter; «~A» = complement, «U_1» = index"""
    bar, s = s.startswith("~"), s.lstrip("~")
    base, _, sub = s.partition("_")
    size = 14 if len(base) < 3 else 12.5
    w = _w(base, size) + _w(sub, 9.5)
    hw = max(r, w / 2 + 6)
    o = f'<rect x="{x - hw:.1f}" y="{y - r}" width="{2 * hw:.1f}" height="{2 * r}" rx="{r}" fill="#14293F" stroke="{hexa}" stroke-width="2"/>'
    o += _t(x - _w(sub, 9.5) / 2, y + 5, base, size, INK, "middle", 800)
    if sub:
        o += _t(x - _w(sub, 9.5) / 2 + _w(base, size) / 2 + .5, y + 8, sub, 9.5, INK, "start", 800)
    if bar:
        o += f'<path d="M{x - w / 2:.1f} {y - 8}h{w:.1f}" stroke="{INK}" stroke-width="1.4"/>'
    return o, hw


CHIP = {0: "#4ADE80", 1: "#F2C177", 2: "#8FD6E8"}


def tree(branches, blank=False, products=True, label="شجرة الاحتمالات", colours=None, marks=None, names="ABC"):
    """branches = [(name, value or None, [children])] ; blank: the missing values are dots; the products in the last column
    marks: for every leaf, from top to bottom, (letters of the events that the path realises, value of X or None)"""
    colours = colours or {}

    def depth(bs):
        return 1 + max((depth(b[2]) for b in bs if b[2]), default=0)

    def leaves(bs):
        return sum(leaves(b[2]) if b[2] else 1 for b in bs)
    d, n = depth(branches), leaves(branches)
    step = 46 if d < 3 and (blank or not products) else 50
    x0, dx = 10, {1: 130, 2: 88 if marks else 104, 3: 70 if marks else 82}.get(d, 60)
    top = 34 if products else 18
    h = top + n * step + 4
    out, nodes = [], []
    k = [0]
    xl = x0 + d * dx + 24
    wide, rows = [xl], []

    def go(bs, x, lv, path):
        """-> list of y of the branches"""
        ys = []
        for name, v, ch in bs:
            if ch:
                yy = go(ch, x + dx, lv + 1, path + [v])
                y = sum(yy) / len(yy)
            else:
                y = top + step * (k[0] + .5)
                k[0] += 1
                rows.append(y)
                if products:
                    p = path + [v]
                    if blank or any(q is None for q in p):
                        out.append(_t(xl + 16, y + 4, "…", 15, MUT))
                    else:
                        t = Fraction(1)
                        parts = []
                        for q in p:
                            t *= q
                            parts += [q, "×"]
                        parts = ([] if d > 2 else parts[:-1] + ["="]) + [t]
                        s, xe = _line(xl, y, parts, 12)
                        wide.append(xe)
                        out.append(s if len(parts) > 1 else s.replace(INK, GOLD))
            ys.append((y, name, v, ch))
        yc = sum(y for y, *_ in ys) / len(ys)
        for y, name, v, ch in ys:
            xa, xb = x + (0 if lv else 0), x + dx
            o, hw = _name(xb, y, name, 12.5, colours.get(name, GOLD if not ch else SKY))
            f = .6 if blank else .66
            lx, ly = xa + (xb - hw - xa) * f, yc + (y - yc) * f
            w = _size(v, 12)
            nodes.append(f'<path d="M{xa + (12 if lv else 3):.1f} {yc + (y - yc) * (12 if lv else 3) / (xb - xa):.1f}L{xb - hw:.1f} {y:.1f}" stroke="{SKY}" stroke-width="1.7" opacity=".75"/>'
                         f'<rect x="{lx - w / 2 - 3:.1f}" y="{ly - 15:.1f}" width="{w + 6:.1f}" height="{30 if not (v is None or isinstance(v, str) or v.denominator == 1) else 20}" rx="5" fill="#10243A"/>'.replace('y="%.1f"' % (ly - 15), 'y="%.1f"' % (ly - (15 if not (v is None or isinstance(v, str) or v.denominator == 1) else 10)))
                         + _val(lx, ly, v, 12, GOLD if v is None else INK))
            nodes.append(o)
        return [y for y, *_ in ys]
    ys = go(branches, x0, 0, [])
    xr = max(wide)
    head = _t((xl + max(wide[-1] if len(wide) > 1 else xl + 34, max(wide))) / 2, 18, "الاحتمال", 12.5, GOLD, "middle", 800) if products else ""
    if marks and not blank:
        ev = [c for c in names if any(c in m[0] for m in marks)]
        if ev:
            for i, c in enumerate(ev):
                cx = xr + 14 + 20 * i
                for y, m in zip(rows, marks):
                    if c in m[0]:
                        q = CHIP[names.index(c) % 3]
                        out.append(f'<circle cx="{cx:.1f}" cy="{y:.1f}" r="8.5" fill="{q}"/>' + _t(cx, y + 4.2, c, 11.5, "#0F1C2E", "middle", 800))
            xr += 28 + 20 * (len(ev) - 1)
        if any(m[1] is not None for m in marks):
            for y, m in zip(rows, marks):
                out.append(_t(xr + 16, y + 4.5, m[1], 13, SKY, "middle", 800))
            head += _t(xr + 16, 18, "X", 13, SKY, "middle", 800)
            xr += 30
        wide.append(xr)
    w = max(max(wide) + 6, xl + 44) if products else x0 + d * dx + 34
    return wrap(w, h, "".join(nodes) + f'<circle cx="{x0}" cy="{sum(ys) / len(ys):.1f}" r="4" fill="{INK}"/>' + "".join(out) + head, label)


def urn(balls, label="محتوى الكيس", title="", per=6):
    """balls = [(hex, text)] in a glass jar"""
    n = len(balls)
    per = 5 if n <= 10 else 6 if n <= 18 else 8
    r = 15 if per < 8 else 12.5
    rows = max(1, -(-n // per))
    w, gap = per * 2 * r + (per - 1) * 4 + 34, 2 * r + 3
    H = rows * gap + 34
    top = 22 if title else 4
    o = _t(w / 2, 14, title, 14, SKY, "middle", 800) if title else ""
    o += (f'<path d="M14 {top + 4}h{w - 28:.0f}" stroke="{SKY}" stroke-width="5" stroke-linecap="round" opacity=".85"/>'
          f'<path d="M20 {top + 8}v5c0 6-12 8-12 18V{top + H - 14}q0 14 14 14H{w - 22:.0f}q14 0 14-14V{top + 31}c0-10-12-12-12-18v-5" fill="{SKY}" fill-opacity=".09" stroke="{SKY}" stroke-width="2"/>')
    for i, (c, s) in enumerate(balls):
        row = i // per
        m = min(per, n - row * per)
        x = w / 2 + (i % per - (m - 1) / 2) * (2 * r + 3.4)
        y = top + H - 6 - r - row * gap
        dark = c in ("#F4F7FA", "#F3C63F", "#E77FB3")
        o += (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{c}" stroke="{"#5B6B7B" if c != "#F4F7FA" else "#B9C6D2"}" stroke-width="1"/><circle cx="{x - r * .32:.1f}" cy="{y - r * .36:.1f}" r="{r * .22:.1f}" fill="#fff" opacity=".55"/>'
              + (_t(x, y + 5, s, 14 if len(str(s)) < 3 else 11, "#0F172A" if dark else "#fff", "middle", 800) if s != "" else ""))
    return wrap(w, top + H + 4, o, label)


def bars(xs, ps, label="قانون الاحتمال"):
    """bar chart of a probability law; xs = texts"""
    n = len(xs)
    bw = min(46, 290 / n * .62)
    w, h = 330, 170
    m = max(ps) or 1
    o = f'<path d="M16 {h - 28}h{w - 28}" stroke="{MUT}" stroke-width="1.4"/>'
    for i, (a, p) in enumerate(zip(xs, ps)):
        x = 22 + (w - 44) / n * (i + .5)
        bh = float(p) / float(m) * (h - 82)
        o += (f'<rect x="{x - bw / 2:.1f}" y="{h - 28 - bh:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="4" fill="{SKY}" opacity=".85"/>' + _t(x, h - 10, a, 13.5, GOLD, "middle", 800, 'direction="ltr"')
              + _val(x, h - 28 - bh - (19 if p.denominator != 1 else 10), p, 12))
    return wrap(w, h, o, label)


def venn(a, i, b, o, names=("A", "B"), shade=None):
    """two events: only A, both, only B, none (None = not known yet)"""
    s = (f'<rect x="6" y="6" width="318" height="168" rx="14" fill="{SKY}" fill-opacity=".06" stroke="{MUT}" stroke-width="1.6"/>' + _t(24, 26, "Ω", 16, MUT)
         + f'<circle cx="128" cy="92" r="64" fill="{SKY}" fill-opacity=".22" stroke="{SKY}" stroke-width="2"/><circle cx="206" cy="92" r="64" fill="{GOLD}" fill-opacity=".2" stroke="{GOLD}" stroke-width="2"/>'
         + _t(74, 40, names[0], 17, SKY, "middle", 800) + _t(260, 40, names[1], 17, GOLD, "middle", 800))
    for x, y, v in ((100, 92, a), (167, 92, i), (234, 92, b), (297, 150, o)):
        s += _val(x, y, v, 14)
    return wrap(330, 180, s, "مخطط الحادثتين")
