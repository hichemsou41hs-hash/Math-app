# -*- coding: utf-8 -*-
"""LaTeX of the app -> Office Math (OMML) for the Word copies of the exercises (teacher 2026-12-21:
«تحميل الملف بثلاث صيغ وورد ولاتاك و pdf»): equations stay real Word equations the teacher can edit.
Covers what the app writes: fractions, roots, powers and indices, brackets, lim / sum / integral with their
bounds, cases / aligned / array, accents (vector, bar), \\text, \\mathbb, Greek letters and the usual symbols.
An unknown command is written as its name, never lost."""
import re
from xml.sax.saxutils import escape

M = "http://schemas.openxmlformats.org/officeDocument/2006/math"

SYM = {
    "alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ", "epsilon": "ε", "varepsilon": "ε", "theta": "θ", "lambda": "λ",
    "mu": "μ", "pi": "π", "rho": "ρ", "sigma": "σ", "tau": "τ", "varphi": "φ", "phi": "φ", "omega": "ω", "Delta": "Δ",
    "Omega": "Ω", "Gamma": "Γ", "Lambda": "Λ", "Sigma": "Σ", "Pi": "Π", "Phi": "Φ", "Theta": "Θ", "eta": "η", "xi": "ξ",
    "chi": "χ", "psi": "ψ", "zeta": "ζ", "kappa": "κ", "nu": "ν",
    "infty": "∞", "cdot": "⋅", "times": "×", "div": "÷", "pm": "±", "mp": "∓", "le": "≤", "leq": "≤", "ge": "≥", "geq": "≥",
    "leqslant": "⩽", "geqslant": "⩾", "neq": "≠", "ne": "≠", "approx": "≈", "equiv": "≡", "sim": "∼", "simeq": "≃",
    "in": "∈", "notin": "∉", "subset": "⊂", "subseteq": "⊆", "cup": "∪", "cap": "∩", "emptyset": "∅", "varnothing": "∅",
    "to": "→", "rightarrow": "→", "longrightarrow": "⟶", "mapsto": "↦", "Rightarrow": "⇒", "Leftrightarrow": "⇔", "Longleftrightarrow": "⟺", "Longrightarrow": "⟹", "Longleftarrow": "⟸", "leftarrow": "←", "Leftarrow": "⇐", "longleftarrow": "⟵",
    "uparrow": "↑", "downarrow": "↓", "nearrow": "↗", "searrow": "↘", "nmid": "∤", "langle": "⟨", "rangle": "⟩", "lceil": "⌈", "rceil": "⌉",
    "Vert": "‖", "backslash": "∖", "lnot": "¬", "dagger": "†", "cong": "≅", "propto": "∝", "ll": "≪", "gg": "≫",
    "iff": "⇔", "implies": "⇒", "forall": "∀", "exists": "∃", "ldots": "…", "dots": "…", "cdots": "⋯", "vdots": "⋮",
    "perp": "⊥", "parallel": "∥", "angle": "∠", "circ": "∘", "prime": "′", "lbrace": "{", "rbrace": "}", "{": "{", "}": "}",
    "mid": "∣", "vert": "|", "|": "‖", "lvert": "|", "rvert": "|", "lfloor": "⌊", "rfloor": "⌋", "wedge": "∧", "vee": "∨",
    "neg": "¬", "setminus": "∖", "%": "%", "#": "#", "&": "&", "_": "_", "$": "$", "ell": "ℓ", "partial": "∂", "nabla": "∇",
    "star": "⋆", "bullet": "•", "checkmark": "✓", "triangle": "△", "measuredangle": "∡", "widehat": "^",
}
SPACE = {",": "\u2009", ":": "\u2005", ";": "\u2005", "!": "", " ": " ", "quad": "\u2003", "qquad": "\u2003\u2003",
         "enspace": "\u2002", "thinspace": "\u2009", "medspace": "\u2005", "thickspace": "\u2004"}
FUNC = {"ln", "log", "exp", "sin", "cos", "tan", "cot", "arctan", "arcsin", "arccos", "sinh", "cosh", "tanh", "det", "deg",
        "gcd", "max", "min", "sup", "inf", "Re", "Im", "arg", "card", "mod"}
NARY = {"sum": "∑", "prod": "∏", "int": "∫", "iint": "∬", "oint": "∮", "bigcup": "⋃", "bigcap": "⋂"}
ACC = {"vec": "\u20d7", "overrightarrow": "\u20d7", "bar": "\u0305", "overline": "\u0305", "hat": "\u0302", "widehat": "\u0302",
       "tilde": "\u0303", "widetilde": "\u0303", "dot": "\u0307", "ddot": "\u0308"}
BB = {"R": "ℝ", "N": "ℕ", "Z": "ℤ", "Q": "ℚ", "C": "ℂ", "D": "𝔻", "P": "ℙ"}
IGNORE = {"displaystyle", "textstyle", "scriptstyle", "limits", "nolimits", "left.", "right.", "nonumber", "notag",
          "big", "Big", "bigg", "Bigg", "bigl", "bigr", "Bigl", "Bigr", "middle"}
FONT1 = {"mathrm", "mathbf", "mathit", "mathsf", "boldsymbol", "bm", "textbf", "textit", "mathnormal", "rm", "bf"}


UNKNOWN = []          # commands met that have no Word form (tests keep it empty)


def _tok(s):
    """tokens: \\name, \\symbol, {, }, ^, _, &, \\\\, single characters"""
    out, i = [], 0
    while i < len(s):
        c = s[i]
        if c == "\\":
            m = re.match(r"\\([A-Za-z]+\*?|.)", s[i:])
            name = m.group(1) if m else "\\"
            out.append("\\" + name)
            i += len(m.group(0)) if m else 1
            if name.isalpha():                     # spaces after a command name do not count
                while i < len(s) and s[i] == " ":
                    i += 1
        elif c in " \t\n":
            i += 1
        else:
            out.append(c)
            i += 1
    return out


class _P:
    def __init__(self, toks):
        self.t, self.i = toks, 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def next(self):
        self.i += 1
        return self.t[self.i - 1] if self.i <= len(self.t) else None

    def group(self):
        """{...} or one atom, as XML"""
        while self.peek() is not None and self.peek()[1:] in IGNORE:
            self.next()
        if self.peek() == "{":
            self.next()
            x = self.seq(("}",))
            self.next()
            return x
        return self.atom()

    def raw(self):
        """the text of a {...} group (for \\text, \\begin)"""
        if self.peek() != "{":
            return self.next() or ""
        self.next()
        depth, out = 1, []
        while self.peek() is not None:
            t = self.next()
            if t == "{":
                depth += 1
            elif t == "}":
                depth -= 1
                if not depth:
                    break
            out.append(t if not t.startswith("\\") or len(t) == 2 else t + " ")
        return "".join(out)

    def opt(self):
        if self.peek() != "[":
            return None
        self.next()
        x = self.seq(("]",))
        self.next()
        return x

    def seq(self, stop=(), rows=False):
        """until a stop token; with rows: list of rows of cells"""
        cells, row, cur = [], [], []
        while self.peek() is not None and self.peek() not in stop:
            t = self.peek()
            if rows and t == "&":
                self.next(); row.append("".join(cur)); cur = []; continue
            if t == "\\\\":
                self.next()
                if self.peek() == "[":                 # \\[5pt]: spacing only
                    while self.peek() not in (None, "]"):
                        self.next()
                    self.next()
                if rows:
                    row.append("".join(cur)); cells.append(row); row, cur = [], []
                continue
            if t.startswith("\\end"):
                break
            cur.append(self.scripted())
        if rows:
            if cur or row:
                row.append("".join(cur)); cells.append(row)
            return cells
        return "".join(cur)

    def scripted(self):
        base = self.atom()
        sub = sup = None
        while self.peek() in ("^", "_", "'"):
            t = self.next()
            if t == "'":
                sup = (sup or "") + _r("′")
            elif t == "^":
                sup = self.group()
            else:
                sub = self.group()
        if base is None:
            base = ""
        if isinstance(base, tuple):                # n-ary or lim: the bounds go on it
            return base[1](sub, sup)
        if sub is None and sup is None:
            return base
        if sub is not None and sup is not None:
            return f"<m:sSubSup><m:e>{base}</m:e><m:sub>{sub}</m:sub><m:sup>{sup}</m:sup></m:sSubSup>"
        if sup is not None:
            return f"<m:sSup><m:e>{base}</m:e><m:sup>{sup}</m:sup></m:sSup>"
        return f"<m:sSub><m:e>{base}</m:e><m:sub>{sub}</m:sub></m:sSub>"

    def atom(self):
        t = self.next()
        if t is None:
            return ""
        if t == "{":
            x = self.seq(("}",))
            self.next()
            return x
        if t in ("}", "&"):
            return ""
        if not t.startswith("\\"):
            if t.isdigit():                        # 12,5 stays one number
                s = t
                while self.peek() is not None and (self.peek().isdigit() or (self.peek() in ".," and self.i + 1 < len(self.t) and self.t[self.i + 1].isdigit())):
                    s += self.next()
                return _r(s)
            return _r({"-": "−", "*": "⋅", "<": "<", ">": ">"}.get(t, t))
        name = t[1:]
        if name in IGNORE:
            return ""
        if name in SPACE:
            return _r(SPACE[name]) if SPACE[name] else ""
        if name in SYM:
            return _r(SYM[name])
        if name in ("frac", "dfrac", "tfrac", "cfrac"):
            a = self.group(); b = self.group()
            return f"<m:f><m:num>{a}</m:num><m:den>{b}</m:den></m:f>"
        if name == "binom":
            a = self.group(); b = self.group()
            return (f'<m:d><m:dPr><m:begChr m:val="("/><m:endChr m:val=")"/></m:dPr><m:e><m:f><m:fPr><m:type m:val="noBar"/></m:fPr>'
                    f"<m:num>{a}</m:num><m:den>{b}</m:den></m:f></m:e></m:d>")
        if name == "sqrt":
            n = self.opt(); a = self.group()
            if n is None:
                return f'<m:rad><m:radPr><m:degHide m:val="1"/></m:radPr><m:deg/><m:e>{a}</m:e></m:rad>'
            return f"<m:rad><m:deg>{n}</m:deg><m:e>{a}</m:e></m:rad>"
        if name in ("left", "bigl", "Bigl"):
            o = self._delim()
            inner = self.seq(("\\right",))
            self.next()
            c = self._delim()
            return f'<m:d><m:dPr><m:begChr m:val="{escape(o, {chr(34): "&quot;"})}"/><m:endChr m:val="{escape(c, {chr(34): "&quot;"})}"/></m:dPr><m:e>{inner}</m:e></m:d>'
        if name == "right":                        # stray \right
            self._delim()
            return ""
        if name in ACC:
            a = self.group()
            if name == "overline" or name == "bar":
                return f'<m:bar><m:barPr><m:pos m:val="top"/></m:barPr><m:e>{a}</m:e></m:bar>'
            return f'<m:acc><m:accPr><m:chr m:val="{ACC[name]}"/></m:accPr><m:e>{a}</m:e></m:acc>'
        if name == "underline":
            a = self.group()
            return f'<m:bar><m:barPr><m:pos m:val="bot"/></m:barPr><m:e>{a}</m:e></m:bar>'
        if name in ("mathbb", "Bbb"):
            s = self.raw()
            return _r("".join(BB.get(ch, ch) for ch in s))
        if name in ("text", "textrm", "mathrm", "operatorname", "mbox", "textnormal", "textsf", "mathsf") and self.peek() == "{":
            s = self.raw()
            return _r(_plain(s), normal=True)
        if name in FONT1:
            return self.group()
        if name in ("color",):
            self.raw()
            return ""
        if name in ("textcolor",):
            self.raw()
            return self.group()
        if name in ("boxed", "fbox", "colorbox"):
            if name == "colorbox":
                self.raw()
            a = self.group()
            return f"<m:borderBox><m:e>{a}</m:e></m:borderBox>"
        if name in ("overset", "stackrel"):
            top = self.group(); base = self.group()
            return f'<m:limUpp><m:e>{base}</m:e><m:lim>{top}</m:lim></m:limUpp>'
        if name == "underset":
            bot = self.group(); base = self.group()
            return f'<m:limLow><m:e>{base}</m:e><m:lim>{bot}</m:lim></m:limLow>'
        if name == "substack":
            rows = _P(_tok(self.raw())).seq(rows=True)
            return _eqarr(rows)
        if name == "lim":
            def put(sub, sup, n="lim"):
                # lim with its bound under it, then a thin space: no empty argument box (Word shows it as a dotted square)
                return f"<m:limLow><m:e>{_r(n, normal=True)}</m:e><m:lim>{sub or ''}</m:lim></m:limLow>" + _r("\u2009")
            return ("lim", put)
        if name in NARY:
            ch = NARY[name]

            def put(sub, sup, ch=ch):
                pr = f'<m:naryPr><m:chr m:val="{ch}"/>' + ('<m:subHide m:val="1"/>' if sub is None else "") + ('<m:supHide m:val="1"/>' if sup is None else "") + "</m:naryPr>"
                body = self.scripted() if self.peek() is not None else ""
                return f"<m:nary>{pr}<m:sub>{sub or ''}</m:sub><m:sup>{sup or ''}</m:sup><m:e>{body}</m:e></m:nary>"
            return ("nary", put)
        if name in FUNC:
            return _r(name, normal=True)
        if name == "begin":
            env = self.raw()
            if env.startswith("array") or env in ("array", "tabular"):
                self.raw()                         # column spec
            rows = self.seq(("\\end",), rows=True)
            self.next(); self.raw()
            rows = [r for r in rows if any(c for c in r)]
            if env.startswith("cases"):
                body = _eqarr(rows, sep=_r("\u2003"))
                return f'<m:d><m:dPr><m:begChr m:val="{{"/><m:endChr m:val=""/></m:dPr><m:e>{body}</m:e></m:d>'
            if env in ("pmatrix", "bmatrix", "vmatrix", "matrix", "array", "smallmatrix"):
                n = max(len(r) for r in rows) if rows else 1
                mr = "".join("<m:mr>" + "".join(f"<m:e>{c}</m:e>" for c in r + [""] * (n - len(r))) + "</m:mr>" for r in rows)
                body = f"<m:m>{mr}</m:m>"
                br = {"pmatrix": "()", "bmatrix": "[]", "vmatrix": "||"}.get(env)
                return body if not br else f'<m:d><m:dPr><m:begChr m:val="{br[0]}"/><m:endChr m:val="{br[1]}"/></m:dPr><m:e>{body}</m:e></m:d>'
            return _eqarr(rows)                    # aligned, align*, gathered, split
        if name == "end":
            self.raw()
            return ""
        if name == "not":
            a = self.atom()
            return a.replace("=", "≠").replace("∈", "∉") if a else ""
        if name == "mathcal":
            return _r(self.raw())
        if name == "\\":
            return ""
        UNKNOWN.append(name)
        return _r(name, normal=True)               # unknown: its name, never lost

    def _delim(self):
        t = self.next() or ""
        if t in ("\\{", "\\lbrace"):
            return "{"
        if t in ("\\}", "\\rbrace"):
            return "}"
        if t == ".":
            return ""
        if t.startswith("\\"):
            return SYM.get(t[1:], {"langle": "⟨", "rangle": "⟩", "lVert": "‖", "rVert": "‖", "Vert": "‖"}.get(t[1:], ""))
        return t


def _plain(s):
    return s.replace("~", " ").replace("\\,", " ").replace("\\ ", " ").replace("{", "").replace("}", "")


def _r(s, normal=False):
    if not s:
        return ""
    pr = '<m:rPr><m:sty m:val="p"/></m:rPr>' if normal or not re.search(r"[A-Za-z\u0370-\u03ff]", s) else ""
    pr = '<m:rPr><m:nor/></m:rPr>' if normal and re.search(r"[\u0600-\u06ff]", s) else pr
    return f'<m:r>{pr}<m:t xml:space="preserve">{escape(s)}</m:t></m:r>'


def _eqarr(rows, sep=""):
    return "<m:eqArr>" + "".join("<m:e>" + sep.join(r) + "</m:e>" for r in rows) + "</m:eqArr>"


def omml(tex, display=False):
    """<m:oMath> (or <m:oMathPara> for a display) for one LaTeX formula"""
    tex = re.sub(r"\\(?:begin|end)\{(?:align\*?|equation\*?)\}", "", tex.strip().strip("$"))
    tex = tex.replace("\\left\\{", "\\left\\lbrace ").replace("\\right\\}", "\\right\\rbrace ")
    body = _P(_tok(tex)).seq()
    x = f'<m:oMath xmlns:m="{M}">{body}</m:oMath>'
    return f'<m:oMathPara xmlns:m="{M}">{x}</m:oMathPara>' if display else x
