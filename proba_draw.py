# -*- coding: utf-8 -*-
"""Probability page: drawings in SVG (urn, tree, Venn diagram). No library, the text is real text."""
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


def venn(a, i, b, o, names=("A", "B"), shade=None):
    """two events: only A, both, only B, none (None = not known yet)"""
    s = (f'<rect x="6" y="6" width="318" height="168" rx="14" fill="{SKY}" fill-opacity=".06" stroke="{MUT}" stroke-width="1.6"/>' + _t(24, 26, "Ω", 16, MUT)
         + f'<circle cx="128" cy="92" r="64" fill="{SKY}" fill-opacity=".22" stroke="{SKY}" stroke-width="2"/><circle cx="206" cy="92" r="64" fill="{GOLD}" fill-opacity=".2" stroke="{GOLD}" stroke-width="2"/>'
         + _t(74, 40, names[0], 17, SKY, "middle", 800) + _t(260, 40, names[1], 17, GOLD, "middle", 800))
    for x, y, v in ((100, 92, a), (167, 92, i), (234, 92, b), (297, 150, o)):
        s += _val(x, y, v, 14)
    return wrap(330, 180, s, "مخطط الحادثتين")


# ------------------------------------------------------------------ men and women, and the committee round its table (teacher 2027-01-02)
_SKIN = ["#F1C6A3", "#E3AC84", "#F5D2B5"]
_HAIR = ["#3B2A22", "#5A3A26", "#1F2430"]
_SUIT = {"H": ["#2B59B8", "#3E74D6", "#24488F"], "F": ["#C2487E", "#D9669A", "#A93A6B"], "G": ["#3E74D6", "#2E8BC0", "#2B59B8"], "T": ["#D9669A", "#C2487E", "#B565B0"]}


def _p(x, y, s, d, fill="none", stroke=None, lw=1.0):
    """path written round (0, 0), put at (x, y) with the size s (absolute commands M L C Q Z only)"""
    import re
    i, out = [0], []
    for w in re.findall(r"[A-Z]|-?[\d.]+", d):
        if w.isalpha():
            out.append(w)
        else:
            out.append(f"{(y if i[0] % 2 else x) + float(w) * s:.1f} ")
            i[0] += 1
    return f'<path d="{"".join(out)}" fill="{fill}"' + (f' stroke="{stroke}" stroke-width="{lw * s:.2f}" stroke-linecap="round"' if stroke else "") + "/>"


def person(x, y, s, c, i=0, tag=""):
    """bust of a man (H), a woman (F), a boy (G) or a girl (T); (x, y) = the middle of the base, 38 wide and 48 high times s"""
    skin, hair, suit = _SKIN[i % 3], _HAIR[(i // 2) % 3], _SUIT[c][i % 3]
    P = lambda d, *a: _p(x, y, s, d, *a)
    scarf = c in "FT"                                    # every woman and girl wears the hijab (teacher 2027-01-02)
    o = ""
    o += P("M-19 0C-19 -11 -15 -14 -6 -17L6 -17C15 -14 19 -11 19 0Z", suit)
    o += P("M-4.5 -23L4.5 -23L4.5 -16C3 -13 -3 -13 -4.5 -16Z", skin)
    if c == "H":
        o += P("M-6 -17L0 -4L6 -17L3.5 -18.5L0 -14L-3.5 -18.5Z", "#FDFEFF") + P("M-1.8 -14L1.8 -14L2.4 -5L0 -2L-2.4 -5Z", "#B3303A")
        o += P("M-6.5 -17.2L-9 -11L-5.5 -9.5L0 0", "none", "#173469", 1.1) + P("M6.5 -17.2L9 -11L5.5 -9.5L0 0", "none", "#173469", 1.1)
    elif c == "G":
        o += P("M-6 -17.4L0 -10L6 -17.4L3.5 -19L0 -15L-3.5 -19Z", "#FDFEFF")
    if scarf:                                            # the head scarf goes round the face and down on the shoulders
        q = ["#F3E3EA", "#D9C2F0", "#FBE6C8", "#BFE3DC"][i % 4]
        o += P("M0 -48C-13 -48 -13.5 -34 -12 -26C-11.5 -20 -14 -15 -13 -11C-6 -5 6 -5 13 -11C14 -15 11.5 -20 12 -26C13.5 -34 13 -48 0 -48Z", q)
        o += P("M0 -43.5C-8.5 -43.5 -9 -35 -8.4 -30C-7.6 -24 -4 -20.5 0 -20.5C4 -20.5 7.6 -24 8.4 -30C9 -35 8.5 -43.5 0 -43.5Z", skin)
        o += P("M-9 -18C-4 -13 5 -13 11 -17", "none", "#C59BB0", 1)
    else:
        o += P("M-10.4 -33C-12.4 -33 -12 -27.5 -9.4 -27.5L9.4 -27.5C12 -27.5 12.4 -33 10.4 -33Z", skin)
        o += P("M0 -45C-9.5 -45 -10 -36 -9.4 -31C-8.6 -24 -4.5 -20 0 -20C4.5 -20 8.6 -24 9.4 -31C10 -36 9.5 -45 0 -45Z", skin)
        o += P("M-10 -33C-12 -45 -6 -48.5 1 -48C9 -48 12 -42 10 -33C9 -36 8 -38.5 6.5 -39.5C2 -38.5 -4 -38.5 -7 -40.5C-8.5 -38.5 -9.3 -36 -10 -33Z", hair)
    for dx in (-3.6, 3.6):
        o += f'<circle cx="{x + dx * s:.1f}" cy="{y - 31.5 * s:.1f}" r="{1.15 * s:.2f}" fill="#2A2320"/>'
    o += P("M-3 -25.8C-1.5 -24 1.5 -24 3 -25.8", "none", "#9A4B3C", 1.1)
    if tag:
        w = max(20, _w(tag, 12) + 8)
        o += f'<rect x="{x - w / 2:.1f}" y="{y - 11:.1f}" width="{w:.1f}" height="17" rx="5" fill="#14293F" stroke="{SKY}" stroke-width="1.2"/>' + _t(x, y + 2, tag, 12)
    return o


def _example(cols, k):
    """k members, both sexes when possible, never more than there are"""
    left = {c: cols.count(c) for c in dict.fromkeys(cols)}
    out = []
    while len(out) < k and any(left.values()):
        for c in left:
            if left[c] and len(out) < k:
                out.append(c)
                left[c] -= 1
    return out


def people(group, k=0, roles=None, title="", head="", foot="", label="المجموعة واللجنة"):
    """group = [(H F G or T, number in letters or '')]; then, for k > 1, an example of the committee behind its table, with the task of each member"""
    n = len(group)
    per, s = (min(n, 6), 1.0) if n <= 12 else (7, .88) if n <= 21 else (10, .66) if n <= 40 else (12, .56)
    cw, ch = 42 * s, 54 * s
    rows = -(-n // per)
    per = -(-n // rows)                                  # rows of the same length: nobody alone on the last one
    slot = 54
    w = max(per * cw + 28, k * slot + 44 if k > 1 else 0, _w(head, 13) + 30, _w(foot, 13) + 30, 150)
    y = 20
    o = _t(w / 2, 15, f"{title}" if title else head, 14, SKY, "middle", 800)
    H = rows * ch + 14
    o += f'<rect x="4" y="{y + 3}" width="{w - 8:.1f}" height="{H:.1f}" rx="14" fill="{SKY}" fill-opacity=".09" stroke="{SKY}" stroke-width="1.6"/>'
    for i, (c, tag) in enumerate(group):
        r = i // per
        m = min(per, n - r * per)
        o += person(w / 2 - (i % per - (m - 1) / 2) * cw, y + 3 + (r + 1) * ch + 3, s, c, i, tag)       # from the right, as one reads
    y += H + 6
    if k > 1:
        o += f'<path d="M{w / 2:.1f} {y + 3:.1f}L{w / 2:.1f} {y + 15:.1f}" stroke="{GOLD}" stroke-width="2.4" stroke-linecap="round"/>' + f'<path d="M{w / 2 - 6:.1f} {y + 13:.1f}L{w / 2 + 6:.1f} {y + 13:.1f}L{w / 2:.1f} {y + 21:.1f}Z" fill="{GOLD}"/>'
        y += 38
        o += _t(w / 2, y, foot, 13, GOLD, "middle", 800)
        who = _example([c for c, _ in group for _ in range(1 if not _ else k)], k)
        y += 62
        for i, c in enumerate(who):
            o += person(w / 2 - (i - (len(who) - 1) / 2) * slot, y, 1.08, c, i)
        tw = k * slot + 26
        o += f'<rect x="{(w - tw) / 2:.1f}" y="{y - 3:.1f}" width="{tw:.1f}" height="9" rx="4.5" fill="#B9814A"/>'
        o += f'<rect x="{(w - tw) / 2 + 8:.1f}" y="{y + 6:.1f}" width="{tw - 16:.1f}" height="25" rx="4" fill="#8A5A30"/>'
        for i in range(k):
            x = w / 2 - (i - (k - 1) / 2) * slot
            o += f'<rect x="{x - 25:.1f}" y="{y + 10:.1f}" width="50" height="16" rx="3" fill="#FFFDF7" stroke="#D9B98F" stroke-width="1"/>' + _t(x, y + 22, (roles or ["عضو"] * k)[i], 10.5, "#0F172A", "middle", 800)
        y += 36
    return wrap(w, y, o, label)
