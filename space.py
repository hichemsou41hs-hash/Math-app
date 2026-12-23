# -*- coding: utf-8 -*-
"""The page of space geometry (all the science streams; sphere equations: mathematics and technical mathematics): points and planes, lines and their representations,
relative positions, distances and projections, sets of points -> drawing and first results (free), then the solution step by step and the exercise in a PDF."""
import re

import streamlit as st

import icons
import lessonexport
import lessonpdf
import lessonui as ui
import space_engine as E
import space_pos as P
import space_set as S
from arith_num import Bad
from cplx_num import R
from mathinput_convert import ascii_to_app
from space_num import line, number, plane, plane_param, point, poly

MODES = {"pts": "النقط  \nوالمستوي", "line": "المستقيم  \nوالتمثيلات", "pos": "الأوضاع  \nالنسبية", "dist": "المسافة  \nوالمسقط", "set": "مجموعات  \nالنقط والكرة"}
SUBS = {
    "pts": {"tri": "ثلاث نقط  \n$A$، $B$، $C$", "tetra": "أربع نقط  \nرباعي وجوه"},
    "line": {"two": "مستقيم  \nمن نقطتين", "pcart": "مستوٍ وسيطي  \nإلى معادلة", "pparam": "معادلة مستوٍ  \nإلى تمثيل وسيطي", "lsys": "مستقيم  \nإلى جملة معادلتين"},
    "pos": {"lp": "مستقيم  \nومستوٍ", "ll": "مستقيمان", "pp": "مستويان", "ppp": "ثلاثة  \nمستويات"},
    "dist": {"ptp": "نقطة  \nومستوٍ", "ptl": "نقطة  \nومستقيم"},
    "set": {"med": "$MA=MB$", "dia": "$\\overrightarrow{MA}\\cdot\\overrightarrow{MB}=k$", "bary": "مرجح  \nوأطوال", "eqd": "مسافتان  \nإلى مستويين", "sph": "سطح الكرة  \nومستوٍ"},
}
KIND = {"k": "$\\|\\ldots\\|=k$", "eq": "$\\|\\ldots\\|=\\|\\ldots\\|$", "dot": "$(\\ldots)\\cdot(\\ldots)=0$"}
LBL = {"tri": ["A :", "B :", "C :"], "tetra": ["A :", "B :", "C :", "D :"], "two": ["A :", "B :", "C :"], "pcart": ["(P) :"], "pparam": ["(P) :"], "lsys": ["(Δ) :"],
       "lp": ["(Δ) :", "(P) :"], "ll": ["(Δ) :", "(Δ') :"], "pp": ["(P) :", "(Q) :", "A :"], "ppp": ["(P₁) :", "(P₂) :", "(P₃) :"], "ptp": ["A :", "(P) :"], "ptl": ["A :", "(Δ) :"],
       "med": ["A :", "B :"], "dia": ["A :", "B :", "k ="], "bary": ["A :", "B :", "C :", "k ="], "eqd": ["(P) :", "(Q) :", "k ="], "sph": ["(S) :", "(P) :"]}
HELP = {
    "tri": "اكتب إحداثيات كل نقطة بينها فاصلة منقوطة، مثل $1;-2;3$.",
    "tetra": "اكتب إحداثيات كل نقطة بينها فاصلة منقوطة، مثل $1;-2;3$.",
    "two": "النقطة $C$ اختيارية (لحساب مسقطها والمسافة بينها وبين المستقيم $(AB)$).",
    "pcart": "اكتب عبارات $x$ و $y$ و $z$ بدلالة $t$ و $s$ بينها فاصلة منقوطة، مثل $1+t-s;2t+s;3-t$.",
    "pparam": "اكتب معادلة المستوي، مثل $2x+3y+6z-6=0$.",
    "lsys": "اكتب عبارات $x$ و $y$ و $z$ بدلالة $t$ بينها فاصلة منقوطة، مثل $1+3t;1+2t;4t$.",
    "lp": "المستقيم: عبارات $x$ و $y$ و $z$ بدلالة $t$، والمستوي: معادلته.",
    "ll": "اكتب كل مستقيم بعبارات $x$ و $y$ و $z$ بدلالة $t$ (الوسيط الثاني يُكتب $s$ في الحل).",
    "pp": "النقطة $A$ اختيارية (لحساب المسافة بينها وبين المستويين ومستقيم تقاطعهما).",
    "ppp": "اكتب معادلات المستويات الثلاثة.",
    "ptp": "اكتب إحداثيات النقطة ثم معادلة المستوي.",
    "ptl": "اكتب إحداثيات النقطة ثم عبارات $x$ و $y$ و $z$ بدلالة $t$.",
    "med": "مجموعة النقط $M$ حيث $MA=MB$.",
    "dia": "مجموعة النقط $M$ حيث $\\overrightarrow{MA}\\cdot\\overrightarrow{MB}=k$ (الفارغ يعني $k=0$).",
    "eqd": "مجموعة النقط $M$ حيث $d(M;(P))=k\\,d(M;(Q))$ (الفارغ يعني $k=1$، ويمكن كتابة $k=\\frac{\\sqrt{14}}{\\sqrt{6}}$).",
    "sph": "اكتب معادلة $(S)$ مثل $x^2+y^2+z^2-2x+4y-6z+5=0$، والمستوي $(P)$ اختياري.",
}
MT = {"dia", "sph"}


def _e(*z, **k):
    """values of the keyboard fields (as typed), then the other fields"""
    return {"z": z, **k}


# real exercises of the Bac (science streams), with the year
EX = {
    "tri": [("بكالوريا  \n2015", _e("2;1;0", "1;2;2", "3;3;1")), ("بكالوريا  \n2016", _e("2;1;-3", "0;-1;2", "-3;-1;-1")), ("بكالوريا  \n2012", _e("-1;0;1", "2;1;0", "1;-1;0")), ("بكالوريا  \n2017", _e("3;0;0", "0;2;0", "0;0;1"))],
    "tetra": [("بكالوريا  \n2009", _e("1;0;2", "0;2;1", "2;1;3", "2;3;4")), ("بكالوريا  \n2015", _e("2;1;0", "1;2;2", "3;3;1", "1;1;4")), ("بكالوريا  \n2017", _e("3;0;0", "0;2;0", "0;0;1", "0;0;0")), ("بكالوريا  \n2012", _e("-1;0;1", "2;1;0", "1;-1;0", "2;-1;3"))],
    "two": [("بكالوريا  \n2013", _e("2;1;-1", "1;-1;3", "-3/2;-2;1")), ("بكالوريا  \n2011", _e("2;1;7", "3;-3;6", "0;1;5")), ("بكالوريا  \n2015", _e("3;1;-3", "1;0;-2", "3;2;-1")), ("دون  \nنقطة ثالثة", _e("1;2;-1", "3;0;1"))],
    "pcart": [("مستوٍ  \nوسيطي", _e("1+t-s;2t+s;3-t")), ("مستوٍ  \nبثلاثة حدود", _e("-1+2t+s;1-t;3+t-4s")), ("مستوٍ  \nبنقطة ثابتة", _e("t;s;2-t+3s"))],
    "pparam": [("بكالوريا  \n2017", _e("2x+3y+6z-6=0")), ("بكالوريا  \n2010", _e("x-2y+z+3=0")), ("بكالوريا  \n2016", _e("2x-7y-2z-3=0"))],
    "lsys": [("بكالوريا  \n2016", _e("1+3t;1+2t;4t")), ("بكالوريا  \n2014", _e("t-3;-t;t+1")), ("بكالوريا  \n2015", _e("2t-1;t-1;-t-1"))],
    "lp": [("بكالوريا  \n2017", _e("1+t;1-2t;4+7t", "2x+y-3=0")), ("بكالوريا  \n2014", _e("t-3;-t;t+1", "x-y-2z+5=0")), ("بكالوريا  \n2018", _e("1+t;-2+5t;1-2t", "-x+y+2z+1=0")), ("مستقيم  \nيوازي المستوي", _e("1+t;2-t;3", "x+y+z-1=0"))],
    "ll": [("بكالوريا  \n2016", _e("1+3t;1+2t;4t", "5-2t;-1+t;-2+t")), ("بكالوريا  \n2016 د2", _e("1+2t;t;2-t", "t;4+t;2+t")), ("مستقيمان  \nمتوازيان", _e("1+t;2t;-1+t", "3-2t;1-4t;-2t"))],
    "pp": [("بكالوريا  \n2008", _e("x+2y-z+7=0", "y+2z-2=0", "2;0;1")), ("بكالوريا  \n2016", _e("x-2y+z-2=0", "2x+y-z+1=0", "1;2;0")), ("بكالوريا  \n2018", _e("-x+y+2z+1=0", "-3x+y+z+4=0", "2;-1;0")), ("بكالوريا  \n2010", _e("x+2y-3z+1=0", "2x+y-z-1=0"))],
    "ppp": [("بكالوريا  \n2010", _e("x+y-z-2=0", "x+2y-3z+1=0", "2x+y-z-1=0")), ("تقاطع  \nوفق مستقيم", _e("x+y+z-1=0", "x-y+2z=0", "3x+y+4z-2=0")), ("تقاطع  \nخالٍ", _e("x+y-z=1", "x-y+z=3", "2x+2y-2z=5"))],
    "ptp": [("بكالوريا  \n2017", _e("1;-1;2", "x-y+z+2=0")), ("بكالوريا  \n2009", _e("3;1;-2", "2x-y+2z+1=0")), ("بكالوريا  \n2011", _e("3;4;0", "x+2y-7=0"))],
    "ptl": [("بكالوريا  \n2016", _e("1;0;2", "t;4+t;2+t")), ("بكالوريا  \n2011", _e("0;1;5", "2+t;1-4t;7-t")), ("بكالوريا  \n2013", _e("2;1;-1", "-3/2+t;-2+2t;1-4t"))],
    "med": [("بكالوريا  \n2013", _e("2;1;-1", "1;-1;3")), ("بكالوريا  \n2012", _e("1;-2;5", "2;2;-1")), ("قطعة  \nأخرى", _e("1;1;1", "-1;3;0"))],
    "dia": [("قطر  \n$[AB]$", _e("1;2;-1", "3;0;1")), ("$k=5$", _e("2;-1;0", "0;1;2", "5")), ("نقطتان  \nأخريان", _e("1;2;1", "2;3;-1"))],
    "bary": [("بكالوريا  \n2016", _e("2;1;-3", "0;-1;2", "-3;-1;-1", "3", kind="k", w0="1", w1="1", w2="1", v0="", v1="", v2="")),
             ("بكالوريا  \n2017", _e("-8;0;-2", "1;2;1", "2;3;-1", kind="dot", w0="1", w1="-2", w2="3", v0="0", v1="1", v2="-1")),
             ("طولان  \nمتساويان", _e("2;-1;1", "-1;2;1", "1;-1;2", kind="eq", w0="1", w1="2", w2="-1", v0="0", v1="0", v2="2"))],
    "eqd": [("بكالوريا  \n2016", _e("x-2y+z-2=0", "2x+y-z+1=0")), ("بكالوريا  \n2014", _e("x-y-2z+5=0", "3x+2y-z+10=0", "sqrt(14)/sqrt(6)")), ("مستويان  \nمتوازيان", _e("x+y+z-1=0", "x+y+z+3=0"))],
    "sph": [("كرة  \nومستوٍ", _e("x^2+y^2+z^2-2x+4y-6z+5=0", "2x+y-z+6=0")), ("كرة  \nمماسة", _e("x^2+y^2+z^2-2x-2y-2z-1=0", "x+y+z-6=0")), ("دون  \nمستوٍ", _e("x^2+y^2+z^2+4x-2z-4=0"))],
}
GO = {"tri": "ادرس النقط", "tetra": "ادرس الرباعي", "two": "حل التمرين", "pcart": "اكتب المعادلة", "pparam": "اكتب التمثيل", "lsys": "اكتب الجملة", "lp": "ادرس الوضع", "ll": "ادرس الوضع", "pp": "ادرس الوضع", "ppp": "عيّن التقاطع",
      "ptp": "احسب المسافة", "ptl": "احسب المسافة", "med": "عيّن المجموعة", "dia": "عيّن المجموعة", "bary": "عيّن المجموعة", "eqd": "عيّن المجموعة", "sph": "ادرس الكرة"}
CSS = """<style>
.stApp div[class*="st-key-sp_"] input { direction: ltr; text-align: center; }
.stApp div[class*="st-key-sp_"] label p { font-size: 14.5px !important; }
.stApp div[class*="st-key-sp_g"] div[data-testid="stHorizontalBlock"] { flex-wrap: nowrap !important; gap: 8px !important; direction: ltr; margin-bottom: 0; align-items: flex-end; }
.stApp div[class*="st-key-sp_g"] div[data-testid="stColumn"] { min-width: 0 !important; flex: 1 1 0 !important; }
.stApp div[class*="st-key-sp_g"] label { width: 100%; justify-content: center; }
.stApp div[class*="st-key-ls_ex_sp"] button p { direction: rtl; }
</style>"""


# ------------------------------------------------------------------ calculation -> plain data (cached)
def _need(t, what):
    if not (t or "").strip():
        raise Bad(f"اكتب {what}.")
    return t


def _pt(t, n):
    return point(_need(t, f"إحداثيات النقطة ${n}$"), f"إحداثيات ${n}$")


def _pl(t, n):
    return plane(_need(t, f"معادلة المستوي ${n}$"), f"معادلة ${n}$")


def _ln(t, n):
    return line(_need(t, f"التمثيل الوسيطي للمستقيم ${n}$"), f"تمثيل ${n}$")


def _w(t, n):
    return number((t or "").strip() or "0", f"المعامل ${n}$")


def _solve(sub, a):
    if sub == "tri":
        return E.analyse_tri(*[_pt(t, n) for t, n in zip(a, "ABC")])
    if sub == "tetra":
        return E.analyse_tetra(*[_pt(t, n) for t, n in zip(a, "ABCD")])
    if sub == "two":
        return E.analyse_two(_pt(a[0], "A"), _pt(a[1], "B"), _pt(a[2], "C") if (a[2] or "").strip() else None)
    if sub == "pcart":
        return E.analyse_pcart(*plane_param(_need(a[0], "التمثيل الوسيطي للمستوي"), "التمثيل الوسيطي"))
    if sub == "pparam":
        return E.analyse_pparam(_pl(a[0], "(P)"))
    if sub == "lsys":
        return E.analyse_lsys(*_ln(a[0], "(Δ)"))
    if sub == "lp":
        return P.analyse_lp(*_ln(a[0], "(Δ)"), _pl(a[1], "(P)"))
    if sub == "ll":
        return P.analyse_ll(*_ln(a[0], "(Δ)"), *_ln(a[1], "(Δ')"))
    if sub == "pp":
        return P.analyse_pp(_pl(a[0], "(P)"), _pl(a[1], "(Q)"), _pt(a[2], "A") if (a[2] or "").strip() else None)
    if sub == "ppp":
        return P.analyse_ppp(*[_pl(t, f"(P_{i})") for i, t in enumerate(a[:3], 1)])
    if sub == "ptp":
        return P.analyse_ptp(_pt(a[0], "A"), _pl(a[1], "(P)"))
    if sub == "ptl":
        return P.analyse_ptl(_pt(a[0], "A"), *_ln(a[1], "(Δ)"))
    if sub == "med":
        return S.analyse_med(_pt(a[0], "A"), _pt(a[1], "B"))
    if sub == "dia":
        return S.analyse_dia(_pt(a[0], "A"), _pt(a[1], "B"), number(a[2] or "0", "العدد k"))
    if sub == "bary":
        z, kind, w, v = a
        pts = [_pt(t, n) for t, n in zip(z[:3], "ABC") if (t or "").strip() or n != "C"]
        w = [_w(t, n) for t, n in zip(w, "αβγ")][:len(pts)]
        v = [_w(t, n) for t, n in zip(v, "αβγ")][:len(pts)]
        if not any(w):
            raise Bad("اكتب معاملات الطرف الأول.")
        if kind == "k":
            k = number(_need(z[3], "الطول k"), "الطول k")
            if k.sign() < 0:
                raise Bad("الطول $k$ عدد موجب.")
            return S.analyse_bary(pts, w, "k", k=k)
        if not any(v):
            raise Bad("اكتب معاملات الطرف الثاني.")
        return S.analyse_bary(pts, w, kind, w2=v)
    if sub == "eqd":
        return S.analyse_eqd(_pl(a[0], "(P)"), _pl(a[1], "(Q)"), number(a[2] or "1", "النسبة k", True))
    e = poly(_need(a[0], "معادلة $(S)$"), "xyz=", "معادلة $(S)$", 2)
    return S.analyse_sph(e, _pl(a[1], "(P)") if (a[1] or "").strip() else None)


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
    """sections of the PDF: the drawing of the free part goes into the first section when the solution has none"""
    S_ = [(t, list(its)) for t, its in d["full"]]
    D_ = [c for _, its in d["free"] for k, c in its if k == "svg"]
    if D_ and not any(k == "svg" for _, its in S_ for k, _ in its):
        S_[0][1].append(("svg", D_[0]))
    return S_


def figures(free):
    """the sections with a drawing, without the results written under it"""
    return [(t, [(k, c) for k, c in its if k == "svg"]) for t, its in free if any(k == "svg" for k, _ in its)]


@st.cache_data(show_spinner=False, max_entries=60)
def _pdf(sub, args, fmt="pdf"):
    d = solve(sub, args)
    b = ui.run(lessonexport.make, (fmt, "الهندسة في الفضاء", d["stmt"], drawn(sub, d)), 40)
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
    k = "sp_" + k
    st.session_state[k] = st.session_state.get(k, v)
    return k


def _set(**kw):
    for k, v in kw.items():
        st.session_state["sp_" + k] = v


def shown(t):
    """LaTeX of a field, from what is typed"""
    t = re.sub(r"sqrt\((\d+)\)", r"\\sqrt{\1}", t or "")
    t = re.sub(r"(?<![\w)])(\d+)/(\d+)", r"\\frac{\1}{\2}", t)
    t = re.sub(r"\\sqrt\{(\d+)\}/\\sqrt\{(\d+)\}", r"\\frac{\\sqrt{\1}}{\\sqrt{\2}}", t)
    return t.replace("*", "")


def _load(sub, e):
    e = dict(e)
    z = tuple(e.pop("z")) + ("",) * 4
    _set(**{"asc_" + sub: z[:4], "tex_" + sub: tuple(shown(t) for t in z[:4])}, **e)
    st.session_state["sp_sync_" + sub] = st.session_state.get("sp_sync_" + sub, 0) + 1


def _radio(key, options, name, default, box):
    with st.container(key=box):
        return st.radio(name, list(options), horizontal=True, label_visibility="collapsed", format_func=options.get, key=_d(key, default))


def _row(box, *fields):
    """number fields side by side, from left to right: (key, label, placeholder)"""
    with st.container(key="sp_g" + box):
        cs = st.columns(len(fields))
    return [c.text_input(lab, key=_d(k, ""), placeholder=ph) for c, (k, lab, ph) in zip(cs, fields)]


def _keyboard(sub, labels):
    """the keyboard with one to four fields -> texts of the fields"""
    t = st.session_state.get("sp_tex_" + sub, ("",) * 4)
    L = tuple(labels) + ("",) * (4 - len(labels))
    v = ui.keyboard("sp_kbd_" + sub, *[t[i] if L[i] else "" for i in (0, 1)], letters="sp", f_label=L[0], g_label=L[1], go=GO.get(sub, "حل التمرين"), sync=st.session_state.get("sp_sync_" + sub, 0),
                    h_latex=t[2] if L[2] else "", h_label=L[2], k_latex=t[3] if L[3] else "", k_label=L[3])
    if v and v.get("n") != st.session_state.get("sp_n_" + sub):
        st.session_state["sp_n_" + sub] = v.get("n")
        old = st.session_state.get("sp_asc_" + sub, ("",) * 4)
        _set(**{"asc_" + sub: tuple(ascii_to_app(v.get(k) or "") if L[i] else old[i] for i, k in enumerate("fghk"))})
        st.session_state.sp_go = st.session_state.get("sp_go", 0) + 1
        st.session_state.sp_new = True
    a = st.session_state.get("sp_asc_" + sub, ("",) * 4)
    return tuple(x if L[i] else "" for i, x in enumerate(a))


def _step(t):
    st.markdown(f"<div class='ls-step'>{t}</div>", unsafe_allow_html=True)


def _form(sub):
    ui.items(([("text", HELP[sub])] if sub in HELP else []) + ([("ok", "هذا السؤال لشعبتي رياضيات وتقني رياضي.")] if sub in MT else []))
    if sub == "bary":
        k = _radio("kind", KIND, "العلاقة", "k", "ls_mode_sp1")
        ui.items([("text", "معاملات الطرف الأول $\\alpha\\overrightarrow{MA}+\\beta\\overrightarrow{MB}+\\gamma\\overrightarrow{MC}$ (النقطة $C$ اختيارية):")])
        w = _row("1", ("w0", "$\\alpha$", "1"), ("w1", "$\\beta$", "1"), ("w2", "$\\gamma$", "1"))
        v = ("", "", "")
        if k != "k":
            ui.items([("text", "معاملات الطرف الثاني:")])
            v = _row("2", ("v0", "$\\alpha'$", "0"), ("v1", "$\\beta'$", "1"), ("v2", "$\\gamma'$", "-1"))
        z = _keyboard(sub, LBL[sub] if k == "k" else LBL[sub][:3])
        return (z, k, tuple(w), tuple(v))
    return _keyboard(sub, LBL[sub])[:len(LBL[sub])]


def page():
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown(f"<div class='ls-hero'>{icons.img('espace', 84)}<b>الهندسة في الفضاء</b>المستوي والشعاع الناظمي، التمثيلات الوسيطية، الأوضاع النسبية، المسافات والمساقط، مجموعات النقط وسطح الكرة</div>"
                "<div class='ls-tag'>هذا الدرس لكل الشعب العلمية، ومعادلة سطح الكرة لشعبتي رياضيات وتقني رياضي</div><div class='ls-step'>① ما نوع التمرين؟</div>", unsafe_allow_html=True)
    mode = _radio("mode", MODES, "نوع التمرين", "pts", "ls_mode5_space")
    n = len(SUBS[mode])
    sub = _radio("sub_" + mode, SUBS[mode], "السؤال", list(SUBS[mode])[0], {2: "ls_mode_k_", 4: "ls_mode_k_", 5: "ls_mode5_"}[n] + "sp_" + mode)
    if not st.session_state.get("sp_in_" + sub):
        st.session_state["sp_in_" + sub] = True
        _load(sub, EX[sub][0][1])
    _step("② اكتب المعطيات، أو اختر مثالًا")
    k = 3 if len(EX[sub]) == 3 else 4
    for i in range(0, len(EX[sub]), k):
        with st.container(key=f"ls_ex_sp_{sub}{i}"):
            for j, (col, e) in enumerate(zip(st.columns(k), EX[sub][i:i + k])):
                if col.button(e[0], key=f"sp_ex_{sub}_{i + j}", width="stretch"):
                    _load(sub, e[1])
    args = _form(sub)
    go = st.session_state.pop("sp_new", False)
    with st.spinner("⏳ أحسب…"):
        d = solve(sub, args)
    if d.get("error"):
        with st.container(key="ls_err"):
            st.warning("⚠️ " + d["error"])
        if go:
            ui.scroll_to("ls_err", st.session_state.sp_go)
        return
    ui.result_title()
    if d.get("note"):
        st.info(d["note"])
    if go:
        ui.scroll_to("ls_res", st.session_state.sp_go)
    ex = ("space", sub, args)
    if not ui.open_for(*ex):
        ui.sections(d["free"], 1, "f")
        ui.locked("الحل الكامل خطوة بخطوة", "الرسم والنتائج الأولى مجانًا", d["full"], *ex)
        return
    ui.opened(*ex)
    first = figures(d["free"])          # the solution follows: the drawing only, no results in advance
    ui.sections(first, 1, "f")
    ui.sections(d["full"], len(first) + 1, "s")
    ui.pdf_button((sub, args), lambda fmt: pdf(sub, args, fmt), "tamrin_fadaa.pdf")
