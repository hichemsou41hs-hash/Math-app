# -*- coding: utf-8 -*-
"""Probability, 3AS programme (teacher 2026-12-16): the exercises of the page, no screen.

analyse_urn(...)      one urn: events A, B, C, random variable X, unknown number n
analyse_tree(...)     two or three urns chosen at random (die, card, first ball): tree, total probability, P_E(U1), X
analyse_cond(...)     a tree given by its numbers (some may be missing)
analyse_two(...)      two events: P(A), P(B), P(A∩B), P(A∪B), P_A(B)…, independence
analyse_law(...)      a probability law given by its table, with a letter alpha to find, or a game
analyse_count(...)    lists, arrangements, combinations ; analyse_binom(...) the expansion of (a+b)^n
Each gives {'free', 'full', 'head', 'tiles'}; sections = (title, [(text|math|result|ok|table|svg, content)]).
Counting is done with classes of balls, as the pupil does; tests/test_proba.py counts every draw one by one and compares."""
import itertools
from fractions import Fraction
from math import comb, factorial

import sympy as sp

import proba_draw as D
from proba_words import AL, COLOURS, KINDS, LABEL, NOUN_GROUPS, PEOPLE, TASKS, N, Bad, adj, approx, balls, chain, committee, count, dec, group, is_int, noun, num, one_only, par, prob, value, width

ORD = ["الأولى", "الثانية", "الثالثة", "الرابعة", "الخامسة"]
ORDM = ["الأول", "الثاني", "الثالث", "الرابع", "الخامس"]
NAMES = "ABCDEGH"
HOW = {"sim": "في آن واحد", "seq": "على التوالي دون إرجاع", "rep": "على التوالي مع الإرجاع"}


def F(v):
    v = sp.Rational(v)
    return Fraction(int(v.p), int(v.q))


def primes(v):
    return v.is_Integer and v > 1 and sp.isprime(int(v))


# ------------------------------------------------------------------ the urn: atoms (colour, number) -> how many
class Urn:
    def __init__(self, kind, atoms):
        self.kind, self.atoms = kind, {a: n for a, n in atoms.items() if n != 0}
        self.total = sp.sympify(sum(self.atoms.values()))
        self.total = int(self.total) if self.total.is_Integer else self.total
        self.cols = [c for c in COLOURS if any(a[0] == c for a in self.atoms)]
        self.nums = sorted({a[1] for a in self.atoms if a[1] is not None})
        self.sym = not is_int(self.total)

    def n(self, atoms):
        v = sp.sympify(sum(self.atoms[a] for a in atoms))
        return int(v) if v.is_Integer else v

    def classes(self, key):
        """partition by key: {key: frozenset of atoms}, in a steady order"""
        out = {}
        for a in self.atoms:
            out.setdefault(key(a), []).append(a)
        return {k: frozenset(v) for k, v in out.items()}

    # -------------------------------------------------------------- «كريتين حمراوين تحملان الرقم 2»
    def words(self, atoms, r, q="", hint=None, brief=False):
        kind, fem = self.kind, KINDS[self.kind][1]
        C, M = {a[0] for a in atoms}, {a[1] for a in atoms}
        allc = brief and all(a in atoms for a in self.atoms if a[0] in C)      # every ball of these colours: the numbers say nothing
        if brief and not allc and all(a in atoms for a in self.atoms if a[1] in M):
            C = set(self.cols)                                       # every ball with these numbers: the colour says nothing
        if len(C) == 1 and len(self.cols) > 1 and None not in C:
            c = next(iter(C))
            s = group(kind, c, r, q)
        elif C != set(self.cols) and C and None not in C:
            rest = [c for c in self.cols if c not in C]
            if len(rest) == 1 and rest[0] not in NOUN_GROUPS:
                s = noun(kind, r, q) + " " + (f"ليست {adj(rest[0], 1)}" if r == 1 else "من لون آخر" if kind in ("ball", "card") else "من الصنف الآخر")
            elif all(c in NOUN_GROUPS for c in C):
                s = " أو ".join(group(kind, c, r, q) for c in self.cols if c in C)
            else:
                s = noun(kind, r, q) + " " + " أو ".join(adj(c, r) for c in self.cols if c in C)
        else:
            s = noun(kind, r, q)
        if self.nums and M != set(self.nums) and not allc:
            s += " " + self.nword(M, r, hint)
        return s

    def nword(self, M, r, hint=None):
        one, two, many = ("تحمل", "تحملان", "تحمل")
        v = one if r == 1 else two if r == 2 else many
        al = set(self.nums)
        p = "رقمها" if r == 1 else "رقماهما" if r == 2 else "أرقامها"
        if hint == "prime" and M == {m for m in al if primes(m)}:
            return f"{p} " + ("أولي" if r == 1 else "أوليان" if r == 2 else "أولية")
        if hint == "prime" and M == {m for m in al if not primes(m)}:
            return f"{p} غير " + ("أولي" if r == 1 else "أوليين" if r == 2 else "أولية")
        if hint == "par" and M == {m for m in al if m % 2 == 0}:
            return f"{p} " + ("زوجي" if r == 1 else "زوجيان" if r == 2 else "زوجية")
        if hint == "par" and M == {m for m in al if m % 2 == 1}:
            return f"{p} " + ("فردي" if r == 1 else "فرديان" if r == 2 else "فردية")
        if len(M) == 1:
            return f"{v} الرقم ${num(next(iter(M)))}$"
        if len(al - M) == 1:
            z = next(iter(al - M))
            return f"{v} رقمًا مختلفًا عن ${num(z)}$" if r == 1 else f"{v} أرقامًا مختلفة عن ${num(z)}$" if r > 2 or not is_int(r) else f"{v} رقمين مختلفين عن ${num(z)}$"
        if isinstance(hint, tuple) and hint[0] == "lt":
            return f"{v} {'رقمًا' if r == 1 else 'أرقامًا' if not is_int(r) or r > 2 else 'رقمين'} {hint[1]} من ${num(hint[2])}$"
        return f"{v} {'رقمًا' if r == 1 else 'أرقامًا' if not is_int(r) or r > 2 else 'رقمين'} من بين " + "، ".join(f"${num(m)}$" for m in sorted(M))


# ------------------------------------------------------------------ counting
def _ff(n, r):
    out = sp.Integer(1)
    for i in range(r):
        out *= (n - i)
    return out


class Draw:
    """k balls drawn from an urn, how = sim | seq | rep"""

    def __init__(self, urn, k, how):
        self.u, self.k, self.how = urn, k, how
        if not urn.sym and how != "rep" and k > urn.total:
            if urn.kind in PEOPLE:
                raise Bad(f"لا يمكن اختيار {noun(urn.kind, k)} من بين {noun(urn.kind, urn.total)}.")
            raise Bad(f"لا يمكن سحب ${k}$ من بين ${urn.total}$ {'' if how == 'sim' else 'دون إرجاع'}.")
        self.card = self.val(((frozenset(urn.atoms), k),))

    def val(self, term):
        """number of draws of a term ((atoms, r), …)"""
        out = sp.Integer(1)
        for at, r in term:
            n = self.u.n(at)
            out *= n ** r if self.how == "rep" else _ff(n, r) / (factorial(r) if self.how == "sim" else 1)
        if self.how != "sim":
            m = factorial(sum(r for _, r in term))
            for _, r in term:
                m //= factorial(r)
            out *= m
        out = sp.factor(out) if out.free_symbols else out
        return int(out) if out.is_Integer else out

    def one(self, n, r):
        if self.how == "sim":
            b = num(n)
            return f"C_{{{b}}}^{{{r}}}"
        if self.how == "seq":
            return f"A_{{{num(n)}}}^{{{r}}}"
        return f"{par(n)}^{{{r}}}" if r > 1 else par(n)

    def tex(self, term):
        """C_4^2 × C_5^1 (with the number of orders when the balls come one by one)"""
        t = [(a, r) for a, r in term if r]
        f = [self.one(self.u.n(a), r) for a, r in t]
        m = 1
        if self.how != "sim" and len(t) > 1:
            m = factorial(sum(r for _, r in t))
            for _, r in t:
                m //= factorial(r)
        return (f"{m}\\times " if m > 1 else "") + r"\times ".join(f)

    def nums(self, term):
        """6 × 5"""
        t = [(a, r) for a, r in term if r]
        if self.how == "rep" or len(t) == 1 and self.how == "sim" or self.u.sym:
            return ""
        f = [num(_ff(self.u.n(a), r) / (factorial(r) if self.how == "sim" else 1)) for a, r in t]
        m = 1
        if self.how != "sim" and len(t) > 1:
            m = factorial(self.k)
            for _, r in t:
                m //= factorial(r)
        f = ([str(m)] if m > 1 else []) + f
        return r"\times ".join(f) if len(f) > 1 else ""

    def ok(self, term):
        return self.how == "rep" or all(not is_int(self.u.n(a)) or r <= self.u.n(a) for a, r in term)

    def terms(self, key, pred):
        """compositions of the draw by classes that satisfy pred(dict key -> r)"""
        cl = self.u.classes(key)
        ks, out = list(cl), []

        def go(i, left, comp):
            if i == len(ks):
                if not left and pred({k: r for k, r in comp if r}):
                    t = tuple((cl[k], r) for k, r in comp if r)
                    if self.ok(t):
                        out.append(t)
                return
            for r in range(left, -1, -1):
                go(i + 1, left - r, comp + [(ks[i], r)])
        go(0, self.k, [])
        return out

    def p(self, terms):
        s = sum((sp.sympify(self.val(t)) for t in terms), sp.Integer(0)) / self.card
        return sp.factor(sp.cancel(s)) if s.free_symbols else s

    def count(self, terms):
        s = sum((sp.sympify(self.val(t)) for t in terms), sp.Integer(0))
        return int(s) if s.is_Integer else sp.factor(s)

    def words(self, term, hint=None):
        return " و".join(self.u.words(a, r, hint=hint, brief=True) for a, r in term if r)

    # seq of classes, for the events about «the second ball»
    def seqs(self, key, pred, m):
        cl = self.u.classes(key)
        out = []
        for s in itertools.product(list(cl), repeat=m):
            if pred(s):
                used, q, fr = {}, sp.Integer(1), []
                tot = self.u.total
                for i, c in enumerate(s):
                    n = self.u.n(cl[c]) - (used.get(c, 0) if self.how != "rep" else 0)
                    d = tot - (i if self.how != "rep" else 0)
                    q *= sp.Rational(n, d)
                    fr.append((n, d))
                    used[c] = used.get(c, 0) + 1
                if q:
                    out.append((s, fr, q))
        return cl, out


# ------------------------------------------------------------------ events: spec -> Event
class Event:
    def __init__(self, text, key, pred, terms=None, neg=None, hint=None, order=None):
        self.text, self.key, self.pred, self.custom, self.neg, self.hint, self.order = text, key, pred, terms, neg, hint, order


_col = lambda a: a[0]
_num = lambda a: a[1]
_OPW = {"ge": "على الأقل", "le": "على الأكثر"}


def _is(test):
    return lambda a: bool(test(a))


def _cnt(u, c_words, k, r, op, only):
    """text of «كرية حمراء على الأقل», c_words(r, q)"""
    if op == "eq":
        return c_words(r, "") if r == k else c_words(r, only + " فقط" if r == 1 else " بالضبط")
    return c_words(r, "") + " " + _OPW[op]


def event(u, k, spec, how="sim"):
    """spec = tuple made by specs(); -> Event"""
    e = _event(u, k, spec, how)
    if u.kind in PEOPLE:
        e.text = _member(u, k, spec)
    return e


_TASK_OF = ["رئيس اللجنة", "نائب الرئيس", "كاتب اللجنة", "أمين المال", "مقرر اللجنة"]


def _member(u, k, spec):
    """the event said of a committee: «اللجنة تضم رجلًا على الأقل»"""
    f, kind, two = spec[0], u.kind, k == 2
    if f == "same":
        return ("عضوا" if two else "أعضاء") + " اللجنة من نفس الجنس"
    if f == "notsame":
        return "عضوا اللجنة من جنسين مختلفين" if two else "أعضاء اللجنة ليسوا كلهم من نفس الجنس"
    if f == "most":
        return f"اللجنة تضم {noun(kind, k - 1)} بالضبط من نفس الجنس"
    if f == "pos":
        return f"{_TASK_OF[spec[1]]} {COLOURS[spec[2]][2][0]}"
    _, c, op, r = spec
    word = COLOURS[c][2]
    if k == 1:
        return "اختيار " + word[0]
    if r == 0:
        return f"اللجنة لا تضم أي {word[0]}"
    if op == "eq" and r == k:
        return f"عضوا اللجنة {({'H': 'رجلان', 'F': 'امرأتان', 'G': 'تلميذان', 'T': 'تلميذتان'})[c]}" if two else f"أعضاء اللجنة كلهم {word[2] if c != 'G' else 'ذكور'}"
    male = c in "HG"
    who = word[0] + ("ًا" if male else "") if r == 1 else group(kind, c, r)
    return f"اللجنة تضم {who} " + (_OPW[op] if op != "eq" else ("واحدًا" if male else "واحدة") + " فقط" if r == 1 else "بالضبط")


def _event(u, k, spec, how="sim"):
    f = spec[0]
    kind = u.kind
    on = one_only(kind)
    ball = KINDS[kind][0]
    if f == "same":
        t = "من نفس اللون" if kind in ("ball", "card") else "من نفس الجنس" if kind in ("people", "pupils") else "من نفس الصنف"
        return Event(noun(kind, k) + " " + t, _col, lambda c: len(c) == 1, neg="notsame")
    if f == "notsame":
        t = ("ليست كلها من نفس اللون" if k > 2 else "مختلفتي اللون") if kind in ("ball", "card") else ("ليسوا كلهم من نفس الجنس" if k > 2 else "من جنسين مختلفين") if kind in ("people", "pupils") else "ليست كلها من نفس الصنف"
        return Event(noun(kind, k) + " " + t, _col, lambda c: len(c) > 1, neg="same")
    if f == "diff":
        t = ("الألوان الثلاثة" if k == 3 else "الألوان الأربعة" if k == 4 else "اللونين معًا") if k == len(u.cols) else noun(kind, k) + (" مختلفة الألوان مثنى مثنى" if k > 2 else " من لونين مختلفين")
        return Event(t, _col, lambda c: len(c) == k)
    if f == "most":                                    # exactly k-1 of the same colour
        return Event((noun(kind, k - 1) + " بالضبط من نفس " + ("اللون" if kind in ("ball", "card") else "الصنف")), _col, lambda c: max(c.values()) == k - 1,
                     terms=lambda d: [t for t in (((cl, k - 1), (frozenset(u.atoms) - cl, 1)) for cl in u.classes(_col).values() if frozenset(u.atoms) - cl) if d.ok(t)])
    if f == "cnt":
        _, c, op, r = spec
        g = lambda r, q="": group(kind, c, r, q)
        if r == 0:
            t = f"عدم الحصول على أي {COLOURS[c][2][0] if c in NOUN_GROUPS else ball[0] + ' ' + COLOURS[c][2][0]}"
        else:
            t = _cnt(u, g, k, r, op, one_only(kind, c))
        ok = {"eq": lambda m: m == r, "ge": lambda m: m >= r, "le": lambda m: m <= r}[op]
        return Event(t, _is(lambda a: a[0] == c), lambda q: ok(q.get(True, 0)), neg=("cnt", c, "eq", 0) if op == "ge" and r == 1 else ("cnt", c, "ge", 1) if r == 0 else None)
    if f == "pos":                                     # the i-th ball
        _, i, c = spec
        t = f"{ball[0]} {ORD[i] if KINDS[kind][1] else ORDM[i]}"
        t = "ال" + t + " " + (f"{COLOURS[c][2][0]}")
        return Event(t, _is(lambda a: a[0] == c), None, order=(i + 1, lambda s: s[i] is True))
    if f == "posn":
        _, i, w = spec
        test, word, hint = _NT[w]
        return Event(f"ال{ball[0]} {ORD[i]} رقمها {word[0]}", _is(lambda a: test(a[1])), None, order=(i + 1, lambda s: s[i] is True), hint=hint)
    if f == "samen":
        return Event(noun(kind, k) + (" تحملان" if k == 2 else " تحمل") + " نفس الرقم", _num, lambda c: len(c) == 1)
    if f == "diffn":
        return Event(noun(kind, k) + (" تحملان رقمين مختلفين" if k == 2 else " أرقامها مختلفة مثنى مثنى"), _num, lambda c: len(c) == k)
    if f == "nt":                                      # number type: r balls with an even number…
        _, w, op, r = spec
        test, word, hint = _NT[w] if isinstance(w, str) else (lambda m: m == w, None, None)
        cls = frozenset(a for a in u.atoms if test(a[1]))
        g = lambda r, q="": u.words(cls, r, q, hint) if cls else noun(kind, r, q) + " " + (word[0] if word else f"تحمل الرقم ${num(w)}$")
        if r == 0:
            t = f"عدم الحصول على أي {ball[0]} " + (f"تحمل الرقم ${num(w)}$" if not word else f"رقمها {word[0]}")
        else:
            t = _cnt(u, g, k, r, op, on)
        ok = {"eq": lambda m: m == r, "ge": lambda m: m >= r, "le": lambda m: m <= r}[op]
        return Event(t, _is(lambda a: test(a[1])), lambda q: ok(q.get(True, 0)), hint=hint, neg=("nt", w, "eq", 0) if op == "ge" and r == 1 else None)
    if f in ("sum", "prod"):
        _, op, v = spec
        big = (lambda c: sum(m * r for m, r in c.items())) if f == "sum" else (lambda c: sp.prod([m ** r for m, r in c.items()]))
        name = "مجموع" if f == "sum" else "جداء"
        pos = ("رقميهما" if k == 2 else "أرقامها")
        pre = noun(kind, k) + f" {name} {pos} "
        if op in ("even", "odd"):
            t = pre + ("عدد زوجي" if op == "even" else "عدد فردي")
            par_ = _is(lambda a: a[1] % 2 == 1)
            if f == "sum":
                return Event(t, par_, lambda q: q.get(True, 0) % 2 == (op == "odd"), hint="par")
            if op == "odd":
                return Event(t, par_, lambda q: q.get(False, 0) == 0, hint="par", neg=("prod", "even", None))
            return Event(t, par_, lambda q: q.get(False, 0) > 0, hint="par", neg=("prod", "odd", None))
        if f == "prod" and op == "eq" and v == 0:
            return Event(pre + "معدوم", _is(lambda a: a[1] == 0), lambda q: q.get(True, 0) > 0, neg="جداء الأرقام غير معدوم")
        w = {"eq": f"يساوي ${num(v)}$" if v != 0 else "معدوم", "ge": f"أكبر من أو يساوي ${num(v)}$", "le": f"أصغر من أو يساوي ${num(v)}$"}[op]
        ok = {"eq": lambda m: m == v, "ge": lambda m: m >= v, "le": lambda m: m <= v}[op]
        return Event(pre + w, _num, lambda q: ok(big(q)))
    raise Bad("حادثة غير معروفة.")


_NT = {"even": (lambda m: m % 2 == 0, ("زوجي",), "par"), "odd": (lambda m: m % 2 == 1, ("فردي",), "par"), "prime": (primes, ("أولي",), "prime")}


def specs(u, k, how="sim"):
    """what can be asked about this urn: {family: [spec, …]}"""
    out = {}
    col = []
    if len(u.cols) > 1:
        if k > 1:
            col += [("same",), ("notsame",)]
            if 1 < k <= len(u.cols) and not (k == 2):
                col.append(("diff",))
            if k > 2:
                col.append(("most",))
        for c in u.cols:
            if k == 1:
                col.append(("cnt", c, "eq", 1))
                continue
            col += [("cnt", c, "ge", 1), ("cnt", c, "eq", 1), ("cnt", c, "eq", 0)]
            col += [("cnt", c, "eq", r) for r in range(2, k + 1)] + [("cnt", c, "ge", r) for r in range(2, k)] + [("cnt", c, "le", r) for r in range(1, k)]
        out["c"] = [s for s in col if not _never(u, k, s, how)]
        if how != "sim" and k > 1 and not u.sym:
            out["o"] = [("pos", i, c) for i in range(k) for c in u.cols]
    if u.nums and len(u.nums) > 1:
        nb = [("samen",), ("diffn",)] if k > 1 else []
        if all(m.is_Integer for m in u.nums):
            kinds = [w for w in ("even", "odd", "prime") if 0 < sum(1 for m in u.nums if _NT[w][0](m)) < len(u.nums)]
        else:
            kinds = []
        for w in kinds + (u.nums if len(u.nums) <= 8 else []):
            nb += [("nt", w, "eq", 1)] if k == 1 else [("nt", w, "ge", 1), ("nt", w, "eq", 1), ("nt", w, "eq", 0)] + [("nt", w, "eq", r) for r in range(2, k + 1)] + [("nt", w, "ge", r) for r in range(2, k)] + [("nt", w, "le", r) for r in range(1, k)]
        out["n"] = [s for s in nb if not _never(u, k, s, how)]
        if how != "sim" and k > 1 and len(u.cols) < 2:
            out["o"] = [("posn", i, w) for i in range(k) for w in kinds]
        if k > 1:
            cs = list(itertools.combinations_with_replacement(u.nums, k))
            cs = [c for c in cs if how == "rep" or all(c.count(m) <= u.n([a for a in u.atoms if a[1] == m]) for m in set(c))]
            S, Q = sorted({sum(c) for c in cs}), sorted({sp.prod(c) for c in cs})
            ints = all(m.is_Integer for m in u.nums)
            both = ints and len({int(m) % 2 for m in u.nums}) == 2
            out["s"] = ([("sum", "even", None), ("sum", "odd", None)] if both else []) + [("sum", "eq", v) for v in S] + [("sum", "ge", v) for v in S[1:]] + [("sum", "le", v) for v in S[:-1]]
            out["p"] = ([("prod", "even", None), ("prod", "odd", None)] if both else []) + [("prod", "eq", v) for v in Q] + [("prod", "ge", v) for v in Q[1:]] + [("prod", "le", v) for v in Q[:-1]]
    return out


FAMILY = {"c": "اللون أو الصنف", "n": "الأرقام المسحوبة", "s": "مجموع الأرقام", "p": "جداء الأرقام", "o": "ترتيب السحب (الأولى، الثانية…)"}


def _never(u, k, s, how):
    """impossible because there are not enough balls"""
    if how == "rep" or u.sym or s[0] not in ("cnt", "nt") or s[2] == "le":
        return False
    at = [a for a in u.atoms if a[0] == s[1]] if s[0] == "cnt" else [a for a in u.atoms if (_NT[s[1]][0](a[1]) if isinstance(s[1], str) else a[1] == s[1])]
    n, rest = u.n(at), u.total - u.n(at)
    if s[2] == "eq":
        return s[3] > n or k - s[3] > rest
    return s[3] > n


def family(u):
    """names of the families of events, for these things"""
    return dict(FAMILY, c="أعضاء اللجنة", o="مهام اللجنة (الرئيس، النائب…)") if u.kind in PEOPLE else FAMILY


def label(u, k, spec, how="sim"):
    """text of an event for a list: «كرية حمراء على الأقل»"""
    return event(u, k, spec, how).text


# ------------------------------------------------------------------ writing one probability
def frac(a, b):
    return rf"\frac{{{a}}}{{{b}}}"


def _els(k):
    return "عنصرين" if k == 2 else f"${k}$ عناصر"


def _do(u):
    return "اختيار" if u.kind in ("people", "pupils") else "سحب"


def _lines(d, terms, hint):
    return [("text", f"• {_do(d.u)} {d.words(t, hint)}: $" + "=".join(q for q in (d.tex(t), d.nums(t), num(d.val(t))) if q) + "$") for t in terms]


def _pchain(name, d, terms, last=True):
    """P(A) = (C+C)/C = (4+1)/84 = 5/84"""
    c, T = d.count(terms), d.card
    ct = d.tex(((frozenset(d.u.atoms), d.k),))
    up = "+".join(d.tex(t) for t in terms)
    a = [frac(up, ct) if len(terms) <= 3 and width(up) < 24 else ""]
    v = [num(d.val(t)) for t in terms]
    if not d.u.sym:
        a.append(frac("+".join(v) if 1 < len(v) <= 6 else num(c), num(T)))
        a.append(frac(num(c), num(T)))
        p = sp.Rational(c, T)
        a.append(num(p))
    else:
        a.append(num(d.p(terms)))
    return chain(f"P({name})", *[q for q in a if q])


def prob_of(d, e, name):
    """-> (P(name), items): the solution of one event"""
    u = d.u
    if e.order:
        return _ordered(d, [e], name)
    T = e.custom(d) if e.custom else d.terms(e.key, e.pred)
    its = []
    if not T:
        return sp.Integer(0), [("text", "لا توجد أي حالة ملائمة، فالحادثة مستحيلة:"), ("result", f"P({name})=0")]
    C = d.terms(e.key, lambda c: not e.pred(c))
    if not C:
        return sp.Integer(1), [("text", "كل الحالات ملائمة، فالحادثة أكيدة:"), ("result", f"P({name})=1")]
    mult = d.how != "sim" and any(len([1 for _, r in t if r]) > 1 for t in T)
    if len(C) < len(T) and len(T) > 1 and not u.sym or (len(C) < len(T) and len(C) == 1):
        neg = e.neg
        if isinstance(neg, (tuple, str)) and neg and not (isinstance(neg, str) and " " in neg):
            neg = event(u, d.k, (neg,) if isinstance(neg, str) else neg, d.how).text
        nm = rf"\overline{{{name}}}"
        its.append(("text", f"نمرّ إلى الحادثة العكسية $\\overline{{{name}}}$: «{_got(neg)}»." if neg else f"نمرّ إلى الحادثة العكسية $\\overline{{{name}}}$ لأن حالاتها أقل:"))
        its += _lines(d, C, e.hint)
        q = d.p(C)
        if u.sym:
            its.append(("math", _pchain(nm, d, C)))
            return sp.factor(1 - q), its + [("result", chain(f"P({name})", f"1-P({nm})", num(sp.factor(sp.cancel(1 - q)))))]
        its.append(("math", _pchain(nm, d, C)))
        return 1 - q, its + [("result", chain(f"P({name})", f"1-P({nm})", f"1-{num(q)}", num(1 - q)))]
    if mult:
        its.append(("text", f"ال{KINDS[u.kind][0][2]} تُسحب الواحدة بعد الأخرى، فنضرب في عدد الترتيبات الممكنة للأصناف." if KINDS[u.kind][1] else f"المهام مختلفة، فنضرب في عدد طرق توزيعها بين {_sexes(u)}."))
    its += _lines(d, T, e.hint)
    its.append(("result", _pchain(name, d, T)))
    return d.p(T), its


def _got(t):
    return t if t.startswith(("عدم", "ال", "عضوا", "أعضاء", "اختيار", "رئيس", "نائب", "كاتب", "أمين", "مقرر")) or "الأرقام" in t else "الحصول على " + t


def _ordered(d, evs, name):
    """events about the order of the balls: sum of the paths"""
    u = d.u
    m = max([e.order[0] for e in evs if e.order] + [d.k if any(not e.order for e in evs) else 0])
    key = lambda a: tuple(e.key(a) for e in evs)

    def pred(s):
        for j, e in enumerate(evs):
            t = [q[j] for q in s]
            if e.order:
                if not e.order[1](t):
                    return False
            elif not e.pred({q: t.count(q) for q in set(t)}):
                return False
        return True
    cl, S = d.seqs(key, pred, m)
    hint = next((e.hint for e in evs if e.hint), None)
    P = sum((q for *_, q in S), sp.Integer(0))
    its = []
    if d.how == "rep" and len(evs) == 1:
        n = sum(u.n(v) for k, v in cl.items() if k[0] is True)
        return P, [("text", "يمكن للواحد أن يأخذ أكثر من مهمة، فالاحتمال هو نفسه لكل مهمة:" if u.kind in PEOPLE else "السحب بالإرجاع، فالاحتمالات هي نفسها عند كل سحب:"), ("result", chain(f"P({name})", frac(n, u.total), num(P)))]
    if not S:
        return sp.Integer(0), [("text", "لا توجد أي حالة ملائمة:"), ("result", f"P({name})=0")]
    ppl = u.kind in PEOPLE
    its.append(("text", f"نعيّن أصحاب المهام واحدًا بعد الآخر، ونجمع احتمالات الحالات الملائمة (بعد كل تعيين ينقص عدد ال{KINDS[u.kind][0][2]} بواحد):" if ppl and d.how == "seq" else f"نجمع احتمالات الحالات الملائمة (بعد كل سحب ينقص عدد ال{KINDS[u.kind][0][2]} بواحد):" if d.how == "seq" else "نجمع احتمالات الحالات الملائمة:"))
    if len(S) <= 9:
        for s, fr, q in S:
            its.append(("text", "• " + ("، ".join(f"{TASKS[i]}: {u.words(cl[c], 1, hint=hint)}" for i, c in enumerate(s)) if ppl else " ثم ".join(u.words(cl[c], 1, hint=hint) for c in s)) + ": $" + r"\times ".join(rf"\frac{{{a}}}{{{b}}}" for a, b in fr) + (f"={num(q)}" if len(fr) > 1 or rf"\frac{{{fr[0][0]}}}{{{fr[0][1]}}}" != num(q) else "") + "$"))
    its.append(("result", chain(f"P({name})", "+".join(num(q) for *_, q in S) if 1 < len(S) <= 6 else "", num(P))))
    return P, its


def joint(d, a, b, na, nb):
    """-> P(A∩B), items"""
    nm = rf"{na}\cap {nb}"
    if a.order or b.order:
        return _ordered(d, [a, b], nm)
    T = d.terms(lambda q: (a.key(q), b.key(q)), lambda c: a.pred(_marg(c, 0)) and b.pred(_marg(c, 1)))
    if not T:
        return sp.Integer(0), [("text", f"لا توجد أي حالة تحقق $ {na}$ و ${nb}$ معًا: الحادثتان غير متلائمتين."), ("result", f"P({nm})=0")]
    hint = a.hint or b.hint
    its = []
    p = d.p(T)
    if len(T) <= 12:
        its += _lines(d, T, hint)
    else:
        its.append(("text", f"نعدّ الحالات التي تحقق ${na}$ و ${nb}$ معًا حسب اللون والرقم، فنجد ${num(d.count(T))}$ حالة."))
    its.append(("result", _pchain(nm, d, T)))
    return p, its


def _marg(c, j):
    out = {}
    for k, r in c.items():
        out[k[j]] = out.get(k[j], 0) + r
    return out


# ------------------------------------------------------------------ random variable
def variables(u, k, how):
    """what X may be: [(spec, text)]"""
    one, two, many, _ = KINDS[u.kind][0]
    out = []
    if len(u.cols) > 1:
        for c in u.cols:
            out.append((("cnt", c), ("عدد " + {"H": "الرجال", "F": "النساء", "G": "الذكور", "T": "الإناث"}[c]) if c in NOUN_GROUPS else f"عدد {_the(many)} {_adjmany(c)} المسحوبة"))
        if k > 1:
            out.append((("ncol",), tree_var_text(u.kind, ("ncol",)) if u.kind in PEOPLE else "عدد الألوان المتحصل عليها" if u.kind in ("ball", "card") else "عدد الأصناف المتحصل عليها"))
        if how != "rep":
            out += [(("rest", c), f"عدد {_the(many)} {_adjmany(c)} المتبقية") for c in u.cols if c not in NOUN_GROUPS]
    if len(u.nums) > 1:
        if k == 1:
            out.append((("sum",), "الرقم المسجّل على الكرية"))
        else:
            out += [(("sum",), "مجموع الأرقام المسحوبة"), (("prod",), "جداء الأرقام المسحوبة"), (("max",), "أكبر الأرقام المسحوبة"), (("min",), "أصغر الأرقام المسحوبة")]
        if all(m.is_Integer for m in u.nums):
            for w, t in (("even", "زوجي"), ("odd", "فردي"), ("prime", "أولي")):
                if 0 < sum(1 for m in u.nums if _NT[w][0](m)) < len(u.nums):
                    out.append((("nt", w), f"عدد {_the(many)} التي رقمها {t}"))
        out += [(("nt", m), f"عدد {_the(many)} التي تحمل الرقم {m}") for m in u.nums[:6]]
    return out


def _the(w):
    return "ال" + w


def _adjmany(c):
    return {"R": "الحمراء", "B": "البيضاء", "V": "الخضراء", "N": "السوداء", "J": "الصفراء", "Z": "الزرقاء", "S": "السليمة", "D": "المعيبة", "P": "ذات الرقم الزوجي", "I": "ذات الرقم الفردي"}.get(c, "")


def law(d, spec):
    """-> {value: terms}, hint"""
    u, k = d.u, d.k
    f = spec[0]
    if f in ("cnt", "rest"):
        c = spec[1]
        key = _is(lambda a: a[0] == c)
        n = u.n([a for a in u.atoms if a[0] == c])
        g = (lambda q: sp.Integer(q.get(True, 0))) if f == "cnt" else (lambda q: n - q.get(True, 0))
        return _group(d, key, g), None
    if f == "nt":
        test, _, hint = _NT[spec[1]] if isinstance(spec[1], str) else (lambda m: m == spec[1], None, None)
        return _group(d, _is(lambda a: test(a[1])), lambda q: sp.Integer(q.get(True, 0))), hint
    if f == "ncol":
        return _group(d, _col, lambda q: sp.Integer(len(q))), None
    if f == "sum":
        return _group(d, _num, lambda q: sum(m * r for m, r in q.items())), None
    if f == "prod":
        return _group(d, _num, lambda q: sp.prod([m ** r for m, r in q.items()])), None
    out = {}                                       # max, min: r balls with v and the others below (above)
    for v in u.nums:
        key = lambda a, v=v: 0 if a[1] == v else 1 if (a[1] < v) == (f == "max") else 2
        T = d.terms(key, lambda c: c.get(0, 0) > 0 and not c.get(2))
        if T:
            out[v] = T
    return out, ("lt", "أصغر" if f == "max" else "أكبر", None)


def _group(d, key, g):
    out = {}
    for t, c in _comps(d, key):
        out.setdefault(sp.sympify(g(c)), []).append(t)
    return dict(sorted(out.items(), key=lambda q: q[0] if q[0].is_number else q[0].subs(N, 50)))


def _comps(d, key):
    got = []
    d.terms(key, lambda c: got.append(dict(c)) or True)      # every composition, in the order of the terms
    T = d.terms(key, lambda c: True)
    cl = {v: k for k, v in d.u.classes(key).items()}
    return [(t, {cl[a]: r for a, r in t}) for t in T]


def law_table(xs, ps, name="X", common=None):
    """rows for the page, at most 5 values in one table"""
    out = []
    cell = (lambda p: rf"$\dfrac{{{num(p * common)}}}{{{common}}}$" if common and p != 1 else f"${num(p)}$".replace(r"\frac", r"\dfrac"))
    for i in range(0, len(xs), 5):
        out.append(("table", [["$x_i$"] + [f"${num(v)}$" for v in xs[i:i + 5]], [f"$P({name}=x_i)$"] + [cell(p) for p in ps[i:i + 5]]]))
    return out


def _long_mean(name, a, common, end):
    """many values: 1/common in front of a bracket cut over several lines"""
    rows, cur, w0 = [], "", width(frac(1, common)) + 7
    parts = [("+" if i else "") + q for i, q in enumerate(a.split("+"))]
    for q in parts:
        if cur and w0 + width(cur + q) > 27:
            rows.append(cur)
            cur = ""
        cur += q
    rows.append(cur)
    body = [f"E({name}) &=" + r"\sum x_i\,P(" + name + "=x_i)", "&=" + frac(1, common) + r"\,\big[" + rows[0]] + [r"&\qquad " + q for q in rows[1:]]
    body[-1] += r"\big]"
    return r"\begin{aligned}" + r"\\[5pt] ".join(body + ["&=" + q for i, q in enumerate(end) if q and q not in end[:i]]) + r"\end{aligned}"


def moments(xs, ps, name="X", common=None, ab=None, cond=None):
    """E, V, sigma, E(aX+b), P(X > v): items, tiles"""
    its, tiles = [], []
    E = sum((x * p for x, p in zip(xs, ps)), sp.Integer(0))
    sym = bool(sp.sympify(sum(ps)).free_symbols or any(sp.sympify(p).free_symbols or sp.sympify(x).free_symbols for x, p in zip(xs, ps)))
    E = sp.factor(sp.cancel(E)) if sym else E
    if not sym and common:
        a = "+".join(par(x) + r"\times " + num(p * common) for x, p in zip(xs, ps))
        s = sum(x * p * common for x, p in zip(xs, ps))
        end = [frac(num(s), common) if s.is_Integer and common != 1 else "", num(E)]
        its.append(("math", chain(f"E({name})", r"\sum x_i\,P(" + name + "=x_i)", frac(a, common), *end) if width(frac(a, common)) < 22 else _long_mean(name, a, common, end)))
    elif not sym:
        its.append(("math", chain(f"E({name})", r"\sum x_i\,P(" + name + "=x_i)", "+".join(par(x) + r"\times " + num(p) for x, p in zip(xs, ps)), num(E))))
    else:
        its.append(("math", chain(f"E({name})", r"\sum x_i\,P(" + name + "=x_i)", num(E))))
    its.append(("result", f"E({name})={num(E)}" + ("" if sym or E.is_Integer else rf"{approx(E)}")))
    tiles.append(("result", f"E({name})={num(E)}"))
    if not sym:
        E2 = sum((x ** 2 * p for x, p in zip(xs, ps)), sp.Integer(0))
        V = E2 - E ** 2
        s = sp.sqrt(V)
        its.append(("text", "**التباين والانحراف المعياري:**"))
        its.append(("math", chain(f"E({name}^2)", r"\sum x_i^2\,P(" + name + "=x_i)", num(E2))))
        its.append(("math", chain(f"V({name})", f"E({name}^2)-E({name})^2", f"{num(E2)}-" + (rf"\left({num(E)}\right)^2" if not E.is_Integer or E < 0 else f"{num(E)}^2"), num(V))))
        its.append(("result", rf"\sigma({name})=\sqrt{{V({name})}}" + (f"={num(s)}" if s.is_Rational else rf"=\sqrt{{{num(V)}}}{approx(s)}")))
        if ab and (ab[0] != 1 or ab[1] != 0):
            a, b = ab
            e = f"{'' if a == 1 else '-' if a == -1 else num(a)}{name}" + (f"+{num(b)}" if b > 0 else num(b) if b < 0 else "")
            its.append(("text", f"**حساب** $E({e})$: نستعمل الخاصية $E(aX+b)=aE(X)+b$:"))
            its.append(("result", chain(f"E({e})", f"{num(a)}\\times {par(E)}" + (f"+{num(b)}" if b > 0 else num(b) if b < 0 else ""), num(a * E + b))))
            tiles.append(("result", f"E({e})={num(a * E + b)}"))
        if cond:
            op, v = cond
            ok = {">": lambda q: q > v, r"\geqslant": lambda q: q >= v, "<": lambda q: q < v, r"\leqslant": lambda q: q <= v}[op]
            z = [(x, p) for x, p in zip(xs, ps) if ok(x)]
            P = sum((p for _, p in z), sp.Integer(0))
            its.append(("text", f"**حساب** $P({name}{op} {num(v)})$: " + ("نجمع احتمالات القيم " + "، ".join(f"${num(x)}$" for x, _ in z) + ":" if z else "لا توجد قيمة تحقق الشرط:")))
            its.append(("result", chain(f"P({name}{op} {num(v)})", "+".join(num(p) for _, p in z) if len(z) > 1 else "", num(P))))
            tiles.append(("result", f"P({name}{op} {num(v)})={num(P)}"))
    return E, its, tiles


# ------------------------------------------------------------------ page 1: one urn
def make_urn(kind, fields, numbered):
    """fields = {colour: text}; '' = a single list of numbers without colour"""
    atoms = {}
    for c, t in fields.items():
        if numbered:
            for b in balls(t):
                atoms[(c or None, b)] = atoms.get((c or None, b), 0) + 1
        else:
            n = count(t)
            if n != 0:
                atoms[(c, None)] = n
    u = Urn(kind, atoms)
    if not u.atoms:
        raise Bad(f"اكتب عدد {_sexes(u)} أولًا." if kind in PEOPLE else "اكتب محتوى الكيس أولًا.")
    if not u.sym and u.total > 60:
        raise Bad("عدد العناصر كبير: 60 على الأكثر.")
    return u


def _sexes(u):
    return "الرجال والنساء" if u.kind == "people" else "الذكور والإناث"


def picture(u, title="", lab="محتوى الكيس", k=0, how="sim"):
    """the urn with its balls ; men and women: the group, then an example of the committee of k members"""
    if u.kind in PEOPLE:
        g = []
        for c in u.cols:
            n = u.n([a for a in u.atoms if a[0] == c])
            g += [(c, "")] * n if is_int(n) else [(c, str(n).replace(" ", ""))]
        return D.people(g, k, TASKS[:k] if how != "sim" else None, title, "المجموعة" if u.sym or title else "المجموعة: " + noun(u.kind, u.total).replace("$", ""), f"مثال عن لجنة من {noun(u.kind, k)}".replace("$", "") if k > 1 else "")
    b = []
    if u.sym:
        for c in u.cols:
            n = u.n([a for a in u.atoms if a[0] == c])
            b += [(COLOURS[c][1], "")] * n if is_int(n) else [(COLOURS[c][1], str(n).replace(" ", ""))] * 1
    else:
        for (c, m), n in u.atoms.items():
            b += [(COLOURS[c][1] if c else "#5CC8E6", "" if m is None else str(m))] * n
    return D.urn(b, lab, title)


def content(u):
    """the table of the urn"""
    if u.cols and not u.nums:
        return [["الصنف"] + [LABEL[c] for c in u.cols] + ["المجموع"], ["العدد"] + [f"${num(u.n([a for a in u.atoms if a[0] == c]))}$" for c in u.cols] + [f"${num(u.total)}$"]]
    if not u.cols:
        return [["الرقم"] + [f"${num(m)}$" for m in u.nums] + ["المجموع"], ["العدد"] + [f"${u.n([a for a in u.atoms if a[1] == m])}$" for m in u.nums] + [f"${u.total}$"]]
    rows = [["الرقم"] + [f"${num(m)}$" for m in u.nums] + ["المجموع"]]
    for c in u.cols:
        rows.append([LABEL[c]] + [f"${u.atoms.get((c, m), 0)}$" for m in u.nums] + [f"${u.n([a for a in u.atoms if a[0] == c])}$"])
    return rows + [["المجموع"] + [f"${u.n([a for a in u.atoms if a[1] == m])}$" for m in u.nums] + [f"${u.total}$"]]


def cases(d):
    """how many draws"""
    u, k = d.u, d.k
    T = num(u.total)
    one = KINDS[u.kind][0][0]
    what = noun(u.kind, k)
    ppl = u.kind in PEOPLE
    many = KINDS[u.kind][0]
    if d.how == "sim" or k == 1:
        its = [("text", f"أعضاء اللجنة لهم نفس الدور: الترتيب غير مهم ولا تكرار، فكل لجنة **توفيقة** من {what} من بين ${T}$." if ppl and k > 1 else f"نختار {many[3]} واحدًا من بين ${T}$، والنتائج متساوية الاحتمال." if ppl else f"السحب في آن واحد: الترتيب غير مهم ولا تكرار، فكل نتيجة **توفيقة** من {_els(k)} من بين ${T}$." if k > 1 else f"نسحب {what}{one_only(u.kind)} من بين ${T}$، والنتائج متساوية الاحتمال.")]
        if u.sym:
            its.append(("math", chain(r"\mathrm{card}\,\Omega", f"C_{{{T}}}^{{{k}}}", num(d.card))))
        elif k > 1:
            its.append(("math", chain(r"\mathrm{card}\,\Omega", f"C_{{{T}}}^{{{k}}}", frac(r"\times ".join(str(u.total - i) for i in range(k)), r"\times ".join(str(i) for i in range(k, 0, -1))), num(d.card))))
        else:
            its.append(("math", rf"\mathrm{{card}}\,\Omega={T}"))
    elif d.how == "seq":
        its = [("text", f"لكل عضو مهمة مختلفة ({'، '.join(TASKS[:k])}): الترتيب مهم، ولا يأخذ الواحد أكثر من مهمة، فكل لجنة **ترتيبة** من {what} من بين ${T}$." if ppl else f"السحب على التوالي دون إرجاع: الترتيب مهم ولا تكرار، فكل نتيجة **ترتيبة** من {_els(k)} من بين ${T}$."),
               ("math", chain(r"\mathrm{card}\,\Omega", f"A_{{{T}}}^{{{k}}}", r"\times ".join(str(u.total - i) for i in range(k)) if not u.sym else "", num(d.card)))]
    else:
        its = [("text", f"يمكن للواحد أن يأخذ أكثر من مهمة: الترتيب مهم والتكرار ممكن، فكل توزيع للمهام **قائمة** من ${k}$ عناصر مأخوذة من ${T}$." if ppl else f"السحب على التوالي مع الإرجاع: الترتيب مهم والتكرار ممكن، فكل نتيجة **قائمة** من ${k}$ عناصر مأخوذة من ${T}$."),
               ("math", chain(r"\mathrm{card}\,\Omega", f"{par(u.total)}^{{{k}}}", num(d.card)))]
    return its


def analyse_urn(u, k, how, evs=(), var=None, pair=None, ab=None, cond=None, target=None, tree=None):
    """tree: branches of the tree (tree_options), None = chosen here, "no" ; evs: specs of A, B, C ; var: spec of X ; pair: indices of the two events to combine ; target: P(first event) = value, to find n"""
    if k == 1:
        how = "sim"
    d = Draw(u, k, how)
    ppl = u.kind in PEOPLE
    free = [("المجموعة واللجنة" if ppl and k > 1 else "التجربة", [("svg", picture(u, k=k, how=how)), ("tabler", content(u)), ("text", committee(u.kind, k, how) + (". كل اللجان لها نفس الاحتمال." if k > 1 else ". كل الأفراد لهم نفس الاحتمال.") if ppl else f"نسحب عشوائيًا {noun(u.kind, k)}{'' if k == 1 else ' ' + HOW[how]}. العناصر متماثلة، فالنتائج متساوية الاحتمال.")])]
    full, tiles, P = [("عدد اللجان الممكنة" if ppl and k > 1 else "عدد الحالات الممكنة", cases(d))], [], []
    E = [event(u, k, s, how) for s in evs]
    tr = seq_tree(d, E, var, tree)
    if tr:
        full.insert(0, ("شجرة الاحتمالات", tr["items"]))
    for i, e in enumerate(E):
        p, its = prob_of(d, e, NAMES[i])
        P.append(p)
        full.append((f"الحادثة ${NAMES[i]}$: «{_got(e.text)}»", its))
        tiles.append(("result", f"P({NAMES[i]})={num(p)}" + ("" if u.sym or p.is_Integer else rf"{approx(p)}")))
    if u.sym:
        if target is not None:
            if not E:
                raise Bad("اختر الحادثة التي أُعطي احتمالها.")
            s, t = find_n(P[0], target, k, u)
            full.append((f"تعيين $n$ حتى يكون $P(A)={num(target)}$", s))
            tiles.append(t)
    elif len(E) > 1:
        i, j = pair or (0, 1)
        a, b = NAMES[i], NAMES[j]
        pj, its = joint(d, E[i], E[j], a, b)
        full.append((f"الحادثة ${a}\\cap {b}$", its))
        s, t = relations(P[i], P[j], pj, a, b)
        full.append((f"العلاقة بين ${a}$ و ${b}$", s))
        tiles += [("result", rf"P({a}\cap {b})={num(pj)}")] + t
    if var:
        L, hint = law(d, var)
        s, t = _law_section(d, var, L, hint, ab, cond)
        full += s
        tiles += t
    h = rf"\mathrm{{card}}\,\Omega={num(d.card)}"
    return {"free": free, "full": full, "head": h, "tiles": tiles, "P": P, "lock": [("شجرة الاحتمالات", [("svg", tr["blank"]), ("text", "تُكتب الاحتمالات على الفروع والنتائج في آخرها في الحل الكامل.")])] if tr else [], "tree": tr}


def _law_section(d, var, L, hint, ab, cond):
    u = d.u
    xs = list(L)
    ps = [d.p(L[v]) for v in xs]
    its = [("text", "قيم المتغير العشوائي: $X(\\Omega)=\\{" + r";\ ".join(num(v) for v in xs) + "\\}$")]
    for v in xs:
        h = (hint[0], hint[1], v) if isinstance(hint, tuple) else hint
        T = L[v]
        if len(T) <= 6:
            its.append(("text", f"**$X={num(v)}$**: " + _do(u) + " " + " أو ".join(d.words(t, h) for t in T)))
        its.append(("math", _pchain(f"X={num(v)}", d, T)))
    common = None if u.sym else int(d.card)
    sec = [(f"قانون احتمال المتغير العشوائي $X$", its)]
    t = [("text", "نلخّص القانون في جدول:")] + law_table(xs, ps, common=common if common and common < 10000 else None)
    if not u.sym:
        t.append(("text", "تحقق: $" + "+".join(num(p * common) for p in ps) + f"={common}$ أي المجموع يساوي $1$ ✓"))
    E, m, tiles = moments(xs, ps, common=common, ab=ab, cond=cond)
    return sec + [("جدول القانون", t), ("الأمل الرياضياتي والتباين" if not u.sym else "الأمل الرياضياتي", m)], tiles


def _plain(v):
    v = sp.sympify(v)
    return ("−" if v < 0 else "") + (f"{abs(v.p)}/{v.q}" if v.q != 1 else str(abs(v)))


def tree_options(u, k, how):
    """what the branches of the tree may be: [(spec, text)], at most 27 paths"""
    if u.sym or not 2 <= k <= 4:
        return []
    ball = u.kind in ("ball", "card")
    out = []
    if len(u.cols) > 1:
        out.append((("col",), "الألوان" if ball else " / ".join(COLOURS[c][2][0] for c in u.cols) if u.kind in PEOPLE else "الأصناف"))
        if len(u.cols) > 2:
            out += [(("one", c), f"{COLOURS[c][2][0]} / غير {COLOURS[c][2][0]}") for c in u.cols]
    if len(u.nums) > 1:
        out.append((("num",), "الأرقام"))
        if all(m.is_Integer for m in u.nums) and len({int(m) % 2 for m in u.nums}) == 2:
            out.append((("par",), "رقم زوجي / رقم فردي"))
        if len(u.nums) > 2:
            out += [(("nb", m), f"الرقم {_plain(m)} / رقم آخر") for m in u.nums]
    return [(s, t) for s, t in out if len(_tree_classes(u, s)[1]) ** k <= 27]


def _tree_classes(u, spec):
    """-> key, {key: (name on the node, words)}, colours of the nodes"""
    f = spec[0]
    hexa = lambda c: "#7C8B9A" if c == "N" else COLOURS[c][1]
    if f == "col":
        return _col, {c: (COLOURS[c][0], COLOURS[c][2][0]) for c in u.cols}, {COLOURS[c][0]: hexa(c) for c in u.cols}
    if f == "one":
        c = spec[1]
        return _is(lambda a: a[0] == c), {True: (COLOURS[c][0], COLOURS[c][2][0]), False: ("~" + COLOURS[c][0], "غير " + COLOURS[c][2][0])}, {COLOURS[c][0]: hexa(c)}
    if f == "num":
        return _num, {m: (_plain(m), f"الرقم ${num(m)}$") for m in u.nums}, {}
    if f == "par":
        return _is(lambda a: a[1] % 2 == 0), {True: ("P", "رقم زوجي"), False: ("I", "رقم فردي")}, {}
    m = spec[1]
    return _is(lambda a: a[1] == m), {True: (_plain(m), f"الرقم ${num(m)}$"), False: ("~" + _plain(m), f"رقم يختلف عن ${num(m)}$")}, {}


def _single(cl, key):
    """{tree class: value of key} when every class has one value only, otherwise None"""
    out = {}
    for c, at in cl.items():
        v = {key(a) for a in at}
        if len(v) > 1:
            return None
        out[c] = v.pop()
    return out


def _on_tree(cl, e):
    """path -> is the event true? ; None when these branches do not decide it"""
    m = _single(cl, e.key)
    if m is None:
        return None

    def f(path):
        s = [m[c] for c in path]
        return e.order[1](s) if e.order else bool(e.pred({q: s.count(q) for q in set(s)}))
    return f


def _x_on_tree(u, cl, var):
    """path -> value of X ; None when these branches do not decide it"""
    f = var[0]
    if f in ("cnt", "rest"):
        key, g = _is(lambda a: a[0] == var[1]), lambda s: sum(s)
        if f == "rest":
            n = u.n([a for a in u.atoms if a[0] == var[1]])
            g = lambda s: n - sum(s)
    elif f == "ncol":
        key, g = _col, lambda s: len(set(s))
    elif f == "nt":
        test = _NT[var[1]][0] if isinstance(var[1], str) else (lambda m: m == var[1])
        key, g = _is(lambda a: test(a[1])), lambda s: sum(s)
    else:
        key, g = _num, {"sum": sum, "prod": sp.prod, "max": max, "min": min}[f]
    m = _single(cl, key)
    return m and (lambda path: sp.sympify(g([m[c] for c in path])))


def seq_tree(d, E=(), var=None, spec=None):
    """tree of the draws one by one -> {'blank', 'items', 'P'} or None; spec None: the branches that answer most of the questions"""
    u, k = d.u, d.k
    opts = [s for s, _ in tree_options(u, k, d.how)]
    if not opts or spec == "no":
        return None

    def ready(s):
        cl = u.classes(_tree_classes(u, s)[0])
        fs = [_on_tree(cl, e) for e in E]
        return cl, fs, _x_on_tree(u, cl, var) if var else None
    if spec not in opts:
        small = [s for s in opts if len(_tree_classes(u, s)[1]) ** k <= 16] or opts
        score = lambda s: (lambda r: 2 * sum(f is not None for f in r[1]) + (r[2] is not None))(ready(s))
        spec = max(small, key=lambda s: (score(s), -len(_tree_classes(u, s)[1]), -opts.index(s)))
    _, names, cmap = _tree_classes(u, spec)
    cl, fs, fx = ready(spec)
    paths, rep = [], d.how == "rep"

    def go(used, p):
        out = []
        for c in names:
            n, t = u.n(cl[c]) - (0 if rep else used.count(c)), u.total - (0 if rep else len(used))
            if n <= 0:
                continue
            q = used + [c]
            if len(q) == k:
                paths.append((q, p * sp.Rational(n, t)))
            out.append((names[c][0], Fraction(n, t), go(q, p * sp.Rational(n, t)) if len(q) < k else []))
        return out
    nodes = go([], sp.Integer(1))
    marks = [("".join(NAMES[i] for i, f in enumerate(fs) if f and f(q)), _plain(fx(q)) if fx else None) for q, _ in paths]
    its = []
    if d.how == "sim":
        its.append(("text", "الترتيب غير مهم في اللجنة، واحتمالات الحوادث هي نفسها لو اخترنا الأعضاء **واحدًا بعد الآخر**. لذلك نرسم الشجرة على هذا الأساس." if u.kind in PEOPLE else "السحب في آن واحد لا يهتم بالترتيب، واحتمالات الحوادث هي نفسها لو سُحبت العناصر **واحدًا بعد الآخر دون إرجاع**. لذلك نرسم الشجرة على هذا الأساس."))
    its.append(("svg", D.tree(nodes, colours=cmap, marks=marks)))
    end = [q for q, on in (("الحوادث التي يحققها" if sum(1 for f in fs if f) > 1 else "الحادثة إن حققها", any(fs)), ("قيمة $X$", fx)) if on]
    its.append(("text", "أمام كل مسار: احتماله" + "".join("، و" + q for q in end) + "."))
    its.append(("text", "، ".join(f"${n.replace('~', '') if '~' not in n else chr(92) + 'overline{' + n[1:] + '}'}$: {w}" for n, w in names.values()) + "."))
    its.append(("text", ("الاحتمالات نفسها عند كل مهمة، لأن الواحد يمكن أن يأخذ أكثر من مهمة." if rep else "بعد كل اختيار ينقص العدد الكلي بواحد، وينقص عدد الجنس المختار بواحد.") if u.kind in PEOPLE else "السحب بالإرجاع: الاحتمالات نفسها عند كل سحب." if rep else "بعد كل سحب ينقص العدد الكلي بواحد، وينقص عدد الصنف المسحوب بواحد."))
    its.append(("text", "احتمال المسار هو **جداء** الاحتمالات المكتوبة على فروعه، واحتمال الحادثة هو **مجموع** احتمالات مساراتها:"))
    P, miss = {}, []
    for i, f in enumerate(fs):
        if not f:
            miss.append(NAMES[i])
            continue
        ps = [p for q, p in paths if f(q)]
        P[NAMES[i]] = sum(ps, sp.Integer(0))
        its.append(("result", chain(f"P({NAMES[i]})", _path_sum(ps), num(P[NAMES[i]]))))
    if fx:
        L = {}
        for q, p in paths:
            L.setdefault(fx(q), []).append(p)
        for v in sorted(L):
            P["X", v] = sum(L[v])
    elif var:
        miss.append("X")
    if not any(f for f in fs):
        its.pop()
    if miss:
        def all_of(o):
            _, g, x = ready(o)
            return all(g) and (x is not None or not var)
        better = next((t for o, t in tree_options(u, k, d.how) if all_of(o)), None)
        its.append(("text", "على هذه الفروع لا يظهر " + " و ".join(f"${m}$" for m in miss) + ". " + (f"لإظهار كل الأسئلة اختر «{better}» من قائمة «ماذا نكتب على الفروع؟»." if better else "الحساب بالعدّ في الأسفل.")))
    empty = lambda b: [(n, None, empty(ch)) for n, _, ch in b]
    return {"blank": D.tree(empty(nodes), blank=True, colours=cmap), "items": its, "P": P, "paths": paths, "spec": spec}


def _path_sum(ps):
    """equal paths together: 3×4/35 + 1/35"""
    n = {}
    for p in ps:
        n[p] = n.get(p, 0) + 1
    return "+".join((rf"{r}\times " if r > 1 else "") + num(p) for p, r in n.items()) if len(ps) > 1 else ""


def relations(pa, pb, pj, a, b):
    """union, conditional probabilities, independence"""
    its, tiles = [], []
    pu = pa + pb - pj
    its += [("math", chain(rf"P({a}\cup {b})", rf"P({a})+P({b})-P({a}\cap {b})", f"{num(pa)}+{num(pb)}-{num(pj)}", num(pu))), ("result", rf"P({a}\cup {b})={num(pu)}")]
    for x, y, px in ((a, b, pa), (b, a, pb)):
        if px:
            its.append(("math", chain(f"P_{{{x}}}({y})", rf"\frac{{P({a}\cap {b})}}{{P({x})}}", r"\dfrac{%s}{%s}" % (num(pj), num(px)), num(pj / px))))
            tiles.append(("result", f"P_{{{x}}}({y})={num(pj / px)}"))
    its.append(("text", "**الاستقلال:**"))
    its.append(("math", chain(rf"P({a})\times P({b})", rf"{num(pa)}\times {num(pb)}", num(pa * pb))))
    its.append(("ok", f"$P({a})\\times P({b}){'=' if pa * pb == pj else chr(92) + 'neq '}P({a}\\cap {b})$ إذن الحادثتان ${a}$ و ${b}$ {'مستقلتان' if pa * pb == pj else 'غير مستقلتين'}."))
    return its, [("result", rf"P({a}\cup {b})={num(pu)}")] + tiles


def find_n(p, v, k, u):
    """natural n with p(n) = v"""
    if not sp.sympify(p).has(N):
        raise Bad("احتمال هذه الحادثة لا يتعلق بالعدد $n$.")
    a, b = sp.fraction(sp.cancel(p))
    eq = sp.Poly(sp.expand(a * v.q - b * v.p), N)
    if eq.LC() < 0:
        eq = -eq
    eq = eq.primitive()[1]
    its = [("text", f"لدينا $P(A)={num(p)}$، ونضع:"), ("math", f"{num(p)}={num(v)}"), ("text", "بالجداء المتصالب والتبسيط نجد:"), ("math", f"{sp.latex(eq.as_expr(), order='lex')}=0")]
    rts = []
    if eq.degree() == 2:
        A, B, C = eq.all_coeffs()
        D_ = B ** 2 - 4 * A * C
        its.append(("math", chain(r"\Delta", rf"{par(B)}^2-4\times {par(A)}\times {par(C)}", num(D_))))
        if D_ >= 0:
            rts = sorted(set(sp.roots(eq, N)))
            rts = sorted({(-B - sp.sqrt(D_)) / (2 * A), (-B + sp.sqrt(D_)) / (2 * A)})
            its.append(("math", r",\quad ".join(f"n_{i + 1}={num(r)}" if r.is_Rational else rf"n_{i + 1}{approx(r, 2)}" for i, r in enumerate(rts))))
    else:
        rts = [r for r in sp.real_roots(eq)]
        its.append(("math", r",\quad ".join(f"n={num(r)}" if r.is_Rational else rf"n{approx(r, 2)}" for r in sorted(set(rts)))))
    least = [c for c in u.atoms.values()]
    good = [r for r in set(rts) if r.is_Integer and all(not sp.sympify(c).has(N) or sp.sympify(c).subs(N, r) >= 0 for c in least) and u.total.subs(N, r) >= k and sp.cancel(p).subs(N, r) == v and r >= 0]
    if good:
        bad = [r for r in set(rts) if r not in good]
        if bad:
            its.append(("text", "القيمة " + " و ".join(f"${num(r) if r.is_Rational else dec(r, 2)}$" for r in bad) + " مرفوضة لأن $n$ عدد طبيعي ملائم للتجربة."))
        t = r"\ \text{,}\ ".join(f"n={num(r)}" for r in sorted(good)).replace(r"\text{,}", ";")
        its.append(("result", t))
        return its, ("result", t)
    its.append(("ok", "لا يوجد عدد طبيعي $n$ يحقق الشرط."))
    return its, ("ok", "لا توجد قيمة للعدد $n$")


# ------------------------------------------------------------------ page 2: two or three urns (die, card, first ball)
class Branch:
    def __init__(self, name, p, urn, k, how, first=None):
        self.name, self.p, self.u, self.k, self.how, self.first = name, p, urn, k, "sim" if k == 1 else how, first
        self.d = Draw(urn, k, self.how)
        self.K = k + (1 if first else 0)

    def comps(self):
        """[(term, {colour: r}, probability)] with the first ball counted"""
        out = []
        for t, c in _comps(self.d, _col):
            c = dict(c)
            if self.first:
                c[self.first] = c.get(self.first, 0) + 1
            out.append((t, c, sp.Rational(self.d.val(t), self.d.card)))
        return out


def _all_cols(bs):
    cs = {c for b in bs for c in b.u.cols} | {b.first for b in bs if b.first}
    return [c for c in COLOURS if c in cs]


def outcomes(bs):
    """the second level of the tree: [(name on the node, text, pred(comp, K))]"""
    cols = _all_cols(bs)
    ks = {b.k for b in bs}
    only = lambda c: {q: r for q, r in c.items() if r}
    if len(ks) == 1:
        k = ks.pop()
        seen = []
        for b in bs:
            for t, c in _comps(b.d, _col):
                q = tuple(c.get(x, 0) for x in cols)
                if q not in seen:
                    seen.append(q)
        if len(seen) <= (4 if len(bs) == 2 else 3) or k == 1:
            seen.sort(reverse=True)
            kind = bs[0].u.kind
            return [("".join(COLOURS[c][0] * r for c, r in zip(cols, q)), " و".join(group(kind, c, r) for c, r in zip(cols, q) if r), (lambda c, q=q: tuple(c.get(x, 0) for x in cols) == q)) for q in seen], True
    out = []
    for c in cols:
        if any(b.u.n([a for a in b.u.atoms if a[0] == c]) >= b.k or b.how == "rep" and c in b.u.cols for b in bs):
            out.append((lambda q, c=c: set(only(q)) == {c}, f"{KINDS[bs[0].u.kind][0][2]} {COLOURS[c][2][2] if c not in NOUN_GROUPS else ''} فقط".replace("  ", " ") if c not in NOUN_GROUPS else COLOURS[c][2][2] + " فقط"))
    if any(b.k > 1 and len(b.u.cols) > 1 for b in bs):
        out.append((lambda q: len(only(q)) > 1, f"{KINDS[bs[0].u.kind][0][2]} ليست كلها من نفس اللون" if bs[0].u.kind in ("ball", "card") else {"people": "رجال ونساء معًا", "pupils": "ذكور وإناث معًا"}.get(bs[0].u.kind, "أصناف مختلفة")))
    return [(NAMES[i], t, f) for i, (f, t) in enumerate(out)], False


def tree_specs(bs):
    """events one may ask about the whole experiment"""
    K = max(b.K for b in bs)
    cols = _all_cols(bs)
    u = Urn(bs[0].u.kind, {(c, None): 9 for c in cols})
    S = specs(u, K, "sim").get("c", [])
    if len({b.K for b in bs}) > 1:
        S = [s for s in S if s[0] == "same" or s[0] == "notsame" or s[0] == "cnt" and (s[2] == "ge" and s[3] == 1 or s[3] == 0)]
    return S, u, K


def analyse_tree(bs, evs=(), var=None, ab=None, cond=None, tree=True):
    """tree=False: the same solution written without any tree"""
    if len(bs) < 2:
        raise Bad("اكتب محتوى كيسين أو مجموعتين على الأقل.")
    s = sum(b.p for b in bs)
    if s != 1:
        raise Bad(f"مجموع الاحتمالات ${"+".join(f"P({b.name})" for b in bs)}$ يجب أن يساوي $1$، وهو هنا ${num(s)}$.")
    cols = _all_cols(bs)
    O, same = outcomes(bs)
    used = {b.name for b in bs}
    data = {}
    for b in bs:
        for o in O:
            T = [t for t, c in _comps(b.d, _col) if o[2](c)]
            data[b.name, o[0]] = (sp.Rational(b.d.count(T), b.d.card), T)
    hexs = {c: COLOURS[c][1] for c in cols}
    nodes = lambda blank: [(b.name, F(b.p), [(o[0], None if blank else F(data[b.name, o[0]][0]), []) for o in O if data[b.name, o[0]][0] != 0]) for b in bs]
    cmap = {COLOURS[c][0]: (COLOURS[c][1] if c != "N" else "#7C8B9A") for c in cols}
    free = [("التجربة", [("svg2", pictures(bs))] + [("text", f"• {_bl(b)}: الاحتمال ${num(b.p)}$، ثم " + _then(b) + "." if b.u.kind in PEOPLE else f"• {_bl(b)}: الاحتمال ${num(b.p)}$، ثم نسحب {noun(b.u.kind, b.k)}" + (f" {HOW[b.how]}" if b.k > 1 else "") + ".") for b in bs])]
    lock = [("شجرة الاحتمالات", [("svg", D.tree(nodes(True), blank=True, colours=cmap)), ("text", "تُكتب الاحتمالات على كل الفروع والنتائج في آخرها في الحل الكامل.")])] if tree else []
    full = []
    for b in bs:
        its = [("math", _card_line(b))]
        for o in O:
            p, T = data[b.name, o[0]]
            if p == 0:
                continue
            c = b.d.count(T)
            up = "+".join(b.d.tex(t) for t in T)
            ct = b.d.tex(((frozenset(b.u.atoms), b.k),))
            its.append(("math", chain(f"P_{{{b.name}}}({o[0]})", frac(up, ct) if b.k > 1 and width(up) < 22 else "", frac(num(c), num(b.d.card)), num(p))))
        full.append((f"الاحتمالات على فروع ${b.name}$" if tree else f"الاحتمالات الشرطية علمًا أن ${b.name}$ محققة", its))
    leg = [("text", f"• ${o[0]}$: {'اختيار ' if bs[0].u.kind in PEOPLE else ''}{o[1]}") for o in O]
    ti = len(full)
    if not tree:
        full.insert(0, ("رموز النتائج", leg))
    full += [] if not tree else [("الشجرة كاملة", [None] + leg + [("text", "مجموع احتمالات الفروع الخارجة من عقدة واحدة يساوي $1$، واحتمال المسار هو جداء احتمالات فروعه.")])]
    tiles = []
    its = [("text", "حسب دستور الاحتمالات الكلية:")]
    tot = {}
    for o in O:
        z = [(b, data[b.name, o[0]][0]) for b in bs if data[b.name, o[0]][0] != 0]
        p = sum((b.p * q for b, q in z), sp.Integer(0))
        tot[o[0]] = p
        its.append(("math", chain(f"P({o[0]})", "+".join(rf"P({b.name})\times P_{{{b.name}}}({o[0]})" for b, _ in z) if len(z) > 1 else "", "+".join(rf"{num(b.p)}\times {num(q)}" for b, q in z), num(p))))
        tiles.append(("result", f"P({o[0]})={num(p)}"))
    its.append(("text", "تحقق: $" + "+".join(num(p) for p in tot.values()) + "=1$ ✓"))
    full.append(("الاحتمالات الكلية", its))
    its = [("text", "علمًا أن النتيجة تحققت، ما احتمال أن تكون من كل فرع؟" if tree else "نطبّق تعريف الاحتمال الشرطي:")]
    for o in O:
        for b in bs[:1] if len(bs) == 2 else bs:
            q = data[b.name, o[0]][0]
            its.append(("math", chain(f"P_{{{o[0]}}}({b.name})", rf"\frac{{P({b.name}\cap {o[0]})}}{{P({o[0]})}}", r"\dfrac{%s}{%s}" % (num(b.p * q), num(tot[o[0]])), num(b.p * q / tot[o[0]]))))
    if len(bs) == 2:
        its.append(("text", f"والاحتمال الآخر هو المتمّم، فمن أجل كل نتيجة $E$: $P_E({bs[1].name})=1-P_E({bs[0].name})$."))
    full.append(("الاحتمال الشرطي (قلب الشجرة)" if tree else "الاحتمال الشرطي", its))
    # extra events
    S, U, K = tree_specs(bs)
    free_names = [x for x in "EFGHMT" if x not in used and x not in tot]
    EV = []
    for i, s in enumerate(evs):
        nm = free_names[i]
        e = event(U, K, s)
        its, parts = [], []
        for b in bs:
            eb = event(Urn(b.u.kind, {(c, None): 9 for c in cols}), b.K, s)
            T = [(t, c) for t, c, _ in b.comps() if eb.pred(_key(eb, c))]
            q = sum((sp.Rational(b.d.val(t), b.d.card) for t, _ in T), sp.Integer(0))
            parts.append((b, q))
            its.append(("text", f"• في ${b.name}$: {_do(b.u)} " + (" أو ".join(b.d.words(t) for t, _ in T) if len(T) <= 4 else f"${len(T)}$ حالات ملائمة") + f": $P_{{{b.name}}}({nm})={num(q)}$" if T else f"• في ${b.name}$: لا توجد حالة ملائمة، $P_{{{b.name}}}({nm})=0$"))
        p = sum((b.p * q for b, q in parts), sp.Integer(0))
        EV.append(p)
        its.append(("result", chain(f"P({nm})", "+".join(rf"{num(b.p)}\times {num(q)}" for b, q in parts if q) or "0", num(p))))
        tiles.append(("result", f"P({nm})={num(p)}"))
        if p:
            b, q = parts[0]
            its.append(("math", chain(f"P_{{{nm}}}({b.name})", rf"\frac{{P({b.name}\cap {nm})}}{{P({nm})}}", r"\dfrac{%s}{%s}" % (num(b.p * q), num(p)), num(b.p * q / p))))
        full.append((f"الحادثة ${nm}$: «{_got(e.text)}»", its))
    X = None
    g = None
    if var:
        g = (lambda c: sp.Integer(c.get(var[1], 0))) if var[0] == "cnt" else (lambda c: sp.Integer(sum(1 for r in c.values() if r)))
        L = {}
        for b in bs:
            for t, c, q in b.comps():
                L.setdefault(g(c), {}).setdefault(b.name, []).append((t, q))
        xs = sorted(L)
        its, ps = [("text", "قيم المتغير العشوائي: $X(\\Omega)=\\{" + r";\ ".join(num(v) for v in xs) + "\\}$")], []
        for v in xs:
            z = [(b, sum(q for _, q in L[v][b.name])) for b in bs if b.name in L[v]]
            p = sum((b.p * q for b, q in z), sp.Integer(0))
            ps.append(p)
            its.append(("math", chain(f"P(X={num(v)})", "+".join(rf"{num(b.p)}\times {num(q)}" for b, q in z), num(p))))
        full.append(("قانون احتمال $X$: " + tree_var_text(bs[0].u.kind, var), its))
        com = int(sp.ilcm(1, *[p.q for p in ps]))
        t = law_table(xs, ps, common=com if com < 10000 else None) + [("text", "تحقق: المجموع يساوي $1$ ✓")]
        E, m, tl = moments(xs, ps, common=com, ab=ab, cond=cond)
        full += [("جدول القانون", t), ("الأمل الرياضياتي والتباين", m)]
        tiles += tl
        X = dict(zip(xs, ps))
    marks = []
    for b in bs:
        for o in O:
            C = [c for t, c, _ in b.comps() if o[2](dict(c, **{b.first: c[b.first] - 1}) if b.first else c)]
            if not C:
                continue
            ok = ""
            for i, s in enumerate(evs):
                eb = event(Urn(b.u.kind, {(c, None): 9 for c in cols}), b.K, s)
                v = {bool(eb.pred(_key(eb, {q: r for q, r in c.items() if r}))) for c in C}
                ok += free_names[i] if v == {True} else "?" + free_names[i] if len(v) > 1 else ""
            v = {g(c) for c in C} if g else set()
            marks.append((ok, _plain(v.pop()) if len(v) == 1 else None if not g else "?"))
    bad = {m[0][i + 1] for m in marks for i, q in enumerate(m[0]) if q == "?"}       # an event that a leaf does not decide is not written
    noX = any(m[1] == "?" for m in marks)
    marks = [("".join(c for c in m[0] if c != "?" and c not in bad), None if noX else m[1]) for m in marks]
    sec = full[ti][1] if tree else [None]
    if any(m[0] for m in marks) or any(m[1] is not None for m in marks):
        sec.insert(1, ("text", "أمام كل مسار: احتماله" + ("، والحوادث التي يحققها" if any(m[0] for m in marks) else "") + ("، وقيمة $X$" if any(m[1] is not None for m in marks) else "") + "."))
    sec[0] = ("svg", D.tree(nodes(False), colours=cmap, marks=marks, names="".join(free_names[:len(evs)])))
    return {"marks": marks, "lock": lock, "free": free, "full": full, "head": r",\quad ".join(f"P({b.name})={num(b.p)}" for b in bs), "tiles": tiles, "P": tot, "EV": EV, "X": X}


def _key(e, c):
    """the counter by colour -> the counter by the classes of the event"""
    out = {}
    for col, r in c.items():
        q = e.key((col, None))
        out[q] = out.get(q, 0) + r
    return out


def tree_var_text(kind, var):
    if var[0] == "ncol" and kind in PEOPLE:
        return "عدد الأصناف الممثّلة"
    if var[0] == "ncol":
        return "عدد الألوان المتحصل عليها" if kind in ("ball", "card") else "عدد الأصناف المتحصل عليها"
    c = var[1]
    return "عدد " + ({"H": "الرجال", "F": "النساء", "G": "الذكور", "T": "الإناث"}[c] if c in NOUN_GROUPS else f"{_the(KINDS[kind][0][2])} {_adjmany(c)}")


def pictures(bs):
    """the urns side by side ; for people: each group with an example of its committee"""
    return [picture(b.u, title=_bt(b), k=0 if b.first else b.k, how=b.how) for b in bs]


def _then(b):
    """what is done in the group of this branch"""
    if b.first:
        return "نختار عشوائيًا " + (f"{KINDS[b.u.kind][0][3]} آخر" if b.k == 1 else f"{noun(b.u.kind, b.k)} آخرين")
    return committee(b.u.kind, b.k, b.how, " منها")


def _bt(b):
    return b.name if "_" not in b.name else b.name.replace("_", "")


def _bl(b):
    return f"{'المجموعة' if b.u.kind == 'people' else 'الكيس'} ${b.name}$" if not b.first else f"{'الفرد الأول' if b.u.kind in PEOPLE else 'السحب الأول'} {COLOURS[b.first][2][0]} (${b.name}$)"


def _card_line(b):
    return chain(rf"\mathrm{{card}}\,\Omega_{{{b.name.replace('_', '')}}}", b.d.tex(((frozenset(b.u.atoms), b.k),)) if b.k > 1 else "", num(b.d.card))


# ------------------------------------------------------------------ page 3: a tree given by its numbers ; two events
def analyse_cond(ps, qs, pb=None, tree=True):
    """P(A_i) and P_{A_i}(B), None = not given ; pb = P(B) if it is given ; tree=False: no tree in the solution"""
    n = len(ps)
    names = ["A", "~A"] if n == 2 else [f"A_{i + 1}" for i in range(n)]
    T = {"A": "A", "~A": r"\overline{A}"}
    tx = [T.get(q, q) for q in names]
    find, given = [], (list(ps), list(qs))
    ps, qs = list(ps), list(qs)
    miss = [i for i, p in enumerate(ps) if p is None]
    mq = [i for i, q in enumerate(qs) if q is None]
    if n == 2 and len(miss) == 2 and pb is not None and not mq:
        if qs[0] == qs[1]:
            raise Bad("لا يمكن تعيين $P(A)$ من هذه المعطيات.")
        p = (pb - qs[1]) / (qs[0] - qs[1])
        if not 0 <= p <= 1:
            raise Bad("المعطيات متناقضة: $P(A)$ ليس بين $0$ و $1$.")
        find += [("text", r"نضع $P(A)=p$، فيكون $P(\overline{A})=1-p$، وحسب دستور الاحتمالات الكلية:"), ("math", rf"{num(pb)}=p\times {num(qs[0])}+(1-p)\times {num(qs[1])}"), ("result", f"p=P(A)={num(p)}")]
        ps = [p, 1 - p]
    elif len(miss) == 1:
        i = miss[0]
        ps[i] = 1 - sum(p for p in ps if p is not None)
        if ps[i] < 0:
            raise Bad("مجموع الاحتمالات المعطاة أكبر من $1$.")
        find.append(("math", chain(f"P({tx[i]})", "1-" + (num(ps[1 - i]) if n == 2 else r"\left(" + "+".join(num(p) for j, p in enumerate(ps) if j != i) + r"\right)"), num(ps[i]))))
    elif miss:
        raise Bad(f"اكتب ${"$ و $".join(f"P({t})" for t in tx)}$ (يمكن ترك واحدة فارغة فقط).")
    if sum(ps) != 1:
        raise Bad(f"المجموع ${"+".join(f"P({t})" for t in tx)}$ يجب أن يساوي $1$، وهو هنا ${num(sum(ps))}$.")
    if len(mq) == 1 and pb is not None:
        i = mq[0]
        rest = sum(p * q for j, (p, q) in enumerate(zip(ps, qs)) if j != i)
        if not ps[i] or not 0 <= (pb - rest) / ps[i] <= 1:
            raise Bad("المعطيات متناقضة: احتمال شرطي خارج المجال $[0;1]$.")
        qs[i] = (pb - rest) / ps[i]
        find += [("text", "حسب دستور الاحتمالات الكلية:"), ("math", "P(B)=" + "+".join(rf"P({tx[j]})\times P_{{{tx[j]}}}(B)" for j in range(n)) if n == 2 else r"P(B)=\sum P(A_i)\times P_{A_i}(B)"),
                 ("math", chain(f"P_{{{tx[i]}}}(B)", rf"\frac{{{num(pb)}-{num(rest)}}}{{{num(ps[i])}}}", num(qs[i])))]
    elif mq:
        raise Bad("اكتب الاحتمالات الشرطية، أو اترك واحدة فارغة مع كتابة $P(B)$.")
    P = sum(p * q for p, q in zip(ps, qs))
    if pb is not None and P != pb:
        raise Bad(f"المعطيات متناقضة: دستور الاحتمالات الكلية يعطي $P(B)={num(P)}$.")
    shown = lambda v, g: F(v) if g is not None else None
    g1, g2 = given
    free = [("شجرة الاحتمالات", [("svg", D.tree([(names[i], shown(ps[i], g1[i]), [("B", shown(qs[i], g2[i]), []), ("~B", None, [])]) for i in range(n)], blank=True)),
                                 ("text", "كل فرع عليه نقط هو قيمة مطلوبة.")])]
    if not tree:
        free = [("المعطيات", [("text", "، ".join([f"$P({t})={num(p)}$" for t, p in zip(tx, given[0]) if p is not None] + [f"$P_{{{t}}}(B)={num(q)}$" for t, q in zip(tx, given[1]) if q is not None] + ([f"$P(B)={num(pb)}$"] if pb is not None else [])) + ".")])]
    full = []
    its = find + [("text", "مجموع احتمالات الفروع الخارجة من عقدة واحدة يساوي $1$:" if tree else r"$\overline{B}$ هي الحادثة العكسية للحادثة $B$، إذن:")]
    for i in range(n):
        its.append(("math", chain(rf"P_{{{tx[i]}}}(\overline{{B}})", f"1-{num(qs[i])}", num(1 - qs[i]))))
    full.append(("إكمال الشجرة" if tree else "الاحتمالات الناقصة", its if not tree else its + [("svg", D.tree([(names[i], F(ps[i]), [("B", F(qs[i]), []), ("~B", F(1 - qs[i]), [])]) for i in range(n)]))]))
    its = []
    for i in range(n):
        its.append(("math", chain(rf"P({tx[i]}\cap B)", rf"P({tx[i]})\times P_{{{tx[i]}}}(B)", rf"{num(ps[i])}\times {num(qs[i])}", num(ps[i] * qs[i]))))
    full.append(("احتمال التقاطع", its))
    full.append(("احتمال $B$: دستور الاحتمالات الكلية", [("math", chain("P(B)", "+".join(rf"P({t}\cap B)" for t in tx), "+".join(num(p * q) for p, q in zip(ps, qs)), num(P))), ("result", f"P(B)={num(P)}" + ("" if P.is_Integer else rf"{approx(P)}")),
                                                         ("math", chain(r"P(\overline{B})", "1-P(B)", num(1 - P)))]))
    its, tiles = [], [("result", f"P(B)={num(P)}")]
    if P:
        its.append(("text", "علمًا أن $B$ تحققت:"))
        for i in range(n):
            r = ps[i] * qs[i] / P
            its.append(("math", chain(f"P_B({tx[i]})", rf"\frac{{P({tx[i]}\cap B)}}{{P(B)}}", r"\dfrac{%s}{%s}" % (num(ps[i] * qs[i]), num(P)), num(r))))
            tiles.append(("result", f"P_B({tx[i]})={num(r)}"))
    if P != 1:
        its.append(("text", r"علمًا أن $\overline{B}$ تحققت:"))
        for i in range(n):
            a = ps[i] * (1 - qs[i])
            its.append(("math", chain(rf"P_{{\overline{{B}}}}({tx[i]})", rf"\frac{{P({tx[i]}\cap \overline{{B}})}}{{P(\overline{{B}})}}", r"\dfrac{%s}{%s}" % (num(a), num(1 - P)), num(a / (1 - P)))))
    full.append(("الاحتمال الشرطي (قلب الشجرة)" if tree else "الاحتمال الشرطي", its))
    if n == 2:
        s, t = relations(ps[0], P, ps[0] * qs[0], "A", "B")
        full.append(("الاتحاد والاستقلال", [q for q in s if not (q[0] == "math" and q[1].startswith(("P_", r"\begin{aligned}P_")))]))
        tiles.append(t[0])
    return {"free": free, "full": full, "head": r",\quad ".join(f"P({t})={num(p)}" if g is not None or pb is None else f"P({t})=?" for t, p, g in zip(tx[:1] if n == 2 else tx, ps, g1)), "tiles": tiles, "P": P, "ps": ps, "qs": qs}


def analyse_two(g, indep=False, tree=True):
    """two events: g = {'A','B','I','U','AB','BA'} -> value or None (AB = P_A(B), BA = P_B(A))"""
    v = {k: q for k, q in g.items() if q is not None}
    given = dict(v)
    tx = {"A": "P(A)", "B": "P(B)", "I": r"P(A\cap B)", "U": r"P(A\cup B)", "AB": "P_A(B)", "BA": "P_B(A)"}
    its = []

    def put(k, q, *rhs):
        q = sp.nsimplify(q)
        if not 0 <= q <= 1:
            raise Bad(f"المعطيات متناقضة: نجد ${tx[k]}={num(q)}$.")
        v[k] = q
        its.append(("math", chain(tx[k], *rhs, num(q))))
    for _ in range(8):
        n0 = len(v)
        has = lambda *a: all(k in v for k in a)
        if indep:
            if has("A", "B") and "I" not in v:
                its.append(("text", r"الحادثتان مستقلتان، إذن $P(A\cap B)=P(A)\times P(B)$:"))
                put("I", v["A"] * v["B"], rf"{num(v['A'])}\times {num(v['B'])}")
            for a, b in (("A", "B"), ("B", "A")):
                if has(a, "I") and b not in v and v[a]:
                    its.append(("text", r"الحادثتان مستقلتان، إذن $P(A\cap B)=P(A)\times P(B)$:"))
                    put(b, v["I"] / v[a], rf"\dfrac{{{num(v['I'])}}}{{{num(v[a])}}}")
                if has(a, "U") and b not in v and v[a] != 1:
                    its.append(("text", f"الحادثتان مستقلتان: ${tx['U']}=P(A)+P(B)-P(A)P(B)$، ومنه:"))
                    put(b, (v["U"] - v[a]) / (1 - v[a]), rf"\frac{{P(A\cup B)-P({a})}}{{1-P({a})}}", rf"\dfrac{{{num(v['U'] - v[a])}}}{{{num(1 - v[a])}}}")
                if a + b in v and b not in v:
                    its.append(("text", f"الحادثتان مستقلتان، إذن $P_{{{a}}}({b})=P({b})$:"))
                    put(b, v[a + b])
        for a, b in (("A", "B"), ("B", "A")):
            if has(a, a + b) and "I" not in v:
                put("I", v[a] * v[a + b], rf"P({a})\times P_{a}({b})", rf"{num(v[a])}\times {num(v[a + b])}")
            if has("I", a + b) and a not in v and v[a + b]:
                put(a, v["I"] / v[a + b], rf"\frac{{P(A\cap B)}}{{P_{a}({b})}}", rf"\dfrac{{{num(v['I'])}}}{{{num(v[a + b])}}}")
            if has("U", a, "I") and b not in v:
                put(b, v["U"] - v[a] + v["I"], rf"P(A\cup B)-P({a})+P(A\cap B)", f"{num(v['U'])}-{num(v[a])}+{num(v['I'])}")
        if has("A", "B", "U") and "I" not in v:
            put("I", v["A"] + v["B"] - v["U"], r"P(A)+P(B)-P(A\cup B)", f"{num(v['A'])}+{num(v['B'])}-{num(v['U'])}")
        if has("A", "B", "I") and "U" not in v:
            put("U", v["A"] + v["B"] - v["I"], r"P(A)+P(B)-P(A\cap B)", f"{num(v['A'])}+{num(v['B'])}-{num(v['I'])}")
        for a, b in (("A", "B"), ("B", "A")):
            if has(a, "I") and a + b not in v and v[a]:
                put(a + b, v["I"] / v[a], rf"\frac{{P(A\cap B)}}{{P({a})}}", rf"\dfrac{{{num(v['I'])}}}{{{num(v[a])}}}")
        if len(v) == n0:
            break
    if not all(k in v for k in "ABIU"):
        raise Bad("المعطيات غير كافية. اكتب ثلاث قيم على الأقل، أو قيمتين مع تفعيل «الحادثتان مستقلتان».")
    a, b, i, u = (v[k] for k in "ABIU")
    if a + b - i != u or i > min(a, b) or u > 1 or any(x in v and v[x] * v[x[0]] != i for x in ("AB", "BA")) or indep and a * b != i:
        raise Bad("المعطيات متناقضة: راجع القيم.")
    none = {k: (F(v[k]) if k in given else None) for k in "ABIU"}
    reg = lambda full: D.venn(*((F(a - i), F(i), F(b - i), F(1 - u)) if full else (None, none["I"], None, None)))
    free = [("الحادثتان", [("svg", reg(False)), ("text", "المعطيات: " + "، ".join(f"${tx[k]}={num(q)}$" for k, q in given.items()) + ("، والحادثتان مستقلتان." if indep else "."))])]
    full = [("حساب الاحتمالات الناقصة", its or [("text", "كل القيم معطاة.")]), ("مخطط الحادثتين كاملًا", [("svg", reg(True)), ("text", "في كل منطقة احتمالها، ومجموعها يساوي $1$.")])]
    na, nb = r"\overline{A}", r"\overline{B}"
    if tree and 0 < a < 1:
        q1, q2 = i / a, (b - i) / (1 - a)
        sub = lambda q: [(n, F(p), []) for n, p in (("B", q), ("~B", 1 - q)) if p]
        full.append(("شجرة الاحتمالات", [("svg", D.tree([("A", F(a), sub(q1)), ("~A", F(1 - a), sub(q2))])), ("text", f"على الفروع الأولى $P(A)$ و $P({na})$، وعلى الثانية الاحتمالات الشرطية $P_A(B)={num(q1)}$ و $P_{{{na}}}(B)={num(q2)}$."),
                                         ("result", chain("P(B)", r"P(A\cap B)+P(%s\cap B)" % na, f"{num(i)}+{num(b - i)}", num(b)))]))
    full.append(("الحوادث العكسية", [("math", chain(f"P({na})", "1-P(A)", num(1 - a))), ("math", chain(f"P({nb})", "1-P(B)", num(1 - b))), ("math", chain(rf"P(A\cap {nb})", r"P(A)-P(A\cap B)", num(a - i))),
                                     ("math", chain(rf"P({na}\cap B)", r"P(B)-P(A\cap B)", num(b - i))), ("math", chain(rf"P({na}\cap {nb})", r"1-P(A\cup B)", num(1 - u)))]
                 + ([("math", chain(f"P_{{{na}}}(B)", rf"\frac{{P({na}\cap B)}}{{P({na})}}", num((b - i) / (1 - a))))] if a != 1 else [])))
    s, t = relations(a, b, i, "A", "B")
    if not indep:
        full.append(("الاستقلال", s[-2:]))
    return {"free": free, "full": full, "head": r",\quad ".join(f"{tx[k]}={num(q)}" for k, q in list(given.items())[:2]), "tiles": [("result", f"{tx[k]}={num(v[k])}") for k in tx if k in v and k not in given], "v": v}


# ------------------------------------------------------------------ page 4: a law given by its table
def analyse_law(xt, pt, ab=None, cond=None, fair=False):
    """lists of texts; the letter a (alpha) may stand in the probabilities or in the values"""
    split = lambda t: [w for w in t.replace("؛", " ").replace(";", " ").replace("|", " ").split() if w]
    xs, ps = [value(w, "x_i", True) for w in split(xt)], [value(w, "p_i", True) for w in split(pt)]
    if len(xs) != len(ps):
        raise Bad(f"عدد القيم ${len(xs)}$ وعدد الاحتمالات ${len(ps)}$: يجب أن يتساويا (افصل بينها بفراغ).")
    if len(xs) < 2:
        raise Bad("اكتب قيمتين على الأقل وبينهما فراغ.")
    if len(set(xs)) != len(xs):
        raise Bad("القيم $x_i$ يجب أن تكون مختلفة.")
    free = [("المعطيات", law_table(xs, ps))]
    full, tiles, al = [], [], None
    S = sp.expand(sum(ps))
    if S.has(AL):
        its = [("text", "مجموع الاحتمالات يساوي $1$:"), ("math", chain("", "+".join(num(p) for p in ps)).lstrip("=") + "=1" if len(ps) < 4 else f"{num(S)}=1")]
        c, d = S.coeff(AL, 1), S.coeff(AL, 0)
        if sp.degree(S, AL) == 1:
            al = (1 - d) / c
            its.append(("math", f"{num(S)}=1" if len(ps) < 4 else rf"{num(c * AL)}={num(1 - d)}"))
        else:
            r = [q for q in sp.solve(S - 1, AL) if q.is_real and all(0 <= p.subs(AL, q) <= 1 for p in ps)]
            if len(r) != 1:
                raise Bad(r"لم أجد قيمة وحيدة للعدد $\alpha$.")
            al = r[0]
            its.append(("text", r"نحل المعادلة ونحتفظ بالقيمة التي تجعل كل الاحتمالات بين $0$ و $1$:"))
        ps = [sp.nsimplify(p.subs(AL, al)) for p in ps]
        xs = [sp.nsimplify(x.subs(AL, al)) for x in xs]
        if not all(0 <= p <= 1 for p in ps):
            raise Bad(rf"نجد $\alpha={num(al)}$، وهذا يعطي احتمالًا خارج المجال $[0;1]$: راجع المعطيات.")
        its.append(("result", rf"\alpha={num(al)}"))
        its += [("text", "فيصبح الجدول:")] + law_table(xs, ps)
        full.append((r"تعيين $\alpha$", its))
        tiles.append(("result", rf"\alpha={num(al)}"))
    elif S != 1:
        raise Bad(f"مجموع الاحتمالات ${num(S)}$ ولا يساوي $1$.")
    elif any(p.has(AL) for p in ps):
        raise Bad(r"مجموع الاحتمالات يساوي $1$ مهما كان $\alpha$: المعطيات غير كافية لتعيينه.")
    z = sorted(zip(xs, ps), key=lambda q: float(q[0].subs(AL, 0)))
    xs, ps = [q[0] for q in z], [q[1] for q in z]
    if any(not 0 <= p <= 1 for p in ps):
        raise Bad("كل احتمال محصور بين $0$ و $1$.")
    sym = any(x.has(AL) for x in xs)
    com = int(sp.ilcm(1, *[p.q for p in ps]))
    if sym:
        E = sp.expand(sum(x * p for x, p in zip(xs, ps)))
        its = [("math", chain("E(X)", r"\sum x_i\,P(X=x_i)", "+".join((rf"\left({num(x)}\right)" if x.is_Add or num(x).startswith("-") else num(x)) + r"\times " + num(p) for x, p in zip(xs, ps)), num(E))), ("result", f"E(X)={num(E)}")]
        tiles.append(("result", f"E(X)={num(E)}"))
        if sp.degree(E, AL) == 1:
            r = -E.coeff(AL, 0) / E.coeff(AL, 1)
            its += [("text", "اللعبة **عادلة** إذا وفقط إذا كان $E(X)=0$:"), ("result", rf"\alpha={num(r)}" + ("" if r.is_Integer else rf"{approx(r, 2)}")),
                    ("text", "وتكون **في صالح اللاعب** إذا كان $E(X)>0$، أي:"), ("result", rf"\alpha{'<' if E.coeff(AL, 1) < 0 else '>'}{num(r)}")]
            if E.coeff(AL, 1) < 0 and r > 0 and not r.is_Integer:
                its.append(("ok", rf"أكبر عدد طبيعي ممكن هو $\alpha={sp.floor(r)}$."))
            tiles.append(("result", rf"E(X)=0\ \ :\ \ \alpha={num(r)}"))
        full.append((r"الأمل الرياضياتي بدلالة $\alpha$", its))
    else:
        E, m, t = moments(xs, ps, common=com, ab=ab, cond=cond)
        full.append(("الأمل الرياضياتي والتباين", m))
        if E == 0:
            full[-1][1].append(("ok", "$E(X)=0$: لو كانت لعبة لكانت عادلة."))
        tiles += t
    return {"free": free, "full": full, "head": r"X(\Omega)=\{" + r";\ ".join(num(x) for x in xs) + r"\}", "tiles": tiles, "al": al, "xs": xs, "ps": ps}


# ------------------------------------------------------------------ page 5: counting
def analyse_count(n, p):
    if not 1 <= n <= 60 or not 1 <= p <= 12:
        raise Bad("اختر $n$ من 1 إلى 60، و $p$ من 1 إلى 12.")
    A = factorial(n) // factorial(n - p) if p <= n else 0
    C = comb(n, p)
    free = [("متى نستعمل كل طريقة؟", [("tabler", [["", "الترتيب مهم", "التكرار ممكن"], ["قائمة", "نعم", "نعم"], ["ترتيبة", "نعم", "لا"], ["توفيقة", "لا", "لا"]]),
                                        ("text", "• سحب **على التوالي مع الإرجاع**: قوائم."), ("text", "• سحب **على التوالي دون إرجاع**، أو لجنة بمهام مختلفة (رئيس، نائب): ترتيبات."), ("text", "• سحب **في آن واحد**، أو لجنة دون مهام: توفيقات.")])]
    prod = r"\times ".join(str(n - i) for i in range(p)) if p <= 5 else r"\times ".join(str(n - i) for i in range(2)) + r"\times \ldots\times " + str(n - p + 1)
    full = [(f"القوائم: ${p}$ عناصر من ${n}$ مع التكرار", [("text", f"لكل موضع ${n}$ اختيارات:"), ("result", chain("", f"{n}^{{{p}}}", str(n ** p)).lstrip("=") if n ** p < 10 ** 14 else f"{n}^{{{p}}}")])]
    if p <= n:
        full.append(("الترتيبات: دون تكرار والترتيب مهم", [("math", chain(f"A_{{{n}}}^{{{p}}}", rf"\frac{{{n}!}}{{({n}-{p})!}}", prod if p > 1 else "", str(A))), ("result", f"A_{{{n}}}^{{{p}}}={A}")]))
        down = r"\times ".join(str(i) for i in range(p, 0, -1)) if p <= 5 else f"{p}!"
        full.append(("التوفيقات: دون تكرار والترتيب غير مهم", [("math", chain(f"C_{{{n}}}^{{{p}}}", rf"\frac{{A_{{{n}}}^{{{p}}}}}{{{p}!}}", frac(prod, down) if p > 1 else "", str(C))), ("result", f"C_{{{n}}}^{{{p}}}={C}"),
                                                               ("text", f"خاصية: $C_{{{n}}}^{{{p}}}=C_{{{n}}}^{{{n - p}}}$.")]))
        if n <= 20:
            full.append((f"التبديلات: ترتيب كل العناصر", [("result", f"{n}!={factorial(n)}")]))
    else:
        full.append(("الترتيبات والتوفيقات", [("text", f"غير ممكنة لأن $p={p}$ أكبر من $n={n}$ (لا تكرار).")]))
    return {"free": free, "full": full, "head": rf"n={n},\quad p={p}", "tiles": [("result", f"{n}^{{{p}}}={n ** p}" if n ** p < 10 ** 10 else f"{n}^{{{p}}}")] + ([("result", f"A_{{{n}}}^{{{p}}}={A}"), ("result", f"C_{{{n}}}^{{{p}}}={C}")] if p <= n else []), "v": (n ** p, A, C)}


def analyse_binom(a, b, n):
    """(a + b)^n ; a, b expressions in x"""
    if not 2 <= n <= 8:
        raise Bad("اختر الأس $n$ من 2 إلى 8.")
    x = sp.Symbol("x")
    e = sp.Poly(sp.expand((a + b) ** n), x) if (a + b).has(x) and (a + b).is_polynomial(x) else None
    tex = lambda v: num(v)
    br = lambda v: rf"\left({tex(v)}\right)" if v.is_Add or tex(v).startswith("-") or v.is_Mul or v.is_Pow or (v.is_Rational and v.q != 1) else tex(v)
    rows = [[sp.binomial(i, j) for j in range(i + 1)] for i in range(n + 1)]
    pas = [["$n$"] + [f"${j}$" for j in range(n + 1)]] + [[f"${i}$"] + [f"${c}$" for c in r] + [""] * (n - i) for i, r in enumerate(rows)]
    s = tex(a) + ("+" + tex(b) if not tex(b).startswith("-") else tex(b))
    free = [("مثلث باسكال", [("table", pas), ("text", "كل عدد هو مجموع العدد الذي فوقه والعدد الذي على يساره في السطر السابق.")])]
    T = []
    for k in range(n + 1):
        f = [f"C_{{{n}}}^{{{k}}}"] + ([f"{br(a)}^{{{n - k}}}" if n - k > 1 else br(a)] if n - k else []) + ([f"{br(b)}^{{{k}}}" if k > 1 else br(b)] if k else [])
        T.append((k, r"\,".join(f), sp.expand(sp.binomial(n, k) * a ** (n - k) * b ** k)))
    its = [("text", "دستور ثنائي الحد:"), ("math", chain(f"(a+b)^{{{n}}}", rf"\sum_{{k=0}}^{{{n}}}C_{{{n}}}^{{k}}\,a^{{{n}-k}}\,b^{{k}}")), ("text", f"نضع $a={tex(a)}$ و $b={tex(b)}$:")]
    its += [("math", f"k={k}:\\quad {t}={tex(v)}") for k, t, v in T]
    R = e.as_expr() if e else sp.expand((a + b) ** n)
    rt = sp.latex(R, order="lex")
    res = chain(rf"\left({s}\right)^{{{n}}}", rt)
    return {"free": free, "full": [("النشر", its), ("النتيجة", [("result", res)])], "head": rf"\left({s}\right)^{{{n}}}", "tiles": [("result", res)], "v": R}
