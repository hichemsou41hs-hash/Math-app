"""Maths correctness of the engine (no UI): the graphical discussion, the limits and the asymptotes
are compared with an independent numerical computation. Run `python -m pytest tests -q`."""
import math
import os
import re
import warnings

import numpy as np
import pytest
import sympy as sp

warnings.filterwarnings("ignore")
APP = os.path.join(os.path.dirname(__file__), "..", "app.py")


def _engine():
    """Load build_math_context from app.py without running the Streamlit page:
    imports/helpers, then the maths helpers, then the engine (the UI parts are skipped)."""
    lines = open(APP, encoding="utf-8").read().split("\n")
    find = lambda prefix: next(i for i, l in enumerate(lines) if l.startswith(prefix))
    end = find("def _ctx_store")
    while lines[end - 1].startswith("@"):
        end -= 1
    parts = [lines[:find("st.set_page_config")],
             lines[find("NUMPY_MATH_MAP = {"):find("if 'auto_play' not in st.session_state")],
             lines[find("def k_rows_to_m_rows"):end]]
    ns = {"__name__": "engine", "__file__": APP}
    exec(compile("\n".join("\n".join(p) for p in parts), APP, "exec"), ns)
    return ns["build_math_context"]


build = None


def ctx(f, g="m"):
    global build
    if build is None:
        build = _engine()
    c = build(f, g, "test", None)
    assert c.get("valid"), c.get("error")
    return c


X = np.unique(np.concatenate([np.linspace(-40, 40, 400001), np.linspace(-3e-3, 3e-3, 601)]))
X = X[np.abs(X) > 1e-12]


def roots(h, m):
    with np.errstate(all="ignore"):
        y = np.broadcast_to(np.asarray(h(X, m), dtype=float), X.shape).copy()
    ok = np.isfinite(y)
    zi = np.where(ok & (y == 0))[0]
    out = []
    if len(zi):   # a long run of exact zeros = f constant there (or rounding far away, |x| > 30)
        for run in np.split(zi, np.where(np.diff(zi) > 1)[0] + 1):
            if len(run) > 100:
                if np.min(np.abs(X[run])) < 30:
                    return "inf"
            else:
                out += list(X[run])
    sc = np.where(ok[:-1] & ok[1:] & (np.sign(y[:-1]) * np.sign(y[1:]) < 0))[0]
    out += [X[i] - y[i] * (X[i + 1] - X[i]) / (y[i + 1] - y[i]) for i in sc if abs(y[i]) < 1 and abs(y[i + 1]) < 1]
    ay = np.abs(y)
    idx = np.where(ok[1:-1] & (ay[1:-1] <= ay[:-2]) & (ay[1:-1] <= ay[2:]) & (ay[1:-1] < 2e-5) & (ay[1:-1] > 0) & (np.abs(X[1:-1]) < 30))[0] + 1
    out += list(X[idx])
    cl = []
    for r in sorted(out):
        if cl and abs(r - cl[-1][-1]) <= 2e-2:
            cl[-1].append(r)
        else:
            cl.append([r])
    return [min(c, key=abs) for c in cl]


def count_text(t):
    if "لا توجد" in t:
        return 0
    if "ما لا نهاية" in t:
        return "inf"
    if "أربعة" in t:
        return 4
    if "ثلاثة" in t:
        return 3
    d = re.search(r"(\d+)\s*حلول", t)
    if d:
        return int(d.group(1))
    w = re.findall(r"حلان|حلين|حل", t)
    return sum(2 if x in ("حلان", "حلين") else 1 for x in w)


def sample_m(L, H):
    if L == H:
        return L
    if not math.isfinite(L) and not math.isfinite(H):
        return 0.37
    if not math.isfinite(L):
        return H - 1.37
    if not math.isfinite(H):
        return L + 1.37
    return L + (H - L) * 0.437


DISCUSSIONS = [
    ("(x^2+1)/(x-1)", "m"), ("x*ln(x)", "m"), ("x^3-3x+1", "m"), ("x^2*exp(-x)", "m"),
    ("(x^2-x+1)exp(-x)", "m"), ("abs(x+1)+x", "m"), ("x^2*exp(x)+4", "m"), ("x-1+ln(x)/x", "x+m"), ("(x-2)^2*exp(x)", "x+m"),
]


@pytest.mark.parametrize("f,g", DISCUSSIONS)
def test_discussion_counts_match_numerical_roots(f, g):
    c = ctx(f, g)
    x, m = sp.symbols("x m", real=True)
    fe, ge = c["f_expr"], c["g_expr"]
    fx = fe.subs({s: x for s in fe.free_symbols if s.name == "x"})
    gx = ge.subs({s: x for s in ge.free_symbols if s.name == "x"}).subs({s: m for s in ge.free_symbols if s.name == "m"})
    h = sp.lambdify((x, m), fx - gx, modules=["numpy"])
    for (mlat, txt, L, H) in c["final_table"]:
        rs = roots(h, sample_m(L, H))
        want = count_text(txt)
        got = rs if rs == "inf" else len(rs)
        assert got == want, (mlat, txt, rs)


def test_constant_piece_gives_infinitely_many_solutions():
    """|x+1| + x = -1 for every x <= -1: the line y = -1 lies on the curve."""
    rows = ctx("abs(x+1)+x")["final_table"]
    row = next(r for r in rows if r[2] == r[3] == -1.0)
    assert "ما لا نهاية" in row[1] and "≤ −1" in row[1]


def _numlim(fn, pt, side):
    xs = [25, 50, 100, 300, 700] if pt == math.inf else [-25, -50, -100, -300, -700] if pt == -math.inf \
        else [pt + side * h for h in (1e-4, 1e-6, 1e-8)]
    with np.errstate(all="ignore"):
        ys = [float(fn(v)) for v in xs]
    ys = [y for y in ys if math.isfinite(y)]
    if len(ys) < 2:
        return None   # not defined on that side
    if abs(ys[-1]) > 1e4 and abs(ys[-1]) > abs(ys[-2]):
        return math.copysign(math.inf, ys[-1])
    return ys[-1]


@pytest.mark.parametrize("f", ["x-1+ln(x)/x", "(x^2+1)/(x-1)", "x+2-4exp(x)/(exp(x)+3)", "x^2*exp(-x)"])
def test_asymptotes_are_real(f):
    c = ctx(f)
    x = [s for s in c["f_expr"].free_symbols if s.name == "x"][0]
    fn = sp.lambdify(x, c["f_expr"], "numpy")
    for a in c["unique_asymptotes"]:
        if a["type"] == "v":
            assert any(v is not None and math.isinf(v) for v in (_numlim(fn, a["val"], s) for s in (-1, 1))), a
        else:
            A, B = a.get("a", 0.0), a.get("b", a.get("val", 0.0))
            gaps = []
            for X0 in (1e4, 700, -700, -1e4):
                with np.errstate(all="ignore"):
                    gaps.append(float(fn(X0)) - (A * X0 + B))
            assert any(math.isfinite(d) and abs(d) < 1e-2 for d in gaps), a


@pytest.mark.parametrize("f,g,m_val", [("x*ln(x)", "m", -1 / math.e), ("(x-2)^2*exp(x)", "x+m", None)])
def test_tangency_is_a_double_root(f, g, m_val):
    """Where the line touches the curve (extremum of m(x)) the row must say «حل مضاعف»."""
    rows = ctx(f, g)["final_table"]
    points = [r for r in rows if r[2] == r[3]]
    if m_val is not None:
        points = [r for r in points if abs(r[2] - m_val) < 1e-3]
        assert points
    else:   # the first value of m: the line y = x + m touches the curve (minimum of f(x) - x)
        points = points[:1]
    for r in points:
        assert "مضاعف" in r[1], r


@pytest.mark.parametrize("f,points", [("abs(x+1)+x", [-1.0]), ("abs(x+1)+abs(x-1)", [-1.0, 1.0]), ("abs(x-2)-x", [2.0])])
def test_variation_table_of_constant_pieces(f, points):
    """No fake point (scan edge −30, plateau middle 0) in the variation table of a function constant on an interval."""
    xs = [v for v in ctx(f)["var_x_points"] if math.isfinite(v)]
    assert xs == points, xs


def test_abs_derivative_written_on_intervals():
    """|x+1|+x: f = -1 then 2x+1; f' = 0 then 2; f'_g(-1) = 0 ≠ f'_d(-1) = 2 (corner)."""
    p = ctx("abs(x+1)+x")["df_pieces"]
    assert p["f_lines"][0].startswith("f(x) = -1") and r"]{-\infty};{-1}]" in p["f_lines"][0]
    assert p["f_lines"][1].startswith("f(x) = 2 x + 1")
    assert p["df_lines"][0].startswith("f'(x) = 0") and p["df_lines"][1].startswith("f'(x) = 2")
    assert p["notes"] == [r"f'_g(-1) = 0 \neq f'_d(-1) = 2"]
    assert ctx("x*abs(x)")["df_pieces"]["notes"] == []   # differentiable at 0: no corner note


def test_non_exact_root_of_derivative_is_named_alpha():
    """x²+x ln x+2: f'(x)=2x+ln x+1=0 has no exact root -> α with 0.23 < α < 0.24, ln α = -2α-1,
    f(α) = -α²-α+2 ≈ 1.71, 1.70 < f(α) < 1.72; no long decimal in the discussion."""
    c = ctx("x^2+x*ln(x)+2")
    lines = [ln for n in c["alpha_notes"] for ln in n["lines"]]
    assert r"0.23 < \alpha < 0.24" in lines
    assert any(ln.startswith(r"f(\alpha) = - \alpha^{2} - \alpha + 2") and ln.endswith("1.71") for ln in lines)
    assert r"0.23 < \alpha < 0.24 \quad ; \quad 1.70 < f(\alpha) < 1.72" in lines   # bounds under the table
    rows = [r[0] for r in c["final_table"]]
    assert r"m = f(\alpha) \approx 1.71" in rows and r"m \in ]-\infty ; f(\alpha)[" in rows
    assert not any(re.search(r"\d\.\d{3,}", r) for r in rows)
