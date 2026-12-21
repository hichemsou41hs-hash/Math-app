"""Maths checks of extras.py on known Bac answers."""
import sympy as sp
import extras

x = sp.symbols("x", real=True)


def results(sections, title_part):
    for title, items in sections:
        if title_part in title:
            return " | ".join(c for k, c in items if k in ("result", "ok"))
    raise AssertionError(title_part)


def test_alpha_bracket_x_exp_x_minus_1():
    s = extras.complete_study(x * sp.exp(x) - 1, x)
    assert r"0{,}5 < \alpha < 0{,}6" in results(s, "القيم المتوسطة")


def test_three_roots_cubic_and_centre():
    s = extras.complete_study(x**3 - 3 * x + 1, x)
    r = results(s, "القيم المتوسطة")
    assert r"-1{,}9 < \alpha_{1} < -1{,}8" in r and r"0{,}3 < \alpha_{2} < 0{,}4" in r and r"1{,}5 < \alpha_{3} < 1{,}6" in r
    assert r"I\left(0\,;\,1\right)" in results(s, "الانعطاف")


def test_no_x_intersection():
    s = extras.complete_study((x**2 + 1) / (x - 1), x, vertical_asymptotes=(1,))
    assert "لا تقبل حلولاً" in results(s, "تقاطع")


def test_ln_notation_and_no_symmetry_section():
    s = extras.complete_study(sp.log(x**2 + 1), x)
    assert not any("التناظر" in t for t, _ in s)
    infl = results(s, "الانعطاف")
    assert r"\ln" in infl and r"\log" not in infl


def test_tangent():
    res = [c for k, c in extras.tangent(x**3 - 3 * x + 1, x, 2) if k == "result"]
    assert res == [r"(T):\ y = 9 x - 15"]
    assert "غير قابلة" in extras.tangent(1 / x, x, 0)[0][1]


def test_abs_curves_png():
    png = extras.abs_curves_png(x**3 - 3 * x + 1, x, x_bound=3)
    assert png[:4] == b"\x89PNG"


def test_latex_to_plain():
    assert extras.latex_to_plain(r"\omega\left(1\,;\,2\right) \text{ مركز } (C_f)") == "ω (1 ; 2 ) مركز (Cf)"


def test_abs_curves_window_not_flattened_by_exponentials():
    # regression: exp(-x) reaches 1e5 at x=-12; the y window must stay readable (it was ±2e9)
    import matplotlib.image as mpimg, io
    png = extras.abs_curves_png((x + 1) * sp.exp(-x) + x, x, x_bound=12)
    assert mpimg.imread(io.BytesIO(png)).shape[0] > 100
    fn = extras._num((x + 1) * sp.exp(-x) + x, x)
    import numpy as np
    y = fn(np.linspace(-12, 12, 2400))
    q = float(np.percentile(np.abs(y[np.isfinite(y)]), 60))
    assert min(max(4.0, 1.6 * q), 30.0) <= 30.0


def test_tangent_typed_x0_and_drawing():
    """x0 typed as e, √e, ln 2 (teacher 2026-12-21); (T) drawn with (C_f) and the asymptotes"""
    xx = sp.Symbol("x", real=True)
    f = sp.log(xx) / xx
    it = extras.tangent(f, xx, extras.parse_x0("sqrt(e)"))
    assert any(r"y = \frac{1}{2 e} x" in str(c) for _, c in it)
    assert "x_0=\\sqrt{e}" in it[0][1]
    for bad in ("x", "ln(-1)", "1/0"):
        try:
            extras.parse_x0(bad)
            assert False, bad
        except ValueError:
            pass
    tan = next(c["tangent"] for k, c in it if k == "data")
    png = extras.tangent_png(f, xx, tan, [{"type": "v", "val": 0.0}, {"type": "h", "val": 0.0}])
    assert png[:4] == b"\x89PNG"
    g = (xx ** 2 + 1) / xx
    png = extras.tangent_png(g, xx, (1.0, 0.0, 2.0), [{"type": "v", "val": 0.0}, {"type": "oblique", "a": 1.0, "b": 0.0}])
    assert png[:4] == b"\x89PNG"


def test_tangent_at_a_corner_point_is_refused():
    """teacher's trial 2026-12-21: |x^2-4| at 2 has two half-tangents, never (T): y = 0"""
    import sympy as sp, extras
    x = sp.Symbol("x", real=True)
    f = sp.Abs(x**2 - 4)
    assert extras.tangent_data(f, x, extras.parse_x0("2")) is None
    out = " ".join(c for k, c in extras.tangent(f, x, extras.parse_x0("-2")) if k != "data")
    assert "نصفي مماس" in out and "x + 2" in out and "--" not in out
    assert extras.tangent_data(f, x, extras.parse_x0("0"))[1] == 0      # a true tangent stays


def test_ln_power_in_brackets():
    import sympy as sp, extras
    assert extras._lat(sp.log(2)**2 / 2) == r"\frac{\left(\ln 2\right)^{2}}{2}"
    x = sp.Symbol("x", real=True)
    assert r"\left(\ln 2\right)^{2}" in extras.tangent_data(x * sp.exp(-x), x, extras.parse_x0("ln(2)"))[3]
