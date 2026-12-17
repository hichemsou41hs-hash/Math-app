# -*- coding: utf-8 -*-
"""PDF of the pages of sequences and antiderivatives: one question for each part of the solution, and every formula is drawn."""
import os
import random
import re
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ["LESSON_TEST"] = "1"            # an error in the words of the exercise is raised, not hidden
import integ as Y  # noqa: E402
import lessonpdf as L  # noqa: E402
import suites as X  # noqa: E402
import suites_engine as S  # noqa: E402

SEQ = [("rec", (X.ASC[e[1]], e[2], 0)) for e in X.EX["rec"]] + [("exp", (X.ASC[e[1]],)) for e in X.EX["exp"]] + [("pair", (e[2][0], e[2][1], 0, e[2][2])) for e in X.PAIR] + \
      [("sys", (e[3], *e[2], e[4], e[5])) for e in X.SYS] + [("known", a) for a in (("a", 0, "5", None, None, "3", 0), ("g", 1, "12", 4, "96", None, 1), ("g", 2, "12", 4, "48", None, 0), ("a", 3, "5", None, None, "-2", 0))]
INT = [(m, (*e[2], e[3], e[3], False) if m == "area" else (*e[2], None) if m == "prim" else e[2]) for m in Y.EX for e in Y.EX[m]]


def check(M, mode, a):
    """solve, read the exercise again: -> (data, statement)"""
    d = M._solve(mode, a)
    s = d["stmt"]
    assert s, (mode, a)
    lines = [c for k, c in s["text"] if k == "text"] + [x for lead, subs, _ in s["q"] for x in [lead, *subs] if x]
    for t in lines:
        assert t.count("$") % 2 == 0 and "None" not in t and not re.search(r"  |\.\.|،،|«»|: *\.|\$\$", t), t
        assert re.search(r"[.:؛؟]$", t), t
    assert len(s["tags"]) == len(s["sections"])
    names = [t for t, _ in s["sections"]]
    assert all(t in names for t, _ in d["full"]), (mode, a, names)          # nothing of the solution is lost
    asked = [f"{i}-{L.LET[j]}" if len(subs) > 1 else str(i) for i, (_, subs, _) in enumerate(s["q"], 1) for j in range(max(1, len(subs)))]
    tags = list(dict.fromkeys(s["tags"]))
    assert tags == asked, (mode, a, tags, asked)                            # one answer for each question, in the same order
    for k, c in [x for _, its in s["sections"] for x in its] + s["text"]:
        assert k in ("text", "ok", "math", "result", "table", "tabler", "fig"), k
        if k == "fig":
            w, h, els = c
            for e in els:
                for p in (e[1] if e[0] == "p" else ()):
                    assert all(-.5 <= v <= m + .5 for v, m in zip(p[1:3], (w, h))), (mode, a, p, w, h)
    return d, s


@pytest.mark.parametrize("i", range(len(SEQ)))
def test_sequence_examples(i):
    d, s = check(X, *SEQ[i])
    w = "".join(c for k, c in s["text"] if k != "fig")
    if SEQ[i][0] in ("rec", "pair"):
        assert "u_{0}=" in w and "u_{n+1}=" in w


@pytest.mark.parametrize("i", range(len(INT)))
def test_integral_examples(i):
    d, s = check(Y, *INT[i])
    figs = [1 for _, its in s["sections"] for k, _ in its if k == "fig"]
    assert len(figs) == (1 if INT[i][0] == "area" else 0) or INT[i][0] == "int"


def some_sequences(n):
    R = random.Random(23)
    out = []
    while len(out) < n:
        a, b, c = R.choice([2, 3, "1/2", "1/3", "2/3", "-1/2", "3/4"]), R.randint(-4, 5), R.randint(1, 5)
        k = R.randrange(9)
        if k == 0:
            out.append(("rec", (f"{a}x+{b}" if b >= 0 else f"{a}x{b}", str(R.randint(-3, 6)), R.randint(0, 1))))
        elif k == 1:
            p = R.randint(1, 4)
            out.append(("rec", (f"({c + p}x+{R.randint(0, 4)})/(x+{p + 1})", str(R.randint(0, 6)), R.randint(0, 1))))
        elif k == 2:
            out.append(("rec", (f"sqrt({c}x+{R.randint(0, 6)})", str(R.randint(0, 8)), 0)))
        elif k == 3:
            out.append(("rec", (f"{a}x+{c}n-{R.randint(1, 4)}", str(R.randint(0, 4)), 0)))
        elif k == 4:
            out.append(("exp", (R.choice([f"{c}n-{abs(b)}", f"({c}n+1)/(n+{abs(b) + 1})", f"{c}*({a})^n+{abs(b)}", f"n^2-{c}n", f"(-1)^n/{c}", f"ln(n+{c})", f"e^(-{c}n)"]),)))
        elif k == 5:
            p = R.randint(0, 3)
            out.append(("known", ("a", p, str(b), p + R.randint(1, 4), str(b + R.randint(-9, 9)), None, R.randint(0, 1))))
        elif k == 6:
            p, q, r = R.randint(1, 2), R.choice([2, 3, -2]), R.randint(2, 4)
            out.append(("known", ("g", p, str(c), p + r, str(c * q ** r), None, R.randint(0, 1))))
        elif k == 7:
            u, r = R.randint(-5, 9), R.choice([-3, -2, 2, 3, 4])
            out.append(("sys", ("a", f"u_1+u_3={2 * u + 4 * r}", f"u_2*u_4={(u + 2 * r) * (u + 4 * r)}", 0, R.choice(["", "inc" if r > 0 else "dec"]))))
        else:
            out.append(("pair", (f"{a}x+{c}", str(R.randint(-2, 6)), 0, R.choice([f"u_n-{c}", f"u_n+{abs(b)}", "u_n"]))))
    return out


@pytest.mark.parametrize("k", range(6))
def test_random_sequences(k):
    """exercises typed by a pupil: the words follow the data, or there is no button"""
    done = 0
    for mode, a in some_sequences(60)[k * 10:k * 10 + 10]:
        try:
            X._solve(mode, a)
        except S.Bad:
            continue
        check(X, mode, a)
        done += 1
    assert done >= 5


@pytest.mark.parametrize("mode,a", [
    ("prim", ("2x+1", "", None, None, None)), ("prim", ("cos(x)-sin(x)", "", "0", "2", None)), ("prim", ("1/(x-3)", "", "4", "1", None)), ("prim", ("(x+1)/(x^2+2x+5)", "", None, None, None)),
    ("int", ("x^3", "", "-1", "1")), ("int", ("x^2+1", "", "-2", "2")), ("int", ("x^2-1", "", "0", "3")), ("int", ("e^(2x)", "", "1", "0")), ("int", ("abs(x-2)", "", "0", "5")), ("int", ("1/x", "", "1", "e")),
    ("area", ("x^2", "2x", "", "", 1, 1, False)), ("area", ("x^3-x", "", "", "", 1, 1, False)), ("area", ("1/x", "", "1", "lambda", 2, 3, False)), ("area", ("sqrt(x)", "", "1", "4", 1, 1, True)), ("area", ("e^x", "x", "0", "1", 2, 2, False)),
    ("area", ("-x^2-1", "", "0", "2", 1, 1, False)), ("area", ("ln(x)", "x", "1", "e", 1, 2, False)), ("area", ("x^2", "x^3", "0", "2", 3, 3, False)),
    ("check", ("x^2+x", "2x+1", "", "")), ("check", ("x^2", "3x", "", "")), ("check", ("a x^3+b x", "3x^2+4", "", ""))])
def test_other_integrals(mode, a):
    check(Y, mode, a)


def test_no_button_without_solution():
    assert Y._solve("prim", ("e^(x^2)", "", None, None, None))["stmt"] is None


def test_pdf_files():
    """the files are made, and no formula is left as text"""
    L.MISSED.clear()
    for M, t, (mode, a) in [(X, "المتتاليات العددية", q) for q in SEQ] + [(Y, "الحساب التكاملي", q) for q in INT]:
        s = M._solve(mode, a)["stmt"]
        b = bytes(L.make(t, s))
        assert b[:5] == b"%PDF-" and 20000 < len(b) < 600000, (mode, a, len(b))
        assert 2 <= len(re.findall(rb"/Type /Page\b", b)) <= 7, (mode, a)
    assert not L.MISSED, L.MISSED[:5]
