# -*- coding: utf-8 -*-
"""Probability page: Arabic words (كرية، كريتين، 3 كريات…), numbers typed by the pupil, small LaTeX helpers."""
import re
from fractions import Fraction

import sympy as sp

import mathguard
from integ_tex import chain, width  # noqa: F401  (re-exported: lines that fit a phone)

N = sp.Symbol("n", integer=True, positive=True)
AL = sp.Symbol("alpha", real=True)


class Bad(Exception):
    """message for the pupil"""


# id: letter on the tree, colour on the drawing, (one, two, many), name of the field
COLOURS = {
    "R": ("R", "#E5484D", ("حمراء", "حمراوين", "حمراء")), "B": ("B", "#F4F7FA", ("بيضاء", "بيضاوين", "بيضاء")), "V": ("V", "#37B26C", ("خضراء", "خضراوين", "خضراء")),
    "N": ("N", "#20262E", ("سوداء", "سوداوين", "سوداء")), "J": ("J", "#F3C63F", ("صفراء", "صفراوين", "صفراء")), "Z": ("Z", "#3E7BFA", ("زرقاء", "زرقاوين", "زرقاء")),
    "S": ("S", "#37B26C", ("سليمة", "سليمتين", "سليمة")), "D": ("D", "#E5484D", ("معيبة", "معيبتين", "معيبة")),
    "P": ("P", "#3E7BFA", ("رقمها زوجي", "رقماهما زوجيان", "أرقامها زوجية")), "I": ("I", "#F3C63F", ("رقمها فردي", "رقماهما فرديان", "أرقامها فردية")),
    "H": ("H", "#3E7BFA", ("رجل", "رجلين", "رجال")), "F": ("F", "#E77FB3", ("امرأة", "امرأتين", "نساء")),
    "G": ("G", "#3E7BFA", ("تلميذ", "تلميذين", "تلاميذ")), "T": ("T", "#E77FB3", ("تلميذة", "تلميذتين", "تلميذات")),
}
LABEL = {"R": "حمراء", "B": "بيضاء", "V": "خضراء", "N": "سوداء", "J": "صفراء", "Z": "زرقاء", "S": "سليمة", "D": "معيبة", "P": "رقمها زوجي", "I": "رقمها فردي", "H": "رجال", "F": "نساء", "G": "ذكور", "T": "إناث"}
# kind: noun (one, two, many, many after 10), feminine?, groups
KINDS = {
    "ball": (("كرية", "كريتين", "كريات", "كرية"), True, "RBVNJZ"), "card": (("بطاقة", "بطاقتين", "بطاقات", "بطاقة"), True, "RBVNJZ"),
    "part": (("قطعة", "قطعتين", "قطع", "قطعة"), True, "SD"), "people": (("فرد", "فردين", "أفراد", "فردًا"), False, "HF"), "pupils": (("تلميذ", "تلميذين", "تلاميذ", "تلميذًا"), False, "GT"),
    "parity": (("كرية", "كريتين", "كريات", "كرية"), True, "PI"),
}
NOUN_GROUPS = "HFGT"      # groups that are nouns by themselves
PEOPLE = ("people", "pupils")
TASKS = ["رئيس", "نائب", "كاتب", "أمين المال", "مقرر"]


def tasks(k):
    """«رئيس ونائب وكاتب»"""
    return " و".join(TASKS[:k])


def committee(kind, k, how, place=""):
    """people are chosen, never drawn like balls (teacher 2027-01-02): «نختار عشوائيًا لجنة من 3 أفراد»"""
    if k == 1:
        return f"نختار عشوائيًا{place} {KINDS[kind][0][3]} واحدًا"
    return f"نختار عشوائيًا{place} لجنة من {noun(kind, k)}" + ("" if how == "sim" else f"، لكل عضو فيها مهمة مختلفة: {tasks(k)}" if how == "seq" else f"، فيها المهام: {tasks(k)}، ويمكن للواحد أن يأخذ أكثر من مهمة")


def is_int(v):
    return isinstance(v, int) or getattr(v, "is_Integer", False)


def num(v):
    """number in a formula: -3, 1/2, n+2"""
    if isinstance(v, Fraction):
        v = sp.Rational(v.numerator, v.denominator)
    v = sp.sympify(v)
    if v.is_Rational and v.q != 1:
        return ("-" if v < 0 else "") + rf"\frac{{{abs(v.p)}}}{{{v.q}}}"
    return sp.latex(v, order="rev-lex" if v.has(AL) and sp.diff(v, AL).is_negative else "lex")


def par(v):
    """the same inside a product or a power"""
    s = num(v)
    return rf"\left({s}\right)" if s.startswith("-") or sp.sympify(v).is_Add or r"\frac" in s and False else s


def approx(v, d=4):
    """«\\approx 0{,}0595», or «=0{,}6» when the decimal is exact"""
    return ("=" if is_exact(v, d) else r"\approx ") + dec(v, d)


def is_exact(v, d=4):
    return bool(getattr(v, "is_Rational", False)) and (10 ** d) % v.q == 0


def dec(v, d=4):
    s = f"{float(v):.{d}f}".rstrip("0").rstrip(".")
    return s.replace(".", "{,}")


def noun(kind, r, q=""):
    """«كرية», «كريتين», «3 كريات», «11 كرية»; q = «واحدة فقط», «بالضبط»… after the noun"""
    one, two, many, ten = KINDS[kind][0]
    if r == 1:
        return one + q
    if r == 2:
        return two + q
    if not is_int(r):
        return f"${num(r)}$ {one}{q}"
    return f"${r}$ {many if r <= 10 else ten}{q}"


def adj(c, r):
    a = COLOURS[c][2]
    return a[0] if r == 1 else a[1] if r == 2 else a[2] if not is_int(r) or r <= 10 else a[0]


def group(kind, c, r, q=""):
    """«كرية حمراء», «3 كريات حمراء», «رجلين», with q after"""
    if c in NOUN_GROUPS:
        a = COLOURS[c][2]
        w = a[0] if r == 1 else a[1] if r == 2 else f"${num(r)}$ " + (a[2] if not is_int(r) or r <= 10 else a[0] + ("ًا" if c in "HG" else ""))
        return w + q
    if c in "PI":
        return noun(kind, r, q) + " " + adj(c, r)
    return noun(kind, r) + " " + adj(c, r) + q


def one_only(kind, c=None):
    """«واحدة» or «واحد» """
    fem = KINDS[kind][1] if c not in tuple(NOUN_GROUPS) else c in "FT"
    return " واحدة" if fem else " واحد"


# ------------------------------------------------------------------ what the pupil types
_AR = str.maketrans("٠١٢٣٤٥٦٧٨٩−–٪", "0123456789--%")


def clean(t):
    return re.sub(r"[‎‏‪-‮⁦-⁩]", "", str(t or "")).translate(_AR).strip()


def prob(t, name, blank=False, alpha=False):
    """«2/5», «0,4», «40%» -> Rational between 0 and 1; '' -> None"""
    s = clean(t).replace(" ", "")
    if not s:
        if blank:
            return None
        raise Bad(f"اكتب قيمة ${name}$.")
    v = value(s, name, alpha)
    if v.is_number and not 0 <= v <= 1:
        raise Bad(f"${name}={num(v)}$ ليس احتمالًا: الاحتمال محصور بين $0$ و $1$ (اكتب مثلًا 2/5 أو 0,4 أو 40%).")
    return v


def value(t, name, alpha=False):
    """number, possibly with the letter a (alpha): «-3», «2a», «1/2 - a», «0,12», «30%»"""
    s = clean(t).replace(" ", "").replace(",", ".").replace("،", ".").replace("α", "a").replace("×", "*").replace("٫", ".")
    s = re.sub(r"(\d+(?:\.\d+)?)%", r"(\1/100)", s)
    if not s or not re.fullmatch(r"[\d.+\-*/()" + ("a" if alpha else "") + r"]+", s):
        raise Bad(f"لم أفهم «{clean(t)}»" + (f" في ${name}$" if name else "") + ".")
    s = re.sub(r"(?<=[\d)])(?=[a(])|(?<=a)(?=[\d(])", "*", s)
    try:
        assert len(s) <= 60
        mathguard.check(s, {"a": AL})
        v = sp.sympify(re.sub(r"\d+\.\d*|\.\d+", lambda m: f"Rational('{m[0]}')", s), locals={"a": AL}, rational=True)
        assert v.free_symbols <= {AL} and (v.has(AL) or v.is_Rational)
    except Exception:
        raise Bad(f"لم أفهم «{clean(t)}»" + (f" في ${name}$" if name else "") + ".")
    return sp.expand(v)


MAX_BALLS = 200      # «2×99999999» filled the memory of the server


def balls(t):
    """the numbers written on the balls: «0 1 1 3», «0، 1، 1، 3», «2×4» = four balls with 2"""
    out = []
    for w in re.split(r"[\s,،;؛]+", clean(t)):
        if not w:
            continue
        m = re.fullmatch(r"(-?\d+(?:/\d+)?)(?:[×x*](\d+))?", w)
        if not m:
            raise Bad(f"لم أفهم «{w}». اكتب أرقام الكريات وبينها فراغ، مثل: 0 1 1 3")
        k = int(m[2] or 1) if len(m[2] or "") < 6 else MAX_BALLS + 1
        if len(out) + k > MAX_BALLS or len(m[1]) > 12:
            raise Bad(f"عدد الكريات أو رقمها كبير جدًّا (الحد الأقصى {MAX_BALLS} كرية).")
        out += [sp.Rational(m[1])] * k
    return sorted(out)


def count(t):
    """number of balls: «4», or with the unknown n: «n», «n+2»"""
    s = clean(t).replace(" ", "").lower()
    if not s or s == "0":
        return 0
    if re.fullmatch(r"\d+", s):
        return int(s)
    m = re.fullmatch(r"(?:n(?:([+-])(\d+))?|(\d+)\+n)", s)
    if not m:
        raise Bad(f"لم أفهم «{clean(t)}». اكتب عددًا مثل 4، أو n، أو n+2.")
    return N + (int(m[3]) if m[3] else int(m[1] + m[2]) if m[2] else 0)
