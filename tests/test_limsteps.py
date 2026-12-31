# -*- coding: utf-8 -*-
"""The removal of an indeterminate form is written in steps, and never when the new writing is not equal to f (2026-12-31)."""
import os
import sys

import pytest
import sympy as sp

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import extras
import limsteps
import realcalc

x = sp.Symbol("x", real=True)
e, ln, q, oo = sp.exp, sp.log, sp.sqrt, sp.oo


def steps(f, v):
    v = sp.sympify(v)
    r = limsteps.remove(f, x, v, lambda a: realcalc.limit(a, x, v, "+"), extras.LATEX, "x")
    return None if r is None else " | ".join(c for _, c in r)


@pytest.mark.parametrize("f,v,form,word", [
    (x ** 2 + 4 * x - ln(x), oo, r"+\infty-\infty", "عاملًا مشتركًا"),
    ((x + 3) * e(-x) + 2, oo, r"0\times\infty", "التزايد المقارن"),
    (x - q(x ** 2 + 2), oo, r"+\infty-\infty", "المرافق"),
    ((e(x) - 1) / x, 0, r"\frac{0}{0}", "العدد المشتق"),
    ((x ** 2 - 1) / (x - 1), 1, r"\frac{0}{0}", "نختزل"),
    ((x ** 3 + 2 * x) / (x ** 2 + 1), -oo, r"\frac{\infty}{\infty}", "الأعلى درجة"),
    (x - ln(e(x) + 1), oo, r"+\infty-\infty", "خواص اللوغاريتم"),
])
def test_steps(f, v, form, word):
    s = steps(f, v)
    assert s and form in s and word in s


@pytest.mark.parametrize("f,v", [((x ** 2 - x + 1) * e(-x), -oo), (x ** 2 + 1, oo), (1 / x, 0), (2 * x + 3, -oo)])
def test_nothing_when_the_limit_is_read_directly(f, v):
    assert steps(f, v) is None


def test_power_of_ln_is_not_ln_of_a_power():
    assert extras.LATEX(ln(x) ** 2) == r"\left(\ln{\left(x\right)}\right)^{2}"
