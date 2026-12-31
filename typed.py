# -*- coding: utf-8 -*-
"""What a pupil types -> plain text with every sign written: «xlnx» -> x*ln(x), «(lnx)²» -> (ln(x))^2, «x.e^x», «cos2x», «ln²x», «٢x».
Linear reading of the marks: nothing is computed here, brackets that are missing stay missing, an unknown word gives the text back unchanged."""
import re

FUN = ("asin", "acos", "atan", "sqrt", "cbrt", "exp", "abs", "log", "cos", "sin", "tan", "ln")
SUP = {**dict(zip("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789")), "⁻": "-", "⁺": "+", "ⁿ": "n", "ˣ": "x"}
CHARS = {**{ord(c): str(i) for d in ("٠١٢٣٤٥٦٧٨٩", "۰۱۲۳۴۵۶۷۸۹") for i, c in enumerate(d)}, ord("٫"): ".", ord("،"): ",", ord("−"): "-", ord("–"): "-", ord("—"): "-",
         ord("×"): "*", ord("⋅"): "*", ord("·"): "*", ord("∗"): "*", ord("÷"): "/", ord("∕"): "/", ord("⁄"): "/", ord("√"): " sqrt ", ord("π"): " pi ", ord("’"): None, ord(" "): " "}
MARK = re.compile(r"\s*(\d+(?:\.\d+)?|\.\d+|[A-Za-z]+|\*\*|\S)")


def chars(t):
    """signs of any keyboard -> the usual ones"""
    t = re.sub(r"[\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff]", "", str(t or "")).translate(CHARS)
    t = re.sub("[" + "".join(SUP) + "]+", lambda m: "^(" + "".join(SUP[c] for c in m[0]) + ")" if len(m[0]) > 1 or not SUP[m[0]].isdigit() else "^" + SUP[m[0]], t)
    return re.sub(r"(?<=\d),(?=\d)", ".", re.sub(r"\+\s*-", "-", re.sub(r"-\s*-", "+", t)))      # «+-6» is -6


def _words(w, letters):
    """«xlnx» -> x, ln, x ; None when a part has no meaning"""
    if w in letters:
        return [w]
    out, low = [], w.lower()
    if low.startswith("in") and w[0] == "I" or low.startswith("tg"):         # In(x): a capital i for the l of ln
        low = ("ln" if low[0] == "i" else "tan") + low[2:]
        w = low
    i = 0
    while i < len(w):
        q = next((n for n in (*FUN, "pi") if low.startswith(n, i)), None) or next((n for n in sorted(letters, key=len, reverse=True) if w.startswith(n, i) or low.startswith(n, i)), None) or ("e" if low[i] == "e" else None)
        if not q:
            return None
        out.append(q)
        i += len(q)
    return out


def tidy(t, letters=("x",)):
    s = chars(t)
    if "\\" in s or "{" in s or "_" in s:
        return s.strip()
    K = []                                        # (kind, text): n number, v letter, f function, o the rest
    for q in MARK.findall(s):
        if q[0].isdigit() or q[0] == "." and len(q) > 1:
            if q[0] == "." and K and K[-1][0] in "nv":            # x.2
                K.append(("o", "*"))
                q = q[1:]
            K.append(("n", q))
        elif q[0].isalpha():
            if not q.isascii():
                return s.strip()
            W = _words(q, letters)
            if W is None:
                return s.strip()
            K += [("f" if n in FUN else "v", n) for n in W]
        else:
            K.append(("o", {"**": "^", ".": "*", "[": "(", "]": ")"}.get(q, q)))
    out, i, last = [], 0, ""                      # last: kind of what was written: a = a value ends here

    def join(v, k):
        nonlocal last
        if last == "a" and k in "ab":
            out.append("*")
        out.append(v)
        last = "a" if k == "a" else ""

    def power(j):
        """«^2» or «^(…)» from j -> (text, next)"""
        if j < len(K) and K[j][1] == "^" and j + 1 < len(K):
            if K[j + 1][0] in "nv":
                return "^" + K[j + 1][1], j + 2
            if K[j + 1][1] == "(":
                d, h = 0, j + 1
                while h < len(K):
                    d += (K[h][1] == "(") - (K[h][1] == ")")
                    h += 1
                    if not d:
                        inner = "".join(x for _, x in K[j + 1:h])
                        return ("^" + inner, h) if re.fullmatch(r"\([\w+\-*/.^]+\)", inner) and not any(k == "f" for k, _ in K[j + 1:h]) else ("", j)
        return "", j
    deep, bars, ends = 0, 0, []                   # ends: depth of the bracket of a function raised to a power, and that power
    while i < len(K):
        k, v = K[i]
        if k == "n":
            join(v, "a")
        elif k == "v":
            join(v, "a")
        elif k == "f":
            p, j = power(i + 1)
            if p and re.match(r"\^\(?-", p):      # sin^-1: not our business
                return s.strip()
            if j < len(K) and K[j][1] in "(|":
                if p:
                    join("(" + v, "b")
                    ends.append((deep if K[j][1] == "(" else ("|", bars), p))
                else:
                    join(v, "b")
                if K[j][1] == "|":
                    out.append("(")
                    if not p:
                        ends.append((("|", bars), ""))
                i = j
                last = ""
                continue
            # no bracket: a number, a letter with its coefficient and its power (√2x is √2 times x)
            a, h = "", j
            if h < len(K) and K[h][0] == "n":
                a, h = K[h][1], h + 1
            if h < len(K) and K[h][0] == "v" and (not a or v not in ("sqrt", "cbrt")):
                a, h = (a + "*" if a else "") + K[h][1], h + 1
                if v not in ("sqrt", "cbrt"):
                    q, h = power(h)
                    a += q
            if not a:
                return s.strip()
            join(f"({v}({a})){p}" if p else f"{v}({a})", "a")
            i = h
            continue
        elif v == "(":
            join("(", "b")
            deep += 1
        elif v == ")":
            deep -= 1
            out.append(")")
            last = "a"
            if ends and ends[-1][0] == deep:
                out.append(")" + ends.pop()[1])
        elif v == "|":
            if last == "a" and bars:
                bars -= 1
                out.append(")")
                last = "a"
                if ends and ends[-1][0] == ("|", bars):
                    e = ends.pop()[1]
                    out.append(")" + (")" + e if e else ""))
            else:
                join("abs(", "b")
                bars += 1
        else:
            out.append(v)
            last = ""
        i += 1
    return "".join(out)


def power_e(s):
    """e^2x, e^-2x typed on one line: the pupil means e^(2x) (the keyboard with raised powers writes e^2*x)"""
    return re.sub(r"(?<![A-Za-z])((?:x|m)?e)\^(-?\d+(?:\.\d+)?[xm])(?![\w^])", r"\1^(\2)", s)


def ln_power(s):
    """LaTeX of SymPy: \\ln{(x )}^{2} -> (\\ln{(x)})^{2} : a pupil may read the first one as ln(x^2)"""
    i = 0
    while True:
        k = re.compile(r"\\ln\{(\\left)?\(").search(s, i)
        if not k:
            return s
        i, d, j = k.start(), 0, k.start() + 3
        while j < len(s):
            d += (s[j] == "{") - (s[j] == "}")
            j += 1
            if not d:
                break
        big = bool(k[1])
        body = re.sub(r"\s+(\\right\)|\))$", r"\1", s[i + 4:j - 1].rstrip())
        body, step = r"\ln{" + body + "}", 4
        if s[j:j + 1] == "^":
            body, step = (r"\left(" + body + r"\right)", 10) if big else ("(" + body + ")", 5)
        s = s[:i] + body + s[j:]
        i += step


def comma(s, mpl=False):
    """1.67 -> 1{,}67 in a formula: the decimal comma everywhere, as in the bac (mpl: for a picture drawn by matplotlib)"""
    return re.sub(r"(?<=\d)\.(?=\d)", r",\\!" if mpl else "{,}", s)
