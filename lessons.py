# -*- coding: utf-8 -*-
"""«أدوات دروس البكالوريا» (teacher 2026-12-16): one tile per lesson on the home page; an open lesson is a page of its own."""
import importlib

import streamlit as st

import icons
import library
import lessonui as ui

# id, name, module (None = not built yet); the picture is icons/<id>.webp
LESSONS = [
    ("suites", "المتتاليات العددية", "suites"),
    ("primitives", "الدوال الأصلية والتكامل", "integ"),
    ("proba", "الاحتمالات", "proba"),
    ("arith", "الأعداد والحساب", "arith"),
    ("complexes", "الأعداد المركبة", "cplx"),
    ("espace", "الهندسة في الفضاء", "space"),
]
CSS = """<style>
.ls-home { font-family: Tajawal, sans-serif; direction: rtl; text-align: center; color: #F2C177; font-size: 20px; font-weight: 900; margin: 10px 0 6px 0; }
.ls-home small { display: block; color: #94A3B8; font-size: 14px; font-weight: 500; }
.stApp div.st-key-ls_tiles div[data-testid="stHorizontalBlock"] { flex-wrap: nowrap !important; direction: rtl; gap: 8px !important; }
.stApp div.st-key-ls_tiles div[data-testid="stColumn"] { min-width: 0 !important; flex: 1 1 0 !important; }
.stApp div.st-key-ls_tiles button[kind] { min-height: 128px !important; height: 100% !important; margin: 0 !important; padding: 10px 4px 8px !important; display: flex !important; flex-direction: column; justify-content: flex-start !important; gap: 6px; border-radius: 14px !important;
  background: linear-gradient(160deg, rgba(36,64,92,.95), rgba(17,35,54,.95)) !important; border: 1px solid rgba(143,214,232,.35) !important; box-shadow: 0 4px 12px rgba(0,0,0,.3) !important; }
.stApp div.st-key-ls_tiles button[kind] p { color: #E9F1F4 !important; font-size: 14.5px !important; font-weight: 800 !important; line-height: 1.45; white-space: normal !important; text-align: center; }
.stApp div.st-key-ls_tiles button[kind] * { white-space: normal !important; overflow: visible !important; }
.stApp div.st-key-ls_tiles button[kind]:disabled { opacity: .55; border-style: dashed !important; }
.stApp div.st-key-ls_tiles div[data-testid="stColumn"] *:has(> button), .stApp div.st-key-ls_tiles div[data-testid="stColumn"] *:has(button) { height: 100%; }
.stApp div.st-key-ls_tiles button[kind] p span { font-size: 13px !important; color: #F2C177 !important; }
</style>"""


def render():
    """tiles on the home page, or the open lesson (then st.stop)"""
    q = st.query_params
    if not st.session_state.get("ls_restored"):       # the phone reloaded the page: come back to the same lesson
        st.session_state.ls_restored = True
        if any(q.get("les") == i and m for i, _, m in LESSONS):
            st.session_state.ls_open = q.get("les")
    cur = st.session_state.get("ls_open")
    if not cur:
        if "les" in q:
            del q["les"]
        st.markdown(CSS.replace("</style>", "\n".join(icons.css(f".stApp div.st-key-ls_t_{i}", i) for i, _, _ in LESSONS) + "</style>"), unsafe_allow_html=True)
        st.markdown("<div class='ls-home'>أدوات دروس البكالوريا<small>اكتب معطيات تمرينك يظهر لك الحل بالخطوات</small></div>", unsafe_allow_html=True)
        with st.container(key="ls_tiles"):
            for k in range(0, len(LESSONS), 3):
                for col, (i, name, mod) in zip(st.columns(3), LESSONS[k:k + 3]):
                    if col.button(name if mod else f"{name}  \n:orange[قريبًا]", key=f"ls_t_{i}", width="stretch", disabled=not mod):
                        st.session_state.ls_open = i
                        st.rerun()
        return
    q["les"] = cur
    st.markdown(library.PAGE_CSS, unsafe_allow_html=True)      # two calls: one <style> block per Markdown text
    st.markdown(ui.CSS, unsafe_allow_html=True)
    if st.button("➡️ رجوع إلى التطبيق", key="ls_close", width="stretch"):
        st.session_state.ls_open = None
        st.rerun()
    importlib.import_module(next(m for i, _, m in LESSONS if i == cur)).page()
    library.footer()
    st.stop()
