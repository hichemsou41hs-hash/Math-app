# -*- coding: utf-8 -*-
"""Audit of 2026-12-23: texts that froze the server, the highlighted row of the discussion, trigonometric functions."""
import os
import re
import sys
import time

import numpy as np
import pytest
import sympy as sp

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(__file__))
import arith_num  # noqa: E402
import extras  # noqa: E402
import integ_prim  # noqa: E402
import mathguard  # noqa: E402
import proba  # noqa: E402
import proba_words  # noqa: E402
import suites_engine  # noqa: E402
import test_math_correctness as tm  # noqa: E402
from sympy.parsing.sympy_parser import implicit_multiplication_application, standard_transformations  # noqa: E402

HOW = standard_transformations + (implicit_multiplication_application,)
LOC = {"x": sp.Symbol("x", real=True), "m": sp.Symbol("m", real=True), "e": sp.E}


@pytest.mark.parametrize("s", ["9**9**9", "((9**999)**999)**999", "(((x+9)**999)**999)**999+9**(999)", "exp(exp(exp(exp(9))))", "9**(9**2)**3", "(x+1)**900",
                               "((x+1)**30)**30", "(9**99*x+1)**50", "2**-99999", "(1/9)**99999", "10**(10**8)", "e**(e**(e**(e**e)))", "(1+9**200*9**200)*x", "x**99999"])
def test_a_giant_number_is_refused_before_it_is_computed(s):
    t = time.time()
    with pytest.raises(mathguard.TooBig):
        mathguard.check(s, LOC, None, HOW)
    assert time.time() - t < 5


@pytest.mark.parametrize("s", ["x+1+x*exp(-2x)", "(x-1)**3/(x**2+1)", "2**x-3**(2x)", "x**(1/3)", "sqrt(x**2+1)", "ln(abs(x+1))/x", "10**6*x", "(x+2)**12", "e**(e**x)",
                               "sin(2x)+cos(x)**2", "x**100", "1/(x-2)**5", "1.5x**2-0.25", "((x+1)", "x**x", "1/0", "(-8)**(1/3)", "ln(-1)"])
def test_the_usual_functions_pass(s):
    mathguard.check(s, LOC, None, HOW)


@pytest.mark.parametrize("read,args,bad", [
    (proba._poly, ("9^9^9^9", "x"), proba_words.Bad), (proba_words.value, ("9**9**9**9", "p"), proba_words.Bad),
    (proba_words.value, ("(((9**999)**999)**999)", "p"), proba_words.Bad), (proba_words.balls, ("2x99999999",), proba_words.Bad),
    (proba_words.balls, ("1 1 2x999999999999",), proba_words.Bad), (suites_engine.parse, ("(((9^99)^99)^99)^99",), suites_engine.Bad),
    (suites_engine.parse, ("exp(exp(exp(exp(9))))",), suites_engine.Bad), (integ_prim.parse, ("(((9^99)^99)^99)^99*x",), suites_engine.Bad),
    (arith_num.parse, ("9^9^9^9^9",), arith_num.Bad), (arith_num.parse, ("2^(9^9^9*n+1)",), arith_num.Bad), (arith_num.parse, ("n^999999999", "n"), arith_num.Bad)])
def test_the_lesson_pages_refuse_giant_numbers_too(read, args, bad):
    t = time.time()
    with pytest.raises(bad):
        read(*args)
    assert time.time() - t < 5


def test_the_lesson_pages_still_read_the_usual_texts():
    assert proba._poly("2x^2-1/2", "x") == sp.sympify("2*x**2-1/2")
    assert proba_words.value("30%", "p") == sp.Rational(3, 10) and proba_words.value("0,12", "p") == sp.Rational(3, 25)
    assert proba_words.balls("0 1 1 2×4") == [0, 1, 1, 2, 2, 2, 2]
    for s in ("1945^2023", "3*5^(2n+1)-4", "2023^(1444^1954)", "7^(2n)+n^2"):
        arith_num.parse(s)


INF = float("inf")
TABLE = [(r"m \in ]-\infty ; 1[", "a", -INF, 1.0), ("m = 1", "b", 1.0, 1.0), (r"m \in ]1 ; 1.02[", "c", 1.0, 1.02), (r"m \in [1.02 ; 3]", "d", 1.02, 3.0),
         (r"m \in ]3 ; +\infty[", "e", 3.0, INF)]


@pytest.mark.parametrize("m,row", [(-50, 0), (.99, 0), (1, 1), (1.001, 1), (1.012, 2), (1.02, 3), (1.03, 3), (2.99, 3), (3, 3), (3.001, 4), (99, 4)])
def test_the_highlighted_row_holds_m(m, row):
    assert extras.active_row(TABLE, m) == row


def test_no_row_outside_the_domain_of_m():
    assert extras.active_row([(r"m \in ]0 ; 2[", "a", 0.0, 2.0)], -1) is None


COUNT = {"خمسة": 5, "ستة": 6, "سبعة": 7, "ثمانية": 8, "تسعة": 9, "عشرة": 10, "12": 12, "13": 13}
X = np.linspace(-2 * np.pi, 2 * np.pi, 400001)


def _roots(f, m):
    with np.errstate(all="ignore"):
        y = np.asarray(f(X), dtype=float) - m
    r = [X[i] for i in np.where((np.sign(y[:-1]) * np.sign(y[1:]) < 0) & (np.abs(y[:-1]) < 1))[0]]
    a = np.concatenate([[INF], np.abs(y), [INF]])
    r += [X[i - 1] for i in range(1, len(a) - 1) if a[i] < 2e-6 and a[i] <= a[i - 1] and a[i] <= a[i + 1]] if np.nanmin(np.abs(y)) < 2e-6 else []
    out = []
    for v in sorted(r):
        if not out or v - out[-1] > .02:
            out.append(v)
    return len(out)


@pytest.mark.parametrize("f,line,h", [("sin(x)", "m", np.sin), ("cos(x)", "m", np.cos), ("sin(x)+x", "x+m", np.sin), ("2cos(x)-1", "m", lambda x: 2 * np.cos(x) - 1),
                                      ("sin(2x)", "m", lambda x: np.sin(2 * x)), ("x+cos(x)", "m", lambda x: x + np.cos(x)),
                                      ("1/(2+sin(x))", "m", lambda x: 1 / (2 + np.sin(x))), ("(cos(x))^2-cos(x)", "m", lambda x: np.cos(x) ** 2 - np.cos(x)),
                                      ("sin(3x)", "m", lambda x: np.sin(3 * x)), ("sin(x)+cos(x)", "m", lambda x: np.sin(x) + np.cos(x)),
                                      ("exp(-x)*sin(x)", "m", lambda x: np.exp(-x) * np.sin(x)), ("abs(sin(x))", "m", lambda x: np.abs(np.sin(x)))])
def test_trigonometric_functions_are_discussed_on_minus_2pi_2pi(f, line, h):
    c = tm.ctx(f, line)
    assert c["on_2pi"]
    for tex, txt, a, b in c["final_table"]:
        m = tm.sample_m(a, b)
        n = next((v for w, v in COUNT.items() if re.match(w, txt)), None) or tm.count_text(txt)
        assert n == _roots(h, m), (tex, txt, m)


def test_a_constant_sine_is_not_a_trigonometric_function():
    assert not tm.ctx("x^2+sin(1)*0", "m")["on_2pi"]


def test_the_keyboard_shows_the_function_of_the_page():
    """the box f(x) = … was empty when the reading of the text failed silently"""
    tm.ctx("x")
    ns = dict(tm.build.__globals__)
    src = open(tm.APP, encoding="utf-8").read()
    exec(src[src.index("def kbd_preview"):src.index("shell.step(1,")], ns)
    assert ns["kbd_preview"]("x+1+x*e^(-2*x)").replace(" ", "") == "x+1+xe^{-2x}"
    assert ns["kbd_preview"]("9^9^9^9") is None


def test_zeros_of_a_trigonometric_function_are_exact():
    items, approx = extras.axes_intersections(sp.sin(LOC["x"]), LOC["x"], lambda v: np.sin(v))
    tex = next(v for k, v in items if k == "result" and "x'x" in v)
    assert not approx and tex.count(r"\pi") == 4 and "alpha" not in tex


def test_a_long_sentence_of_the_pdf_is_printed_from_its_first_line():
    tm.ctx("x")
    ns = tm.build.__globals__
    if not ns["PDF_ENABLED"]:
        pytest.skip("fpdf2 not installed")
    text = "الدالة $f$ مستمرة ومتزايدة تمامًا على المجال $[-9,5\\,;\\,-9,4]$ وحسب مبرهنة القيم المتوسطة المعادلة تقبل حلاً"
    one, many = ns["pdf_lines"](text), ns["pdf_lines"](text, 40)
    assert len(one) == 1 and "[-9,5 ; -9,4]" in one[0]
    assert len(many) > 2 and one[0].endswith(many[0]) and one[0].startswith(many[-1])      # first line = the right end
