# -*- coding: utf-8 -*-
"""The page of antiderivatives and integrals: antiderivative, integral, area, check -> drawing (free), then the solution step by step."""
import json
import os

import streamlit as st
import streamlit.components.v1 as components

import icons
import integ_engine as G
import integ_text as T
import lessonexport
import lessonpdf
import lessonui as ui
from integ_prim import Bad, parse
from mathinput_convert import ascii_to_app

DIR = os.path.dirname(os.path.abspath(__file__))
MODES = {"prim": "دالة أصلية  \n$F'(x)=f(x)$", "int": "حساب تكامل  \n$\\int_a^b f(x)\\,\\mathrm{d}x$", "area": "حساب مساحة  \nمنحنى، منحنيان، $\\lambda$", "check": "التحقق من $F$  \nأو تعيين $a$، $b$، $c$"}
# fields of the keyboard, in this order: f, g, h, k   (label, LaTeX of the fields, the same as text)
EX = {
    "prim": [("لوغاريتم  \n2019", (r"\ln\left(x\right)", "", "3", "0"), ("ln(x)", "", "3", "0")),
             ("تجزئة  \n2016", (r"\left(x^{2}+3x+2\right)e^{-x}", "", "", ""), ("(x^2+3x+2)e^(-x)", "", "", "")),
             ("كسر  \n2008", (r"\frac{x^{3}+3x^{2}+3x+2}{\left(x+1\right)^{2}}", "", "0", "0"), ("(x^3+3x^2+3x+2)/(x+1)^2", "", "0", "0")),
             ("لوغاريتم  \n2018", (r"\frac{1+\ln\left(x\right)}{1+x\ln\left(x\right)}", "", "1", "0"), ("(1+ln(x))/(1+x ln(x))", "", "1", "0")),
             ("أسية  \n2009", (r"\frac{2}{e^{x}+1}", "", "", ""), ("2/(e^x+1)", "", "", "")),
             ("أسية  \nمركبة", (r"\left(x+1\right)e^{x^{2}+2x-5}", "", "", ""), ("(x+1)e^(x^2+2x-5)", "", "", "")),
             ("جذر", (r"\frac{5x}{\sqrt{x^{2}+1}}", "", "0", "1"), ("5x/sqrt(x^2+1)", "", "0", "1")),
             ("مثلثية", (r"x\sin\left(x\right)", "", "0", "0"), ("x sin(x)", "", "0", "0"))],
    "int": [("تجزئة", (r"x\ln\left(x\right)", "", "1", "e"), ("x ln(x)", "", "1", "e")),
            ("مطلقة  \n2009", (r"\left|x\right|+\frac{4}{x+1}", "", r"-\frac{1}{2}", r"\frac{1}{2}"), ("abs(x)+4/(x+1)", "", "-1/2", "1/2")),
            ("أسية  \n2014", (r"\frac{e^{x}-1}{e^{x}-x}", "", "0", "1"), ("(e^x-1)/(e^x-x)", "", "0", "1")),
            ("مثلثية", (r"\sin\left(x\right)^{2}", "", "0", r"\pi"), ("sin(x)^2", "", "0", "pi"))],
    "area": [("المحور  \n2026", (r"x^{2}+2x-4x\ln\left(x\right)", "", "1", "e"), ("x^2+2x-4x ln(x)", "", "1", "e"), 1),
             ("مستقيم  \n2022", (r"1+\left(x-1\right)\ln\left(x\right)", "x", "1", "e"), ("1+(x-1)ln(x)", "x", "1", "e"), 2),
             ("منحنيان  \n2019", (r"e^{x}-\frac{1}{2}ex^{2}", "e^{x}-ex", "0", "2"), ("e^x-1/2 e x^2", "e^x-e x", "0", "2"), 2),
             ("مستقيم  \n2025", (r"x+\left(x^{2}+1\right)e^{-x}", "x", "0", "1"), ("x+(x^2+1)e^(-x)", "x", "0", "1"), 2),
             ("$\\lambda$  \nونهاية", ("x+1+e^{-x}", "x+1", "0", r"\lambda"), ("x+1+e^(-x)", "x+1", "0", "lambda"), 2),
             ("$\\lambda$  \n2011", (r"\left(3x+4\right)e^{x}", "", r"\lambda", r"-\frac{4}{3}"), ("(3x+4)e^x", "", "lambda", "-4/3"), 1),
             ("جزءان", ("x^{2}-1", "", "0", "2"), ("x^2-1", "", "0", "2"), 1),
             ("نقط  \nالتقاطع", ("4-x^{2}", "x+2", "", ""), ("4-x^2", "x+2", "", ""), 1)],
    "check": [("تعيين  \n2016", (r"\left(ax^{2}+bx+c\right)e^{-x}", r"\left(x^{2}+3x+2\right)e^{-x}", "", ""), ("(a x^2+b x+c)e^(-x)", "(x^2+3x+2)e^(-x)", "", "")),
              ("تعيين  \n2012", (r"\left(ax+b\right)e^{x}", "xe^{x}", "", ""), ("(a x+b)e^x", "x e^x", "", "")),
              ("تحقق  \n2023", (r"x\left(\left(\ln x\right)^{3}-3\left(\ln x\right)^{2}+3\ln x-3\right)", r"\left(\left(\ln x\right)^{2}-3\right)\ln x", "", ""),
               ("x((ln(x))^3-3(ln(x))^2+3ln(x)-3)", "((ln(x))^2-3)ln(x)", "", "")),
              ("تحقق  \n2017", (r"2x+\left(x^{2}+2x+2\right)e^{1-x}", "2-x^{2}e^{1-x}", "", ""), ("2x+(x^2+2x+2)e^(1-x)", "2-x^2 e^(1-x)", "", ""))]}
LAB = {"prim": ("f(x) =", "", "x_{0} =", "y_{0} ="), "int": ("f(x) =", "", "a =", "b ="), "area": ("f(x) =", "g(x) =", "a =", "b ="), "check": ("F(x) =", "f(x) =", "", "")}
KEYS = {"prim": "x", "int": "x", "area": "xl", "check": "xabc"}
TIP = {"prim": "الشرط $F(x_0)=y_0$ اختياري: اترك الخانتين فارغتين إن لم يُعطَ.", "int": "اكتب حدّي التكامل $a$ و $b$ (عدد، كسر، $e$، $\\ln 2$، $\\pi$…).",
       "area": "$g(x)$ فارغة: المساحة مع محور الفواصل. $g(x)=x+1$: مستقيم $(\\Delta)$. الحدّان فارغان: بين نقط التقاطع. ويُقبل $\\lambda$ في أحد الحدّين.",
       "check": "اكتب $F$ كما أُعطيت في التمرين، مع الحروف $a$، $b$، $c$ إن كانت مجهولة."}
GO = {"prim": "تعيين الدالة الأصلية", "int": "حساب التكامل", "area": "حساب المساحة", "check": "تحقق"}


# ------------------------------------------------------------------ calculation -> plain data (cached)
def _solve(mode, a):
    P = lambda t, **k: parse(t, **k) if str(t or "").strip() else None
    if mode == "prim":
        f, x0, y0 = parse(a[0]), P(a[2]), P(a[3])
        if (x0 is None) != (y0 is None):
            raise Bad("اكتب $x_0$ و $y_0$ معًا، أو اترك الخانتين فارغتين.")
        r = G.analyse_prim(f, _number(x0, "x_0"), _number(y0, "y_0"), a[4])
        w = (T.prim, r)
    elif mode == "int":
        f, p, q = parse(a[0]), _number(P(a[2]), "a"), _number(P(a[3]), "b")
        r = G.analyse_int(f, p, q)
        w = (T.integral, r | {"f": f}, p, q)
    elif mode == "area":
        g = P(a[1])
        b = [_number(P(t, lam=True), n) for t, n in ((a[2], "a"), (a[3], "b"))]
        f, line = parse(a[0]), g is not None and g.is_polynomial(G.x) and G.sp.degree(g, G.x) <= 1 and g != 0
        r = G.analyse_area(f, g, *b, a[4], a[5], line=line, volume=a[6])
        w = (T.area, r, f, g, *b, a[4], a[5], line)
    else:
        if not str(a[1] or "").strip():
            raise Bad("اكتب الدالة $f(x)$ أيضًا.")
        F, f = parse(a[0], "abc"), parse(a[1])
        r = G.analyse_check(F, f)
        w = (T.check, r, F, f)
    return {k: r[k] for k in ("free", "full", "head", "tiles", "intervals", "k", "plot")} | {"stmt": words(*w)}


def words(fn, *a):
    """the exercise in words for the PDF; None (no PDF button) rather than no solution"""
    try:
        return fn(*a)
    except Exception:
        if os.environ.get("LESSON_TEST"):
            raise
        return None


def _number(v, name):
    if v is not None and v.has(G.x):
        raise Bad(f"القيمة ${name}$ عدد: لا تكتب فيها $x$.")
    return v


@st.cache_data(show_spinner=False, max_entries=200)
def solve(mode, args):
    """-> plain data for the page, or {'error': message}"""
    try:
        d = ui.run(_solve, (mode, args), 30)
    except Bad as e:
        return {"error": str(e)}
    except Exception:
        return {"error": "تعذّر الحساب لهذه العبارة. راجعها أو جرّب كتابة أبسط."}
    return d or {"error": "الحساب طويل جدًا لهذه العبارة. جرّب عبارة أبسط."}


TITLE = {"prim": "الدوال الأصلية", "int": "الحساب التكاملي", "area": "حساب المساحات", "check": "الدوال الأصلية"}


@st.cache_data(show_spinner=False, max_entries=40)
def _pdf(mode, args, fmt="pdf"):
    b = ui.run(lessonexport.make, (fmt, TITLE[mode], solve(mode, args)["stmt"]), 40)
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
    with open(os.path.join(DIR, "integ_plot.html"), encoding="utf-8") as f:
        return f.read()


def plot(p, mode, full):
    d = {"f": p["f"], "g": p.get("g"), "win": p["win"], "ywin": p["ywin"], "names": p["names"], "area": p.get("area"), "cuts": p.get("cuts") or [], "lam": p.get("lam"), "pt": p.get("pt"),
         "mean": p.get("mean") if full else None, "show": bool(full), "word": "الحيز المطلوب" if mode == "area" else "التكامل"}
    if not full and d["names"][-1] == "F":          # the curve of the antiderivative belongs to the full solution
        d["g"], d["pt"] = None, None
        d["ywin"] = G.window(p["win"][0], p["win"][1], [p["f"]])
    if d["g"] is None:
        d["names"] = d["names"][:1]
    components.html(_tpl().replace("__DATA__", json.dumps(d, allow_nan=False)), height=520)


# ------------------------------------------------------------------ page
def _load(mode, e):
    st.session_state[f"in_tex_{mode}"], st.session_state[f"in_{mode}"] = e[1], e[2]
    st.session_state[f"in_sync_{mode}"] = st.session_state.get(f"in_sync_{mode}", 0) + 1
    if mode == "area":
        st.session_state.in_ci = st.session_state.in_cj = float(e[3])


def _fields(mode):
    if f"in_{mode}" not in st.session_state:
        _load(mode, EX[mode][0])
    elif mode == "area":                             # Streamlit forgets a widget that was not on the screen
        for k in ("in_ci", "in_cj"):
            st.session_state[k] = st.session_state.get(k, 1.0)
    st.markdown("<div class='ls-step'>② اكتب المعطيات، أو اختر مثالًا</div>", unsafe_allow_html=True)
    for i in range(0, len(EX[mode]), 4):
        with st.container(key=f"ls_ex_{mode}{i}"):
            for j, (col, e) in enumerate(zip(st.columns(4), EX[mode][i:i + 4])):
                if col.button(e[0], key=f"in_ex_{mode}_{i + j}", width="stretch"):
                    _load(mode, e)
    ui.items([("text", TIP[mode])])
    t, b = st.session_state[f"in_tex_{mode}"], LAB[mode]
    v = ui.keyboard(f"in_kbd_{mode}", t[0], t[1], letters=KEYS[mode], f_label=b[0], g_label=b[1], h_latex=t[2], h_label=b[2], k_latex=t[3], k_label=b[3], go=GO[mode],
                    sync=st.session_state[f"in_sync_{mode}"])
    if v and v.get("n") != st.session_state.get(f"in_n_{mode}"):
        st.session_state[f"in_n_{mode}"] = v.get("n")
        st.session_state[f"in_{mode}"] = tuple(ascii_to_app(v.get(k) or "") if b[i] else "" for i, k in enumerate("fghk"))
        st.session_state.in_go = st.session_state.get("in_go", 0) + 1
    return st.session_state[f"in_{mode}"]


def page():
    st.markdown("<div class='ls-hero'>" + icons.img('primitives') + "<b>الدوال الأصلية والحساب التكاملي</b>دالة أصلية، تكامل بالتجزئة، قيمة متوسطة، مساحة مظللة بجدول الوضع النسبي، ونهاية $\\mathcal{A}(\\lambda)$</div>".replace("$\\mathcal{A}(\\lambda)$", "A(λ)")
                + "<div class='ls-step'>① ماذا تريد أن تحسب؟</div>", unsafe_allow_html=True)
    with st.container(key="ls_mode_k_integ"):
        mode = st.radio("ماذا تحسب", list(MODES), horizontal=True, label_visibility="collapsed", format_func=MODES.get, key="in_mode")
    a = _fields(mode)
    if mode == "area":
        with st.container(key="ls_row_unit"):
            c1, c2 = st.columns(2)
        ci = c1.number_input("الوحدة على محور الفواصل (cm)", .1, 10.0, step=.5, format="%.1f", key="in_ci")
        cj = c2.number_input("الوحدة على محور التراتيب (cm)", .1, 10.0, step=.5, format="%.1f", key="in_cj")
        vol = not a[1].strip() and st.toggle("احسب أيضًا حجم المجسم الناتج عن دوران المنحنى حول محور الفواصل", key="in_vol")
        args = (*a, _int(ci), _int(cj), bool(vol) and "lambda" not in a[2] + a[3])
    elif mode == "prim":
        args = (*a, st.session_state.get("in_at_" + a[0]))
    else:
        args = a
    with st.spinner("⏳ أحسب…"):
        d = solve(mode, args)
    if d.get("error"):
        with st.container(key="ls_err"):
            st.warning("⚠️ " + d["error"])
        go = st.session_state.pop("in_go", None)
        if go:
            ui.scroll_to("ls_err", go)
        return
    if mode == "prim" and len(d["intervals"]) > 1 and not a[2].strip():
        st.markdown("<div class='ls-step'>المجال</div>", unsafe_allow_html=True)
        with st.container(key="ls_mode_k_dom"):
            st.radio("المجال", range(len(d["intervals"])), index=d["k"] if "in_at_" + a[0] not in st.session_state else None, horizontal=True, label_visibility="collapsed",
                     format_func=lambda i: f"${d['intervals'][i]}$", key="in_at_" + a[0])
    ui.result_title("③ الحل")
    ex = ("integ", mode, tuple(a))
    full = ui.open_for(*ex)
    go = st.session_state.pop("in_go", None)
    if go:
        ui.scroll_to("ls_res", go)
    ui.sections(d["free"], 1, "f")
    k = len(d["free"]) + 1
    with st.container(key="ls_sec_plot"):
        ui.title("التمثيل البياني", k)
        plot(d["plot"], mode, full)
    if not full:
        ui.locked("الحل الكامل خطوة بخطوة", "الرسم مجانًا", d["full"], *ex)
        return
    ui.opened(*ex)
    ui.sections(d["full"], k + 1, "s")
    if d.get("stmt"):
        ui.pdf_button(("integ", mode, args), lambda fmt: pdf(mode, args, fmt), "tamrin_takamul.pdf")


def _int(v):
    return int(v) if float(v).is_integer() else float(v)
