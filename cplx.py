# -*- coding: utf-8 -*-
"""The page of complex numbers (all the science streams): forms and powers, equations, points and shapes, sets of points, transformations -> first results and drawing (free),
then the solution step by step and the exercise in a PDF."""
import streamlit as st

import cplx_engine as E
import cplx_eq as Q
import cplx_geo as G
import cplx_trans as T
import icons
import lessonexport
import lessonpdf
import lessonui as ui
from arith_num import Bad, whole
from cplx_num import number, parse, tex, turn
from mathinput_convert import ascii_to_app

MODES = {"form": "الأشكال  \nوالقوى", "eq": "المعادلات  \nفي $\\mathbb{C}$", "pts": "النقط  \nوالأشكال", "set": "مجموعات  \nالنقط", "trans": "التحويلات  \n$z'=az+b$"}
SUBS = {
    "eq": {"eq": "حل معادلة  \n$P(z)=0$", "root": "الجذران التربيعيان  \n(علوم تجريبية)"},
    "pts": {"tri": "مثلث  \n$A$، $B$، $C$", "quad": "رباعي  \n$A$، $B$، $C$، $D$", "bary": "مرجح  \nومجموعة نقط"},
    "set": {"mod": "طويلة  \n$|u|=k|v|$", "arg": "عمدة  \n$\\arg(u)=\\alpha$", "nat": "حقيقي  \nأو تخيلي صرف", "par": "وسيط  \n$z=a+ke^{i\\alpha}$"},
    "trans": {"ab": "طبيعة  \n$z'=az+b$", "elem": "كتابة تحويل  \nمن عناصره", "two": "من نقطتين  \nوصورتيهما", "ctr": "من المركز  \nونقطة", "comp": "تركيب  \n$g\\circ f$"},
}
COND = {"": "بلا شرط", "re": "عدد حقيقي", "pos": "عدد حقيقي موجب", "neg": "عدد حقيقي سالب", "im": "تخيلي صرف"}
KIND = {"re": "حقيقي", "im": "تخيلي صرف", "pos": "حقيقي  \nموجب تمامًا", "neg": "حقيقي  \nسالب تمامًا"}
PAR = {"ang": "$z=a+re^{i\\theta}$  \n$\\theta$ متغير", "R+": "$z=a+kw$  \n$k\\in\\mathbb{R}_+$", "R": "$z=a+kw$  \n$k\\in\\mathbb{R}$", "R+*": "$z=a+kw$  \n$k\\in\\mathbb{R}_+^*$"}
ELEM = {"s": "تشابه مباشر", "r": "دوران", "h": "تحاكٍ", "t": "انسحاب"}


def _e(*z, **k):
    """values of the keyboard fields (as typed), then the other fields"""
    return {"z": z, **k}


# real exercises of the Bac
EX = {
    "form": [("علوم  \n2026", _e("(1+isqrt(3))/(1+i)", cond="", N="12")), ("علوم  \n2019", _e("((sqrt(2)+isqrt(6))/(2sqrt(2)))^2019+((sqrt(2)-isqrt(6))/(2sqrt(2)))^2019")), ("رياضيات  \n2026", _e("(1+i)/(1-isqrt(3))", cond="re")),
             ("تقني  \n2019", _e("4e^(i*pi/3)+4e^(i*5pi/6)", cond="im")), ("علوم  \n2023", _e("(1+i)/(sqrt(3)-i)", N="2023")), ("قوة  \nكبيرة", _e("(1+i)^2026")), ("متى $z^n$  \nحقيقي؟", _e("-sqrt(3)+i", cond="pos", N="6")), ("زاوية  \nمتممة", _e("sin(pi/12)+i*cos(pi/12)", N="4"))],
    "eq": [("علوم  \n2026", _e("(iz+4)(z^2-4z+16)", "0")), ("علوم  \n2023", _e("8z^2-4z+1", "0")), ("علوم  \n2016", _e("z^3-24sqrt(3)", "0", "2sqrt(3)")), ("تقني  \n2018", _e("z^2-2sqrt(2)z+4", "0")),
           ("رياضيات  \n2025", _e("(z^2+1)(z^2-6z+13)", "0")), ("علوم  \n2018", _e("(conj(z)-4+i)(z^2-4z+5)", "0")), ("علوم  \n2008", _e("z^2-(1+2i)z-1+i", "0")), ("$z$ و $\\overline{z}$", _e("2z+iconj(z)", "5+4i"))],
    "root": [("علوم  \n2023", _e("-8+6i")), ("علوم  \n2025", _e("8i")), ("$5-12i$", _e("5-12i"))],
    "tri": [("علوم  \n2025", _e("2i", "-sqrt(3)+i", "-sqrt(3)-i")), ("علوم  \n2017", _e("-3-2i", "1+i", "4-3i")), ("علوم  \n2025 م2", _e("2+2i", "-2-2i", "-2+2i")), ("متقايس  \nالأضلاع", _e("2", "-1+isqrt(3)", "-1-isqrt(3)"))],
    "quad": [("مربع", _e("1+2i", "4+i", "5+4i", "2+5i")), ("معين", _e("1-sqrt(3)+i", "1-2sqrt(3)", "1-sqrt(3)-i", "1")), ("من دائرة  \nواحدة", _e("4", "4i", "2-2isqrt(3)", "-2sqrt(3)-2i")), ("شبه  \nمنحرف", _e("-2", "4", "2+3i", "3i"))],
    "bary": [("علوم  \n2024", _e("1-2sqrt(3)", "1-sqrt(3)-i", "1-sqrt(3)+i", "", w0="1", w1="-1", w2="1")), ("علوم  \n2017", _e("-3-2i", "1+i", "4-3i", "5sqrt(2)", w0="1", w1="0", w2="1")), ("ثلاثة  \nمعاملات", _e("1+i", "3-i", "-2", "6", w0="2", w1="1", w2="-1"))],
    "mod": [("تقني  \n2018", _e("abs(iz+sqrt(3)-i)", "abs(z-1+isqrt(3))")), ("دائرة", _e("abs(z-2+i)", "3")), ("$|u|=2|v|$", _e("abs(z-1)", "2abs(z+2i)")), ("مع $\\overline{z}$", _e("abs(conj(z)-1+2i)", "abs(z+3)"))],
    "arg": [("علوم  \n2017", _e("(2+2i-z)/(2-2i-z)", th="pi/2", per="2")), ("نصف  \nمستقيم", _e("z-1+i", th="pi/4", per="2")), ("$[\\pi]$", _e("iz-2", th="pi/3", per="1")), ("$\\frac{z}{\\overline{z}}$", _e("z/conj(z)", th="0", per="2"))],
    "nat": [("علوم  \n2016", _e("(z-2)/(z-1)", kind="im")), ("نسبة  \nحقيقية", _e("(z-1+i)/(z+2)", kind="re")), ("سالب  \nتمامًا", _e("(z-3i)/(z+1)", kind="neg"))],
    "par": [("دائرة", _e("2-i", "3", pk="ang")), ("نصف  \nمستقيم", _e("-1", "1/2+isqrt(3)/2", pk="R+")), ("مستقيم", _e("2i", "1-i", pk="R"))],
    "ab": [("تقني  \n2019", _e("1+isqrt(3)", "sqrt(3)-isqrt(3)", "2+i")), ("تقني  \n2019 م2", _e("i/2", "0", "4")), ("دوران", _e("i", "2", "3")), ("تحاكٍ", _e("-2", "3-3i", "i"))],
    "elem": [("علوم  \n2017", _e("0", "1/2", "2pi/3", "2", el="s")), ("دوران", _e("1+i", "", "pi/2", "3", el="r")), ("تحاكٍ", _e("2i", "-3", "", "1", el="h"))],
    "two": [("تشابه", _e("1", "2i", "i", "-2+2i")), ("دوران", _e("1", "i", "2+i", "-1+2i")), ("انسحاب", _e("1", "3+i", "2i", "2+3i"))],
    "ctr": [("تشابه", _e("1", "2", "2+i")), ("دوران", _e("0", "sqrt(3)+i", "2i")), ("تشابه  \nزاوية قائمة", _e("1+i", "2+i", "1+3i"))],
    "comp": [("دوران  \nثم تحاكٍ", _e("i", "1", "2", "-i")), ("دورانان", _e("i", "1", "-i", "2")), ("تشابه  \nثم دوران", _e("1+i", "0", "i", "2"))],
}
GO = {"form": "ادرس العدد", "eq": "حل المعادلة", "root": "عيّن الجذرين", "tri": "ادرس المثلث", "quad": "ادرس الرباعي", "bary": "حل التمرين"}
ANG = ["0", "pi/6", "pi/4", "pi/3", "pi/2", "2pi/3", "3pi/4", "5pi/6", "pi", "-pi/6", "-pi/4", "-pi/3", "-pi/2", "-2pi/3", "-3pi/4", "-5pi/6"]
CSS = """<style>
.stApp div[class*="st-key-cx_"] input { direction: ltr; text-align: center; }
.stApp div[class*="st-key-cx_"] label p { font-size: 14.5px !important; }
.stApp div[class*="st-key-cx_g"] div[data-testid="stHorizontalBlock"] { flex-wrap: nowrap !important; gap: 8px !important; direction: ltr; margin-bottom: 0; align-items: flex-end; }
.stApp div[class*="st-key-cx_g"] div[data-testid="stColumn"] { min-width: 0 !important; flex: 1 1 0 !important; }
.stApp div[class*="st-key-cx_g"] label { width: 100%; justify-content: center; }
.stApp div[data-testid="stSelectbox"] [role="group"] { background: rgba(8,18,28,.6) !important; border: 1px solid rgba(143,214,232,.35) !important; border-radius: 12px !important; direction: rtl; }
.stApp div[data-testid="stSelectbox"] [role="group"] input { direction: rtl !important; text-align: right !important; font-size: 15px !important; padding: 0 12px 0 0 !important; text-overflow: ellipsis; cursor: pointer; }
[role="listbox"] [role="option"], [role="listbox"] [role="option"] * { direction: rtl !important; text-align: right !important; font-family: Tajawal, sans-serif !important; font-size: 15.5px; white-space: normal !important; }
.stApp div[class*="st-key-ls_ex_cx"] button p { direction: rtl; }
</style>"""


def _select(label, options, **k):
    """a list without typing: no phone keyboard over the choices (older Streamlit: an ordinary list)"""
    try:
        return st.selectbox(label, options, filter_mode=None, **k)
    except TypeError:
        return st.selectbox(label, options, **k)


# ------------------------------------------------------------------ calculation -> plain data (cached)
def _tree(t, what):
    """tree of a number, its size is not limited: (1+i)^2026"""
    if not (t or "").strip():
        raise Bad(f"اكتب {what}.")
    return parse(t, what=what)


def _num(t, what):
    """tree of a number; empty or wrong -> a message that names the field"""
    if not (t or "").strip():
        raise Bad(f"اكتب {what}.")
    return number(t, what)[0]


def _real(t, what, pos=False):
    v = number(t, what)[1]
    if v.y or pos and v.x.sign() < 0:
        raise Bad(f"{what} عدد حقيقي{' موجب' if pos else ''}.")
    return v


def _opt(t, what):
    return _num(t, what) if (t or "").strip() else None


def _z(t, what, empty=""):
    """an expression of z"""
    t = (t or "").strip() or empty
    if not t:
        raise Bad(f"اكتب {what}.")
    return parse(t, True, what)


def _solve(sub, a):
    if sub == "form":
        z, n = _tree(a[0], "العدد المركب z"), whole(a[1], "الأس N", 0, 10 ** 5, True)
        try:
            return E.analyse_form(z, n, a[2])
        except Bad as e:
            if n is None and not a[2]:
                raise
            return {**E.analyse_form(z), "note": f"{e} لذلك لم ندرس القوة هنا."}        # the number itself is still studied
    if sub == "eq":
        z0 = _opt(a[2], "الحل المعطى z₀")
        return Q.analyse_eq(_z(a[0], "الطرف الأول"), _z(a[1], "الطرف الثاني", "0"), None if z0 is None else Q.ev(z0))
    if sub == "root":
        return Q.analyse_root(_num(a[0], "العدد المركب"))
    if sub == "tri":
        return G.analyse_tri(*[_num(t, f"لاحقة {n}") for t, n in zip(a, "ABC")])
    if sub == "quad":
        return G.analyse_quad(*[_num(t, f"لاحقة {n}") for t, n in zip(a, "ABCD")])
    if sub == "bary":
        z, w = a
        k = _real(z[3], "الطول k", True).x if (z[3] or "").strip() else None
        return G.analyse_bary([_num(t, f"لاحقة {n}") for t, n in zip(z, "ABC")], [G.real(whole(t, f"معامل {n}", -100, 100)) for t, n in zip(w, "ABC")], k)
    if sub == "mod":
        return G.analyse_mod(_z(a[0], "الطرف الأول"), _z(a[1], "الطرف الثاني"))
    if sub == "arg":
        return G.analyse_arg(_z(a[0], "العبارة"), turn(a[1]), a[2] == "2")
    if sub == "nat":
        return G.analyse_arg(_z(a[0], "العبارة"), kind=a[1])
    if sub == "par":
        return G.analyse_param(_num(a[0] or "0", "العدد a"), _num(a[1], "نصف القطر r" if a[2] == "ang" else "العدد w"), a[2])
    if sub == "ab":
        return T.analyse_trans(_num(a[0], "المعامل a"), _num(a[1] or "0", "العدد b"), _opt(a[2], "لاحقة A"))
    if sub == "elem":
        el, z = a
        k = _real(z[1], "النسبة k") if el in "hs" and _num(z[1], "النسبة k") else None
        th = None
        if el in "rs":
            _tree(z[2], "الزاوية θ")
            th = turn(z[2], "الزاوية θ")
        return T.analyse_elem(el, _num(z[0] if el == "t" else z[0] or "0", "لاحقة الشعاع" if el == "t" else "لاحقة المركز"), k, th, _opt(z[3], "لاحقة A"))
    if sub == "two":
        return T.analyse_two(*[_num(t, f"لاحقة {n}") for t, n in zip(a, ("A", "A'", "B", "B'"))])
    if sub == "ctr":
        o, p, q = [_num(t, f"لاحقة {n}") for t, n in zip(a, ("Ω", "A", "A'"))]
        return T.analyse_two(p, q, w=o)
    return T.analyse_comp(*[_num(t or ("0" if i % 2 else ""), n) for i, (t, n) in enumerate(zip(a, ("المعامل a", "العدد b", "المعامل c", "العدد d")))])


def _plain(sub, a):
    try:
        r = _solve(sub, a)
    except ZeroDivisionError:
        raise Bad("قسمة على صفر: راجع المعطيات.")
    return {k: r.get(k) for k in ("free", "full", "stmt", "note")}


@st.cache_data(show_spinner=False, max_entries=200)
def solve(sub, args):
    try:
        d = ui.run(_plain, (sub, args), 30)
    except Bad as e:
        return {"error": str(e)}
    except Exception:
        return {"error": "تعذّر الحساب لهذه المعطيات. راجعها من فضلك."}
    return d or {"error": "الحساب طويل جدًا لهذه المعطيات. خذ أعدادًا أصغر."}


def drawn(sub, d):
    """sections of the PDF: the drawing of the free part is added to the solution when it has none"""
    S = [(t, list(its)) for t, its in d["full"]]
    P = [c for _, its in d["free"] for k, c in its if k == "svg"]
    if P and not any(k == "svg" for _, its in S for k, _ in its):
        i = 0 if sub in SUBS["set"] else next((i for i, (t, _) in enumerate(S) if "الطويلة" in t), -1) if sub == "form" else -1
        S[i][1].append(("svg", P[0]))
    return S


def figures(free):
    """the sections with a drawing, without the results written under it"""
    return [(t, [(k, c) for k, c in its if k not in ("math", "result") and not (k == "text" and c.endswith(":") and its[-1][1] != c and its[its.index((k, c)) + 1][0] in ("math", "result"))])
            for t, its in free if any(k == "svg" for k, _ in its)]


@st.cache_data(show_spinner=False, max_entries=60)
def _pdf(sub, args, fmt="pdf"):
    d = solve(sub, args)
    b = ui.run(lessonexport.make, (fmt, "الأعداد المركبة", d["stmt"], drawn(sub, d)), 40)
    if not b:
        raise RuntimeError("pdf")       # a failure is not kept in the cache
    return b


def pdf(sub, args, fmt="pdf"):
    try:
        return _pdf(sub, args, fmt)
    except Exception:
        return None


# ------------------------------------------------------------------ state of the fields
def _d(k, v):
    """first value of a widget, kept when the widget leaves the screen"""
    k = "cx_" + k
    st.session_state[k] = st.session_state.get(k, v)
    return k


def _set(**kw):
    for k, v in kw.items():
        st.session_state["cx_" + k] = v


def shown(t, sub=""):
    """LaTeX of a field, from what is typed"""
    if not t:
        return ""
    return tex(parse(t, sub in ("eq", "mod", "arg", "nat")))


def _load(sub, e):
    e = dict(e)
    z = tuple(e.pop("z")) + ("",) * 4
    if sub == "form":
        _set(N="", cond="")
    _set(**{"asc_" + sub: z[:4], "tex_" + sub: tuple(shown(t, sub) for t in z[:4])}, **e)
    st.session_state["cx_sync_" + sub] = st.session_state.get("cx_sync_" + sub, 0) + 1


def _radio(key, options, name, default, box):
    with st.container(key=box):
        return st.radio(name, list(options), horizontal=True, label_visibility="collapsed", format_func=options.get, key=_d(key, default))


def _row(box, *fields):
    """number fields side by side, from left to right: (key, label, placeholder)"""
    with st.container(key="cx_g" + box):
        cs = st.columns(len(fields))
    return [c.text_input(lab, key=_d(k, ""), placeholder=ph) for c, (k, lab, ph) in zip(cs, fields)]


def _keyboard(sub, labels, letters="cx", go="حل التمرين"):
    """the keyboard with one to four fields -> texts of the fields"""
    t = st.session_state.get("cx_tex_" + sub, ("",) * 4)
    L = tuple(labels) + ("",) * (4 - len(labels))
    v = ui.keyboard("cx_kbd_" + sub, *[t[i] if L[i] else "" for i in (0, 1)], letters=letters, f_label=L[0], g_label=L[1], go=GO.get(sub, go), sync=st.session_state.get("cx_sync_" + sub, 0),
                    h_latex=t[2] if L[2] else "", h_label=L[2], k_latex=t[3] if L[3] else "", k_label=L[3])
    if v and v.get("n") != st.session_state.get("cx_n_" + sub):
        st.session_state["cx_n_" + sub] = v.get("n")
        old = st.session_state.get("cx_asc_" + sub, ("",) * 4)
        _set(**{"asc_" + sub: tuple(ascii_to_app(v.get(k) or "") if L[i] else old[i] for i, k in enumerate("fghk"))})
        st.session_state.cx_go = st.session_state.get("cx_go", 0) + 1
        st.session_state.cx_new = True
    a = st.session_state.get("cx_asc_" + sub, ("",) * 4)
    return tuple(x if L[i] else "" for i, x in enumerate(a))


def _step(t):
    st.markdown(f"<div class='ls-step'>{t}</div>", unsafe_allow_html=True)


# ------------------------------------------------------------------ the forms -> arguments of solve
def _form(sub):
    if sub == "form":
        N = _row("1", ("N", "الأس $N$ لحساب $z^N$ (اختياري)", "2026"))[0]
        c = _select("متى يكون $z^n$ من هذا النوع؟ (اختياري)", list(COND), key=_d("cond", ""), format_func=COND.get)
        _step("③ اكتب العدد المركب")
        return (_keyboard(sub, ["z ="])[0], N, c)
    if sub == "eq":
        ui.items([("text", "الطرف الثاني الفارغ يعني $0$، و $z_0$ حل معطى في نص التمرين (اختياري).")])
        return _keyboard(sub, ["​", "=", "z_{0} ="], "cz")[:3]
    if sub == "root":
        return (_keyboard(sub, ["a ="])[0],)
    if sub == "tri":
        return _keyboard(sub, ["z_{A} =", "z_{B} =", "z_{C} ="])[:3]
    if sub == "quad":
        return _keyboard(sub, ["z_{A} =", "z_{B} =", "z_{C} =", "z_{D} ="])
    if sub == "bary":
        ui.items([("text", "$G$ مرجح الجملة $\\{(A,\\alpha)\\,;\\,(B,\\beta)\\,;\\,(C,\\gamma)\\}$، والطول $k$ (اختياري) يعطي المجموعة:"), ("math", r"\left\|\alpha\overrightarrow{MA}+\beta\overrightarrow{MB}+\gamma\overrightarrow{MC}\right\|=k")])
        w = _row("2", ("w0", "$\\alpha$", "1"), ("w1", "$\\beta$", "-1"), ("w2", "$\\gamma$", "1"))
        return (_keyboard(sub, ["z_{A} =", "z_{B} =", "z_{C} =", "k ="]), tuple(w))
    if sub == "mod":
        return _keyboard(sub, ["​", "="], "cz", "عيّن المجموعة")[:2]
    if sub == "arg":
        th = _select("الزاوية $\\alpha$", ANG, key=_d("th", "pi/2"), format_func=lambda t: "⁦" + t.replace("pi", "π") + "⁩")
        per = _radio("per", {"2": "$+2k\\pi$", "1": "$+k\\pi$"}, "الترديد", "2", "ls_mode_k_cx1")
        return (_keyboard(sub, ["arg"], "cz", "عيّن المجموعة")[0], th, per)
    if sub == "nat":
        k = _radio("kind", KIND, "النوع", "im", "ls_mode_k_cx2")
        return (_keyboard(sub, ["u ="], "cz", "عيّن المجموعة")[0], k)
    if sub == "par":
        k = _radio("pk", PAR, "الشكل", "ang", "ls_mode_k_cx3")
        return (*_keyboard(sub, ["a =", "r =" if k == "ang" else "w ="], go="عيّن المجموعة")[:2], k)
    if sub == "ab":
        ui.items([("text", "الكتابة هي $z'=az+b$، ولاحقة النقطة $A$ اختيارية (لحساب صورتها).")])
        return _keyboard(sub, ["a =", "b =", "z_{A} ="], go="ادرس التحويل")[:3]
    if sub == "elem":
        k = _radio("el", ELEM, "التحويل", "s", "ls_mode_k_cx4")
        ui.items([("text", "لاحقة النقطة $A$ اختيارية (لحساب صورتها).")])
        L = {"t": ["w =", "", "", "z_{A} ="], "h": ["ω =", "k =", "", "z_{A} ="], "r": ["ω =", "", "θ =", "z_{A} ="], "s": ["ω =", "k =", "θ =", "z_{A} ="]}[k]
        return (k, _keyboard(sub, L, go="اكتب التحويل"))
    if sub == "two":
        return _keyboard(sub, ["z_{A} =", "z_{A'} =", "z_{B} =", "z_{B'} ="], go="عيّن التحويل")
    if sub == "ctr":
        return _keyboard(sub, ["z_{Ω} =", "z_{A} =", "z_{A'} ="], go="عيّن التحويل")[:3]
    ui.items([("text", "التحويل $f$ كتابته $z'=az+b$، والتحويل $g$ كتابته $z'=cz+d$.")])
    return _keyboard(sub, ["a =", "b =", "c =", "d ="], go="ركّب التحويلين")


def page():
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown(f"<div class='ls-hero'>{icons.img('complexes', 84)}<b>الأعداد المركبة</b>الأشكال والقوى، المعادلات، النقط والأشكال الهندسية، مجموعات النقط، والتحويلات النقطية</div>"
                "<div class='ls-tag'>هذا الدرس لكل الشعب العلمية</div><div class='ls-step'>① ما نوع التمرين؟</div>", unsafe_allow_html=True)
    sub = mode = _radio("mode", MODES, "نوع التمرين", "form", "ls_mode5_cplx")
    if mode in SUBS:
        n = len(SUBS[mode])
        sub = _radio("sub_" + mode, SUBS[mode], "السؤال", list(SUBS[mode])[0], {2: "ls_mode_k_", 3: "ls_mode_", 4: "ls_mode_k_", 5: "ls_mode5_"}[n] + "cx_" + mode)
    if not st.session_state.get("cx_in_" + sub):
        st.session_state["cx_in_" + sub] = True
        _load(sub, EX[sub][0][1])
    _step("② اكتب المعطيات، أو اختر مثالًا")
    n = 3 if len(EX[sub]) == 3 else 4
    for i in range(0, len(EX[sub]), n):
        with st.container(key=f"ls_ex_cx_{sub}{i}"):
            for j, (col, e) in enumerate(zip(st.columns(n), EX[sub][i:i + n])):
                if col.button(e[0], key=f"cx_ex_{sub}_{i + j}", width="stretch"):
                    _load(sub, e[1])
    args = _form(sub)
    go = st.session_state.pop("cx_new", False)
    with st.spinner("⏳ أحسب…"):
        d = solve(sub, args)
    if d.get("error"):
        with st.container(key="ls_err"):
            st.warning("⚠️ " + d["error"])
        if go:
            ui.scroll_to("ls_err", st.session_state.cx_go)
        return
    ui.result_title()
    if d.get("note"):
        st.info(d["note"])
    if go:
        ui.scroll_to("ls_res", st.session_state.cx_go)
    ex = ("cplx", sub, args[0] if sub == "form" else args)      # without the extra question
    if not ui.open_for(*ex):
        ui.sections(d["free"], 1, "f")
        ui.locked("الحل الكامل خطوة بخطوة", "الرسم والنتائج الأولى مجانًا", d["full"], *ex)
        return
    ui.opened(*ex)
    first = figures(d["free"])          # the solution follows: the drawing only, no results in advance
    ui.sections(first, 1, "f")
    ui.sections(d["full"], len(first) + 1, "s")
    ui.pdf_button((sub, args), lambda fmt: pdf(sub, args, fmt), "tamrin_murakkaba.pdf")
