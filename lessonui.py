# -*- coding: utf-8 -*-
"""Shared parts of the lesson tools (teacher 2026-12-16): keyboard, solution cards, safe calculation, free / full gate."""
import base64
import ctypes
import html
import os
import re
import sys
import threading

import streamlit as st
import streamlit.components.v1 as components

import activation
import trial
from integ_tex import width

_DIR = os.path.dirname(os.path.abspath(__file__))
_kbd = components.declare_component("lesson_kbd", path=os.path.join(_DIR, "mathinput"))

CSS = """<style>
.ls-hero, .ls-step, .ls-h, .ls-tag { font-family: Tajawal, sans-serif; }
.ls-hero { direction: rtl; text-align: center; background: linear-gradient(160deg, rgba(28,51,82,.95), rgba(15,28,46,.95)); border: 1px solid #E8B56A;
           border-radius: 16px; padding: 14px 16px; margin: 6px 0 12px 0; color: #CBD5E1; font-size: 15px; }
.ls-hero b { display: block; color: #F2C177; font-size: 23px; font-weight: 900; margin-bottom: 2px; }
.ls-step { direction: rtl; text-align: right; color: #8FD6E8; font-weight: bold; font-size: 17px; margin: 8px 0 2px 0; }
.ls-h { direction: rtl; display: flex; align-items: center; gap: 10px; color: #F2C177; font-weight: 800; font-size: 18px; line-height: 1.5; margin: 2px 0 4px 0; }
.ls-h i { font-style: normal; flex: 0 0 30px; height: 30px; border-radius: 9px; background: linear-gradient(135deg,#C98F2E,#F2C177); color: #0F172A;
          display: flex; align-items: center; justify-content: center; font-size: 16px; font-weight: 900; }
.stApp div[class*="st-key-ls_sec_"] { background: rgba(17,35,54,.78); border: 1px solid rgba(143,214,232,.22); border-radius: 16px; padding: 14px 14px 14px 14px; }
.stApp div[class*="st-key-ls_sec_"] [data-testid="stMarkdownContainer"] p { line-height: 2.05; font-size: 16.5px; margin: 0 !important; }
.stApp div[class*="st-key-ls_sec_"] { gap: 8px !important; }
.stApp div[class*="st-key-ls_sec_"] .ls-h p { font-size: 18px !important; font-weight: 800; line-height: 1.6 !important; }
.stApp div[class*="st-key-ls_sec_"] [data-testid="stMarkdownContainer"] { margin-bottom: 0 !important; }
.stApp div[class*="st-key-ls_sec_"] .katex-display { overflow-x: auto; overflow-y: hidden; padding: 4px 2px; margin: .35em 0; }
.ls-tag { direction: rtl; text-align: center; color: #94A3B8; font-size: 14px; }
/* examples: small buttons side by side */
.stApp div[class*="st-key-ls_ex"] div[data-testid="stHorizontalBlock"] { flex-wrap: nowrap !important; gap: 8px !important; direction: ltr; }
.stApp div[class*="st-key-ls_ex"] div[data-testid="stColumn"] { min-width: 0 !important; flex: 1 1 0 !important; }
.stApp div[class*="st-key-ls_ex"] button[kind] { min-height: 54px !important; margin: 0 !important; padding: 4px 2px !important; background: rgba(8,18,28,.6) !important;
   border: 1px solid rgba(143,214,232,.3) !important; box-shadow: none !important; border-radius: 12px !important; }
.stApp div[class*="st-key-ls_ex"] button[kind] p { font-size: 14px !important; color: #E9F1F4 !important; white-space: nowrap; }
.stApp div[class*="st-key-ls_row"] div[data-testid="stHorizontalBlock"] { flex-wrap: nowrap !important; gap: 10px !important; direction: rtl; }
.stApp div[class*="st-key-ls_row"] div[data-testid="stColumn"] { min-width: 0 !important; flex: 1 1 0 !important; }
.stApp div[class*="st-key-ls_mode_k"] { --n: 2; }
.stApp div[class*="st-key-ls_sec_"] .katex-display > .katex { font-size: 1em; }
.ls-tab { overflow-x: auto; } .ls-tab table { width: 100%; border-collapse: collapse !important; margin: 4px 0 !important; direction: ltr; }
.ls-tab th, .ls-tab td { border: 1px solid rgba(143,214,232,.35) !important; padding: 6px 5px !important; direction: rtl; text-align: center !important; font-size: 14.5px !important; line-height: 1.5; color: #E9F1F4 !important; background: rgba(56,189,248,.14) !important; }
.ls-tab th { background: rgba(74,222,128,.2) !important; } .ls-tab th:first-child, .ls-tab td:first-child { background: rgba(232,150,70,.34) !important; font-weight: 700; }
.ls-tab.rtl table { direction: rtl; }
.ls-svg { display: flex; justify-content: center; align-items: flex-end; gap: 10px; direction: rtl; padding: 4px 0; } .ls-svg img { min-width: 0; max-width: 100%; height: auto; display: block; }
.ls-tab .katex { font-size: 1em !important; white-space: nowrap; }
/* modes: three equal tiles */
.stApp div[class*="st-key-ls_mode"] > div, .stApp div[class*="st-key-ls_mode"] [data-testid="stRadio"] { width: 100% !important; }
.stApp div[class*="st-key-ls_mode"] div[role="radiogroup"] { direction: rtl; display: grid !important; grid-template-columns: repeat(var(--n,3), 1fr); gap: 8px !important; width: 100%; }
.stApp div[class*="st-key-ls_mode"] [role="radiogroup"] > div { width: 100%; height: 100%; }
/* five tiles: three, then two */
.stApp div[class*="st-key-ls_mode5"] div[role="radiogroup"] { grid-template-columns: repeat(6, 1fr) !important; }
.stApp div[class*="st-key-ls_mode5"] div[role="radiogroup"] > * { grid-column: span 2; }
.stApp div[class*="st-key-ls_mode5"] div[role="radiogroup"] > *:nth-child(n+4) { grid-column: span 3; }
.stApp div[class*="st-key-ls_mode"] [role="radiogroup"] label { width: 100%; height: 100%; margin: 0 !important; padding: 9px 4px !important; display: flex; justify-content: center;
   align-items: center; text-align: center; border-radius: 12px; background: rgba(8,18,28,.6) !important; border: 1px solid rgba(143,214,232,.3); }
.stApp div[class*="st-key-ls_mode"] [role="radiogroup"] label > div { background: none !important; }
.stApp div[class*="st-key-ls_mode"] [role="radiogroup"] label div:not([data-testid="stMarkdownContainer"]):not(:has([data-testid="stMarkdownContainer"])) { display: none; }
.stApp div[class*="st-key-ls_mode"] [role="radiogroup"] label p { color: #E9F1F4 !important; font-size: 15px !important; font-weight: 700; }
.stApp div[class*="st-key-ls_mode"] [role="radiogroup"] label .katex { font-size: 15px !important; white-space: nowrap; }
.stApp div[class*="st-key-ls_mode"] [role="radiogroup"] label:has(input:checked) { background: linear-gradient(135deg,#C98F2E,#F2C177) !important; border-color: #F2C177; }
.stApp div[class*="st-key-ls_mode"] [role="radiogroup"] label:has(input:checked) p { color: #0F172A !important; }
</style>"""


def keyboard(key, f_latex, g_latex="", letters="un", f_label="", g_label="", go="حل", sync=0, h_latex="", h_label="", k_latex="", k_label=""):
    """the app's maths keyboard with the letters of the lesson -> {'f','g','h','n'} (ascii) or None"""
    return _kbd(k_latex=k_latex, k_label=k_label, h_latex=h_latex, h_label=h_label, f_latex=f_latex, g_latex=g_latex, letters=letters, f_label=f_label, g_label=g_label, go=go, sync=sync, g_default="", key=key, default=None)


def result_title(t="الحل"):
    """the line above the solution (no short answer: teacher 2026-12-16, the detailed solution is just below)"""
    with st.container(key="ls_res"):
        st.markdown(f"<div class='ls-step'>{t}</div>", unsafe_allow_html=True)


def scroll_to(key, n):
    """after the pupil pressed «حل»: bring the result on the screen (n changes at each press)"""
    components.html("<script>const n=%d;setTimeout(()=>{try{const e=window.parent.document.querySelector('.st-key-%s');"
                    "e&&e.scrollIntoView({behavior:'smooth',block:'start'})}catch(x){}},250)</script>" % (n, key), height=0)


def _colour(t, c):
    return re.sub(r"(?<!\\)\$([^$]+)\$", lambda m: "$\\color{" + c + "}{" + m.group(1) + "}$", t)


def _svg_w(v):
    return float(re.search(r'viewBox="0 0 ([\d.]+)', v)[1]) * 1.25


def fit(c):
    """a formula a little too wide for a phone is written smaller"""
    if len(c) < 60:
        return c
    try:
        w = max(width(q) for q in re.split(r"\\\\(?:\[\d+pt\])?", re.sub(r"\\(begin|end)\{\w+\}|&|\\color\{[^}]*\}", "", c)))
    except Exception:
        return c
    return c if w <= 32 else (r"\small " if w <= 35.5 else r"\footnotesize " if w <= 40 else r"\scriptsize ") + c


def items(its):
    """text: white, maths blue · math: white · result: green · ok: conclusion"""
    for k, c in its:
        if k in ("text", "ok"):
            bold = "font-weight:bold;" if k == "ok" else ""
            st.markdown(f"<div dir='rtl' style='text-align:right; color:#F8FAFC; {bold}'>\n\n{_colour(c, '#4ADE80' if k == 'ok' else '#38BDF8')}\n\n</div>",
                        unsafe_allow_html=True)
        elif k in ("svg", "svg2"):    # drawings (proba_draw.py): one, or two or three side by side
            c = [c] if k == "svg" else c
            st.markdown("<div class='ls-svg'>" + "".join(f"<img alt='' style='flex:0 1 {_svg_w(v):.0f}px' src='data:image/svg+xml;base64,{base64.b64encode(v.encode()).decode()}'>" for v in c) + "</div>", unsafe_allow_html=True)
        elif k in ("table", "tabler"):   # rows of Markdown cells, read from left to right; tabler: words, read from right to left
            st.markdown(f"<div class='ls-tab{' rtl' if k == 'tabler' else ''}' dir='ltr'>\n\n" + "\n".join("| " + " | ".join(r) + " |" + ("\n|" + ":-:|" * len(r) if not i else "") for i, r in enumerate(c)) + "\n\n</div>",
                        unsafe_allow_html=True)
        else:
            c = fit(c)
            st.latex(c if k == "math" else r"\color{#4ADE80}{" + c + "}")


def title(t, i):
    """card title; its maths goes through Markdown"""
    st.markdown(f"<div class='ls-h'><i>{i}</i><span>\n\n{t}\n\n</span></div>" if "$" in t else f"<div class='ls-h'><i>{i}</i><span>{html.escape(t)}</span></div>",
                unsafe_allow_html=True)


def sections(secs, start=1, pre="a"):
    for i, (t, its) in enumerate(secs, start):
        with st.container(key=f"ls_sec_{pre}{i}"):
            title(t, i)
            items(its)


def run(fn, args, seconds=25):
    """fn(*args) with a time limit -> its result, or None when it takes too long"""
    if sys.platform == "emscripten":
        return fn(*args)
    box = {}

    def work():
        try:
            box["r"] = fn(*args)
        except SystemExit:
            pass
        except BaseException as e:
            box["e"] = e
    t = threading.Thread(target=work, daemon=True)
    t.start()
    t.join(seconds)
    if t.is_alive():      # stop the calculation, it would slow the server for everybody
        ctypes.pythonapi.PyThreadState_SetAsyncExc(ctypes.c_ulong(t.ident), ctypes.py_object(SystemExit))
        return None
    if "e" in box:
        raise box["e"]
    return box.get("r")


MIME = {"pdf": "application/pdf", "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document", "tex": "text/x-tex"}
LABEL = {"pdf": "📥 PDF", "docx": "📥 Word", "tex": "📥 LaTeX"}


def pdf_button(ident, make, name):
    """under the full solution: the exercise in words and its solution, made only when the pupil asks (ident = the data of the exercise),
    in three formats (teacher 2026-12-21: «تحميل الملف بثلاث صيغ وورد ولاتاك و pdf»): make(fmt) -> bytes, fmt = pdf | docx | tex"""
    if not full():
        st.markdown("<div class='ls-tag'>📄 ملف التمرين وحله (PDF وWord وLaTeX) للمشتركين</div>", unsafe_allow_html=True)
        return
    with st.container(key="ls_pdf"):
        if st.session_state.get("ls_pdf_id") != ident:
            first = st.empty()
            if not first.button("📄 حضّر الملف (PDF أو Word أو LaTeX)", key="ls_pdf_go", width="stretch"):
                return
            first.empty()
            st.session_state.ls_pdf_id = ident
        files = {}
        with st.spinner("⏳ أكتب التمرين والحل في الملفات…"):
            for fmt in ("pdf", "docx", "tex"):
                try:
                    files[fmt] = make(fmt)
                except Exception:
                    files[fmt] = None
        if not any(files.values()):
            st.session_state.ls_pdf_id = None
            st.warning("⚠️ تعذّر تحضير الملف. أعد المحاولة من فضلك.")
            return
        base = name.rsplit(".", 1)[0]
        cols = st.columns(3)
        for c, fmt in zip(cols, ("pdf", "docx", "tex")):
            if files[fmt]:
                c.download_button(LABEL[fmt], data=files[fmt], file_name=f"{base}.{fmt}", mime=MIME[fmt], key=f"ls_dl_{fmt}",
                                  type="primary" if fmt == "pdf" else "secondary", width="stretch")
        if files["tex"]:
            st.caption("معادلات ملف Word قابلة للتعديل، وملف LaTeX يُترجَم بـ XeLaTeX.")


def full():
    return activation.full()


def open_for(lesson, *data):
    """the solution of this exercise is shown: subscriber, ready example or free solution (trial.py); data = the exercise itself"""
    return activation.open_for(lesson, trial.ident(lesson, *data))


def opened(lesson, *data):
    activation.tag(lesson, trial.ident(lesson, *data))


def locked(title, free, steps, lesson, *data):
    """under the free part: the steps of the solution of this exercise, closed, then how to open it"""
    if activation.waiting():
        return
    with st.container(key="ls_lock"):
        for t, _ in steps:
            st.markdown(f"<div class='ls-lock'><i>🔒</i><span>\n\n{t}\n\n</span></div>" if "$" in t else f"<div class='ls-lock'><i>🔒</i><span>{html.escape(t)}</span></div>",
                        unsafe_allow_html=True)
    activation.offer(lesson, trial.ident(lesson, *data), title, free)
