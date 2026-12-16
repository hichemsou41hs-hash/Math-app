# -*- coding: utf-8 -*-
"""The sequences page: three kinds of data -> first terms and drawing (free), then the solution step by step."""
import json
import math
import os

import streamlit as st
import streamlit.components.v1 as components

import lessonui as ui
import suites_engine as S
from mathinput_convert import ascii_to_app

DIR = os.path.dirname(os.path.abspath(__file__))
MODES = {"rec": "تراجعية  \n$u_{n+1}=f(u_n)$", "exp": "صريحة  \n$u_n=g(n)$", "known": "حسابية  \nأو هندسية"}
# (label, f or g in LaTeX, u0 in LaTeX)
EX = {"rec": [("تآلفية", r"\frac{3}{4}u_{n}+1", "1"), ("ناطقة", r"\frac{4u_{n}}{u_{n}+2}", "1"), ("جذر", r"\sqrt{2u_{n}+3}", "1"), ("بالعدد n", r"3u_{n}-2n+3", "0")],
      "exp": [("أسية", r"3\left(\frac{1}{2}\right)^{n}+2", ""), ("ناطقة", r"\frac{2n+1}{n+1}", ""), ("مع e", r"ne^{-n}", ""), ("جذور", r"\sqrt{n+1}-\sqrt{n}", "")]}
ASC = {r"\frac{3}{4}u_{n}+1": "3/4 x+1", r"\frac{4u_{n}}{u_{n}+2}": "4x/(x+2)", r"\sqrt{2u_{n}+3}": "sqrt(2x+3)", r"3u_{n}-2n+3": "3x-2n+3",
       r"3\left(\frac{1}{2}\right)^{n}+2": "3(1/2)^n+2", r"\frac{2n+1}{n+1}": "(2n+1)/(n+1)", r"ne^{-n}": "n e^(-n)", r"\sqrt{n+1}-\sqrt{n}": "sqrt(n+1)-sqrt(n)"}


# ------------------------------------------------------------------ calculation -> plain data (cached)
def _fl(v):
    try:
        v = S.num(v)
        return v if abs(v) < 1e12 else None
    except Exception:
        return None


def _pack(r, kind):
    ts = [_fl(t) for t in r["terms"]]
    while ts and ts[-1] is None:
        ts.pop()
    lim = r.get("limit")
    d = {"free": r["free"], "full": r["full"], "terms": ts, "p0": r.get("start", 0), "kind": kind, "curve": None, "fix": [],
         "limit": None if lim is None or not lim.is_finite else S.num(lim)}
    tiles = []
    st_ = r.get("study") or {}
    m = {"inc": {1: "متزايدة", -1: "متناقصة"}.get(st_.get("s")), "dec": "ليست رتيبة"}.get(st_.get("kind")) if kind == "rec" else \
        {1: "متزايدة تمامًا", -1: "متناقصة تمامًا", 0: "ليست رتيبة"}.get(r.get("mono"))
    if m:
        p = st_.get("p") if kind == "rec" else (r["rank"] if r.get("rank") and r["rank"] > d["p0"] else 0)
        tiles.append(("text", f"اتجاه التغير: **{m}**" + (f" ابتداءً من الرتبة ${p}$" if p else "")))
    if lim is not None:
        tiles.append(("result", S.LIM + "u_{n}=" + (S.L(lim) if lim.is_finite and S.short(lim)[1] else S.dec(lim) if lim.is_finite else ("+" if lim == S.sp.oo else "-") + r"\infty")))
    d["tiles"] = tiles
    return d


def _window(vals):
    a, b = min(vals), max(vals)
    if b - a < 1e-9:
        a, b = a - 1, b + 1
    pad = (b - a) * .16
    return a - pad, b + pad


def _solve(mode, args):
    if mode == "rec":
        f = S.parse(args[0], ("x", "n"))
        u0 = S.parse(args[1], ())
        r = S.analyse_rec(f, u0)
        d = _pack(r, "rec")
        if not f.has(S.n) and d["terms"]:
            ts = d["terms"]
            near = [t for t in ts[:25] if abs(t - ts[0]) <= 60 * max(1, abs(ts[0]))]
            if d["limit"] is None:
                near = near[:6]
            fx = [q.v for q in r["fixes"]]
            lo, hi = min(near), max(near)
            keep = [v for v in fx if lo - 1.2 * (hi - lo) - 1 <= v <= hi + 1.2 * (hi - lo) + 1]
            a, b = _window(near + keep)
            if 0 < a < (b - a) * .8:            # show the axes when they are not far
                a = -(b - a) * .06
            elif 0 > b > -(b - a) * .8:
                b = (b - a) * .06
            h = S._fnum(f)
            N = 480
            d["curve"] = [[round(a + (b - a) * i / N, 6), None if math.isnan(h(a + (b - a) * i / N)) or abs(h(a + (b - a) * i / N)) > 1e7
                           else round(h(a + (b - a) * i / N), 6)] for i in range(N + 1)]
            d["win"] = [a, b]
            d["fix"] = keep
        d["head"] = r"u_{0}=" + S.L(u0) + r"\quad;\quad u_{n+1}=" + S.L(f.subs(S.x, S.U))
        return d
    if mode == "exp":
        g = S.parse(args[0], ("n",))
        d = _pack(S.analyse_exp(g), "exp")
        pt = S._split(g)      # the pupil's form 3 x (1/2)^n + 2, not 2 + 3 . 2^-n
        d["head"] = "u_{n}=" + (S.lin([(pt[0], S.powl(pt[1])), (pt[2], "n"), (pt[3], "")]) if pt and pt[1] is not None else S.L(g))
        return d
    kind, p, up, q, uq, ratio = args
    v = [S.parse(t, ()) if t else None for t in (up, uq, ratio)]
    r = S.analyse_known(kind, p, v[0], q, v[1], v[2])
    d = _pack(r, "known")
    c = r["cases"][0]
    if len(r["cases"]) > 1:
        d["tiles"] = []
    d["limit"] = None if c[0] == 0 or abs(S.num(c[0])) >= 1 or kind == "a" else 0.0
    d["head"] = rf"u_{{{p}}}={S.L(v[0])}\quad;\quad " + (("r=" if kind == "a" else "q=") + S.L(v[2]) if v[2] is not None else rf"u_{{{q}}}={S.L(v[1])}")
    return d


@st.cache_data(show_spinner=False, max_entries=200)
def solve(mode, args):
    """-> plain data for the page, or {'error': message}"""
    try:
        d = ui.run(_solve, (mode, args), 25)
    except S.Bad as e:
        return {"error": str(e)}
    except Exception:
        return {"error": "تعذّر حل هذه المتتالية. راجع العبارة أو جرّب كتابة أبسط."}
    return d or {"error": "الحساب طويل جدًا لهذه العبارة. جرّب عبارة أبسط."}


# ------------------------------------------------------------------ drawing
@st.cache_data(show_spinner=False)
def _tpl():
    with open(os.path.join(DIR, "suites_plot.html"), encoding="utf-8") as f:
        return f.read()


def plot(d):
    data = {k: d[k] for k in ("terms", "p0", "curve", "fix", "limit")} | {"win": d.get("win")}
    components.html(_tpl().replace("__DATA__", json.dumps(data, allow_nan=False)), height=540)


# ------------------------------------------------------------------ page
def _example(mode, f, u0):
    st.session_state[f"su_{mode}"] = (ASC[f], u0)
    st.session_state[f"su_tex_{mode}"] = (f, u0)
    st.session_state[f"su_sync_{mode}"] = st.session_state.get(f"su_sync_{mode}", 0) + 1


def _keyboard_mode(mode):
    if f"su_{mode}" not in st.session_state:
        _example(mode, *EX[mode][0][1:])
    st.markdown("<div class='ls-step'>② اكتب المتتالية، أو اختر مثالًا</div>", unsafe_allow_html=True)
    with st.container(key=f"ls_ex_{mode}"):
        for col, (lab, f, u0) in zip(st.columns(4), EX[mode]):
            if col.button(lab, key=f"su_ex_{mode}_{lab}", width="stretch"):
                _example(mode, f, u0)
    tex = st.session_state[f"su_tex_{mode}"]
    v = ui.keyboard(f"su_kbd_{mode}", tex[0], tex[1], letters="un" if mode == "rec" else "n", f_label="u_{n+1} =" if mode == "rec" else "u_{n} =",
                    g_label="u_{0} =" if mode == "rec" else "", go="حل المتتالية", sync=st.session_state[f"su_sync_{mode}"])
    if v and v.get("n") != st.session_state.get(f"su_n_{mode}"):
        st.session_state[f"su_n_{mode}"] = v.get("n")
        st.session_state[f"su_{mode}"] = (ascii_to_app(v.get("f") or ""), ascii_to_app(v.get("g") or ""))
        st.session_state.su_go = st.session_state.get("su_go", 0) + 1
    f, u0 = st.session_state[f"su_{mode}"]
    return (f, u0) if mode == "rec" else (f,)


def _known_mode():
    st.markdown("<div class='ls-step'>② نوع المتتالية والمعطيات</div>", unsafe_allow_html=True)
    with st.container(key="ls_mode_k1"):
        kind = st.radio("النوع", ["a", "g"], horizontal=True, label_visibility="collapsed", format_func={"a": "حسابية", "g": "هندسية"}.get, key="su_kind")
    with st.container(key="ls_mode_k2"):
        two = st.radio("المعطيات", [False, True], horizontal=True, label_visibility="collapsed",
                       format_func={False: "حد + الأساس", True: "حدّان"}.get, key="su_two")
    with st.container(key="ls_row1"):
        c1, c2 = st.columns(2)
    p = c1.number_input("رتبة الحد المعلوم $p$", 0, 60, 2 if two else 0, key=f"su_p{two}")
    up = c2.text_input(f"قيمة الحد $u_{{{p}}}$", "12" if two else "5", key=f"su_up{two}")
    q = uq = ratio = None
    if two:
        with st.container(key="ls_row2"):
            c1, c2 = st.columns(2)
        q = c1.number_input("رتبة الحد الثاني $q$", 0, 60, 5, key="su_q")
        uq = c2.text_input(f"قيمة الحد $u_{{{q}}}$", "96", key="su_uq")
    else:
        ratio = st.text_input("الأساس " + ("$r$" if kind == "a" else "$q$"), "3" if kind == "a" else "1/2", key=f"su_r{kind}")
    st.markdown("<div class='ls-tag'>يمكنك كتابة كسر مثل 3/4 أو عدد سالب مثل 2-</div>".replace("2-", "<span dir='ltr'>-2</span>"), unsafe_allow_html=True)
    return (kind, int(p), up, None if q is None else int(q), uq, ratio)


def page():
    st.markdown("<div class='ls-hero'><b>🔢 المتتاليات العددية</b>حدود أولى، رسم، برهان بالتراجع، اتجاه التغير، نهاية، حد عام ومجموع</div>"
                "<div class='ls-step'>① كيف أُعطيت المتتالية؟</div>", unsafe_allow_html=True)
    with st.container(key="ls_mode"):
        mode = st.radio("كيف أعطيت", list(MODES), horizontal=True, label_visibility="collapsed", format_func=MODES.get, key="su_mode")
    args = _known_mode() if mode == "known" else _keyboard_mode(mode)
    with st.spinner("⏳ أحل المتتالية…"):
        d = solve(mode, args)
    if d.get("error"):
        with st.container(key="ls_err"):
            st.warning("⚠️ " + d["error"])
        go = st.session_state.pop("su_go", None)
        if go:
            ui.scroll_to("ls_err", go)
        return
    st.markdown("<div class='ls-step'>③ النتيجة</div>", unsafe_allow_html=True)
    with st.container(key="ls_sum"):
        st.latex(d["head"])
        if ui.full():
            ui.items(d["tiles"])
    go = st.session_state.pop("su_go", None)
    if go:
        ui.scroll_to("ls_sum", go)
    ui.sections(d["free"], 1, "f")
    if len(d["terms"]) > 2:
        with st.container(key="ls_sec_plot"):
            ui.title("التمثيل البياني", len(d["free"]) + 1)
            plot(d)
    if not ui.full():
        ui.locked("الحل الكامل لهذه المتتالية", "الحدود الأولى والرسم مجانًا")
        return
    ui.sections(d["full"], len(d["free"]) + 2, "s")
