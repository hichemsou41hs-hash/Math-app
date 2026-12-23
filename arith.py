# -*- coding: utf-8 -*-
"""The page of arithmetic (رياضيات وتقني رياضي): a x + b y = c, remainders of powers, congruences, PGCD and PPCM, numeration -> first results and drawing (free),
then the solution step by step and the exercise in a PDF."""
import streamlit as st

import arith_engine as E
import arith_more as M
import icons
import lessonexport
import lessonpdf
import lessonui as ui
from arith_num import Bad, parse, whole
from mathinput_convert import ascii_to_app

MODES = {"eq": "المعادلة  \n$ax+by=c$", "pow": "بواقي القوى  \n$a^n\\equiv r\\,[m]$", "cong": "الموافقات  \n$ax\\equiv b\\,[n]$", "gcd": "القواسم  \nPGCD و PPCM", "base": "أنظمة التعداد  \n$\\overline{abc}^{(7)}$"}
COND = {"": "بلا شرط", "nat": "x و y عددان طبيعيان", "gcd": "PGCD(x ; y) = d", "mg": "\u2066PGCD(x ; y) = d\u2069 و \u2066PPCM(x ; y) = m\u2069", "rel": "αx + βy = γ", "abs": "\u2066|αx + βy + γ| ≤ K\u2069", "cong": "αx + βy ≡ γ [m]"}
# fields of each condition: key, label, name in the messages, smallest value, may be empty
CF = {"gcd": [("d", "$d$ (اختياري)", "القاسم d", 1, True)], "mg": [("d", "$d$", "القاسم d", 1, False), ("m", "$m$", "المضاعف m", 1, False)],
      "rel": [("al", "$\\alpha$", "المعامل α", None, True), ("be", "$\\beta$", "المعامل β", None, True), ("ga", "$\\gamma$", "العدد γ", None, True)],
      "abs": [("al", "$\\alpha$", "المعامل α", None, True), ("be", "$\\beta$", "المعامل β", None, True), ("ga", "$\\gamma$", "العدد γ", None, True), ("K", "$K$", "العدد K", 0, False)],
      "cong": [("al", "$\\alpha$", "المعامل α", None, True), ("be", "$\\beta$", "المعامل β", None, True), ("ga", "$\\gamma$", "العدد γ", None, True), ("K", "$m$", "الترديد m", 2, False)]}
GSUB = {"two": "عددان $a$ و $b$", "one": "عدد واحد  \nأولي؟ قواسمه", "find": "تعيين $a$ و $b$", "expr": "عبارات بدلالة $n$"}
XSUB = {"gcd": "$\\mathrm{PGCD}(a;b)$  \nحسب قيم $n$", "div": "$b$ يقسم $a$  \nقيم $n$"}
BSUB = {"conv": "تحويل  \nمن أساس إلى آخر", "dig": "أرقام مجهولة  \n$\\alpha$، $\\beta$، $\\gamma$", "rad": "أساس مجهول  \n$x$"}
NAME = {"a": "المعامل a", "b": "المعامل b", "c": "العدد c", "x0": "العدد x₀", "y0": "العدد y₀"}


def _e(**k):
    return k


def _ab(al=1, be=0, ga=0, K=""):
    return {"u_al": str(al), "u_be": str(be), "u_ga": str(ga), "u_K": str(K)}


# examples of the Bac: values of the fields; tex / asc: what the keyboard shows and what it means
EX = {
    "eq": [("رياضيات  \n2025", _e(a="13", b="-2", c="35", cond="gcd", u_d="35")), ("رياضيات  \n2026", _e(a="675", b="-525", c="825", x0="2", y0="1", cond="gcd", u_d="11")),
           ("تقني  \n2025", _e(a="116", b="-81", c="2", x0="7", y0="10")), ("تقني  \n2026", _e(a="2", b="3", c="39", cond="nat")),
           ("رياضيات  \n2024", _e(a="7", b="-13", c="29", cond="abs", **_ab(1, -1, -5, 6))), ("تقني  \n2024", _e(a="7", b="-8", c="2", x0="6", y0="5", cond="gcd", u_d="2")),
           ("رياضيات  \n2012", _e(a="2011", b="-1432", c="31")), ("بلا حلول", _e(a="6", b="9", c="4"))],
    "pow": [("$4^n$ على $7$", _e(tex="4^{n}", asc="4^n", m="7")), ("رياضيات  \n2023", _e(tex="3n+9^{n}", asc="3n+9^n", m="11", r="1444", s="2023", q="5")),
            ("$1945^{2023}$", _e(tex="1945^{2023}", asc="1945^2023", m="11")), ("رياضيات  \n2024", _e(tex=r"2024\times 3^{1445}+2023^{4n+2}+9^{2n+3}", asc="2024*3^1445+2023^(4n+2)+9^(2n+3)", m="5", r="0")),
            ("رياضيات  \n2021", _e(tex=r"2021^{2n}+1441^{n}+2\times 1442^{n}", asc="2021^(2n)+1441^n+2*1442^n", m="6", r="0")), ("رياضيات  \n2022", _e(tex=r"\left(2021^{2022}+1962^{1443}\right)^{1954}-2", asc="(2021^2022+1962^1443)^1954-2", m="7", r="0")),
            ("رياضيات  \n2013", _e(tex="4^{5n}+4^{n}+n", asc="4^(5n)+4^n+n", m="11", r="0", s="2", q="10")), ("رياضيات  \n2012", _e(tex="2010^{n}+2011^{n}+1432^{n}", asc="2010^n+2011^n+1432^n", m="7", r="0"))],
    "cong": [("$7x\\equiv 4$  \n$[18]$", _e(csub="eq", tex=("7x", "4"), asc=("7x", "4"), n="18", lim="")), ("$2x^2\\equiv 5$  \n$[9]$", _e(csub="eq", tex=("2x^{2}", "5"), asc=("2x^2", "5"), n="9", lim="")),
             ("جملة  \n2018", _e(csub="sys", R=(("2019", "2017"), ("2019", "1009"), ("", "")), lim="")), ("جملة  \nثلاثية", _e(csub="sys", R=(("1", "2"), ("2", "3"), ("3", "5")), lim="100"))],
    "two": [("$2016$ و $1980$", _e(g_a="2016", g_b="1980")), ("$2025$ و $1446$", _e(g_a="2025", g_b="1446")), ("$1962$ و $1954$", _e(g_a="1962", g_b="1954"))],
    "one": [("$2023$", _e(g_v="2023")), ("$1009$", _e(g_v="1009")), ("$31328$", _e(g_v="31328"))],
    "find": [("رياضيات  \n2023", _e(kind="quad", g_K="2023", g_al="1", g_be="3")), ("تقني  \n2017", _e(kind="lin", g_K="2017", g_al="2", g_be="-1")), ("رياضيات  \n2015", _e(kind="diff", g_K="31328", g_d="2")), ("المجموع  \n72", _e(kind="sum", g_K="72", g_d="6"))],
    "expr": [("رياضيات  \n2022", _e(xsub="gcd", tex=("n^{3}+5n^{2}+7n+9", "n+2"), asc=("n^3+5n^2+7n+9", "n+2"))), ("رياضيات  \n2020", _e(xsub="gcd", tex=("4n+1", "3n+2"), asc=("4n+1", "3n+2"))),
             ("رياضيات  \n2026", _e(xsub="gcd", tex=("77n^{2}+44n", "99n^{2}+55n"), asc=("77n^2+44n", "99n^2+55n"))), ("$2n+27$  \nعلى $n+1$", _e(xsub="div", tex=("2n+27", "n+1"), asc=("2n+27", "n+1"), set="N"))],
    "conv": [("تقني  \n2024", _e(b_t="197", b_p="10", b_q="12")), ("رياضيات  \n2013", _e(b_t="10141", b_p="5", b_q="10")), ("من $2$ إلى $7$", _e(b_t="11111101000", b_p="2", b_q="7"))],
    "dig": [("رياضيات  \n2023", _e(d_t1="5ab0", d_p1="7", d_t2="ba87", d_p2="9", dk="two")), ("رياضيات  \n2025", _e(d_t1="1aabb1", d_p1="4", d_t2="1ab13", d_p2="6", dk="two")),
            ("رياضيات  \n2021", _e(d_t1="ab0cb", d_p1="5", d_t2="a7c5", d_p2="8", dk="two")), ("رياضيات  \n2024", _e(d_t1="5a2b", d_p1="7", d_r="4", d_m="5", dk="cong"))],
    "rad": [("$\\overline{352}$", _e(r_t="352", r_V="290")), ("$\\overline{1413}$", _e(r_t="1413", r_V="549")), ("$\\overline{145}$", _e(r_t="145", r_V="197"))],
}
GO = {"eq": "حل المعادلة", "pow": "ادرس البواقي", "cong": "حل", "gcd": "حل التمرين", "base": "حل التمرين"}
CSS = """<style>
.stApp div[class*="st-key-ar_"] input { direction: ltr; text-align: center; }
.stApp div[class*="st-key-ar_"] label p { font-size: 14.5px !important; }
.stApp div[class*="st-key-ar_g"] div[data-testid="stHorizontalBlock"] { flex-wrap: nowrap !important; gap: 8px !important; direction: ltr; margin-bottom: 0; align-items: flex-end; }
.stApp div[class*="st-key-ar_g"] div[data-testid="stColumn"] { min-width: 0 !important; flex: 1 1 0 !important; }
.stApp div[class*="st-key-ar_g"] label { width: 100%; justify-content: center; }
.stApp div[data-testid="stSelectbox"] [role="group"] { background: rgba(8,18,28,.6) !important; border: 1px solid rgba(143,214,232,.35) !important; border-radius: 12px !important; direction: rtl; }
.stApp div[data-testid="stSelectbox"] [role="group"] input { direction: rtl !important; text-align: right !important; font-size: 15px !important; padding: 0 12px 0 0 !important; text-overflow: ellipsis; cursor: pointer; }
[role="listbox"] [role="option"], [role="listbox"] [role="option"] * { direction: rtl !important; text-align: right !important; font-family: Tajawal, sans-serif !important; font-size: 15.5px; white-space: normal !important; }
.stApp div[class*="st-key-ls_ex_ar"] button p { direction: rtl; }
</style>"""


def _select(label, options, **k):
    """a list without typing: no phone keyboard over the choices (older Streamlit: an ordinary list)"""
    try:
        return st.selectbox(label, options, filter_mode=None, **k)
    except TypeError:
        return st.selectbox(label, options, **k)


# ------------------------------------------------------------------ calculation -> plain data (cached)
def _solve(mode, a):
    if mode == "eq":
        v, cond, w = a
        n = [whole(t, NAME[k]) for k, t in zip("abc", v)]
        x0, y0 = (whole(t, NAME[k], empty=True) for k, t in zip(("x0", "y0"), v[3:]))
        if (x0 is None) != (y0 is None):
            raise Bad("اكتب العددين $x_0$ و $y_0$ معًا، أو اتركهما فارغين.")
        u = tuple((0 if z is None and k in ("al", "be", "ga") else z) for (k, _, _, _, _), z in zip(CF.get(cond, []), (whole(t, nm, lo, empty=em) for (_, _, nm, lo, em), t in zip(CF.get(cond, []), w))))
        r = E.analyse_eq(*n, None if x0 is None else (x0, y0), (cond, *u))
    elif mode == "pow":
        f, m, rr, s, q = a
        s, q = whole(s, "العدد s", empty=True), whole(q, "العدد q", 2, 1000, True)
        if (s is None) != (q is None):
            raise Bad("في الشرط $n\\equiv s\\,[q]$ اكتب العددين معًا، أو اتركهما فارغين.")
        rr = whole(rr, "الباقي r", empty=True)
        if s is not None and rr is None:
            raise Bad("مع الشرط على $n$ اكتب أيضًا الباقي المطلوب $r$.")
        r = E.analyse_mod(parse(f), whole(m, "الترديد m", 2), rr, None if s is None else (s, q))
    elif mode == "cong":
        if a[0] == "eq":
            _, f, g, n, lim = a
            r = E.analyse_cong(parse(f, "x"), parse(g, "x"), whole(n, "الترديد n", 2), whole(lim, "الحد الأعلى", 1, 10 ** 6, True))
        else:
            R = []
            for i, (x, m) in enumerate(a[1]):
                if i == 2 and not x.strip() and not m.strip():
                    continue
                R.append((whole(x, f"الباقي {i + 1}"), whole(m, f"الترديد {i + 1}", 2)))
            r = E.analyse_sys(R, whole(a[2], "الحد الأعلى", 1, 10 ** 6, True))
    elif mode == "two":
        r = M.analyse_two(whole(a[0], "العدد a", 2), whole(a[1], "العدد b", 2))
    elif mode == "one":
        r = M.analyse_one(whole(a[0], "العدد", 2))
    elif mode == "find":
        kind, K, d, al, be = a
        K = whole(K, "القيمة المعطاة", 1)
        r = M.analyse_find(kind, K, None, whole(al, "المعامل α"), whole(be, "المعامل β")) if kind in ("lin", "quad") else M.analyse_find(kind, K, whole(d, "القاسم d", 1))
    elif mode == "expr":
        A, B = parse(a[1]), parse(a[2])
        r = M.analyse_gcdn(A, B) if a[0] == "gcd" else M.analyse_div(A, B, a[3] == "Z")
    elif mode == "conv":
        r = M.analyse_base(a[0], int(a[1]), int(a[2]))
    elif mode == "dig":
        t1, p1, k, t2, p2 = a
        r = M.analyse_digits(t1, int(p1), t2, int(p2)) if k == "two" else M.analyse_digits(t1, int(p1), cong=(whole(t2, "الباقي r"), whole(p2, "الترديد m", 2)))
    else:
        r = M.analyse_radix(a[0], whole(a[1], "القيمة في النظام العشري", 2))
    return {k: r[k] for k in ("free", "full", "stmt")}


@st.cache_data(show_spinner=False, max_entries=200)
def solve(mode, args):
    try:
        d = ui.run(_solve, (mode, args), 30)
    except Bad as e:
        return {"error": str(e)}
    except Exception:
        return {"error": "تعذّر الحساب لهذه المعطيات. راجعها من فضلك."}
    return d or {"error": "الحساب طويل جدًا لهذه المعطيات. خذ أعدادًا أصغر."}


@st.cache_data(show_spinner=False, max_entries=60)
def _pdf(mode, args, fmt="pdf"):
    d = solve(mode, args)
    b = ui.run(lessonexport.make, (fmt, "الأعداد والحساب", d["stmt"], d["full"]), 40)
    if not b:
        raise RuntimeError("pdf")       # a failure is not kept in the cache
    return b


def pdf(mode, args, fmt="pdf"):
    try:
        return _pdf(mode, args, fmt)
    except Exception:
        return None


# ------------------------------------------------------------------ state of the fields
def _d(k, v):
    """first value of a widget, kept when the widget leaves the screen"""
    k = "ar_" + k
    st.session_state[k] = st.session_state.get(k, v)
    return k


def _set(**kw):
    for k, v in kw.items():
        st.session_state["ar_" + k] = v


def _load(mode, e):
    e = dict(e)
    if mode == "eq":
        _set(x0="", y0="", cond="", **{"u_" + k: "" for k in ("d", "m", "al", "be", "ga", "K")})
    elif mode == "pow":
        _set(r="", s="", q="")
    elif mode == "cong" and "R" in e:
        for i, (x, m) in enumerate(e.pop("R")):
            _set(**{f"s_r{i}": x, f"s_m{i}": m})
    elif mode == "find":
        _set(g_d="", g_al="1", g_be="1")
    if "tex" in e:
        t, s = e.pop("tex"), e.pop("asc")
        _set(**{"tex_" + mode: (t,) if isinstance(t, str) else t, "asc_" + mode: (s,) if isinstance(s, str) else s})
        st.session_state["ar_sync_" + mode] = st.session_state.get("ar_sync_" + mode, 0) + 1
    _set(**e)


def _radio(key, options, name, default, box):
    with st.container(key=box):
        return st.radio(name, list(options), horizontal=True, label_visibility="collapsed", format_func=options.get, key=_d(key, default))


def _row(box, *fields):
    """number fields side by side, from left to right: (key, label, placeholder)"""
    with st.container(key="ar_g" + box):
        cs = st.columns(len(fields))
    return [c.text_input(lab, key=_d(k, ""), placeholder=ph) for c, (k, lab, ph) in zip(cs, fields)]


def _keyboard(mode, letters, f, g="", go="حل"):
    t = st.session_state.get("ar_tex_" + mode, ("", ""))
    v = ui.keyboard("ar_kbd_" + mode, t[0], t[1] if g else "", letters=letters, f_label=f, g_label=g, go=go, sync=st.session_state.get("ar_sync_" + mode, 0))
    if v and v.get("n") != st.session_state.get("ar_n_" + mode):
        st.session_state["ar_n_" + mode] = v.get("n")
        _set(**{"asc_" + mode: tuple(ascii_to_app(v.get(k) or "") for k in (("f", "g") if g else ("f",)))})
        st.session_state.ar_go = st.session_state.get("ar_go", 0) + 1
        st.session_state.ar_new = True
    return st.session_state.get("ar_asc_" + mode, ("", ""))


def _step(t):
    st.markdown(f"<div class='ls-step'>{t}</div>", unsafe_allow_html=True)


# ------------------------------------------------------------------ the forms -> (mode of solve, arguments, keyboard?)
def _form_eq():
    v = _row("1", ("a", "$a$", "13"), ("b", "$b$", "-2"), ("c", "$c$", "35"))
    ui.items([("text", "المعادلة هي $ax+by=c$: العدد السالب يُكتب بإشارته، فمثلًا $13x-2y=35$ يعطي $b=-2$.")])
    v += _row("2", ("x0", "$x_0$ إن أُعطي", "…"), ("y0", "$y_0$ إن أُعطي", "…"))
    _step("③ شرط إضافي على الحلول")
    cond = _select("الشرط", list(COND), key=_d("cond", ""), format_func=COND.get, label_visibility="collapsed")
    w = _row("3" + cond, *[("u_" + k, lab, "0" if em else "…") for k, lab, _, _, em in CF[cond]]) if cond in CF else []
    return "eq", (tuple(v), cond, tuple(w)), False


def _form_pow():
    m, r = _row("4", ("m", "الترديد $m$", "7"), ("r", "الباقي المطلوب $r$", "اختياري"))
    with st.expander("شرط إضافي: $n\\equiv s\\,[q]$"):
        s, q = _row("5", ("s", "$s$", "…"), ("q", "$q$", "…"))
    _step("③ اكتب العبارة بدلالة <i>n</i> أو العدد")
    f = _keyboard("pow", "arn", "A_{n} =", go=GO["pow"])
    return "pow", (f[0], m, r, s, q), True


def _form_cong():
    sub = _radio("csub", {"eq": "معادلة  \n$P(x)\\equiv Q(x)\\,[n]$", "sys": "جملة موافقات  \n$x\\equiv r\\,[m]$"}, "النوع", "eq", "ls_mode_k_ar1")
    lim = "الحلول الطبيعية الأصغر من"
    if sub == "eq":
        n, b = _row("6", ("n", "الترديد $n$", "18"), ("lim", lim, "اختياري"))
        f = _keyboard("cong", "arx", "P(x) =", "Q(x) =", "حل المعادلة")
        return "cong", ("eq", f[0], f[1], n, b), True
    R = [tuple(_row(f"7{i}", (f"s_r{i}", f"$x\\equiv$ الباقي {'' if i < 2 else '(اختياري)'}", "…"), (f"s_m{i}", "الترديد", "…"))) for i in range(3)]
    return "cong", ("sys", tuple(R), _row("8", ("lim", lim, "اختياري"))[0]), False


def _form_gcd(sub):
    if sub == "two":
        return sub, tuple(_row("a", ("g_a", "$a$", "2016"), ("g_b", "$b$", "1980"))), False
    if sub == "one":
        return sub, tuple(_row("b", ("g_v", "العدد", "2023"))), False
    if sub == "find":
        k = _select("العلاقة المعطاة (d = PGCD ، m = PPCM)", list(M.FIND), key=_d("kind", "quad"), format_func=M.FIND.get)
        name = {"sum": "$S$", "prod": "$P$", "ppcm": "$m$"}.get(k, "$K$")
        if k in ("lin", "quad"):
            al, be, K = _row("c", ("g_al", "$\\alpha$", "1"), ("g_be", "$\\beta$", "1"), ("g_K", name, "…"))
            return sub, (k, K, "", al, be), False
        K, d = _row("d", ("g_K", name, "…"), ("g_d", "$d=\\mathrm{PGCD}(a;b)$", "…"))
        return sub, (k, K, d, "", ""), False
    x = _radio("xsub", XSUB, "السؤال", "gcd", "ls_mode_k_ar2")
    s = _radio("set", {"N": "$n$ عدد طبيعي", "Z": "$n$ عدد صحيح"}, "مجموعة $n$", "N", "ls_mode_k_ar3") if x == "div" else "N"
    f = _keyboard("expr", "arn", "a =", "b =", GO["gcd"])
    return sub, (x, f[0], f[1], s), True


BASES = [str(i) for i in range(2, 17)]


def _form_base(sub):
    if sub == "conv":
        t = _row("e", ("b_t", "العدد", "10141"))[0]
        with st.container(key="ar_gf"):
            c = st.columns(2)
        with c[0]:
            p = _select("من الأساس", BASES, key=_d("b_p", "10"))
        with c[1]:
            q = _select("إلى الأساس", BASES, key=_d("b_q", "2"))
        ui.items([("text", "في أساس أكبر من $10$ تُكتب الأرقام $10$، $11$، $12$… بالحروف $a$، $b$، $c$…")])
        return sub, (t, p, q), False
    if sub == "dig":
        ui.items([("text", "اكتب الأرقام المجهولة $\\alpha$ و $\\beta$ و $\\gamma$ بالحروف $a$ و $b$ و $c$، مثل: $5ab0$.")])
        t1 = _row("g", ("d_t1", "الكتابة الأولى", "5ab0"))[0]
        p1 = _select("أساسها", BASES[:11], key=_d("d_p1", "7"))
        k = _radio("dk", {"two": "كتابة ثانية  \nفي أساس آخر", "cong": "موافقة  \n$N\\equiv r\\,[m]$"}, "المعطى الثاني", "two", "ls_mode_k_ar4")
        if k == "cong":
            return sub, (t1, p1, k, *_row("h", ("d_r", "$r$", "4"), ("d_m", "$m$", "5"))), False
        t2 = _row("i", ("d_t2", "الكتابة الثانية", "ba87"))[0]
        return sub, (t1, p1, k, t2, _select("أساسها", BASES[:11], key=_d("d_p2", "9"))), False
    ui.items([("text", "عدد نعرف كتابته في أساس مجهول $x$ ونعرف قيمته في النظام العشري.")])
    return sub, tuple(_row("j", ("r_t", "الكتابة في الأساس $x$", "352"), ("r_V", "القيمة العشرية", "290"))), False


def page():
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown(f"<div class='ls-hero'>{icons.img('arith', 84)}<b>الأعداد والحساب</b>المعادلات، بواقي القوى، الموافقات، PGCD و PPCM، الأعداد الأولية، وأنظمة التعداد</div>"
                "<div class='ls-tag'>هذا الدرس لشعبتي رياضيات وتقني رياضي</div><div class='ls-step'>① ما نوع التمرين؟</div>", unsafe_allow_html=True)
    mode = _radio("mode", MODES, "نوع التمرين", "eq", "ls_mode5_arith")
    sub = mode
    if mode == "gcd":
        sub = _radio("gsub", GSUB, "السؤال", "two", "ls_mode_k_ar5")
    elif mode == "base":
        sub = _radio("bsub", BSUB, "السؤال", "conv", "ls_mode_ar6")
    if not st.session_state.get("ar_in_" + sub):
        st.session_state["ar_in_" + sub] = True
        _load(sub, EX[sub][0][1])
    _step("② اكتب المعطيات، أو اختر مثالًا")
    n = 3 if len(EX[sub]) == 3 else 4
    for i in range(0, len(EX[sub]), n):
        with st.container(key=f"ls_ex_ar_{sub}{i}"):
            for j, (col, e) in enumerate(zip(st.columns(n), EX[sub][i:i + n])):
                if col.button(e[0], key=f"ar_ex_{sub}_{i + j}", width="stretch"):
                    _load(sub, e[1])
    md, args, kbd = {"eq": _form_eq, "pow": _form_pow, "cong": _form_cong}[mode]() if mode in ("eq", "pow", "cong") else (_form_gcd if mode == "gcd" else _form_base)(sub)
    if kbd:
        go = st.session_state.pop("ar_new", False)
    else:
        go = st.button(GO[mode], key="ar_go_b", type="primary", width="stretch")
        if go:
            st.session_state.ar_go = st.session_state.get("ar_go", 0) + 1
    with st.spinner("⏳ أحسب…"):
        d = solve(md, args)
    if d.get("error"):
        with st.container(key="ls_err"):
            st.warning("⚠️ " + d["error"])
        if go:
            ui.scroll_to("ls_err", st.session_state.ar_go)
        return
    ui.result_title()
    if go:
        ui.scroll_to("ls_res", st.session_state.ar_go)
    ui.sections(d["free"], 1, "f")
    ex = ("arith", md, args[0][:3] if md == "eq" else args[:2] if md == "pow" else args[:-1] if md == "cong" else args)   # without the extra condition
    if not ui.open_for(*ex):
        ui.locked("الحل الكامل خطوة بخطوة", "النتائج الأولى مجانًا", d["full"], *ex)
        return
    ui.opened(*ex)
    ui.sections(d["full"], len(d["free"]) + 1, "s")
    ui.pdf_button((md, args), lambda fmt: pdf(md, args, fmt), "tamrin_hisab.pdf")
