# -*- coding: utf-8 -*-
"""Bac-style complements to the function study (teacher's request):
intersections with the axes, intermediate value theorem with a bracket for alpha,
tangent at a point, inflection points, and the curves of
|f(x)| and f(|x|).  Pure functions: they take a SymPy expression and return sections
of ('text' | 'math' | 'result' | 'ok', content); 'ok' = conclusion sentence in Arabic (green text) items that the app shows on screen and in the PDF."""
import io
import math

import numpy as np
import sympy as sp
import realcalc
import typed
from numerics import brentq



def LATEX(e, **k):
    """Algerian notation: ln, not log, and (ln x)^2, not ln(x)^2"""
    return typed.ln_power(sp.latex(e, ln_notation=True, **k))



X_RANGE = 12.0      # numeric scan window [-X_RANGE, X_RANGE]
N_SCAN = 4001


# ----------------------------------------------------------------- helpers
def _num(f, x):
    """Vectorised numeric f. Distributions from |x| (DiracDelta) count as 0, an infinite value as NaN,
    a constant result is broadcast to the input shape."""
    f = sp.sympify(f).replace(sp.DiracDelta, lambda *a: sp.S.Zero)
    f = f.subs({sp.zoo: sp.nan, sp.oo: sp.nan, -sp.oo: sp.nan})
    g = sp.lambdify(x, f, modules=["numpy"])

    def ev(v):
        v = np.asarray(v, dtype=float)
        with np.errstate(all="ignore"):
            try:
                r = np.asarray(g(v), dtype=complex)
            except (TypeError, ValueError, ZeroDivisionError, NameError):
                r = np.full(v.shape, np.nan, dtype=complex)
        r = np.broadcast_to(r, v.shape)
        out = np.where(np.abs(r.imag) < 1e-9, r.real, np.nan)
        return out if out.shape else float(out)
    return ev


def _fmt(v, nd=2):
    v = float(v)
    if not math.isfinite(v):
        return "?"
    if abs(v - round(v)) < 1e-9:
        return str(int(round(v)))
    return ("%.*f" % (nd, v)).rstrip("0").rstrip(".").replace(".", "{,}")


def _ln_int(s):
    """ln of a whole number written as in class: \\ln 2, and its powers in brackets (\\ln 2)^{2}, never \\ln 2^{2} (= ln 4)"""
    import re
    s = re.sub(r"\\ln\{\\left\((\d+) ?\\right\)\}\^\{([^{}]+)\}", r"\\left(\\ln \1\\right)^{\2}", s)
    return re.sub(r"\\ln\{\\left\((\d+) ?\\right\)\}", r"\\ln \1", s)


def _lat(e):
    try:
        s = LATEX(sp.nsimplify(e, rational=False) if e.is_Float else e)
    except Exception:
        s = LATEX(e)
    import re
    s = _ln_int(s)                                                                    # \ln 2, (\ln 2)^{2}
    s = re.sub(r"e\^\{-1\}(?![0-9])", r"\\frac{1}{e}", s)
    return s.replace(r"e^{\frac{1}{2}}", r"\sqrt{e}").replace(r"e^{- \frac{1}{2}}", r"\frac{1}{\sqrt{e}}")   # √e as in class


def _exact(e, timeout_ops=60):
    """A short exact form when SymPy finds one, else None."""
    try:
        s = sp.simplify(e)
        if s.is_real is False or sp.count_ops(s) > timeout_ops:
            return None
        return s
    except Exception:
        return None


def _grid(fn):
    xs = np.linspace(-X_RANGE, X_RANGE, N_SCAN)
    ys = fn(xs)
    ys = np.where(np.isfinite(ys), ys, np.nan)
    return xs, ys


def _roots(fn, xs=None, ys=None):
    """Numeric zeros of fn on the scan window (sign changes refined by brentq, no poles)."""
    if xs is None:
        xs, ys = _grid(fn)
    out = []
    flat = _zero_runs(xs, ys)
    for i in range(len(xs) - 1):
        a, b, fa, fb = xs[i], xs[i + 1], ys[i], ys[i + 1]
        if not (np.isfinite(fa) and np.isfinite(fb)) or any(lo - 1e-9 <= a <= hi + 1e-9 for lo, hi in flat):
            continue
        if fa == 0:
            out.append(float(a))
        elif fa * fb < 0:
            try:
                r = brentq(lambda t: float(fn(t)), a, b, xtol=1e-12)
            except Exception:
                continue
            d = 1e-7 * max(1.0, abs(r))
            # a real zero: f small at r and on both sides (not a pole, not a jump like (x-1)/|x-1|)
            fl, f0, fr = fn(r - d), fn(r), fn(r + d)
            if np.isfinite(fl) and np.isfinite(f0) and np.isfinite(fr) and abs(f0) < 1e-6 and abs(fr - fl) < 1e-3:
                out.append(float(r))
    res = []
    for r in sorted(out):
        if not res or abs(r - res[-1]) > 1e-6:
            res.append(r)
    return res


def _zero_runs(xs, ys, min_len=4):
    """Intervals where f is identically 0 (|x+1|+x on ]-inf;-1]): [(lo, hi)]."""
    z = np.isfinite(ys) & (np.abs(ys) < 1e-12)
    runs, i = [], 0
    while i < len(z):
        if z[i]:
            j = i
            while j + 1 < len(z) and z[j + 1]:
                j += 1
            if j - i + 1 >= min_len:
                runs.append((float(xs[i]), float(xs[j])))
            i = j + 1
        else:
            i += 1
    return runs


def _bound(v, lo_edge, hi_edge):
    if v <= lo_edge + 1e-6:
        return r"-\infty"
    if v >= hi_edge - 1e-6:
        return r"+\infty"
    return _fmt(round(v, 2))


def _sign_changes(fn, xs, ys):
    """Zeros of fn where its sign really changes (for f'' -> inflection)."""
    return [r for r in _roots(fn, xs, ys)
            if np.isfinite(fn(r - 1e-4)) and np.isfinite(fn(r + 1e-4)) and fn(r - 1e-4) * fn(r + 1e-4) < 0]


def _trig(f, x):
    return any(t.has(x) for t in f.atoms(sp.sin, sp.cos, sp.tan))


def _on_2pi(f, x, roots):
    """a trigonometric function has no end of zeros: those of [-2π ; 2π], as in the discussion"""
    return [r for r in roots if abs(r) <= 2 * math.pi + 1e-9] if _trig(f, x) else roots


def _exact_root(f, x, r):
    """Exact value of a numeric root r when SymPy solves f=0 exactly near r."""
    k = round(r * 12 / math.pi)
    if k and abs(r - k * math.pi / 12) < 1e-8 and _trig(f, x):          # π, -3π/4 … read as such, not as α ≈ 3,142
        return sp.Rational(k, 12) * sp.pi
    try:
        sols = sp.solveset(f, x, domain=sp.S.Reals)
        if isinstance(sols, sp.FiniteSet):
            for s in sols:
                if s.is_real and abs(float(s) - r) < 1e-6 and sp.count_ops(s) < 40:
                    return s
    except Exception:
        pass
    try:
        q = sp.nsimplify(r, [sp.E, sp.sqrt(2), sp.sqrt(3), sp.sqrt(5)], tolerance=1e-10)
        if sp.count_ops(q) < 12 and abs(float(f.subs(x, q))) < 1e-9:
            return q
    except Exception:
        pass
    return None


# ----------------------------------------------------------------- sections
def axes_intersections(f, x, fn):
    items = []
    y0 = fn(0.0)
    if np.isfinite(y0):
        v = _exact(f.subs(x, 0))
        items += [("text", "مع حامل محور التراتيب: نحسب $f(0)$ :"),
                  ("math", r"f(0) = " + (_lat(v) if v is not None else _fmt(y0))),
                  ("result", r"(C_f) \cap (y'y) = \left\{ \left(0\,;\,%s\right) \right\}" % (_lat(v) if v is not None else _fmt(y0)))]
    else:
        items.append(("text", "العدد $0$ لا ينتمي إلى $D_f$ ، إذن $(C_f)$ لا يقطع حامل محور التراتيب."))
    xs, ys = _grid(fn)
    flat = _zero_runs(xs, ys)
    roots = _on_2pi(f, x, _roots(fn, xs, ys))
    items.append(("text", "مع حامل محور الفواصل: نحل المعادلة $f(x)=0$ " + (r"على المجال $[-2\pi\,;\,2\pi]$ " if _trig(f, x) else "") + ":"))
    for lo, hi in flat:
        lb, hb = _bound(lo, xs[0], xs[-1]), _bound(hi, xs[0], xs[-1])
        items.append(("ok", r"$f(x) = 0$ على المجال $%s%s\,;\,%s%s$" % (
            "]" if lb.endswith("infty") else "[", lb, hb, "[" if hb.endswith("infty") else "]")))
        items.append(("text", "على هذا المجال المنحنى $(C_f)$ ينطبق على حامل محور الفواصل."))
    if flat and not roots:
        items.append(("data", {"roots": [], "flat": flat}))
        return items, []
    if not roots:
        items.append(("ok", r"المعادلة لا تقبل حلولاً، إذن $(C_f)$ لا يقطع حامل محور الفواصل."))
        return items, []
    pts, approx = [], []
    for r in roots:
        q = _exact_root(f, x, r)
        if q is not None:
            pts.append(r"\left(%s\,;\,0\right)" % _lat(q))
        else:
            approx.append(r)
            pts.append(r"\left(\alpha_{%d}\,;\,0\right)" % len(approx) if len(roots) > 1 else r"\left(\alpha\,;\,0\right)")
    items.append(("result", r"(C_f) \cap (x'x) = \left\{ %s \right\}" % r" \,;\, ".join(pts)))
    items.append(("data", {"roots": roots}))
    if approx:
        items.append(("text", "الحلول غير الصريحة نحصرها بمبرهنة القيم المتوسطة (الفقرة الموالية)."))
    return items, approx


def ivt(f, x, fn, dfn, approx_roots, none=False):
    """Each non-explicit root: f continuous and strictly monotone on [a;b] (width 0.1), f(a)f(b)<0."""
    items = []
    if not approx_roots:
        return [("text", "المعادلة $f(x)=0$ لا تقبل حلولاً، فلا حاجة إلى الحصر." if none else "كل حلول المعادلة $f(x)=0$ صريحة، فلا حاجة إلى الحصر.")]
    for k, r in enumerate(approx_roots, 1):
        name = r"\alpha" if len(approx_roots) == 1 else r"\alpha_{%d}" % k
        a = math.floor(r * 10) / 10
        if abs(r - a) < 1e-9:
            a -= 0.1
        b = a + 0.1
        fa, fb = float(fn(a)), float(fn(b))
        d = dfn(np.linspace(a, b, 60))
        mono = np.all(np.isfinite(d)) and (np.all(d > 0) or np.all(d < 0))
        if not (np.isfinite(fa) and np.isfinite(fb) and fa * fb < 0 and mono):
            items.append(("math", r"%s \approx %s" % (name, _fmt(r, 3))))
            continue
        sense = "متزايدة تمامًا" if d[0] > 0 else "متناقصة تمامًا"
        items += [
            ("text", "الدالة $f$ مستمرة و%s على المجال $[%s\\,;\\,%s]$ ، ولدينا:" % (sense, _fmt(a, 1), _fmt(b, 1))),
            ("math", r"f(%s) \approx %s \quad ; \quad f(%s) \approx %s" % (_fmt(a, 1), _fmt(fa, 3), _fmt(b, 1), _fmt(fb, 3))),
            ("text", "إذن $f(%s)\\times f(%s)<0$ ، وحسب مبرهنة القيم المتوسطة المعادلة $f(x)=0$ تقبل حلاً وحيدًا $%s$ حيث:" % (_fmt(a, 1), _fmt(b, 1), name)),
            ("result", r"%s < %s < %s \qquad (%s \approx %s)" % (_fmt(a, 1), name, _fmt(b, 1), name, _fmt(r, 3))),
            ("data", {"alpha": (a, b, r)}),
        ]
    return items


def parse_x0(text):
    """the pupil's x0 (2, -1/2, e, √e, ln 2, π/4…) -> its text, checked: a real number (ValueError with the message)"""
    import suites_engine as E
    try:
        v = E.parse(text, ())
    except E.Bad as e:
        raise ValueError(str(e))
    if v.free_symbols or not v.is_real or v.has(sp.zoo, sp.oo, sp.nan):
        raise ValueError("اكتب عددًا حقيقيًا: مثل 2 أو 1/2 أو e أو √e أو ln 2.")
    return sp.srepr(v)


def x0_value(x0):
    """x0 as given to the study: None, a number, or the srepr text made by parse_x0"""
    if isinstance(x0, str):
        return sp.sympify(x0)
    return x0


def _line_tex(line, x):
    """y = a x + b written as in class: (e^{3/2} - 1) x - e^{3/2}/2, not x(-1 + e^{3/2})"""
    a, b = sp.expand(line).coeff(x, 1), sp.expand(line).coeff(x, 0)
    if a.is_Add:
        ax = r"\left(" + _lat_rev(a) + r"\right) x"
    elif a == 0:
        return _lat(b)
    else:
        ax = {1: "x", -1: "-x"}.get(a, _lat(a) + " x") if a.is_number else _lat(a * x)
    if b == 0:
        return ax
    bt = _lat_rev(b) if b.is_Add else _lat(b)
    return ax + (" - " + bt[1:].lstrip() if bt.startswith("-") else " + " + bt)


def _lat_rev(e):
    s = _lat(e)
    try:
        r = LATEX(e, order="rev-lex")
        import re
        r = _ln_int(r).replace(r"e^{\frac{1}{2}}", r"\sqrt{e}")
        return r
    except Exception:
        return s


def default_x0(f, x, x0=None, fn=None, dfn=None):
    """x0 typed by the pupil, else the first of 0, 1, -1, 2, 3 where f and f' are defined"""
    x0 = x0_value(x0)
    if x0 is not None:
        return x0
    fn = fn or _num(f, x)
    dfn = dfn or _num(realcalc.diff(f, x), x)
    with np.errstate(all="ignore"):
        return next((c for c in (0, 1, -1, 2, 3) if np.isfinite(fn(float(c))) and np.isfinite(dfn(float(c)))), 1)


def tangent_data(f, x, x0=None):
    """(x0, slope, y0, LaTeX of (T)) for the drawing of the function's graph (teacher 2026-12-21), or None"""
    items = tangent(f, x, default_x0(f, x, x0))
    tex = next((c for k, c in items if k == "result"), "")
    for kind, c in items:
        if kind == "data":
            x0f, s0, y0 = c["tangent"]
            return x0f, s0, y0, tex
    return None


def _one_sided(f, x, x0, y0):
    """(left, right) LaTeX of the one-sided derivative numbers when they differ, else None (teacher's test 2026-12-21: |x^2-4| at 2)"""
    fn = _num(f, x)
    a, b = float(x0), float(y0)
    def q(h):
        with np.errstate(all="ignore"):
            v = (float(np.real(fn(a + h))) - b) / h
        return v
    try:
        qs = [(q(-h), q(h)) for h in (1e-4, 1e-6)]
    except Exception:
        return None
    l, r = qs[-1]
    if not (np.isfinite(l) and np.isfinite(r)) or abs(l - r) <= 1e-3 * (1 + abs(l) + abs(r)):
        return None
    out = []
    for d, v in (("-", l), ("+", r)):
        try:
            e = sp.limit((f - y0) / (x - x0), x, x0, d)
            out.append(_lat(e) if e.is_real and e.is_finite else _fmt(v, 3))
        except Exception:
            out.append(_fmt(v, 3))
    return out


def tangent(f, x, x0):
    x0 = x0_value(x0)
    x0 = x0 if isinstance(x0, sp.Basic) and x0.is_number else sp.nsimplify(x0)
    try:
        y0 = sp.simplify(f.subs(x, x0))
        d = realcalc.diff(f, x)
        s0 = sp.simplify(d.subs(x, x0))
        side = _one_sided(f, x, x0, y0) if y0.is_real else None      # a corner point (|u|...): f'(x0) from the formula is not the derivative
        if side is None and (not (y0.is_real and s0.is_real) or y0.has(sp.zoo, sp.oo, sp.nan) or s0.has(sp.zoo, sp.oo, sp.nan)):
            return [("text", "الدالة $f$ غير قابلة للاشتقاق عند $x_0=%s$ (أو غير معرّفة)." % _lat(x0))]
        if side is not None:
            return [("text", "الدالة $f$ غير قابلة للاشتقاق عند $x_0=%s$ :" % _lat(x0)),
                    ("math", r"\lim_{\substack{x \to %s \\ x < %s}} \frac{f(x)-f(%s)}{%s} = %s"
                     % (_lat(x0), _lat(x0), _lat(x0), _lat(x - x0), side[0])),
                    ("math", r"\lim_{\substack{x \to %s \\ x > %s}} \frac{f(x)-f(%s)}{%s} = %s"
                     % (_lat(x0), _lat(x0), _lat(x0), _lat(x - x0), side[1])),
                    ("text", "العددان المشتقان على اليسار وعلى اليمين مختلفان، إذن $(C_f)$ يقبل عند النقطة ذات الفاصلة $%s$ نصفي مماس، ولا يقبل مماسًا." % _lat(x0))]
        line = sp.collect(sp.expand(s0 * (x - x0) + y0), x)
        return [
            ("text", "معادلة المماس $(T)$ للمنحنى $(C_f)$ عند النقطة ذات الفاصلة $x_0=%s$ :" % _lat(x0)),
            ("math", r"(T):\ y = f'(x_0)(x-x_0) + f(x_0)"),
            ("math", r"f(%s) = %s \quad ; \quad f'(%s) = %s" % (_lat(x0), _lat(y0), _lat(x0), _lat(s0))),
            ("result", r"(T):\ y = %s" % _line_tex(line, x)),
            ("data", {"tangent": (float(x0), float(s0), float(y0))}),
        ]
    except Exception:
        return [("text", "تعذّر حساب المماس عند هذه النقطة.")]


def inflection(f, x):
    try:
        d2 = sp.simplify(realcalc.diff(realcalc.diff(f, x), x))
    except Exception:
        return [("text", "تعذّر حساب المشتقة الثانية.")], []
    fn2 = _num(d2, x)
    xs, ys = _grid(fn2)
    fn = _num(f, x)
    roots = [r for r in _sign_changes(fn2, xs, ys) if np.isfinite(fn(r))]   # only points of D_f
    roots = _on_2pi(f, x, roots)
    items = [("math", r"f''(x) = %s" % LATEX(d2))]
    if not roots:
        items.append(("ok", r"$f''$ لا تنعدم مغيّرة إشارتها، إذن $(C_f)$ لا يقبل نقطة انعطاف."))
        return items, []
    fn = _num(f, x)
    pts = []
    for r in roots:
        q = _exact_root(d2, x, r)
        xv = _lat(q) if q is not None else _fmt(r, 3)
        yq = _exact(f.subs(x, q)) if q is not None else None
        yv = _lat(yq) if yq is not None else _fmt(fn(r), 3)
        pts.append(r"I\left(%s\,;\,%s\right)" % (xv, yv))
    items.append(("text", "$f''$ تنعدم مغيّرة إشارتها عند " + ("فاصلة واحدة، إذن $(C_f)$ يقبل نقطة انعطاف:" if len(pts) == 1 else "فاصلتين، إذن $(C_f)$ يقبل نقطتي انعطاف:" if len(pts) == 2 else
                  "الفواصل التالية، إذن $(C_f)$ يقبل نقط انعطاف:")))
    items.append(("result", r" \quad ; \quad ".join(pts)))
    items.append(("data", {"inflection": roots}))
    return items, roots


def complete_study(f, x, x0=None, vertical_asymptotes=()):
    """All sections for f (SymPy expr in real x).  x0: tangent abscissa (default: first point of D_f among 0,1,-1,2)."""
    fn = _num(f, x)
    dfn = _num(realcalc.diff(f, x), x)
    sections = []
    ax_items, approx = axes_intersections(f, x, fn)
    sections.append(("تقاطع المنحنى $(C_f)$ مع حاملي محوري الإحداثيات", ax_items))
    sections.append(("مبرهنة القيم المتوسطة: حصر حلول المعادلة $f(x)=0$", ivt(f, x, fn, dfn, approx, any("لا تقبل حلولاً" in str(c) for _, c in ax_items))))
    sections.append(("معادلة المماس $(T)$", tangent(f, x, default_x0(f, x, x0, fn, dfn))))
    infl_items, _infl_roots = inflection(f, x)
    sections.append(("نقطة الانعطاف", infl_items))   # (symmetry centre/axis removed at the teacher's request)
    return sections


# ----------------------------------------------------------------- |f| and f(|x|)
def abs_curves_png(f, x, x_bound=6.0, y_lim=None, dark=True, which="both"):
    """Two panels: (C_f) dashed with |f(x)|, and with f(|x|).  Returns PNG bytes."""
    from matplotlib.figure import Figure
    fn = _num(f, x)
    xs = np.linspace(-x_bound, x_bound, 2400)
    y = fn(xs)
    y_abs = np.abs(y)
    y_even = fn(np.abs(xs))
    bg, fg, grid = ("#0F172A", "#E2E8F0", "#334155") if dark else ("white", "#1F3A5F", "#CBD5E1")
    cases = {"abs": [(y_abs, "|f(x)|", "#F97316")], "even": [(y_even, "f(|x|)", "#22C55E")]}
    if not dark:                 # paper: one blue for the curve asked, grey for (Cf)
        cases = {k: [(v[0][0], v[0][1], "#1F4E9C")] for k, v in cases.items()}
    panels = cases.get(which) or (cases["abs"] + cases["even"])
    fig = Figure(figsize=(7.5, 5.4 * len(panels)))     # one under the other: each curve uses the full phone width
    fig.patch.set_facecolor(bg)
    axs = fig.subplots(len(panels), 1)
    axs = list(axs) if len(panels) > 1 else [axs]
    if y_lim is None:
        # robust window: exponential functions reach 1e9 at the edges, which flattened both curves
        fin = np.abs(y[np.isfinite(y)])
        q = float(np.percentile(fin, 60)) if fin.size else 4.0
        h = min(max(4.0, 1.6 * q), 30.0)
        y_lim = (-h, h)
    y_lim = (min(y_lim[0], -1.0), max(y_lim[1], -y_lim[0], 1.0))   # room for |f(x)| above the axis
    def cut(v):
        """no line across a forbidden value: a jump from one side of the window to the other is not a piece of the curve"""
        v = np.where(np.abs(v) < 1e3, v, np.nan)
        with np.errstate(invalid="ignore"):
            j = np.nonzero((v[1:] * v[:-1] < 0) & (np.abs(np.diff(v)) > y_lim[1] - y_lim[0]))[0]
        v[j] = np.nan
        return v
    for ax, (yt, title, col) in zip(axs, panels):
        ax.set_facecolor(bg)
        ax.axhline(0, color=fg, lw=0.8)
        ax.axvline(0, color=fg, lw=0.8)
        ax.grid(color=grid, lw=0.5)
        ax.plot(xs, cut(y), "--", color="#60A5FA" if dark else "#6B7280", lw=1.3, label="(Cf)")
        ax.plot(xs, cut(yt), color=col, lw=2.4, label="y = " + title)
        ax.set_xlim(-x_bound, x_bound)
        ax.set_ylim(*y_lim)
        ax.tick_params(colors=fg, labelsize=8)
        for s in ax.spines.values():
            s.set_color(grid)
        ax.legend(loc="upper left", fontsize=12, facecolor=bg, edgecolor=grid, labelcolor=fg)
        ax.tick_params(colors=fg, labelsize=11)
        ax.set_title("y = " + title, color=col, fontsize=17)
    fig.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, facecolor=bg)
    return buf.getvalue()


def tangent_png(f, x, tan, asymptotes=(), x_bound=8.0, y_lim=None, dark=True):
    """(C_f), its asymptotes (dashed) and the tangent (T) at x0 with the point of tangency (teacher 2026-12-21). tan = (x0, slope, y0)."""
    from matplotlib.figure import Figure
    x0, s0, y0 = tan
    fn = _num(f, x)
    xb = max(float(x_bound), abs(x0) + 3.0)
    xs = np.linspace(-xb, xb, 3000)
    with np.errstate(all="ignore"):
        y = fn(xs)
    vas = [a["val"] for a in asymptotes if a.get("type") == "v" and a.get("val") is not None]
    for v in vas:                                         # no line across a vertical asymptote
        y = np.where(np.abs(xs - v) < 2 * xb / 3000, np.nan, y)
    if y_lim is None:
        fin = y[np.isfinite(y) & (np.abs(y) < 1e3)]
        lo, hi = (float(np.percentile(fin, 5)), float(np.percentile(fin, 95))) if fin.size else (-5.0, 5.0)
        lo, hi = min(lo, y0 - 2, -1.0), max(hi, y0 + 2, 1.0)
        pad = 0.15 * (hi - lo)
        y_lim = (lo - pad, hi + pad)
    bg, fg, grid = ("#0F172A", "#E2E8F0", "#334155") if dark else ("white", "#1F3A5F", "#CBD5E1")
    fig = Figure(figsize=(7.5, 5.6))
    fig.patch.set_facecolor(bg)
    ax = fig.subplots()
    ax.set_facecolor(bg)
    ax.axhline(0, color=fg, lw=0.8)
    ax.axvline(0, color=fg, lw=0.8)
    ax.grid(color=grid, lw=0.5)
    big = (y_lim[1] - y_lim[0]) * 4
    ax.plot(xs, np.where(np.abs(y) < big, y, np.nan), color="#60A5FA", lw=2.4, label="$(C_f)$")
    def g(v):
        return f"{float(v):.3g}"
    for a in asymptotes:          # each asymptote with its equation in the legend (no English word on the figure)
        lab = (f"$x={g(a['val'])}$" if a.get("type") == "v" and a.get("val") is not None else
               f"$y={g(a['val'])}$" if a.get("type") == "h" and a.get("val") is not None else
               f"$y={g(a['a'])}x{'+' if float(a['b']) >= 0 else '-'}{g(abs(float(a['b'])))}$" if a.get("type") == "oblique" else None)
        if a.get("type") == "v" and a.get("val") is not None:
            ax.axvline(a["val"], color="#F59E0B", lw=1.4, ls="--", label=lab)
        elif a.get("type") == "h" and a.get("val") is not None:
            ax.axhline(a["val"], color="#F59E0B", lw=1.4, ls="--", label=lab)
        elif a.get("type") == "oblique":
            ax.plot(xs, a["a"] * xs + a["b"], color="#F59E0B", lw=1.4, ls="--", label=lab)
    ax.plot(xs, s0 * (xs - x0) + y0, color="#F43F5E", lw=2.0, label="$(T)$")
    ax.plot([x0], [y0], "o", color="#FDE047", ms=9, zorder=5)
    ax.annotate("A", (x0, y0), textcoords="offset points", xytext=(8, 8), color="#FDE047", fontsize=15, fontweight="bold")
    span = max(4.0, 0.45 * xb)
    ax.set_xlim(max(-xb, x0 - span * 1.6), min(xb, x0 + span * 1.6))
    ax.set_ylim(*y_lim)
    for s in ax.spines.values():
        s.set_color(grid)
    ax.tick_params(colors=fg, labelsize=11)
    ax.legend(loc="upper left", fontsize=12, facecolor=bg, edgecolor=grid, labelcolor=fg)
    fig.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, facecolor=bg)
    return buf.getvalue()


ABS_EXPLAIN = [
    ("text", "منحنى الدالة $x \\mapsto |f(x)|$ : ينطبق على $(C_f)$ في المجالات التي يكون فيها $f(x) \\geq 0$ ، "
             "وهو نظير $(C_f)$ بالنسبة لحامل محور الفواصل في المجالات التي يكون فيها $f(x) < 0$."),
    ("text", "منحنى الدالة $x \\mapsto f(|x|)$ : الدالة زوجية، فمنحناها متناظر بالنسبة لحامل محور التراتيب؛ "
             "ينطبق على $(C_f)$ من أجل $x \\geq 0$ ، ونرسم نظيره بالنسبة لحامل محور التراتيب من أجل $x < 0$."),
]


# ----------------------------------------------------------------- PDF helpers
_SYM = {r"\alpha": "α", r"\omega": "ω", r"\infty": "∞", r"\cap": "∩", r"\times": "×", r"\leq": "≤",
        r"\geq": "≥", r"\approx": "≈", r"\in": "∈", r"\mapsto": "↦", r"\cup": "∪", r"\neq": "≠", r"\pi": "π"}


def latex_to_plain(s):
    """Simple inline LaTeX -> Unicode text for a PDF line (fpdf cannot typeset maths)."""
    import re
    s = s.replace("$", "")
    s = re.sub(r"\\text\{([^{}]*)\}", r" \1 ", s)
    for k, v in _SYM.items():
        s = re.sub(re.escape(k) + r"(?![A-Za-z])", v, s)
    for _ in range(3):
        s = re.sub(r"\\d?frac\{([^{}]*)\}\{([^{}]*)\}", r"(\1)/(\2)", s)
    s = re.sub(r"\^\{([^{}]*)\}", r"^(\1)", s)
    s = re.sub(r"_\{([^{}]*)\}", r"\1", s)
    s = re.sub(r"_([A-Za-z0-9])", r"\1", s)
    s = s.replace("{,}", ",").replace(r"\,", " ").replace(r"\;", " ").replace(r"\ ", " ")
    s = re.sub(r"\\(left|right|quad|qquad|displaystyle)", " ", s)
    s = re.sub(r"\\([A-Za-z]+)", r"\1", s)
    s = s.replace("{", "").replace("}", "")
    return re.sub(r"\s+", " ", s).strip()


def math_png(latex, color="#1F3A5F", fontsize=17):
    """One line of maths rendered by matplotlib mathtext (white background) -> PNG bytes, or None."""
    from matplotlib.figure import Figure
    try:
        fig = Figure(figsize=(0.01, 0.01))
        fig.text(0, 0, "$%s$" % latex.replace(r"\left(", "(").replace(r"\right)", ")"), fontsize=fontsize, color=color)
        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=170, bbox_inches="tight", pad_inches=0.06, facecolor="white")
        return buf.getvalue()
    except Exception:
        return None


def active_row(table, m, snap=0.005):
    """row of the table (latex, text, L, H) that holds m: a single value wins when m is close to it (snap), but never over a narrow
    interval beside it; the ends of an interval count only when its bracket is closed"""
    ends = sorted({float(v) for r in table for v in r[2:4] if abs(v) != float("inf")})
    for i, (_, _, a, b) in enumerate(table):
        if a == b:
            gap = min((abs(v - a) for v in ends if abs(v - a) > 1e-9), default=1.0)
            if abs(m - a) <= min(snap, gap / 3):
                return i
    for i, (tex, _, a, b) in enumerate(table):
        if a == b:
            continue
        left = "in [" in tex or r"\in[" in tex.replace(" ", "")
        right = tex.rstrip().endswith("]")
        if (a < m or left and abs(m - a) < 1e-9) and (m < b or right and abs(m - b) < 1e-9):
            return i
    return None
