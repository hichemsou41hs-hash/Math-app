# -*- coding: utf-8 -*-
"""Frame of the app (2026-12-18): compact top bar, sticky bar of four sections, section headers.

Sections: study (the function study, the app's own tool) · lessons (the six Bac lesson tools) ·
bac (Bac function subjects) · lib (the teacher's library; in the Google Play version previews only, no price).
The open section is kept in the URL (?tab=…) so a phone that reloads the page comes back to it."""
import base64
import os

import streamlit as st

_DIR = os.path.dirname(os.path.abspath(__file__))

TABS = [("study", "دراسة دالة"), ("lessons", "الدروس"), ("bac", "البكالوريا"), ("lib", "المكتبة")]

# line icons (stroke = currentColor is not usable in a CSS mask: the mask only reads the shape)
_SVG = {
    "study": "<path d='M3 20h18M4 20V4'/><path d='M5 17c3-9 6-11 8-6s4 3 7-6'/>",
    "lessons": "<path d='M2 9l10-5 10 5-10 5z'/><path d='M6 11v5c3 2.5 9 2.5 12 0v-5'/><path d='M22 9v6'/>",
    "bac": "<path d='M6 3h9l4 4v14H6z'/><path d='M14 3v5h5M9 12h7M9 16h7'/>",
    "lib": "<path d='M4 4h4v16H4zM10 4h4v16h-4z'/><path d='M16 5l3.5-1 3 15.5-3.5 1z'/>",
}


def _mask(k):
    svg = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.9' "
           "stroke-linecap='round' stroke-linejoin='round'>" + _SVG[k] + "</svg>")
    return "url(data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode() + ")"


CSS = """<style>
/* top bar: photo + app name + teacher */
.app-bar { direction: rtl; display: flex; align-items: center; gap: 14px; background: rgba(17,35,54,.78); border: 1px solid rgba(143,214,232,.22);
  border-radius: 20px; padding: 12px 14px; margin: 0 0 10px 0; box-shadow: 0 8px 24px rgba(0,0,0,.3); }
.stApp .app-bar img.teacher-photo { width: 66px !important; height: 66px !important; flex: 0 0 66px; border-radius: 50%; object-fit: cover;
  border: 2.5px solid #E8B56A !important; box-shadow: 0 0 0 4px rgba(232,181,106,.14), 0 0 18px rgba(232,181,106,.3) !important; }
.app-bar-t { min-width: 0; flex: 1 1 auto; text-align: right; font-family: Tajawal, sans-serif; }
.stApp .app-bar .title-dis { font-size: 20px !important; line-height: 1.35; padding: 0 !important; margin: 0 0 3px 0; text-align: right; }
.app-bar-n { color: #E9F1F4; font-size: 15.5px; font-weight: 800; line-height: 1.4; }
.app-bar-s { color: #9FB3C4; font-size: 13px; line-height: 1.4; }
div[data-testid="stElementContainer"]:has(.app-bar) { margin-bottom: -6px; }
/* the bar of sections: four equal tiles, an icon over each name, stays on top while the page scrolls */
.stApp div[data-testid="stLayoutWrapper"]:has(> div.st-key-nav_bar) { position: sticky; top: 0; z-index: 990; }
.stApp div.st-key-nav_bar { position: sticky; top: 0; z-index: 990; background: rgba(11,22,34,.93); backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px);
  border: 1px solid rgba(143,214,232,.22); border-radius: 16px; padding: 6px !important; margin: 0 0 6px 0; box-shadow: 0 8px 20px rgba(0,0,0,.35); }
.stApp div.st-key-nav_bar > div, .stApp div.st-key-nav_bar [data-testid="stRadio"] { width: 100% !important; }
.stApp div.st-key-nav_bar div[role="radiogroup"] { direction: rtl; display: grid !important; grid-template-columns: repeat(var(--nav-n,4), 1fr); gap: 5px !important; width: 100%; }
.stApp div.st-key-nav_bar [role="radiogroup"] > div { width: 100%; height: 100%; }
.stApp div.st-key-nav_bar [role="radiogroup"] label { width: 100%; height: 100%; margin: 0 !important; padding: 7px 2px 6px !important; display: flex; flex-direction: column;
  align-items: center; justify-content: flex-start; gap: 3px; border-radius: 12px; background: transparent !important; border: 1px solid transparent; cursor: pointer; transition: background .15s; }
.stApp div.st-key-nav_bar [role="radiogroup"] label > div { background: none !important; }
.stApp div.st-key-nav_bar [role="radiogroup"] label div:not([data-testid="stMarkdownContainer"]):not(:has([data-testid="stMarkdownContainer"])) { display: none; }
.stApp div.st-key-nav_bar [role="radiogroup"] label::before { content: ''; width: 24px; height: 24px; background: #8FD6E8; -webkit-mask: var(--ic) center/contain no-repeat; mask: var(--ic) center/contain no-repeat; }
.stApp div.st-key-nav_bar [role="radiogroup"] label p { color: #C7D6E2 !important; font-size: 13px !important; font-weight: 800 !important; line-height: 1.3; text-align: center; white-space: normal; }
.stApp div.st-key-nav_bar [role="radiogroup"] label:has(input:checked) { background: linear-gradient(160deg, rgba(232,181,106,.26), rgba(232,181,106,.10)) !important; border-color: rgba(242,193,119,.75); }
.stApp div.st-key-nav_bar [role="radiogroup"] label:has(input:checked)::before { background: #F2C177; }
.stApp div.st-key-nav_bar [role="radiogroup"] label:has(input:checked) p { color: #F2C177 !important; }
/* narrow phones: a name is never cut in the middle of a word */
.stApp div.st-key-nav_bar [role="radiogroup"] label p { word-break: keep-all !important; overflow-wrap: normal !important; }
@media (max-width: 365px) { .stApp div.st-key-nav_bar [role="radiogroup"] label p { font-size: 11px !important; letter-spacing: -.2px; } }
/* section header */
.sec-hero { direction: rtl; text-align: right; font-family: Tajawal, sans-serif; display: flex; align-items: center; gap: 12px; margin: 8px 0 6px 0;
  padding: 12px 14px; border-radius: 16px; background: linear-gradient(160deg, rgba(28,51,82,.9), rgba(15,28,46,.9)); border: 1px solid rgba(232,181,106,.55); }
.sec-hero i { flex: 0 0 42px; height: 42px; border-radius: 12px; background: linear-gradient(135deg,#C98F2E,#F2C177); display: flex; align-items: center; justify-content: center; }
.sec-hero i::before { content: ''; width: 24px; height: 24px; background: #0F172A; -webkit-mask: var(--ic) center/contain no-repeat; mask: var(--ic) center/contain no-repeat; }
.sec-hero b { display: block; color: #F2C177; font-size: 19px; font-weight: 900; line-height: 1.35; }
.sec-hero span { display: block; color: #AFC2D2; font-size: 13.5px; line-height: 1.6; }
.sec-step { direction: rtl; text-align: right; font-family: Tajawal, sans-serif; display: flex; align-items: center; gap: 8px; color: #8FD6E8; font-weight: 800; font-size: 16px; margin: 12px 0 4px 0; }
.sec-step em { font-style: normal; flex: 0 0 26px; height: 26px; border-radius: 8px; background: rgba(143,214,232,.16); border: 1px solid rgba(143,214,232,.5); color: #E9F1F4;
  display: flex; align-items: center; justify-content: center; font-size: 14px; }
/* links to the parts of the study; a part stops under the sticky bar */
.go-bar { direction: rtl; display: flex; flex-wrap: wrap; gap: 7px; justify-content: center; font-family: Tajawal, sans-serif; margin: 0 0 12px 0; }
.stApp .go-bar a { color: #C7E9F5 !important; text-decoration: none !important; font-size: 14px; font-weight: 800; line-height: 1.2; padding: 9px 13px; border-radius: 999px;
  background: rgba(143,214,232,.10); border: 1px solid rgba(143,214,232,.35); transition: background .15s, border-color .15s; }
.stApp .go-bar a:first-child { background: rgba(232,181,106,.16); border-color: rgba(242,193,119,.75); color: #F2C177 !important; }
.stApp .go-bar a:hover, .stApp .go-bar a:focus-visible { background: rgba(232,181,106,.18); border-color: #F2C177; color: #F2C177 !important; }
.sec-step[id], .go-mark { scroll-margin-top: 92px; }
.go-mark { height: 0; }
div[data-testid="stElementContainer"]:has(.go-mark) { margin-bottom: -16px; }
@media (prefers-reduced-motion: no-preference) { [data-testid="stMain"] { scroll-behavior: smooth; } }
/* the file box in Arabic (Streamlit writes it in English) */
.stApp [data-testid="stFileUploaderDropzone"] { direction: rtl; background: rgba(8,18,28,.6) !important; border: 1.5px dashed rgba(143,214,232,.45) !important; border-radius: 14px !important; padding: 12px !important; }
.stApp [data-testid="stFileUploaderDropzoneInstructions"] { display: none !important; }
.stApp [data-testid="stFileUploaderDropzone"]::before { content: 'صورة واضحة للدالة (PNG أو JPG)'; color: #AFC2D2; font-family: Tajawal, sans-serif; font-size: 14.5px; flex: 1 1 auto; text-align: right; }
.stApp [data-testid="stFileUploaderDropzone"] button { font-size: 0 !important; min-height: 40px; padding: 0 14px !important; border-radius: 10px !important; }
.stApp [data-testid="stFileUploaderDropzone"] button * { display: none !important; }
.stApp [data-testid="stFileUploaderDropzone"] button::after { content: 'اختر صورة'; font-size: 15px; font-weight: 800; font-family: Tajawal, sans-serif; color: #E9F1F4; }
/* a Markdown text that only carries a <style> block takes no room (no gap between the parts of the page) */
div[data-testid="stElementContainer"]:has(> div [data-testid="stMarkdownContainer"] > style:only-child) { display: none !important; }
.stApp h3.sec-band { direction: rtl; text-align: center; color: #F2C177 !important; font-size: 18px !important; font-weight: 900 !important; margin: 16px 0 6px 0; padding: 8px 10px;
  border-radius: 12px; background: linear-gradient(90deg, rgba(232,181,106,.05), rgba(232,181,106,.18), rgba(232,181,106,.05)); border: 1px solid rgba(232,181,106,.35); }
/* expanders: title on the right */
div[data-testid="stExpander"] details summary { direction: rtl; }
</style>"""


def _tabs():
    import library
    return [t for t in TABS if t[0] != "lib" or library.available()]


def header():
    """photo, app name and teacher in one bar (the photo stays round with its gold frame)"""
    icons = "".join(f".stApp div.st-key-nav_bar [role='radiogroup'] > *:nth-child({i + 1}) label{{--ic:{_mask(k)}}}"
                    for i, (k, _) in enumerate(_tabs()))
    st.markdown(CSS.replace("</style>", icons + f".stApp div.st-key-nav_bar{{--nav-n:{len(_tabs())}}}</style>"), unsafe_allow_html=True)
    photo = os.path.join(_DIR, "teacher.jpg")
    img = ""
    if os.path.exists(photo):
        with open(photo, "rb") as f:
            img = ("<img class='teacher-photo' alt='الأستاذ سوايسية هشام' src='data:image/jpeg;base64," + base64.b64encode(f.read()).decode() + "'>")
    st.markdown("<div class='app-bar'>" + img + "<div class='app-bar-t'><div class='title-dis'>المناقشة البيانية ودراسة تغيرات دالة</div>"
                "<div class='app-bar-n'>الأستاذ سوايسية هشام</div><div class='app-bar-s'>أستاذ الرياضيات — ولاية سوق أهراس</div></div></div>",
                unsafe_allow_html=True)


def _changed():
    st.session_state.ls_open = None      # a section chosen again opens on its first page


def nav():
    """the bar of sections -> the open section"""
    tabs = _tabs()
    ids = [k for k, _ in tabs]
    q = st.query_params
    if "nav" not in st.session_state:    # first run, or the phone reloaded the page
        t = q.get("tab")
        if not t and q.get("lib") == "1":
            t = "lib"
        elif not t and q.get("les"):
            t = "lessons"
        st.session_state.nav = t if t in ids else "study"
    if st.session_state.nav not in ids:
        st.session_state.nav = "study"
    with st.container(key="nav_bar"):
        cur = st.radio("القسم", ids, key="nav", horizontal=True, label_visibility="collapsed", format_func=dict(tabs).get, on_change=_changed)
    try:
        if cur == "study":
            if "tab" in q:
                del q["tab"]
        elif q.get("tab") != cur:
            q["tab"] = cur
        for k in ("lib",) + (("les",) if cur != "lessons" else ()) + (("lv",) if cur != "lib" else ()):
            if k in q:
                del q[k]
    except Exception:
        pass
    return cur


def hero(kind, title, sub=""):
    """header of a section: gold icon, title, one line under it"""
    st.markdown(f"<div class='sec-hero' style='--ic:{_mask(kind)}'><i></i><div><b>{title}</b>" + (f"<span>{sub}</span>" if sub else "") + "</div></div>",
                unsafe_allow_html=True)


def step(n, text, ident=""):
    st.markdown(f"<div class='sec-step'{f' id={ident!r}' if ident else ''}><em>{n}</em>{text}</div>", unsafe_allow_html=True)


def anchor(ident):
    """an invisible place to jump to"""
    st.markdown(f"<div class='go-mark' id='{ident}'></div>", unsafe_allow_html=True)


def jumps(places):
    """the study is six screens long on a phone: links to its parts, just under the function"""
    st.markdown("<div class='go-bar'>" + "".join(f"<a href='#{i}' target='_self'>{t}</a>" for i, t in places) + "</div>", unsafe_allow_html=True)
