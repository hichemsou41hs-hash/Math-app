"""«مكتبة الأستاذ سوايسية هشام — اطلب من هنا» (teacher 2026-12-04/05).

level -> stream -> lessons (official order) with their file types, and packs (furud, tests, mock Bacs, series, plans).
Free preview = 2 page images, NO download. Paid files are NOT in this repository: who paid a level or the magazines
downloads them here, from the private one (downloads.py, page «ملفاتي»); Word copies are sent by the teacher himself.
Catalogue + previews are generated in math-docs by documents/tools/app_library.py, the places of the files by app_files.py.
"""
import html
import json
import os
import urllib.parse

import streamlit as st

import offline

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "library")
# Messenger: m.me/<page username>; until the username is set, the Facebook page opens instead.
MESSENGER = "https://m.me/102572536213973"   # page id given by the teacher (2026-12-05)
FACEBOOK = "https://www.facebook.com/share/1CUVRHG69w/"   # order page given by the teacher (2026-12-05)
INSTAGRAM_DM = "https://ig.me/m/prof_hicham_math"
# WhatsApp (teacher 2026-12-05 «اضف واتساب»): international number without + or 0, e.g. "2136xxxxxxxx"; empty = button hidden
WHATSAPP = "213699928024"

# the library and the subscription are pages of their own: the app's title and photo are hidden there
PAGE_CSS = """<style>div[data-testid="stElementContainer"]:has(> div .title-dis), div[data-testid="stElementContainer"]:has(> div img.teacher-photo) { display: none; }</style>"""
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
.stApp .lib-hero .lib-head { font-size: 21px; margin: 0 0 4px 0; font-weight: 900; }
/* streams = four equal tiles; tabs = two halves */
.stApp div.st-key-lib_streams, .stApp div.st-key-lib_streams > div, .stApp div.st-key-lib_streams [data-testid="stRadio"] { width: 100% !important; }
.stApp div.st-key-lib_streams div[role="radiogroup"] { direction: rtl; display: grid !important; grid-template-columns: 1fr 1fr; gap: 8px !important; width: 100%; }
.stApp div.st-key-lib_streams [role="radiogroup"] > div { width: 100%; }
.stApp div.st-key-lib_streams [role="radiogroup"] label { width: 100%; margin: 0 !important; padding: 11px 8px !important; display: flex; justify-content: center; border-radius: 12px; background: rgba(8,18,28,.6) !important; border: 1px solid rgba(143,214,232,.45); cursor: pointer; }
.stApp div.st-key-lib_streams [role="radiogroup"] label > div { background: none !important; }
.stApp div.st-key-lib_streams [role="radiogroup"] label div:not([data-testid="stMarkdownContainer"]):not(:has([data-testid="stMarkdownContainer"])) { display: none; }
.stApp div.st-key-lib_streams [role="radiogroup"] label p { color: #E9F1F4 !important; font-size: 16px !important; }
.stApp div.st-key-lib_streams [role="radiogroup"] label:has(input:checked) { background: linear-gradient(135deg,#C98F2E,#F2C177) !important; border-color: #F2C177; }
.stApp div.st-key-lib_streams [role="radiogroup"] label:has(input:checked) p { color: #0F172A !important; }
.stApp div.st-key-lib_body [role="tablist"] { direction: rtl; width: 100%; display: flex; gap: 0; }
.stApp div.st-key-lib_body [role="tab"] { flex: 1 1 0; display: flex; justify-content: center; padding: 10px 2px !important; }
.stApp div.st-key-lib_body [role="tab"] p { font-size: 17px !important; font-weight: 800 !important; white-space: nowrap; }
.stApp div.st-key-lib_body [role="tab"][aria-selected="true"] p { color: #F2C177 !important; }
.stApp div.st-key-lib_body summary p > span span { color: #8FD6E8 !important; font-weight: 500; white-space: nowrap; }
.stApp div.st-key-lib_levels button[kind] { min-height: 52px !important; height: 52px !important; margin: 0 !important; }
.stApp div.st-key-lib_levels button[kind="primary"] { background: linear-gradient(135deg,#C98F2E,#F2C177) !important; box-shadow: none !important; }
.stApp div.st-key-lib_levels button[kind] p { font-size: 16px !important; }
.lib-hero { direction: rtl; text-align: center; background: linear-gradient(160deg, rgba(28,51,82,.95), rgba(15,28,46,.95));
            border: 1px solid #E8B56A; border-radius: 16px; padding: 14px 16px; margin: 6px 0 14px 0; }
.lib-step { direction: rtl; text-align: right; color: #8FD6E8; font-weight: bold; font-size: 17px; margin: 4px 0; }
.lib-stats { display: flex; gap: 8px; direction: rtl; margin: 4px 0 10px 0; }
.lib-stats div { flex: 1; text-align: center; background: #14263D; border: 1px solid rgba(143,214,232,.35); border-radius: 12px;
                 padding: 8px 4px; color: #CBD5E1; font-size: 14px; line-height: 1.5; }
.lib-stats b { display: block; color: #FFD700; font-size: 21px; }
.lib-term { direction: rtl; text-align: right; color: #E8B56A; font-weight: bold; font-size: 18px; margin: 14px 0 4px 0;
            border-right: 4px solid #E8B56A; padding-right: 10px; }
.lib-chips { direction: rtl; display: flex; flex-direction: column; gap: 6px; margin-bottom: 6px; }
.lib-chips div { display: flex; justify-content: space-between; gap: 10px; background: #14263D; border-radius: 10px; padding: 7px 12px;
                 color: #E9F1F4; font-size: 15px; }
.lib-chips span { color: #8FD6E8; white-space: nowrap; }
.lib-chips div.lib-maj { background: linear-gradient(135deg,#3A2A0B,#1E293B); border: 1px solid #E8B56A; }
.lib-chips div.lib-maj span { color: #E8B56A; }
.lib-got { direction: rtl; text-align: right; color: #86EFAC; font-size: 15px; font-weight: 700; margin-top: 4px; }
/* one file = one button with its name, on the right */
.stApp div[class*="st-key-lib_fl_"] button[kind="primary"] { min-height: 48px !important; border-radius: 12px !important; background: #14263D !important; border: 1px solid #E8B56A !important; box-shadow: none !important; }
.stApp div[class*="st-key-lib_fl_"] button[kind="primary"] > div { justify-content: flex-start; direction: rtl; width: 100%; }
.stApp div[class*="st-key-lib_fl_"] button[kind="primary"] p { color: #F8E3BD !important; font-size: 15.5px !important; font-weight: 700 !important; white-space: normal !important; text-align: right; }
.stApp div[class*="st-key-lib_fl_"] div[data-testid="stDownloadButton"] button { background: linear-gradient(135deg,#34D399,#16A34A) !important; border: 0 !important; }
.stApp div[class*="st-key-lib_fl_"] div[data-testid="stDownloadButton"] button > div { justify-content: center; }
.stApp div[class*="st-key-lib_fl_"] div[data-testid="stDownloadButton"] button p { color: #fff !important; }
.stApp div.st-key-lib_mine_btn button[kind] { min-height: 56px !important; border-radius: 16px !important; background: linear-gradient(135deg,#34D399,#16A34A) !important; border: 0 !important; }
.stApp div.st-key-lib_mine_btn button[kind] p { color: #fff !important; font-size: 18px !important; font-weight: 900 !important; }
/* the three levels stay side by side on phones, أولى on the right */
div.st-key-lib_levels div[data-testid="stHorizontalBlock"] { flex-wrap: nowrap !important; direction: rtl; gap: 8px !important; }
div.st-key-lib_levels div[data-testid="stColumn"] { min-width: 0 !important; flex: 1 1 0 !important; }
/* the magazines: a gold button at the top of the library, then the covers two by two */
.stApp div.st-key-lib_mag_btn button[kind] { min-height: 60px !important; border-radius: 16px !important; border: 1px solid #F2C177 !important;
  background: linear-gradient(135deg,#C98F2E,#F2C177) !important; box-shadow: 0 6px 18px rgba(232,181,106,.28) !important; }
.stApp div.st-key-lib_mag_btn button[kind] p { color: #0F172A !important; font-size: 18px !important; font-weight: 900 !important; }
.stApp div[class*="st-key-lib_mags_row"] div[data-testid="stHorizontalBlock"] { flex-wrap: nowrap !important; direction: rtl; gap: 12px !important; }
.stApp div[class*="st-key-lib_mags_row"] div[data-testid="stColumn"] { min-width: 0 !important; flex: 1 1 0 !important; }
.stApp div[class*="st-key-lib_mags_row"] img { border-radius: 12px; border: 1px solid #E8B56A; box-shadow: 0 8px 20px rgba(0,0,0,.4); }
.stApp div[class*="st-key-lib_mags_row"] button p { font-size: 15px !important; }
.lib-mag-t { font-family: Tajawal, sans-serif; direction: rtl; text-align: center; color: #F2C177; font-weight: 800; font-size: 15px; line-height: 1.5; min-height: 45px; }
.lib-mag-t span { display: block; color: #8FD6E8; font-size: 13px; font-weight: 500; }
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


@st.cache_data
def _cover(rel):
    """cover of a magazine without its last lines (they carry the WhatsApp number: never in the Google Play version), light for a phone"""
    from PIL import Image
    with Image.open(os.path.join(DIR, rel)) as im:
        im = im.convert("RGB")
        im = im.crop((0, 0, im.width, round(im.height * .84)))
        im.thumbnail((720, 900))
        return im


def _files_open(part="maj"):
    """this phone paid for these files and downloads them here (downloads.py)"""
    import activation
    import downloads
    return downloads.enabled() and activation.owns(part)


def _download(mid, key):
    """«تحميل» of one magazine; nothing for a phone that did not pay it"""
    import downloads
    downloads.button("maj", f"maj/{mid}.pdf", f"majalla_{mid}_souaissia.pdf", key)


def _files_code(part="maj", label="🔑 لديك كود الملفات؟ أدخله هنا"):
    """the way to the box for the code of the files (no price: also in the Google Play version)"""
    import downloads
    if downloads.enabled() and not _files_open(part) and st.button(label, key="lib_files_code", width="stretch"):
        st.session_state.act_open = "files"
        st.rerun()


def _files_list(level, files, key):
    """the files of a lesson or a pack: their names, or one download button per file for a phone that paid the level"""
    if not _files_open(level["id"]):
        st.markdown("<div class='lib-chips'>" + "".join(
            f"<div>{_ic(f['type'])} {f['type']}<span>{_pages(f['pages'])}</span></div>" for f in files) + "</div>", unsafe_allow_html=True)
        return
    import downloads
    with st.container(key=f"lib_fl_{key}"):
        for j, f in enumerate(files):
            downloads.button(level["id"], f["f"], os.path.basename(f["f"])[:-4] + "_souaissia.pdf", f"{key}_{j}", f"📥 {f['type']} · " + _pages(f["pages"]).replace(" ", "\u00a0"))


def _mine():
    """what this phone paid: [(part, name)], levels first"""
    names = [(lv["id"], lv["name"]) for lv in catalog().get("levels", [])] + [("maj", "المجلات")]
    return [(p, n) for p, n in names if _files_open(p)]


def _open_mine(on):
    st.session_state.lib_mine, st.session_state.lib_mag = on, None


def _my_files():
    """«ملفاتي»: every file of the offers of this phone, by level, stream and lesson (teacher 2026-12-24)"""
    import shell
    st.button("➡️ رجوع إلى المكتبة", key="lib_mine_back", width="stretch", on_click=_open_mine, args=(False,))
    shell.hero("lib", "ملفاتي", "اضغط اسم الملف ليُجهَّز، ثم «حفظ». نسختك خاصة بك: رقم جهازك مكتوب أسفل كل صفحة")
    mine = _mine()
    if offline.ON:
        st.info("📶 تحميل الملفات يحتاج الإنترنت: اضغط أي ملف لتفتح صفحة ملفاتك. الملف الذي تحمّله يبقى في هاتفك وتقرؤه دون إنترنت.")
    with st.container(key="lib_streams"):
        part = mine[0][0]
        if len(mine) > 1:
            part = st.radio("ملفاتي:", [p for p, _ in mine], horizontal=True, label_visibility="collapsed", format_func=dict(mine).get, key="lib_mine_part")
        level = next((lv for lv in catalog()["levels"] if lv["id"] == part), None)
        stream = level["streams"][0] if level else None
        if level and len(level["streams"]) > 1:
            shell.step(1, "اختر الشعبة")
            sid = st.radio("الشعبة:", [s["id"] for s in level["streams"]], index=None, horizontal=True, label_visibility="collapsed",
                           format_func={s["id"]: s["name"] for s in level["streams"]}.get, key=f"lib_mine_st_{part}")
            stream = next((s for s in level["streams"] if s["id"] == sid), None)
    if not level:
        _mag_tabs(magazines())
    elif stream:
        with st.container(key="lib_body"):
            t_les, t_packs = st.tabs(["📖 الدروس", "📝 الفروض والاختبارات"])
            with t_les:
                for i, les in enumerate(stream["lessons"], 1):
                    with st.expander(f"{i}. {les['name']} · :small[:gray[{_num(len(les['files']), 'ملف واحد', 'ملفان', 'ملفات', 'ملفًا')}]]"):
                        _files_list(level, les["files"], f"my_{part}_{stream['id']}_{i}")
            with t_packs:
                for k, pk in enumerate(stream["packs"]):
                    with st.expander(f"{_ic(pk['name'])} {pk['name']} · :small[:gray[{_num(len(pk['files']), 'ملف واحد', 'ملفان', 'ملفات', 'ملفًا')}]]"):
                        _files_list(level, pk["files"], f"myp_{part}_{stream['id']}_{k}")
    if level and not _play():
        st.markdown("<div class='lib-note'>تريد نسخة Word من ملف؟ اطلبها من الأستاذ.</div>", unsafe_allow_html=True)
    if len(mine) < len(catalog()["levels"]) + 1:
        _files_code(next(p for p in ("maj", "1as", "2as", "3as") if p not in dict(mine)), "🔑 لديك كود آخر؟ أدخله هنا")


def _preview(pages, caption, mine=False):
    n = "لصفحتين" if len(pages) == 2 else f"لـ {len(pages)} صفحات"      # 3 for a magazine (teacher 2026-12-23), 2 elsewhere
    st.markdown(f"<div class='lib-note'>👁️ {caption} — معاينة {n} فقط" + ("، والملف الكامل بزر التحميل" if mine else "" if _play() else "، الملف الكامل يصلك بعد الطلب") + ".</div>",
                unsafe_allow_html=True)
    for p in pages:
        if _play() and "majalla_" in p and p.endswith("-1.webp"):
            st.image(_cover(p), width="stretch")
        else:
            _img(p)


def order_buttons(msg):
    """Messenger / WhatsApp / Instagram with the message ready (also used by activation.py)"""
    st.markdown(CSS, unsafe_allow_html=True)
    fb = (MESSENGER.rstrip("/") + "?text=" + urllib.parse.quote(msg)) if MESSENGER else FACEBOOK
    btns = [("messenger", "Messenger", fb, "linear-gradient(135deg,#0099FF,#A033FF,#FF5280)")]
    if WHATSAPP:
        btns.append(("whatsapp", "WhatsApp", f"https://wa.me/{WHATSAPP}?text=" + urllib.parse.quote(msg), "#25D366"))
    btns.append(("instagram", "Instagram", INSTAGRAM_DM, "linear-gradient(45deg,#F58529,#DD2A7B,#8134AF,#515BD4)"))
    st.markdown("<div class='lib-btns'>" + "".join(
        f"<a class='lib-btn' href='{html.escape(url, quote=True)}' target='_blank' rel='noopener' style='background:{bg}'>"
        f"{_icon(ic)}<span>{name}</span></a>" for ic, name, url, bg in btns) + "</div>", unsafe_allow_html=True)


def _order(level, stream, cat):
    import downloads
    lv_txt = level["name"] + (" — " + stream["name"] if stream else "")
    msg = (f"السلام عليكم أستاذ سوايسية هشام، أريد شراء ملفات {lv_txt} مع كود التطبيق "
           f"({level['price']} دج). كيف أدفع وأستلم الملفات؟")
    dev = st.session_state.get("act", {}).get("dev")   # the teacher needs it to make the activation code
    if dev:
        msg += f" رقم جهازي: {dev[:4]}-{dev[4:]}"
    st.markdown("<div class='lib-card'>🛒 <b>طريقة الطلب:</b> انسخ الرسالة ثم أرسلها إلى الأستاذ في "
                "<b>Messenger</b> أو <b>Instagram</b>" + (" أو <b>WhatsApp</b>" if WHATSAPP else "") + "، والأستاذ يرد عليك بنفسه ويرسل لك بعد الدفع " + ("كودًا تحمّل به الملفات من التطبيق" if downloads.enabled() else "الملفات") + ".</div>",
                unsafe_allow_html=True)
    st.code(msg, language=None, wrap_lines=True)
    order_buttons(msg)
    st.markdown(f"<div class='lib-note'>كل المستويات + المجلات + كود التطبيق: <b>{cat['prices']['all']} دج</b>.</div>",
                unsafe_allow_html=True)


def _num(n, one, two, few, many):
    """Arabic counting: 1 / 2 / 3-10 / 11+"""
    return one if n == 1 else two if n == 2 else f"{n} {few if 3 <= n % 100 <= 10 else many}"


def _pages(n):
    return _num(n, "صفحة واحدة", "صفحتان", "صفحات", "صفحة")


ICONS = (("مجلة", "📰"), ("ملخص", "📘"), ("سلسلة", "✏️"), ("بكالوريا", "🎓"), ("فروض", "📝"), ("اختبارات", "📋"), ("مذكرات", "🗂️"))


def _ic(name):
    return next((i for k, i in ICONS if k in name), "📄")


def _count_pages(les):
    """pages of a lesson; a sheet «بدون حلول» repeats the exercises of the solved one, so it is not counted twice"""
    return sum(f["pages"] for f in les["files"] if "بدون حلول" not in f["type"])


def _lessons(level, stream):
    for i, les in enumerate(stream["lessons"], 1):
        with st.expander(f"{i}. {les['name']} · :small[:gray[{_pages(_count_pages(les))}]]"):
            _files_list(level, les["files"], f"les_{level['id']}_{stream['id']}_{i}")
            mj = les.get("majalla")
            if mj:      # the teacher's magazine of the lesson: in the offer of all the magazines and in the full offer
                offer = "" if _play() or _files_open() else f" · كل المجلات بـ {catalog()['prices']['maj']} دج"
                st.markdown(f"<div class='lib-chips'><div class='lib-maj'>{_ic(mj['type'])} {mj['type']}"
                            f"<span>{_pages(mj['pages'])}{offer}</span></div></div>", unsafe_allow_html=True)
                _download(_mag_id(mj), f"mj_{level['id']}_{stream['id']}_{i}")
            if les.get("preview") and st.toggle("👁️ معاينة مجانية", key=f"lib_lpv_{level['id']}_{stream['id']}_{i}"):
                _preview(les["preview"], les["name"], _files_open(level["id"]))
            if mj and st.toggle("📰 معاينة المجلة", key=f"lib_mpv_{level['id']}_{stream['id']}_{i}"):
                _preview(mj["preview"], f"{mj['type']}: {les['name']}", _files_open())


def _mag_id(mj):
    return mj["preview"][0].split("majalla_")[-1].split("_3as")[0]


def magazines():
    """[(id, title, pages, preview)]: each magazine once, in the order of the lessons (two lessons share the one on functions); id «…_ge» = تسيير واقتصاد"""
    out = {}
    for lv in catalog().get("levels", []):
        for s in lv["streams"]:
            for les in s["lessons"]:
                mj = les.get("majalla")
                if mj:
                    mid = _mag_id(mj)
                    out.setdefault(mid, (mid, MAG_NAMES.get(mid.removesuffix("_ge"), les["name"]), mj["pages"], mj["preview"]))
    return sorted(out.values(), key=lambda m: (m[0].endswith("_ge"), m[0] != "dawal", m[0] == "fadaa"))


MAG_NAMES = {"dawal": "الدوال العددية", "cplx": "الأعداد المركبة"}      # title on the cover when it is not the lesson's name


def magazines_msg():
    """order text of the offer «كل المجلات» (also used by activation.py)"""
    import activation
    import downloads
    dev = activation.device() if downloads.enabled() else ""      # the code of the files is made for this number
    return (f"السلام عليكم أستاذ سوايسية هشام، أريد شراء عرض «كل المجلات» ({catalog()['prices']['maj']} دج). كيف أدفع وأستلم الملفات؟"
            + (f" رقم جهازي: {activation.dash(dev)}" if dev else ""))


def _open_mag(mid):
    if mid not in (None, "all"):
        st.session_state.lib_mag_ge = mid.endswith("_ge")      # back to the same tab after the preview
    st.session_state.lib_mag = mid
    if mid is None:
        st.session_state.lib_mine = False


def _covers(mags):
    for i in range(0, len(mags), 2):
        with st.container(key=f"lib_mags_row_{mags[i][0]}"):
            for col, (mid, name, pages, prev) in zip(st.columns(2), mags[i:i + 2]):
                with col:
                    st.image(_cover(prev[0]), width="stretch")
                    st.markdown(f"<div class='lib-mag-t'>{name}<span>{_pages(pages)}</span></div>", unsafe_allow_html=True)
                    _download(mid, mid)
                    st.button("👁️ معاينة", key=f"lib_mag_{mid}", width="stretch", on_click=_open_mag, args=(mid,))


def _mag_tabs(mags):
    groups = [("🔬 الشعب العلمية", [m for m in mags if not m[0].endswith("_ge")]), ("📊 تسيير واقتصاد", [m for m in mags if m[0].endswith("_ge")])]
    with st.container(key="lib_body"):
        for tab, (_, group) in zip(st.tabs([t for t, _ in groups], default=groups[bool(st.session_state.get("lib_mag_ge"))][0]), groups):
            with tab:
                _covers(group)


def _magazines():
    """page of the magazines: all the covers, then the free preview of the chosen one (teacher 2026-12-23: a button of their own)"""
    import shell
    mags = magazines()
    cur = next((m for m in mags if m[0] == st.session_state.lib_mag), None)
    mine = _files_open()
    offer = "" if _play() or mine else f" · كل المجلات بـ {catalog()['prices']['maj']} دج"
    if cur:
        st.button("➡️ رجوع إلى كل المجلات", key="lib_mag_all", width="stretch", on_click=_open_mag, args=("all",))
        shell.hero("lib", f"مجلة {cur[1]}", ("تسيير واقتصاد · " if cur[0].endswith("_ge") else "") + _pages(cur[2]) + offer)
        _download(cur[0], cur[0])
        _preview(cur[3], f"مجلة {cur[1]}", mine)
        return
    st.button("➡️ رجوع إلى المكتبة", key="lib_mag_back", width="stretch", on_click=_open_mag, args=(None,))
    shell.hero("lib", "مجلات الدروس", f"ثالثة ثانوي، كل الشعب: ملخص وتمارين ومواضيع البكالوريا بالحلول{offer}")
    _files_code(label="🔑 لديك كود المجلات؟ أدخله هنا")
    _mag_tabs(mags)
    if mine:
        st.markdown(f"<div class='lib-price'>✅ كل المجلات ({len(mags)}) مفتوحة لك<br><span style='font-size:14px'>نسختك خاصة بك: رقم جهازك مكتوب أسفل كل صفحة.</span></div>",
                    unsafe_allow_html=True)
    elif not _play():
        import downloads
        p, how = catalog()["prices"], "تحمّلها من التطبيق بكود خاص بجهازك" if downloads.enabled() else "ملفات فقط"
        st.markdown(f"<div class='lib-price'>كل المجلات ({len(mags)}): <b>{p['maj']} دج</b><br><span style='font-size:14px'>{how}، دون كود التطبيق. "
                    f"المجلات + كل المستويات + كود التطبيق: {p['all']} دج</span></div>", unsafe_allow_html=True)
        msg = magazines_msg()
        st.code(msg, language=None, wrap_lines=True)
        order_buttons(msg)


def _packs(level, stream):
    """furud and tests grouped by term, then the plans"""
    groups = [(t, [(k, p) for k, p in enumerate(stream["packs"]) if t in p["name"]])
              for t in ("الفصل الأول", "الفصل الثاني", "الفصل الثالث")]
    seen = {k for _, g in groups for k, _ in g}
    groups.append(("ملفات أخرى", [(k, p) for k, p in enumerate(stream["packs"]) if k not in seen]))
    for title, items in groups:
        if not items:
            continue
        st.markdown(f"<div class='lib-term'>{title}</div>", unsafe_allow_html=True)
        for k, pk in items:
            name, _, rest = pk["desc"].partition(" + ملف الحلول المفصلة")     # «15 فرضًا», «(PDF + Word)»
            name = f"{name} مع الحلول" if rest else f"{pk['name']} ({pk['desc']})" if pk["desc"] else pk["name"]
            with st.expander(f"{_ic(pk['name'])} {name}"):
                if _files_open(level["id"]):
                    _files_list(level, pk["files"], f"pk_{level['id']}_{stream['id']}_{k}")
                elif pk["desc"]:
                    st.markdown(f"<div class='lib-chips'><div>{pk['name']}<span>PDF + Word</span></div></div>", unsafe_allow_html=True)
                if st.toggle("👁️ معاينة مجانية", key=f"lib_pv_{level['id']}_{stream['id']}_{k}"):
                    _preview(pk["preview"], pk["name"], _files_open(level["id"]))


def _library():
    """level -> stream -> summary card -> two tabs (lessons / furud and tests by term) -> order (rearranged 2026-12-16)"""
    cat = catalog()
    import shell
    shell.hero("lib", "مكتبة الأستاذ", "ملخصات، سلاسل، فروض، اختبارات ومذكرات حسب التوزيع الرسمي")
    mags = magazines()
    if _mine():
        st.button("📂 ملفاتي", key="lib_mine_btn", width="stretch", type="primary", on_click=_open_mine, args=(True,))
    if mags:
        st.button(f"📰 مجلات الدروس ({len(mags)})", key="lib_mag_btn", width="stretch", type="primary", on_click=_open_mag, args=("all",))
    levels = cat["levels"]
    shell.step(1, "اختر المستوى")
    with st.container(key="lib_levels"):
        for col, lv in zip(st.columns(len(levels)), levels):
            kind = "primary" if st.session_state.get("lib_level") == lv["id"] else "secondary"
            if col.button(lv["name"], key=f"lib_lv_{lv['id']}", width="stretch", type=kind):
                st.session_state.lib_level = lv["id"]
                st.rerun()
    level = next((lv for lv in levels if lv["id"] == st.session_state.get("lib_level")), None)
    if not level:
        return
    stream = level["streams"][0]
    if len(level["streams"]) > 1:
        shell.step(2, "اختر الشعبة")
        with st.container(key="lib_streams"):
            sid = st.radio("اختر الشعبة:", [s["id"] for s in level["streams"]], index=None, horizontal=True, label_visibility="collapsed",
                           format_func={s["id"]: s["name"] for s in level["streams"]}.get, key=f"lib_st_{level['id']}")
        stream = next((s for s in level["streams"] if s["id"] == sid), None)
        if not stream:
            return
    mine = _files_open(level["id"])
    total = sum(map(_count_pages, stream["lessons"]))
    st.markdown(f"<div class='lib-stats'><div><b>{len(stream['lessons'])}</b>{'دروس' if len(stream['lessons']) <= 10 else 'درسًا'}</div><div><b>{total}</b>صفحة دروس وتمارين</div>"
                f"<div><b>{len(stream['packs'])}</b>ملفات فروض واختبارات ومذكرات</div></div>"
                + (f"<div class='lib-price'>✅ كل ملفات {level['name']} مفتوحة لك</div>" if mine else
                   "" if _play() else f"<div class='lib-price'>كل ملفات {level['name']}: <b>{level['price']} دج</b><br>"
                   "<span style='font-size:14px'>🎁 السعر يشمل كود تفعيل تطبيق المناقشة البيانية</span></div>"), unsafe_allow_html=True)
    _files_code(level["id"])
    with st.container(key="lib_body"):
        t_les, t_packs = st.tabs(["📖 الدروس", "📝 الفروض والاختبارات"])
        with t_les:
            _lessons(level, stream)
        with t_packs:
            _packs(level, stream)
    if not _play() and not mine:          # Google Play: a catalogue with free previews, never a price or a way to pay outside Play (teacher 2026-12-21)
        _order(level, stream if len(level["streams"]) > 1 else None, cat)


def _restore():
    """after a reload (phone killed the page in the background) come back to the same level, from the URL"""
    if st.session_state.get("lib_restored"):
        return
    st.session_state.lib_restored = True
    lv = st.query_params.get("lv")
    if lv and any(l["id"] == lv for l in catalog().get("levels", [])):
        st.session_state.lib_level = lv


def _remember():
    """keep the level in the URL"""
    try:
        if st.session_state.get("lib_level"):
            st.query_params["lv"] = st.session_state.lib_level
    except Exception:
        pass


def _play():
    return bool(st.session_state.get("act", {}).get("play"))


def available():
    """the library section exists; in the Google Play app it shows the files and their previews only (no price, no order: payments policy)"""
    return bool(catalog())


def render():
    """the library section of the bar (shell.nav)"""
    if not available():
        return
    _restore()
    _remember()
    st.markdown(CSS, unsafe_allow_html=True)
    if st.session_state.get("lib_mag"):
        _magazines()
    elif st.session_state.get("lib_mine") and _mine():
        _my_files()
    else:
        _library()


PRIVACY = "https://hichemsou41hs-hash.github.io/Math-app/privacy.html"      # the same link as in the Play Console


def footer():
    """social links at the bottom of the app, and the privacy policy (Google Play asks for it inside the app too)"""
    st.markdown(
        "<div class='footer-social'><span class='footer-text'>تابعني وتواصل معي:</span><div class='social-links-group'>"
        f"<a href='https://www.facebook.com/share/1KHcAq6bVm/' target='_blank' rel='noopener' class='social-btn fb-btn'>{_icon('facebook')}<span>Facebook</span></a>"
        f"<a href='https://www.instagram.com/prof_hicham_math' target='_blank' rel='noopener' class='social-btn ig-btn'>{_icon('instagram')}<span>Instagram</span></a>"
        + (f"<a href='https://wa.me/{WHATSAPP}' target='_blank' rel='noopener' class='social-btn wa-btn'>{_icon('whatsapp')}<span>WhatsApp</span></a>"
           if WHATSAPP and not _play() else "")         # Google Play: no direct line to order outside Play
        + f"</div><a href='{PRIVACY}' target='_blank' rel='noopener' class='privacy-link'>سياسة الخصوصية</a></div>", unsafe_allow_html=True)
