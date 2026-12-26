# -*- coding: utf-8 -*-
"""The sequences page: five kinds of data -> first terms and drawing (free), then the solution step by step."""
import json
import math
import os

import streamlit as st
import streamlit.components.v1 as components

import icons
import lessonexport
import lessonpdf
import lessonui as ui
import suites_engine as S
import suites_pair as P
import suites_text as T
from mathinput_convert import ascii_to_app

DIR = os.path.dirname(os.path.abspath(__file__))
MODES = {"rec": "تراجعية  \n$u_{n+1}=f(u_n)$", "pair": "متتاليتان  \n$u_n$ و $v_n$", "exp": "صريحة  \n$u_n=g(n)$",
         "known": "حسابية أو هندسية  \nحد + أساس، أو حدّان", "sys": "حسابية أو هندسية  \nجملة معادلتين"}
# (label, f or g in LaTeX, u0 in LaTeX)
EX = {"rec": [("تآلفية", r"\frac{3}{4}u_{n}+1", "1"), ("ناطقة", r"\frac{4u_{n}}{u_{n}+2}", "1"), ("جذر", r"\sqrt{2u_{n}+3}", "1"), ("بالعدد n", r"3u_{n}-2n+3", "0")],
      "exp": [("أسية", r"3\left(\frac{1}{2}\right)^{n}+2", ""), ("ناطقة", r"\frac{2n+1}{n+1}", ""), ("مع e", r"ne^{-n}", ""), ("جذور", r"\sqrt{n+1}-\sqrt{n}", "")]}
ASC = {r"\frac{3}{4}u_{n}+1": "3/4 x+1", r"\frac{4u_{n}}{u_{n}+2}": "4x/(x+2)", r"\sqrt{2u_{n}+3}": "sqrt(2x+3)", r"3u_{n}-2n+3": "3x-2n+3",
       r"3\left(\frac{1}{2}\right)^{n}+2": "3(1/2)^n+2", r"\frac{2n+1}{n+1}": "(2n+1)/(n+1)", r"ne^{-n}": "n e^(-n)", r"\sqrt{n+1}-\sqrt{n}": "sqrt(n+1)-sqrt(n)"}

# Bac exercises: (label, u_{n+1}, u0, v_n) in LaTeX, then the same three for the engine
PAIR = [("ناطقة  \n2026", (r"\frac{4u_{n}}{u_{n}+2}", "4", r"\frac{u_{n}-2}{u_{n}}"), ("4x/(x+2)", "4", "(u_n-2)/u_n")),
        ("تآلفية  \n2023", (r"\frac{4}{5}u_{n}+1", "0", "u_{n}-5"), ("4/5 x+1", "0", "u_n-5")),
        ("حسابية  \n2018", (r"1-\frac{9}{u_{n}+5}", "1", r"\frac{1}{u_{n}+2}"), ("1-9/(x+5)", "1", "1/(u_n+2)")),
        ("لوغاريتم  \n2025", (r"2\sqrt{u_{n}}", "e^{2}", r"\ln\left(u_{n}\right)-2\ln\left(2\right)"), ("2sqrt(x)", "e^2", "ln(u_n)-2ln(2)")),
        ("مختلطة  \n2020", ("3u_{n}-2n+3", "0", "u_{n}-n+1"), ("3x-2n+3", "0", "u_n-n+1")),
        ("قوى  \n2026", (r"u_{n}-3\times2^{n}", "1", r"\frac{u_{n}}{2^{n}}+3"), ("x-3*2^n", "1", "u_n/2^n+3")),
        ("مربع  \n2021", (r"\sqrt{2+\frac{1}{2}u_{n}^{2}}", "1", "u_{n}^{2}-4"), ("sqrt(2+1/2 x^2)", "1", "u_n^2-4")),
        ("فرق  \n2022", (r"\frac{1}{2}\left(u_{n}-2\right)", "0", r"\frac{1}{u_{n+1}-u_{n}}"), ("1/2*(x-2)", "0", "1/(u_(n+1)-u_n)"))]
# (label, (equation 1, equation 2) in LaTeX, the same as text, kind, first rank, condition)
SYS = [("جداء  \n2009", ("u_{1}+2u_{2}+u_{3}=32", r"u_{1}\times u_{2}\times u_{3}=216"), ("u_1+2u_2+u_3=32", "u_1*u_2*u_3=216"), "g", 1, "inc"),
       ("لوغاريتم  \n2016", (r"\ln\left(u_{1}\right)+\ln\left(u_{2}\right)=11", r"u_{1}+u_{2}=e^{4}\left(1+e^{3}\right)"), ("ln(u_1)+ln(u_2)=11", "u_1+u_2=e^4(1+e^3)"), "g", 0, "inc"),
       ("أسية  \n2022", (r"u_{0}\times u_{2}=e^{2}", r"\ln\left(u_{1}\right)+\ln\left(u_{7}\right)=-4"), ("u_0*u_2=e^2", "ln(u_1)+ln(u_7)=-4"), "g", 0, "pos"),
       ("حسابية  \nمجموع", ("u_{1}+u_{2}+u_{3}=15", r"u_{1}\times u_{2}\times u_{3}=80"), ("u_1+u_2+u_3=15", "u_1*u_2*u_3=80"), "a", 0, "inc")]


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
        p = (st_["p"] + d["p0"] if st_.get("p") else 0) if kind == "rec" else (r["rank"] if r.get("rank") and r["rank"] > d["p0"] else 0)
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


def words(fn, *a):
    """the exercise in words for the PDF; None (no PDF button) rather than no solution"""
    try:
        return fn(*a)
    except Exception:
        if os.environ.get("LESSON_TEST"):
            raise
        return None


def _solve(mode, args):
    if mode == "sys":
        kind, a, b, s, cond = args
        r = P.analyse_sys(kind, a, b, s, cond)
        d = _pack(r, "known")
        e = [P.parse_eq(t) for t in (a, b)]
        d["head"] = r"\begin{cases}" + r"\\[4pt] ".join(f"{P.L(x)}={P.L(y)}" for x, y, _ in e) + r"\end{cases}"
        d["tiles"] = [("result", rf"u_{{{s}}}={S.L(u)}\quad;\quad {'r' if kind == 'a' else 'q'}={S.L(k)}") for u, k in r["first"]]
        k = r["first"][0][1]
        d["limit"] = 0.0 if kind == "g" and abs(S.num(k)) < 1 else None
        d["stmt"] = words(T.system, r, kind, d["head"], s, cond)
        return d
    if mode in ("rec", "pair"):
        f = S.parse(args[0], ("x", "n"))
        u0 = S.parse(args[1], ())
        s = args[2]
        r = S.analyse_rec(f, u0, s, how=args[3] if len(args) > 3 else "u") if mode == "rec" else \
            P.analyse_pair(f, u0, S.parse(args[3], ("x", "n", "w")), s, args[4] if len(args) > 4 else "u")
        d = _pack(r, "rec")
        d["build"] = (r.get("study") or {}).get("build")      # None: no proof by induction; False: only with the variations of f
        if mode == "pair" and r["v_nature"] and r["v_nature"][0] != "c":
            k, q = r["v_nature"]
            d["tiles"].insert(0, ("text", f"$(v_n)$ **{'هندسية' if k == 'g' else 'حسابية'}** أساسها ${'q' if k == 'g' else 'r'}={S.L(q)}$"))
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
        d["head"] = rf"u_{{{s}}}=" + S.L(u0) + r"\quad;\quad u_{n+1}=" + S.L(f.subs(S.x, S.U))
        if mode == "pair":
            d["head"] = r"\begin{gathered}" + d["head"] + r"\\[6pt] " + r["head_v"] + r"\end{gathered}"
        d["stmt"] = words(T.rec, r, f, u0, s, d, r["head_v"] if mode == "pair" else None)
        return d
    if mode == "exp":
        g = S.parse(args[0], ("n",))
        r = S.analyse_exp(g)
        d = _pack(r, "exp")
        pt = S._split(g)      # the pupil's form 3 x (1/2)^n + 2, not 2 + 3 . 2^-n
        d["head"] = "u_{n}=" + (S.lin([(pt[0], S.powl(pt[1])), (pt[2], "n"), (pt[3], "")]) if pt and pt[1] is not None else S.L(g))
        d["stmt"] = words(T.explicit, r, d["head"])
        return d
    kind, p, up, q, uq, ratio, s = args
    v = [S.parse(t, ()) if t else None for t in (up, uq, ratio)]
    r = S.analyse_known(kind, p, v[0], q, v[1], v[2], s)
    d = _pack(r, "known")
    c = r["cases"][0]
    if len(r["cases"]) > 1:
        d["tiles"] = []
    d["limit"] = None if c[0] == 0 or abs(S.num(c[0])) >= 1 or kind == "a" else 0.0
    d["head"] = rf"u_{{{p}}}={S.L(v[0])}\quad;\quad " + (("r=" if kind == "a" else "q=") + S.L(v[2]) if v[2] is not None else rf"u_{{{q}}}={S.L(v[1])}")
    d["stmt"] = words(T.known, r, kind, p, v[0], q, v[1], v[2], s)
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


@st.cache_data(show_spinner=False, max_entries=40)
def _pdf(mode, args, fmt="pdf"):
    b = ui.run(lessonexport.make, (fmt, "المتتاليات العددية", solve(mode, args)["stmt"]), 40)
    if not b:
        raise RuntimeError("pdf")       # a failure is not kept in the cache
    return b


def pdf(mode, args, fmt="pdf"):
    try:
        return _pdf(mode, args, fmt)
    except Exception:
        return None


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


def _first(mode):
    """rank of the first term: 0 or 1"""
    with st.container(key=f"ls_mode_k_first_{mode}"):
        return st.radio("الحد الأول", [0, 1], horizontal=True, label_visibility="collapsed", format_func={0: "الحد الأول $u_0$", 1: "الحد الأول $u_1$"}.get, key=f"su_first_{mode}")


def _how():
    """the way of the proof by induction chosen by the pupil: "u" = building u_{n+1} step by step, "f" = with the variations of f"""
    return st.session_state.get("su_how", st.session_state.get("su_how_kept", "u"))


def _ask_how(d):
    """just above the proof (teacher 2026-12-26: «إما يستعمل البناء أو يستعين باتجاه تغير الدالة f»)"""
    if not d.get("build"):
        st.markdown("<div class='ls-tag'>بناء الحد الموالي خطوة خطوة غير ممكن مع هذه العبارة، لذلك نستعين باتجاه تغير الدالة</div>", unsafe_allow_html=True)
        return
    st.markdown("<div class='ls-step'>اختر طريقة البرهان بالتراجع:</div>", unsafe_allow_html=True)
    with st.container(key="ls_mode_k_how"):
        st.session_state.su_how_kept = st.radio("طريقة البرهان بالتراجع", ["u", "f"], index=int(_how() == "f"), horizontal=True, label_visibility="collapsed", key="su_how",
                                                format_func={"u": "البناء انطلاقًا من $u_n$", "f": "اتجاه تغير الدالة $f$"}.get)


def _keyboard_mode(mode):
    if f"su_{mode}" not in st.session_state:
        _example(mode, *EX[mode][0][1:])
    st.markdown("<div class='ls-step'>② اكتب المتتالية، أو اختر مثالًا</div>", unsafe_allow_html=True)
    with st.container(key=f"ls_ex_{mode}"):
        for col, (lab, f, u0) in zip(st.columns(4), EX[mode]):
            if col.button(lab, key=f"su_ex_{mode}_{lab}", width="stretch"):
                _example(mode, f, u0)
    s = _first(mode) if mode == "rec" else 0
    tex = st.session_state[f"su_tex_{mode}"]
    v = ui.keyboard(f"su_kbd_{mode}", tex[0], tex[1], letters="un" if mode == "rec" else "n", f_label="u_{n+1} =" if mode == "rec" else "u_{n} =",
                    g_label=f"u_{{{s}}} =" if mode == "rec" else "", go="حل المتتالية", sync=st.session_state[f"su_sync_{mode}"])
    if v and v.get("n") != st.session_state.get(f"su_n_{mode}"):
        st.session_state[f"su_n_{mode}"] = v.get("n")
        st.session_state[f"su_{mode}"] = (ascii_to_app(v.get("f") or ""), ascii_to_app(v.get("g") or ""))
        st.session_state.su_go = st.session_state.get("su_go", 0) + 1
    f, u0 = st.session_state[f"su_{mode}"]
    return (f, u0, s, _how()) if mode == "rec" else (f,)


def _known_mode():
    st.markdown("<div class='ls-step'>② نوع المتتالية والمعطيات</div>", unsafe_allow_html=True)
    with st.container(key="ls_mode_k1"):
        kind = st.radio("النوع", ["a", "g"], horizontal=True, label_visibility="collapsed", format_func={"a": "حسابية", "g": "هندسية"}.get, key="su_kind")
    with st.container(key="ls_mode_k2"):
        two = st.radio("المعطيات", [False, True], horizontal=True, label_visibility="collapsed",
                       format_func={False: "حد + الأساس", True: "حدّان"}.get, key="su_two")
    s = _first("known")
    with st.container(key="ls_row1"):
        c1, c2 = st.columns(2)
    p = c1.number_input("رتبة الحد المعلوم $p$", s, 60, 2 if two else s, key=f"su_p{two}{s}")
    up = c2.text_input(f"قيمة الحد $u_{{{p}}}$", "12" if two else "5", key=f"su_up{two}")
    q = uq = ratio = None
    if two:
        with st.container(key="ls_row2"):
            c1, c2 = st.columns(2)
        q = c1.number_input("رتبة الحد الثاني $q$", s, 60, 5, key=f"su_q{s}")
        uq = c2.text_input(f"قيمة الحد $u_{{{q}}}$", "96", key="su_uq")
    else:
        ratio = st.text_input("الأساس " + ("$r$" if kind == "a" else "$q$"), "3" if kind == "a" else "1/2", key=f"su_r{kind}")
    st.markdown("<div class='ls-tag'>يمكنك كتابة كسر مثل 3/4 أو عدد سالب مثل 2-</div>".replace("2-", "<span dir='ltr'>-2</span>"), unsafe_allow_html=True)
    return (kind, int(p), up, None if q is None else int(q), uq, ratio, s)


def _typed(mode, v, fields):
    """the pupil pressed «حل» on the keyboard"""
    if v and v.get("n") != st.session_state.get(f"su_n_{mode}"):
        st.session_state[f"su_n_{mode}"] = v.get("n")
        st.session_state[f"su_{mode}"] = tuple(ascii_to_app(v.get(k) or "") for k in fields)
        st.session_state.su_go = st.session_state.get("su_go", 0) + 1
    return st.session_state[f"su_{mode}"]


def _load(mode, tex, asc, **radios):
    st.session_state[f"su_{mode}"], st.session_state[f"su_tex_{mode}"] = asc, tex
    st.session_state[f"su_sync_{mode}"] = st.session_state.get(f"su_sync_{mode}", 0) + 1
    for k, x in radios.items():
        st.session_state[f"su_{k}_{mode}"] = x


def _pair_mode():
    if "su_pair" not in st.session_state:
        _load("pair", *PAIR[0][1:], first=0)
    st.markdown("<div class='ls-step'>② اكتب المتتاليتين، أو اختر تمرين بكالوريا</div>", unsafe_allow_html=True)
    for i in (0, 4):
        with st.container(key=f"ls_ex_pair{i}"):
            for col, (lab, tex, asc) in zip(st.columns(4), PAIR[i:i + 4]):
                if col.button(lab, key=f"su_ex_pair_{lab}", width="stretch"):
                    _load("pair", tex, asc, first=0)
    s = _first("pair")
    t = st.session_state.su_tex_pair
    v = ui.keyboard("su_kbd_pair", t[0], t[1], letters="uv", f_label="u_{n+1} =", g_label=f"u_{{{s}}} =", h_latex=t[2], h_label="v_{n} =", go="حل التمرين",
                    sync=st.session_state.su_sync_pair)
    f, u0, h = _typed("pair", v, "fgh")
    return (f, u0, s, h, _how())


COND = {"": "بدون شرط", "pos": "حدودها موجبة", "inc": "متزايدة تمامًا", "dec": "متناقصة تمامًا"}


def _sys_mode():
    def load(e):
        _load("sys", e[1], e[2], kind=e[3], first=e[4], cond=e[5])
    if "su_sys" not in st.session_state:
        load(SYS[0])
    st.markdown("<div class='ls-step'>② اكتب المعادلتين، أو اختر مثالًا</div>", unsafe_allow_html=True)
    with st.container(key="ls_ex_sys"):
        for col, e in zip(st.columns(4), SYS):
            if col.button(e[0], key=f"su_ex_sys_{e[0]}", width="stretch"):
                load(e)
    with st.container(key="ls_mode_k_sys1"):
        kind = st.radio("النوع", ["a", "g"], horizontal=True, label_visibility="collapsed", format_func={"a": "حسابية", "g": "هندسية"}.get, key="su_kind_sys")
    s = _first("sys")
    with st.container(key="ls_mode_k_sys2"):
        cond = st.radio("الشرط", list(COND), horizontal=True, label_visibility="collapsed", format_func=COND.get, key="su_cond_sys")
    t = st.session_state.su_tex_sys
    v = ui.keyboard("su_kbd_sys", t[0], t[1], letters="sys", f_label="(1)", g_label="(2)", go="حل الجملة", sync=st.session_state.su_sync_sys)
    a, b = _typed("sys", v, "fg")
    return (kind, a, b, s, cond)


def page():
    st.markdown("<div class='ls-hero'>" + icons.img('suites', 84) + "<b>المتتاليات العددية</b>حدود أولى، رسم، برهان بالتراجع، اتجاه التغير، نهاية، حد عام ومجموع</div>"
                "<div class='ls-step'>① كيف أُعطيت المتتالية؟</div>", unsafe_allow_html=True)
    with st.container(key="ls_mode5"):
        mode = st.radio("كيف أعطيت", list(MODES), horizontal=True, label_visibility="collapsed", format_func=MODES.get, key="su_mode")
    args = {"known": _known_mode, "pair": _pair_mode, "sys": _sys_mode}.get(mode, lambda: _keyboard_mode(mode))()
    with st.spinner("⏳ أحل المتتالية…"):
        d = solve(mode, args)
    if d.get("error"):
        with st.container(key="ls_err"):
            st.warning("⚠️ " + d["error"])
        go = st.session_state.pop("su_go", None)
        if go:
            ui.scroll_to("ls_err", go)
        return
    ui.result_title("③ الحل")
    go = st.session_state.pop("su_go", None)
    if go:
        ui.scroll_to("ls_res", go)
    ui.sections(d["free"], 1, "f")
    if len(d["terms"]) > 2:
        with st.container(key="ls_sec_plot"):
            ui.title("التمثيل البياني", len(d["free"]) + 1)
            plot(d)
    ex = ("suites", mode, args[:-1] if mode in ("rec", "pair") else args)      # the way of the proof is not another exercise
    if not ui.open_for(*ex):
        ui.locked("الحل الكامل لهذه المتتالية", "الحدود الأولى والرسم مجانًا", d["full"], *ex)
        return
    ui.opened(*ex)
    k = next((i for i, (t, _) in enumerate(d["full"]) if t.startswith("البرهان بالتراجع")), 0)
    ui.sections(d["full"][:k], len(d["free"]) + 2, "s")
    if k:
        _ask_how(d)
    ui.sections(d["full"][k:], len(d["free"]) + 2 + k, "s")
    if d.get("stmt"):
        ui.pdf_button(("suites", mode, args), lambda fmt: pdf(mode, args, fmt), "tamrin_mutataliyat.pdf")
