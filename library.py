"""«مكتبة الأستاذ سوايسية هشام — اطلب من هنا» (teacher 2026-12-04/05).

level -> stream -> lessons (official order) with their file types, and packs (furud, tests, mock Bacs, series, plans).
Free preview = 2 page images with a burnt-in «معاينة» strip, NO download. Paid files are NOT in the app:
the teacher sends them himself after the order (Messenger / Instagram DM, no WhatsApp, no automated replies).
Catalogue + previews are generated in math-docs by documents/tools/app_library.py.
"""
import html
import json
import os
import urllib.parse

import streamlit as st

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "library")
# Messenger: m.me/<page username>; until the username is set, the Facebook page opens instead.
MESSENGER = "https://m.me/102572536213973"   # page id given by the teacher (2026-12-05)
FACEBOOK = "https://www.facebook.com/share/1CUVRHG69w/"   # order page given by the teacher (2026-12-05)
INSTAGRAM_DM = "https://ig.me/m/prof_hicham_math"
# WhatsApp (teacher 2026-12-05 «اضف واتساب»): international number without + or 0, e.g. "2136xxxxxxxx"; empty = button hidden
WHATSAPP = "213699928024"

CSS = """<style>
.lib-head { direction: rtl; text-align: center; color: #FFD700; font-size: 24px; font-weight: bold; margin: 6px 0 2px 0; }
.lib-sub { direction: rtl; text-align: center; color: #CBD5E1; font-size: 15px; margin-bottom: 12px; }
.lib-card { direction: rtl; text-align: right; background: #1E293B; border: 1px solid #38BDF8; border-radius: 12px;
            padding: 12px 16px; margin: 8px 0 12px 0; color: #F8FAFC; font-size: 16px; line-height: 1.9; }
.lib-card b { color: #FFD700; }
.lib-price { direction: rtl; text-align: center; background: #0B3B2E; border: 1px solid #4ADE80; border-radius: 12px;
             padding: 10px; color: #F8FAFC; font-size: 17px; margin: 8px 0; }
.lib-price b { color: #4ADE80; font-size: 21px; }
.lib-files { direction: rtl; text-align: right; color: #E2E8F0; font-size: 15px; line-height: 2; margin: 0; padding-right: 18px; }
.lib-files span { color: #94A3B8; }
.lib-body div[data-testid="stExpander"] summary, div[data-testid="stExpander"] details summary { direction: rtl; text-align: right; }
.lib-btns { display: flex; flex-wrap: wrap; gap: 10px; justify-content: center; margin: 6px 0 10px 0; }
.lib-btn { flex: 1 1 150px; display: flex; align-items: center; justify-content: center; gap: 10px; padding: 12px 14px;
           border-radius: 14px; color: #fff !important; text-decoration: none !important; font-size: 18px; font-weight: bold;
           box-shadow: 0 3px 10px rgba(0,0,0,.35); }
.lib-btn:hover { filter: brightness(1.1); }
div.st-key-lib_open_btn button { background: linear-gradient(135deg,#B8860B,#FFD700,#B8860B) !important; border: 0 !important;
           min-height: 56px; border-radius: 14px !important; animation: libGlow 2.4s ease-in-out infinite; }
div.st-key-lib_open_btn button p { color: #0F172A !important; font-size: 16px !important; white-space: normal !important; font-weight: 800 !important; }
@keyframes libGlow { 0%,100% { box-shadow: 0 0 0 rgba(255,215,0,0); } 50% { box-shadow: 0 0 18px rgba(255,215,0,.55); } }
@media (prefers-reduced-motion: reduce) { div.st-key-lib_open_btn button { animation: none; } }
.lib-note { direction: rtl; text-align: right; color: #94A3B8; font-size: 14px; }
</style>"""


@st.cache_data
def _icon(name):
    """white brand logo (Simple Icons, CC0) as inline SVG"""
    try:
        with open(os.path.join(DIR, "icons", name + ".svg"), encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""


@st.cache_data
def catalog():
    try:
        with open(os.path.join(DIR, "catalog.json"), encoding="utf-8") as f:
            return json.load(f)
    except OSError:
        return {}


def _img(rel):
    st.image(os.path.join(DIR, rel), width="stretch")


def _preview(pages, caption):
    st.markdown(f"<div class='lib-note'>👁️ {caption} — معاينة لصفحتين فقط، الملف الكامل يصلك بعد الطلب.</div>",
                unsafe_allow_html=True)
    for p in pages:
        _img(p)


def _order(level, stream, cat):
    lv_txt = level["name"] + (" — " + stream["name"] if stream else "")
    msg = (f"السلام عليكم أستاذ سوايسية هشام، أريد شراء ملفات {lv_txt} "
           f"({level['price']} دج). كيف أدفع وأستلم الملفات؟")
    st.markdown("<div class='lib-card'>🛒 <b>طريقة الطلب:</b> انسخ الرسالة ثم أرسلها إلى الأستاذ في "
                "<b>Messenger</b> أو <b>Instagram</b>" + (" أو <b>WhatsApp</b>" if WHATSAPP else "") + "، والأستاذ يرد عليك بنفسه ويرسل لك الملفات بعد الدفع.</div>",
                unsafe_allow_html=True)
    st.code(msg, language=None, wrap_lines=True)
    fb = (MESSENGER.rstrip("/") + "?text=" + urllib.parse.quote(msg)) if MESSENGER else FACEBOOK
    btns = [("messenger", "Messenger", fb, "linear-gradient(135deg,#0099FF,#A033FF,#FF5280)")]
    if WHATSAPP:
        btns.append(("whatsapp", "WhatsApp", f"https://wa.me/{WHATSAPP}?text=" + urllib.parse.quote(msg), "#25D366"))
    btns.append(("instagram", "Instagram", INSTAGRAM_DM, "linear-gradient(45deg,#F58529,#DD2A7B,#8134AF,#515BD4)"))
    st.markdown("<div class='lib-btns'>" + "".join(
        f"<a class='lib-btn' href='{html.escape(url, quote=True)}' target='_blank' rel='noopener' style='background:{bg}'>"
        f"{_icon(ic)}<span>{name}</span></a>" for ic, name, url, bg in btns) + "</div>", unsafe_allow_html=True)
    st.markdown(f"<div class='lib-note'>كامل الملفات لكل المستويات: <b>{cat['prices']['all']} دج</b>.</div>",
                unsafe_allow_html=True)


def _library():
    cat = catalog()
    st.markdown("<div class='lib-head'>📚 مكتبة الأستاذ سوايسية هشام</div>"
                "<div class='lib-sub'>ملخصات، سلاسل تمارين، فروض، اختبارات، بكالوريا تجريبية ومذكرات — حسب التوزيع الرسمي</div>",
                unsafe_allow_html=True)
    levels = cat["levels"]
    cols = st.columns(len(levels))
    for col, lv in zip(cols, levels):     # phones stack the columns: أولى first
        kind = "primary" if st.session_state.get("lib_level") == lv["id"] else "secondary"
        if col.button(lv["name"], key=f"lib_lv_{lv['id']}", width="stretch", type=kind):
            st.session_state.lib_level = lv["id"]
            st.rerun()
    level = next((lv for lv in levels if lv["id"] == st.session_state.get("lib_level")), None)
    if not level:
        st.markdown("<div class='lib-note' style='text-align:center'>اختر المستوى.</div>", unsafe_allow_html=True)
        return
    stream = level["streams"][0]
    if len(level["streams"]) > 1:
        sid = st.radio("اختر الشعبة:", [s["id"] for s in level["streams"]], index=None, horizontal=True,
                       format_func={s["id"]: s["name"] for s in level["streams"]}.get, key=f"lib_st_{level['id']}")
        stream = next((s for s in level["streams"] if s["id"] == sid), None)
        if not stream:
            return
    st.markdown(f"<div class='lib-price'>سعر كل ملفات {level['name']}: <b>{level['price']} دج</b><br>"
                "<span style='font-size:14px'>(الدروس + الفروض + الاختبارات + السلاسل + المذكرات)</span></div>",
                unsafe_allow_html=True)
    with st.expander("👁️ معاينة مجانية لملخص درس", expanded=False):
        _preview(level["sample"], "نموذج من ملخصات " + level["name"])

    st.markdown("<h4 style='color:#38BDF8; text-align:right; direction:rtl;'>📖 الدروس حسب الترتيب الرسمي</h4>",
                unsafe_allow_html=True)
    for i, les in enumerate(stream["lessons"], 1):
        with st.expander(f"{i}. {les['name']}"):
            items = "".join(f"<li>{f['type']} <span>({f['pages']} صفحة)</span></li>" if f["pages"] > 10 else
                            f"<li>{f['type']} <span>({f['pages']} صفحات)</span></li>" for f in les["files"])
            st.markdown(f"<ul class='lib-files'>{items}</ul>", unsafe_allow_html=True)
            if les.get("preview") and st.toggle("👁️ معاينة", key=f"lib_lpv_{level['id']}_{stream['id']}_{i}"):
                _preview(les["preview"], les["name"])

    st.markdown("<h4 style='color:#38BDF8; text-align:right; direction:rtl;'>🗂️ الفروض والاختبارات والسلاسل</h4>",
                unsafe_allow_html=True)
    for k, pk in enumerate(stream["packs"]):
        with st.expander(f"📦 {pk['name']}"):
            if pk["desc"]:
                st.markdown(f"<div class='lib-card'>{pk['desc']}</div>", unsafe_allow_html=True)
            if st.toggle("👁️ معاينة", key=f"lib_pv_{level['id']}_{stream['id']}_{k}"):
                _preview(pk["preview"], pk["name"])

    _order(level, stream if len(level["streams"]) > 1 else None, cat)


def _restore():
    """after a reload (phone killed the page in the background) come back to the same place, from the URL"""
    if st.session_state.get("lib_restored"):
        return
    st.session_state.lib_restored = True
    qp = st.query_params
    if qp.get("lib") == "1":
        st.session_state.lib_open = True
        lv = qp.get("lv")
        if lv and any(l["id"] == lv for l in catalog().get("levels", [])):
            st.session_state.lib_level = lv


def _remember():
    """keep the place in the URL (lib / lv)"""
    try:
        if st.session_state.get("lib_open"):
            st.query_params["lib"] = "1"
            if st.session_state.get("lib_level"):
                st.query_params["lv"] = st.session_state.lib_level
        else:
            for k in ("lib", "lv"):
                if k in st.query_params:
                    del st.query_params[k]
    except Exception:
        pass


def render():
    """The library button; when open, the library replaces the rest of the page (st.stop)."""
    if not catalog():
        return
    _restore()
    _remember()
    st.markdown(CSS, unsafe_allow_html=True)
    if not st.session_state.get("lib_open"):
        if st.button("📚 مكتبة الأستاذ سوايسية هشام — اطلب من هنا", key="lib_open_btn", width="stretch"):
            st.session_state.lib_open = True
            st.rerun()
        return
    if st.button("⬅️ رجوع إلى المناقشة البيانية", key="lib_close_btn", width="stretch"):
        st.session_state.lib_open = False
        st.rerun()
    _library()
    st.stop()
