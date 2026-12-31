# -*- coding: utf-8 -*-
"""PDF of a lesson page (teacher 2026-12-17): the exercise written in words on the first page, then the detailed solution on a new page.
Arabic text = Amiri (fpdf2) · formulas = outlines of matplotlib's mathtext, so they stay sharp at any zoom · drawings = our own SVG redrawn for white paper.
No Streamlit here: make(...) takes the items of the engines (text, ok, math, result, table, tabler, svg, svg2) and gives the bytes."""
import os
import re

import typed
import xml.etree.ElementTree as ET
from functools import lru_cache

_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
FONTS = {"Amiri": "Amiri-Regular.ttf", "AmiriB": "Amiri-Bold.ttf", "DejaVu": "DejaVuSans.ttf", "TajB": "Tajawal-Bold.ttf", "TajX": "Tajawal-ExtraBold.ttf"}
NAME = "الأستاذ سوايسية هشام"
BLUE, DARK, BLACK, GREEN, GREY, PALE, GOLD = (31, 78, 156), (23, 50, 92), (25, 28, 34), (21, 110, 62), (107, 114, 128), (227, 236, 248), (176, 106, 0)
X0, X1, TOP, BOT = 16.0, 194.0, 16.0, 279.0
W = X1 - X0
SOFT = (244, 248, 254)       # inside the blue frame of a result (teacher 2026-12-31: numbers in black, solutions in a blue frame)
MISSED = []       # formulas that could not be drawn: the tests want none


def browser_names():
    """Python in the browser (offline version) has no ssl; fpdf2 only needs these names to exist when it is imported"""
    import http.client
    import urllib.request
    if not hasattr(http.client, "HTTPSConnection"):
        http.client.HTTPSConnection = type("HTTPSConnection", (http.client.HTTPConnection,), {})
    if not hasattr(urllib.request, "HTTPSHandler"):
        urllib.request.HTTPSHandler = type("HTTPSHandler", (urllib.request.HTTPHandler,), {})


# ------------------------------------------------------------------ formulas
def _depth0_dfrac(t):
    r"""big fractions on their own line: \frac -> \dfrac outside every brace"""
    out, d, i = [], 0, 0
    while i < len(t):
        if d == 0 and t.startswith(r"\frac", i) and not (out and out[-1] in "^_"):
            out.append(r"\dfrac")
            i += 5
            continue
        if t[i] == "\\" and i + 1 < len(t) and t[i + 1] in "{}":
            out.append(t[i:i + 2])
            i += 2
            continue
        d += (t[i] == "{") - (t[i] == "}")
        out.append(t[i])
        i += 1
    return "".join(out)


def _airy(t):
    """display: a little air around the signs = and \\approx that stand outside every brace"""
    out, d, i = [], 0, 0
    while i < len(t):
        sign = "=" if t[i] == "=" else next((q for q in (r"\approx", r"\neq") if t.startswith(q, i)), "")
        if sign and d == 0 and out and "(" not in "".join(out)[len("".join(out).rpartition(")")[0]):]:
            out.append(r"\;" + sign + r"\;")
            i += len(sign)
            continue
        if t[i] == "\\" and i + 1 < len(t):
            out.append(t[i:i + 2])
            i += 2
            continue
        d += (t[i] == "{") - (t[i] == "}")
        out.append(t[i])
        i += 1
    return "".join(out)


def _exponents(t):
    r"""the fractions of an exponent, e^{i\frac{\pi}{12}}, big enough to be read on paper"""
    out, i = [], 0
    while True:
        j = t.find("^{", i)
        if j < 0:
            return "".join(out) + t[i:]
        d, k = 1, j + 2
        while k < len(t) and d:
            d += (t[k] == "{") - (t[k] == "}")
            k += 1
        out += [t[i:j], t[j:k].replace(r"\frac", r"\dfrac")]
        i = k


def _clean(t):
    t = typed.comma(t)
    t = _exponents(re.sub(r"i\\(sin|cos)", r"i\\,\\\1", t)).replace(r"\;;\;", r"\quad;\quad ")
    t = re.sub(r"\\text\{([ ,;:.]+)\}", lambda m: m[1].replace(" ", r"\ "), t)             # before {,}: the decimal comma
    t = t.replace(r"\displaystyle", "").replace(r"\dotsb", r"\cdots").replace("{,}", r",\!").replace(r"\dotsc", r"\ldots").replace(r"\mathrm{card}", r"\mathrm{card}")
    t = re.sub(r"\\left\|((?:(?!\\left|\\d?frac).)*?)\\right\|", r"|\1|", t)             # the stretched bars of STIX are too short
    return re.sub(r"\\(?:big|Big|bigg|Bigg)[lr]?(?![a-zA-Z])", "", t).strip()


@lru_cache(maxsize=4000)
def outline(t):
    """-> (width, height above the line, depth, [PDF path operators with the coordinates of a 100-point size]) or None"""
    from matplotlib.font_manager import FontProperties
    from matplotlib.textpath import text_to_path
    try:
        f = FontProperties(size=100)
        f.set_math_fontfamily("cm")          # Computer Modern: the formulas look like LaTeX, as in his files
        s = "$" + _clean(t) + "$"
        w, h, d = text_to_path.get_text_width_height_descent(s, f, ismath=True)
        v, c = text_to_path.get_text_path(f, s, ismath=True)
    except Exception:
        MISSED.append(t)
        return None
    ops, i, n, cur = [], 0, len(c), (0, 0)
    up = lo = 0.0
    while i < n:
        k = int(c[i])
        p = (float(v[i][0]), float(v[i][1]))
        up, lo = max(up, p[1]), min(lo, p[1])
        if k in (1, 2):
            ops.append(("ml"[k - 1], (p,)))
            cur = p
            i += 1
        elif k == 3:
            e = (float(v[i + 1][0]), float(v[i + 1][1]))
            ops.append(("c", (tuple(a + 2 / 3 * (b - a) for a, b in zip(cur, p)), tuple(a + 2 / 3 * (b - a) for a, b in zip(e, p)), e)))
            cur = e
            i += 2
        elif k == 4:
            q = [(float(x), float(y)) for x, y in v[i:i + 3]]
            ops.append(("c", tuple(q)))
            cur = q[2]
            i += 3
        else:
            ops.append(("h", ()))
            i += 1
    return float(w), up, -lo, _thin(ops)


def _thin(ops):
    """the tall bars |...| of STIX are stretched and become thick: back to the width of a normal bar"""
    out, i = list(ops), 0
    while i < len(out):
        j = i
        while j < len(out) and out[j][0] != "h":
            j += 1
        sub = out[i:j]
        if 4 <= len(sub) <= 6 and all(o in "ml" for o, _ in sub):
            X, Y = [p[0][0] for _, p in sub], [p[0][1] for _, p in sub]
            w, h, m = max(X) - min(X), max(Y) - min(Y), (max(X) + min(X)) / 2
            if h > 110 and 6 < w < h / 4:
                out[i:j] = [(o, ((m + (p[0][0] - m) * 5.5 / w, p[0][1]),)) for o, p in sub]
        i = j + 1
    return out


def _split(t):
    r"""aligned -> [(left, right)], one line for each row"""
    m = re.fullmatch(r"\\begin\{aligned\}(.*)\\end\{aligned\}", t.strip(), re.S)
    if not m:
        return None
    rows = []
    for r in re.split(r"\\\\(?:\[[^\]]*\])?", m[1]):
        a, _, b = r.partition("&")
        rows.append((a.strip(), b.replace("&", "").strip()))
    return rows


# ------------------------------------------------------------------ the page
def _ratio(png):
    """height / width of a PNG, read in its header"""
    import struct
    w, h = struct.unpack(">II", png[16:24])
    return h / w


class Paper:
    def __init__(self, dense=1.0):
        self.dense = dense
        import arabic_reshaper
        from bidi.algorithm import get_display
        browser_names()
        from fpdf import FPDF
        self._shape = lambda s: get_display(arabic_reshaper.reshape(s), base_dir="R")
        p = self.p = FPDF(orientation="P", unit="mm", format="A4")
        p.set_auto_page_break(False)
        self.bfont = "AmiriB"          # bold words; titles in Tajawal (teacher 2026-12-18: the fonts of his physics files)
        for n, f in FONTS.items():
            p.add_font(n, "", os.path.join(_DIR, f))
        self.k = p.k
        self.page()

    def page(self):
        self.p.add_page()
        self.y = TOP

    def room(self, h):
        if self.y + h > BOT and self.y > TOP + 1:
            self.page()

    # ---- colour and raw drawing
    def fill(self, c):
        self.p.set_fill_color(*c)

    def out(self, s):
        self.p._out(s)

    def X(self, x):
        return x * self.k

    def Y(self, y):
        return (self.p.h - y) * self.k

    def rect(self, x, y, w, h, fill=None, line=None, lw=.3, r=0):
        """rectangle, round corners allowed"""
        k = .5523 * r
        P = [("m", x + r, y), ("l", x + w - r, y), ("c", x + w - r + k, y, x + w, y + r - k, x + w, y + r), ("l", x + w, y + h - r), ("c", x + w, y + h - r + k, x + w - r + k, y + h, x + w - r, y + h),
             ("l", x + r, y + h), ("c", x + r - k, y + h, x, y + h - r + k, x, y + h - r), ("l", x, y + r), ("c", x, y + r - k, x + r - k, y, x + r, y), ("h",)]
        self.path(P, fill, line, lw)

    def path(self, P, fill=None, line=None, lw=.3, dash=None):
        s = ["q"]
        if dash:
            s.append("[%.2f %.2f] 0 d" % tuple(v * self.k for v in dash))
        if fill:
            s.append("%.3f %.3f %.3f rg" % tuple(c / 255 for c in fill))
        if line:
            s.append("%.3f %.3f %.3f RG %.3f w 1 J 1 j" % (*(c / 255 for c in line), lw * self.k))
        for o, *a in P:
            s.append(" ".join(f"{self.X(v) if not i % 2 else self.Y(v):.2f}" for i, v in enumerate(a)) + " " + o)
        s.append(("B" if line else "f") if fill else "S")
        self.out("\n".join(s + ["Q"]))

    # ---- formulas
    def math_size(self, t, size):
        """(width, up, down) in mm"""
        m = outline(t)
        k = size / 100 / self.k
        if not m:
            return self.p.get_string_width(t) if not self.p.set_font("DejaVu", size=size * .8) else 0, size * .3, size * .1
        return m[0] * k, m[1] * k, m[2] * k

    def math(self, x, y, t, size, c):
        m = outline(t)
        if not m:
            self.latin(x, y, t, size * .8, c, "DejaVu")
            return
        k = size / 100
        ox, oy = self.X(x), self.Y(y)
        s = ["q %.3f %.3f %.3f rg" % tuple(v / 255 for v in c)]
        for o, a in m[3]:
            s.append(" ".join(f"{ox + p[0] * k:.2f} {oy + p[1] * k:.2f}" for p in a) + " " + o)
        self.out("\n".join(s + ["f Q"]))

    # ---- words
    def _runs(self, s, font):
        """pieces that one font can write"""
        out = []
        for ch in s:
            if font.startswith("Taj") and ord(ch) not in _cmap_of(font):          # Tajawal has no isolated forms: its base letter is that form
                ch = _base(ch)
            f = font if ch in " " or ord(ch) in _cmap_of(font) else "AmiriB" if font.startswith("Taj") and ord(ch) in _cmap_of("AmiriB") else "DejaVu"
            if out and out[-1][0] == f:
                out[-1][1] += ch
            else:
                out.append([f, ch])
        return out

    def width(self, s, size, font="Amiri"):
        w = 0
        for f, t in self._runs(s, font):
            self.p.set_font(f, size=size if f != "DejaVu" else size * .85)
            w += self.p.get_string_width(t)
        return w

    def latin(self, x, y, s, size, c, font="Amiri"):
        """s already in the order of the eye; y = base line"""
        self.p.set_text_color(*c)
        marks = getattr(s, "marks", ())
        if marks:
            self.p.set_font(font, size=size)
            f = size / self.k
            for i, m in marks:
                a, b, mk = x + self.p.get_string_width(s[:i]), _box(font, s[i]), _box(font, m)
                if b and mk:
                    low = m in "\u064d\u0650"
                    up = min(b[0], -.02) - mk[1] - .05 if low else max(b[1], .42) - mk[0] + .06
                    self.p.text(a + (b[2] + b[3] - mk[2] - mk[3]) / 2 * f, y - up * f, m)
        for f, t in self._runs(s, font):
            self.p.set_font(f, size=size if f != "DejaVu" else size * .85)
            self.p.text(x, y, t)
            x += self.p.get_string_width(t)

    def shape(self, s):
        if HARAKA.search(s):
            return self._marked(s)
        return s if re.fullmatch(r"[-+]?\d+(?:[.,/]\d+)*", s) else self._shape(s)

    def _marked(self, s):
        """the shaper drops shadda and tanween: they are drawn afterwards, over their letter"""
        base, marks = "", []
        for ch in s:
            if HARAKA.match(ch):
                marks.append((len(base) - 1, ch))
            else:
                base += ch
        # where each letter goes: the same word with a private sign in its place would lose the joins, so count the glyphs instead
        z = Shaped(self._shape(base))
        at, g = {}, 0
        for i, ch in enumerate(base):
            at[i] = g
            g += 0 if ch == "ل" and base[i + 1:i + 2] in tuple("اأإآ") and base[i + 1:i + 2] else 1
        if g == len(z):
            z.marks = [(g - 1 - at[i], m) for i, m in marks if i >= 0]
        return z

    def para(self, t, size=14, c=BLACK, bold=False, x1=X1, x0=X0, mc=None, gap=1.6, draw=True, center=False, lead=1.0):
        """right-to-left paragraph with $formulas$ and **bold**; -> height"""
        size, gap = size * (1 + (self.dense - 1) * .45), gap * self.dense
        msize = size * .92
        groups, g, b, raw = [], [], bold, ""
        for piece in re.split(r"(\$[^$]+\$|\*\*|\s+)", t):
            if not piece:
                continue
            if piece == "**":
                b = not b
            elif piece.isspace():
                if len(g) == 1 and g[0][0] == "t" and raw == "و":         # «و» never alone at the end of a line
                    g.append(("t", " ", self.width(" ", size) * .9, 0, 0, "Amiri"))
                elif g:
                    groups.append(g)
                    g = []
            elif piece[0] == "$" and len(piece) > 2:
                f = piece[1:-1]
                w, u, d = self.math_size(f, msize)
                z = min(1, (x1 - x0) / w) if w else 1
                g.append(("m", f, w * z, u * z, d * z, msize * z))
            else:
                s, f, raw = self.shape(piece), self.bfont if b else "Amiri", piece
                g.append(("t", s, self.width(s, size, f), size * .28, size * .12, f))
        if g:
            groups.append(g)
        sp = self.width(" ", size) * 1.25
        lines, cur, wd = [], [], 0
        for g in groups:
            w = sum(r[2] for r in g) + .35 * (len(g) - 1)
            if cur and wd + sp + w > x1 - x0:
                lines.append((cur, wd))
                cur, wd = [], 0
            wd += (sp if cur else 0) + w
            cur.append((g, w))
        if cur:
            lines.append((cur, wd))
        H = 0
        for ln, wd in lines:
            up = max([size * .33 * (1 + (self.dense - 1) * .6)] + [r[3] for g, _ in ln for r in g if r[0] == "m"]) + .5
            dn = max([size * .15] + [r[4] for g, _ in ln for r in g if r[0] == "m"]) + .5
            if draw:
                self.room(up + dn)
                y = self.y + up
                x = x1 if not center else (x0 + x1 + wd) / 2
                for g, w in ln:
                    for r in g:
                        x -= r[2]
                        if r[0] == "m":
                            self.math(x, y, r[1], r[5], mc or c)
                        else:
                            self.latin(x, y, r[1], size, c, r[5])
                        x -= .35
                    x -= sp - .35
                self.y += (up + dn) * lead
            H += (up + dn) * lead
        if draw:
            self.y += gap
        return H + gap

    def block(self, t, size, c, box=False):
        """array (parts), gathered, cases -> True when t is one of them"""
        m = re.fullmatch(r"\\begin\{(array|gathered|cases)\}(?:\{[lcr]+\})?(.*)\\end\{\1\}", t.strip(), re.S)
        pre = post = ""
        if not m:                       # (D): {x = ... (t in R): a name before the brace, the parameter after it
            m = re.fullmatch(r"(.*?)\\begin\{(cases)\}(.*)\\end\{cases\}(.*)", t.strip(), re.S)
            if not m or "begin" in m[1] + m[4] or not (m[1] + m[4]).strip():
                return False
            pre, post = m[1].strip(), m[4].strip()
            m = re.fullmatch(r"\\begin\{(cases)\}(.*)\\end\{cases\}", r"\begin{cases}" + m[3] + r"\end{cases}", re.S)
        body = m[2]
        if m[1] == "gathered":          # a row cut for the phone (aligned inside the gathered) is one line on the sheet
            body = re.sub(r"\\begin\{aligned\}(.*?)\\end\{aligned\}", lambda q: re.sub(r"\\\\(?:\[[^\]]*\])?|&|\\quad", " ", q[1]), body, flags=re.S)
        R = [[_airy(_depth0_dfrac(v.strip())) for v in r.split("&")] for r in re.split(r"\\\\(?:\[[^\]]*\])?", body) if r.strip()]
        S = [[self.math_size(v, size) for v in r] for r in R]
        if m[1] == "gathered":          # side by side when the sheet is wide enough
            one = r"\quad ;\quad ".join(v for r in R for v in r)
            if self.math_size(one, size)[0] < W - 20:
                self.display(one, size, c, box)
                return True
            M = [self.math_size(r[0], size) for r in R]
            if box and sum(q[1] + q[2] + 2.2 for q in M) < 200:
                self.plate(max(q[0] for q in M), sum(q[1] + q[2] + 2.2 for q in M) + 1.2)
            for r, (w, u, d) in zip(R, M):
                self.room(u + d + 2.2)
                self.math((X0 + X1 - w) / 2, self.y + 1.1 + u, r[0], size, c)
                self.y += u + d + 2.2
            self.y += 3.2 if box else 1.2
            return True
        ws = [max(s[j][0] for s in S if len(s) > j) for j in range(max(map(len, S)))]
        gap, hs = 14.0, [(max(v[1] for v in s) + 1.5, max(v[2] for v in s) + 1.5) for s in S]
        H = sum(a + b for a, b in hs)
        self.room(H + 3)
        tw = sum(ws) + gap * (len(ws) - 1)
        P1, P2 = [self.math_size(q, size) if q else (0, 0, 0) for q in (pre, post)]
        xs, y = (X0 + X1 - tw - P1[0] - P2[0] - (6.5 if pre else 0) - (4 if post else 0)) / 2, self.y + 1
        x0 = xs + (P1[0] + 6.5 if pre else 0)
        for q, (w, u, d), x in ((pre, P1, xs), (post, P2, x0 + tw + 4)):    # formulas run left to right: the name, the brace, the parameter
            if q:
                self.math(x, y + H / 2 + (u - d) / 2, q, size, c)
        if m[1] == "cases":             # the brace
            b, y2, q = x0 - 2.5, y + H, 1.5
            mid = (y + y2) / 2
            self.path([("m", b, y), ("c", b - q, y, b - q, y + q, b - q, y + 2 * q), ("l", b - q, mid - q), ("c", b - q, mid - .3, b - 1.6 * q, mid, b - 2 * q, mid),
                       ("c", b - 1.6 * q, mid, b - q, mid + .3, b - q, mid + q), ("l", b - q, y2 - 2 * q), ("c", b - q, y2 - q, b - q, y2, b, y2)], None, c, .35)
        for r, s, (up, dn) in zip(R, S, hs):
            x = x0
            for v, w in zip(r, ws):
                self.math(x, y + up, v, size, c)
                x += w + gap
            y += up + dn
        self.y = y + 2.5
        return True

    def plate(self, w, h):
        """coloured box under a result of several lines"""
        self.room(h + 3)
        self.rect((X0 + X1 - w) / 2 - 4, self.y, w + 8, h, SOFT, BLUE, .45, 1.6)
        self.y += .6

    def display(self, t, size=13.5, c=BLACK, box=False):
        """formula alone on its line; a chain cut for the phone is written again on one line when the sheet is wide enough"""
        if self.block(t, size, c, box):
            return
        rows = _split(t)
        rows = rows and [(a, re.sub(r"^(?:\\q?quad\s*)+", "", b)) for a, b in rows]
        big = lambda q: _airy(_depth0_dfrac(q))
        apart = bool(rows) and any(a for a, _ in rows[1:])            # several equalities, each with its own left side: one line each
        one = big(t if not rows else " ".join(a + " " + b for a, b in rows))
        w, u, d = self.math_size(one, size)
        if rows and (apart or w > W - 12):
            R = [(big(a), big(b)) for a, b in rows]
            # rows joined as long as they fit
            J = [list(R[0])]
            for a, b in R[1:]:
                q = J[-1][1] + " " + b
                if not a and self.math_size(J[0][0] or "x", size)[0] + self.math_size(q, size)[0] < W - 14:
                    J[-1][1] = q
                else:
                    J.append([a, b])
            J = [(a, re.sub(r"^(=|\\equiv|\\leqslant|\\approx)\s*", r"\1\\ ", b)) for a, b in J]        # as much room after the sign as before it
            S = [(self.math_size(a, size) if a else (0, 0, 0), self.math_size(b, size) if b else (0, 0, 0)) for a, b in J]
            wl, wr = max(s[0][0] for s in S), max(s[1][0] for s in S)
            x = (X0 + X1 - wl - wr - 1.5) / 2
            hs = sum(max(a[1], b[1]) + max(a[2], b[2]) + 2.6 for a, b in S)
            if box and hs < 200:
                self.plate(wl + wr + 1.5, hs + 1.2)
            for (a, b), (sa, sb) in zip(J, S):
                up, dn = max(sa[1], sb[1]) + 1.3, max(sa[2], sb[2]) + 1.3
                self.room(up + dn)
                if a:
                    self.math(x + wl - sa[0], self.y + up, a, size, c)
                if b:
                    self.math(x + wl + 1.5, self.y + up, b, size, c)
                self.y += up + dn
            self.y += 3.4 if box else 1.6
            return
        if w > W - 8:
            size *= (W - 8) / w
            w, u, d = self.math_size(one, size)
        m = 2.0 if box else 1.1
        self.room(u + d + 2 * m)
        x = (X0 + X1 - w) / 2
        if box:
            self.rect(x - 4, self.y, w + 8, u + d + 2 * m, SOFT, BLUE, .45, 1.6)
        self.math(x, self.y + m + u, one, size, c)
        self.y += u + d + 2 * m + (2.2 if box else 1.2)

    # ---- tables
    def cell(self, s, size, bold=False):
        s = s.strip()
        if s.startswith("$") and s.endswith("$") and s.count("$") == 2:
            return ("m", s[1:-1], *self.math_size(s[1:-1], size * .92))
        f = "AmiriB" if bold else "Amiri"
        if re.search(r"\$[^$]+\$", s):          # words and formulas: from right to left
            P = [("m", q[1:-1], *self.math_size(q[1:-1], size * .92)) if q[0] == "$" else ("t", self.shape(q), self.width(self.shape(q), size, f), size * .28, size * .1)
                 for q in re.split(r"(\$[^$]+\$)|\s+", s) if q and q.strip()]
            return ("x", P, sum(q[2] for q in P) + 1.3 * (len(P) - 1), max(q[3] for q in P), max(q[4] for q in P), f)
        t = re.sub(r"[$*\\]", "", s)
        z = self.shape(t) if t else ""
        return ("t", z, self.width(z, size, f) if z else 0, size * .28, size * .1, f)

    def table(self, rows, rtl=False, size=13):
        n = max(map(len, rows))
        while True:
            T = [[self.cell(c, size, not i or not j) for j, c in enumerate(r + [""] * (n - len(r)))] for i, r in enumerate(rows)]
            ws = [max(max(r[j][2] for r in T) + 7, 11) for j in range(n)]
            if sum(ws) <= W or size < 7:
                break
            size *= .92
        hs = [max(8.2, max(c[3] + c[4] for c in r) + 3.6) for r in T]
        self.room(sum(hs) + 2)
        x0, y = (X0 + X1 - sum(ws)) / 2, self.y
        for i, (r, h) in enumerate(zip(T, hs)):
            x = x0 if not rtl else x0 + sum(ws)
            for j, (c, w) in enumerate(zip(r, ws)):
                xx = x if not rtl else x - w
                self.rect(xx, y, w, h, PALE if not i or not j else (255, 255, 255), (120, 146, 190), .3)
                yb = y + (h + c[3] - c[4]) / 2
                if c[0] == "m":
                    self.math(xx + (w - c[2]) / 2, yb, c[1], size * .92, BLACK)
                elif c[0] == "x":
                    z = xx + (w + c[2]) / 2
                    for q in c[1]:
                        z -= q[2]
                        if q[0] == "m":
                            self.math(z, yb, q[1], size * .92, BLACK)
                        else:
                            self.latin(z, yb, q[1], size, BLACK, c[5])
                        z -= 1.3
                elif c[1]:
                    self.latin(xx + (w - c[2]) / 2, yb, c[1], size, BLACK, c[5])
                x += w if not rtl else -w
            y += h
        self.y = y + 3.2

    # ---- drawings
    def drawings(self, L, scale=.36):
        V = [svg_parts(s) for s in L]
        k = min(scale, (W - 6 * (len(V) - 1)) / sum(v[0] for v in V), (BOT - TOP - 14) / max(v[1] for v in V))
        h = max(v[1] for v in V) * k
        left = BOT - self.y - 2
        if h > left >= .7 * h:          # a little smaller rather than a half empty page
            k *= left / h
            h = left
        self.room(h + 2)
        x = (X0 + X1 - sum(v[0] for v in V) * k - 6 * (len(V) - 1)) / 2
        for w, hh, els in V:
            self.svg(els, x, self.y + h - hh * k, k)
            x += w * k + 6
        self.y += h + 3.5

    def figure(self, f, k=1.0):
        """(width, height, elements) in millimetres (lessonfig.py)"""
        w, h, els = f
        self.room(h * k + 2)
        self.svg(els, (X0 + X1 - w * k) / 2, self.y, k)
        self.y += h * k + 2.5

    def png(self, data, w):
        """a picture made by the app (graph, table of variations), w millimetres wide"""
        import io
        h = _ratio(data) * w
        if h > BOT - TOP - 14:
            w, h = w * (BOT - TOP - 14) / h, BOT - TOP - 14
        self.room(h + 2)
        self.p.image(io.BytesIO(data), x=(X0 + X1 - w) / 2, y=self.y, w=w, h=h)
        self.y += h + 3

    def svg(self, els, x0, y0, k):
        for e in els:
            if e[0] == "m":
                _, x, y, t, size, c, a = e
                pt = size * k * self.k
                w = self.math_size(t, pt)[0]
                self.math(x0 + x * k - (w / 2 if a == "middle" else w if a == "end" else 0), y0 + y * k, t, pt, c)
            elif e[0] == "t":
                _, x, y, s, size, c, a = e
                if not s:
                    continue
                pt = size * k * self.k
                z = self.shape(s) if re.search("[؀-ۿ]", s) else s
                w = self.width(z, pt, "AmiriB")
                self.latin(x0 + x * k - (w / 2 if a == "middle" else 0), y0 + y * k, z, pt, c, "AmiriB")
            elif e[0] == "r":
                _, x, y, w, h, r, f, l, lw = e
                self.rect(x0 + x * k, y0 + y * k, w * k, h * k, f, l, lw * k, min(r, w / 2, h / 2) * k)
            else:
                _, P, f, l, lw, *da = e
                self.path([(o, *(x0 + v * k if not i % 2 else y0 + v * k for i, v in enumerate(a))) for o, *a in P], f, l, lw * k, da[0] if da else None)

    # ---- titles
    def banner(self, t, sub=""):
        h = 19 if sub else 14
        self.rect(X0, self.y, W, h, PALE, BLUE, .45, 2.4)
        y = self.y
        z = self.shape_line(t)
        self.latin((X0 + X1 - self.width(z, 20, "TajX")) / 2, y + 9.6, z, 20, DARK, "TajX")
        if sub:
            z = self.shape_line(sub)
            self.latin((X0 + X1 - self.width(z, 12.5)) / 2, y + 15.8, z, 12.5, GREY)
        self.y = y + h + 5

    def shape_line(self, s):
        return self._shape(s)

    def heading(self, tag, t, its=()):
        """number of the question in a small box, then the title of the section"""
        its = list(its)
        need = 52 if len(its) > 1 and its[0][0] == "text" and its[0][1].rstrip().endswith(":") and its[1][0] not in ("text", "ok") else 34
        for k, c in its[:2]:          # never a title, or a sentence that announces a table or a drawing, alone at the foot of a page
            need = 56 if k in ("table", "tabler") else max(need, 16 + min(150, svg_parts(c)[1] * .36 * .72)) if k == "svg" else max(need, 18 + c[1]) if k == "fig" else max(need, 22 + min(230, _ratio(c[0]) * c[1])) if k == "png" else need
        self.y += 1.5
        self.room(need)
        tag = self.shape(tag) if tag else tag
        w = max(9.5, self.width(tag, 12.5, "TajB") + 5) if tag else 0
        if tag:
            self.rect(X1 - w, self.y, w, 8, BLUE, r=1.5)
            self.latin(X1 - w / 2 - self.width(tag, 12.5, "TajB") / 2, self.y + 5.7, tag, 12.5, (255, 255, 255), "TajB")
        y = self.y
        self.bfont = "TajB"
        self.para(t, 14, BLUE, True, x1=X1 - w - (2.5 if tag else 0), gap=0)
        self.bfont = "AmiriB"
        self.y = max(self.y, y + 8)
        self.path([("m", X0, self.y + .8), ("l", X1, self.y + .8)], None, (190, 205, 228), .25)
        self.y += 3.2

    def items(self, its, stmt=False):
        its = [x for x in its if not (x[0] == "text" and x[1].startswith("على هذه الفروع"))]      # advice for the screen
        for i, (k, c) in enumerate(its):
            if k in ("text", "ok") and i + 1 < len(its) and its[i + 1][0] == "png":       # the sentence stays with its picture
                self.room(min(BOT - TOP - 14, self.para(c, bold=k == "ok", draw=False) + _ratio(its[i + 1][1][0]) * its[i + 1][1][1] + 4))
            if k == "text":
                if i + 1 < len(its) and c.rstrip().endswith(":") and its[i + 1][0] not in ("text", "ok"):
                    self.room(34)
                self.para(c)
            elif k == "ok":
                self.para(c, bold=True)
            elif k in ("math", "result"):
                self.display(c, box=k == "result", c=BLACK)
            elif k in ("table", "tabler"):
                self.table(c, k == "tabler")
            elif k == "png":
                self.png(*c)
            elif k == "fig":
                self.figure(c, .62 + .38 * self.dense if stmt else 1.0)
            elif k in ("svg", "svg2"):
                self.drawings([c] if k == "svg" else c, .4 * self.dense if stmt else .36)

    def feet(self):
        n = self.p.pages_count if hasattr(self.p, "pages_count") else len(self.p.pages)
        last = self.p.page
        for i in range(1, n + 1):
            self.p.page = i
            self.path([("m", X0, 284), ("l", X1, 284)], None, (190, 205, 228), .25)
            z = self.shape_line(NAME)
            self.latin((X0 + X1 - self.width(z, 12.5, "AmiriB")) / 2, 290, z, 12.5, DARK, "AmiriB")
            self.rect(X1 - 9, 285.6, 9, 6.4, (20, 20, 20), r=.8)
            s = f"{i:02d}"
            self.latin(X1 - 4.5 - self.width(s, 12, "AmiriB") / 2, 290.2, s, 12, (255, 255, 255), "AmiriB")
        self.p.page = last


HARAKA = re.compile("[\u064b-\u0652]")


class Shaped(str):
    """word in the order of the eye, with the places of its shadda and tanween"""
    marks = ()


@lru_cache(maxsize=8)
def _ttf(font):
    from fontTools.ttLib import TTFont
    return TTFont(os.path.join(_DIR, FONTS[font]), lazy=True)


@lru_cache(maxsize=512)
def _base(ch):
    """isolated presentation form -> the plain letter"""
    import unicodedata
    d = unicodedata.decomposition(ch).split()
    return chr(int(d[1], 16)) if len(d) == 2 and d[0] == "<isolated>" else ch


@lru_cache(maxsize=8)
def _cmap_of(font):
    return frozenset(_ttf(font).getBestCmap())


@lru_cache(maxsize=600)
def _box(font, ch):
    """(lowest, highest, left, right) of a letter, in em"""
    f = _ttf(font)
    g = f["glyf"][f.getBestCmap().get(ord(ch), ".notdef")]
    if not g.numberOfContours:
        return None
    u = f["head"].unitsPerEm
    return g.yMin / u, g.yMax / u, g.xMin / u, g.xMax / u


# ------------------------------------------------------------------ SVG of proba_draw.py -> shapes with the colours of white paper
PAPER_INK = {"#E9F1F4": "#1B2A3A", "#8FD6E8": "#1F6F93", "#F2C177": "#B06A00", "#9FB3C4": "#6B7C8C", "#10243A": "#FFFFFF", "#14293F": "#FFFFFF", "#4ADE80": "#15803D", "#0F2236": "#F6F9FB", "#2C4A66": "#C3D0DB", "#F2A0A0": "#B3261E", "#9BE7C0": "#15803D"}
NS = "{http://www.w3.org/2000/svg}"


def _col(v, role, op=1.0):
    if not v or v == "none":
        return None
    v = v.upper() if v != "#fff" else "#FFFFFF"
    if role == "chip":
        pass
    elif role == "stroke" and v == "#F4F7FA":
        v = "#8A99A8"
    else:
        v = PAPER_INK.get(v, v)
    c = [int(v[i:i + 2], 16) for i in (1, 3, 5)]
    return tuple(round(255 - (255 - q) * op) for q in c)


def _path(d):
    """M L H V C Q Z, absolute or relative -> absolute m l c h"""
    T = re.findall(r"[A-Za-z]|-?\d*\.?\d+", d)
    out, i, x, y, sx, sy, o = [], 0, 0., 0., 0., 0., ""
    need = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "Q": 4, "Z": 0}
    while i < len(T):
        if T[i].isalpha():
            o = T[i]
            i += 1
        n = need[o.upper()]
        a = [float(v) for v in T[i:i + n]]
        i += n
        rel = o.islower()
        u = o.upper()
        if u == "Z":
            out.append(("h",))
            x, y = sx, sy
            continue
        if u == "H":
            a, u = [a[0] + (x if rel else 0), y], "L"
        elif u == "V":
            a, u = [x, a[0] + (y if rel else 0)], "L"
        elif rel:
            a = [v + (x if not j % 2 else y) for j, v in enumerate(a)]
        if u == "Q":
            qx, qy, ex, ey = a
            a, u = [x + 2 / 3 * (qx - x), y + 2 / 3 * (qy - y), ex + 2 / 3 * (qx - ex), ey + 2 / 3 * (qy - ey), ex, ey], "C"
        x, y = a[-2:]
        if u == "M":
            sx, sy = x, y
            o = "l" if rel else "L"
        out.append((u.lower(), *a))
    return out


@lru_cache(maxsize=64)
def svg_parts(s):
    last, number = (255, 255, 255), False
    r = ET.fromstring(s)
    w, h = (float(v) for v in r.get("viewBox").split()[2:])
    out = []
    for e in r:
        t, g = e.tag.replace(NS, ""), e.get
        op = float(g("opacity", 1))
        lw = float(g("stroke-width", 1))
        if t == "text":
            ball = g("font-weight") == "800" and (g("fill") in ("#fff", "#0F172A", "#0F1C2E"))
            s = "".join(e.itertext())
            number = g("fill") == "#F2C177" and re.search(r"\d", s) is not None       # a value: black on paper
            out.append(("t", float(g("x")), float(g("y")), s, float(g("font-size")), BLACK if number else _col(g("fill"), "chip" if ball else "ink"), g("text-anchor")))
            continue
        chip = t == "circle" and g("stroke") is None and float(g("r")) > 5 or t == "circle" and g("fill") == "#F2C177" and float(g("fill-opacity", 1)) == 1
        f = _col(g("fill", "none" if t == "path" else "#000000"), "chip" if chip else "fill", float(g("fill-opacity", 1)) * op)
        l = _col(g("stroke"), "stroke", op)
        if number and t in ("line", "path") and g("stroke") == "#F2C177":       # the bar of its fraction
            l = BLACK
        number = False
        if t == "circle" and g("fill") == "#fff":         # light on a ball: mixed with the colour of the ball, not with the paper
            f = tuple(round(255 * op + q * (1 - op)) for q in last)
        last = f or last
        if t == "rect":
            out.append(("r", float(g("x")), float(g("y")), float(g("width")), float(g("height")), float(g("rx", 0)), f, l, lw))
        elif t == "circle":
            x, y, q = float(g("cx")), float(g("cy")), float(g("r"))
            out.append(("r", x - q, y - q, 2 * q, 2 * q, q, f, l, lw))
        elif t == "path":
            out.append(("p", _path(g("d")), f, l, lw))
    return w, h, out


# ------------------------------------------------------------------ the document
LET = ["أ", "ب", "جـ", "د", "هـ", "و", "ز", "ح", "ط", "ي"]


def make(title, stmt, sections=None, sub="تمرين وحلّه المفصّل"):
    """stmt: proba_text.statement or lessontext.Quiz.out ; sections: the full solution of the page, in the order of the questions"""
    sections = stmt["sections"] if sections is None else sections
    for dense in (1, .85, .7, .55, 1):          # the exercise on one page, if it can be
        D = Paper(dense)
        D.banner(title, sub)
        D.heading("", "نص التمرين")
        D.items(stmt["text"], True)
        for i, (t, subs, n) in enumerate(stmt["q"], 1):
            D.room(12)
            lets = iter(LET)
            if not t:               # no sentence over the parts: «1. (أ) …» on the same line
                t, subs = f"**({next(lets)})** {subs[0]}", subs[1:]
            D.para(f"**{i}.** {t}" if len(stmt["q"]) > 1 else t, gap=.8)
            for s in subs:          # an event or a result is named by its own letter
                D.para((f"**({next(lets)})** " if not re.match(r"\$[^$]+\$:", s) else "• ") + s, x1=X1 - 8, gap=.6)
            D.y += 1.2 * dense
        if D.p.page == 1:
            break
    tags = stmt.get("tags") or [str(i) if len(stmt["q"]) > 1 else "" for i, q in enumerate(stmt["q"], 1) for _ in range(q[2])]
    D.dense = 1.0
    D.page()
    D.banner("الإجابة النموذجية")
    for t, its in stmt["pre"]:
        D.heading("", t, its)
        D.items(its)
    for (t, its), g in zip(sections, tags + [""] * len(sections)):
        D.heading(g, t, its)
        D.items(its)
    D.feet()
    return bytes(D.p.output())


def study(title, head, blocks):
    """the function study of the app, same look as the lessons: blocks = [(number, title, items)]"""
    D = Paper()
    D.banner(title, NAME)
    D.display(head, 15)
    for g, t, its in blocks:
        its = [(k, c) for k, c in its if k != "data" and c and not (k == "png" and not c[0])]
        L = []
        for k, c in its:            # mathtext has no Arabic letter: such a line is written as a sentence
            if k in ("math", "result") and re.search("[\u0600-\u06ff]", c):
                c = re.sub(r"\\mathbf\{\{?(\\text\{[^{}]*\})\}?\}", r"\1", c)
                m = re.fullmatch(r"(.*?)=?\s*\\text\{\s*(غير موجودة)\s*\}\s*", c, re.S)
                if m:
                    L.append(("ok", f"النهاية ${m[1].strip()}$ {m[2]}."))
                    continue
                q = re.sub(r"\\text\{([^{}]*[\u0600-\u06ff][^{}]*)\}", r"$ \1 $", c)
                L.append(("ok" if k == "result" else "text", re.sub(r"\$(?:\s|\\quad|\\;|\\,|\\ )*\$", "", "$" + q + "$")))
            else:                   # a stretched bracket around a short term comes out too small
                L.append((k, re.sub(r"\\left\(((?:(?!\\left|\\right|frac|sqrt).)*)\\right\)", r"(\1)", c) if k in ("math", "result") else c))
        D.heading(g, t, L)
        D.items(L)
    D.feet()
    return bytes(D.p.output())
