# -*- coding: utf-8 -*-
"""Faults found on 2026-12-31 by trying the app like many pupils: each one stays repaired."""
import os
import sys

import pytest
import sympy as sp

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import family
import proba
import realcalc
import typed

x, m = sp.symbols("x m", real=True)
LD = {"x": x, "m": m, "e": sp.E, "ln": sp.log, "sqrt": sp.sqrt, "abs": sp.Abs}


def lam(a, e):
    return sp.lambdify(a, e, "numpy")


def read(t):
    return sp.sympify(typed.tidy(typed.chars(t)).replace("^", "**"), locals=LD)


@pytest.mark.parametrize("t,e", [
    ("xlnx", x * sp.log(x)), ("(lnx)²", sp.log(x) ** 2), ("ln²x", sp.log(x) ** 2), ("x.e^x", x * sp.exp(x)), ("٢*x+١", 2 * x + 1), ("x³−3*x", x ** 3 - 3 * x),
])
def test_pupils_writing(t, e):
    assert sp.simplify(read(t) - e) == 0


@pytest.mark.parametrize("e,v,side,want", [
    (2 ** x, -sp.oo, "+", 0), (2 ** x, sp.oo, "+", sp.oo), (sp.Rational(1, 2) ** x, sp.oo, "+", 0), (x * sp.exp(x), -sp.oo, "+", 0),
])
def test_limits_of_powers(e, v, side, want):
    assert realcalc.limit(e, x, v, side) == want


def test_not_defined_at_zero():
    assert not realcalc.defined_at(x / sp.log(x), x, 0)
    assert not realcalc.defined_at(1 / sp.log(x), x, 0)


def test_derivative_of_absolute_value_has_no_delta():
    d = realcalc.diff(sp.Abs(sp.log(x)), x)
    assert not d.has(sp.DiracDelta) and not d.has(sp.Derivative)
    assert abs(float(d.subs(x, sp.Rational(1, 2))) + 2) < 1e-9


NO, ONE_MAX, ONE_MIN, TWO = "لا توجد", "عظمى وحيدة", "صغرى وحيدة", "قيمتين حديتين محليتين"


@pytest.mark.parametrize("f,want", [
    (x - m * sp.log(x), [(-2, NO), (0, NO), (2, ONE_MIN)]),
    (sp.exp(x) - m * x, [(-2, NO), (0, NO), (.01, ONE_MIN), (3, ONE_MIN)]),
    (sp.log(x ** 2 + m), [(-1, NO), (0, NO), (1, ONE_MIN)]),
    (m * x + sp.log(x), [(-1, ONE_MAX), (0, NO), (1, NO)]),
    (sp.log(x) - m * x ** 2, [(-1, NO), (0, NO), (1, ONE_MAX)]),
    (x ** 4 - m * x ** 2, [(-1, ONE_MIN), (0, ONE_MIN), (1, "قيمتين حديتين صغريين")]),
    (sp.sqrt(x) - m * x, [(-1, NO), (0, NO), (1, ONE_MAX)]),
    (x * sp.exp(m * x), [(-1, ONE_MAX), (0, NO), (1, ONE_MIN)]),
    (sp.Abs(x) + m, [(0, ONE_MIN), (2, ONE_MIN)]),
    ((x ** 2 + m) / (x + 1), [(-3, NO), (-1, NO), (0, TWO)]),
])
def test_extrema_of_a_family(f, want):
    rows, _ = family.rows(f, x, m, [], lam)
    assert rows[0][0] == -float("inf") and rows[-1][1] == float("inf")
    for v, w in want:
        hit = [r for r in rows if (r[0] < v < r[1]) or (v == r[0] and r[2]) or (v == r[1] and r[3])]
        assert len(hit) == 1 and w in hit[0][4], (v, rows)


def test_tree_with_a_variable_and_no_event():
    a = ("part", (("0,4", (("S", "3"), ("D", "1")), 1, "seq", None), ("0,6", (("S", "4"), ("D", "0")), 2, "sim", None)), (), "عدد الأصناف المتحصل عليها", ("21", "1428"), ("≥", "1"), False)
    assert proba._solve("tree", a)["full"]


def test_binomial_power_of_a_power():
    full = str(proba._solve("count", ("b", "x", "x²", 3))["full"])
    assert "x^{2}^{2}" not in full and r"\left(x^{2}\right)^{2}" in full.replace("\\\\", "\\")
