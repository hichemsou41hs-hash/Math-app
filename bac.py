"""«تمارين الدوال في البكالوريا»: year -> stream -> subject -> statement pages (images, watermarked)."""
import io
import json
import os

import streamlit as st

DIR = os.path.join(os.path.dirname(__file__), "bac_dawal")
STREAMS = [("SE", "علوم تجريبية"), ("TM", "تقني رياضي (هندسة)"), ("M", "رياضيات"), ("GE", "تسيير واقتصاد")]
SESS = {"b": " (الدورة الثانية)", "x": " (الدورة الاستثنائية)"}
SUBJ = {"1": "الموضوع الأول", "2": "الموضوع الثاني"}
WHATSAPP = "https://wa.me/213699928024"
FACEBOOK = "https://www.facebook.com/share/1KHcAq6bVm/"
INSTAGRAM = "https://www.instagram.com/prof_hicham_math"

CSS = """<style>
.bac-card { direction: rtl; text-align: right; background: #1E293B; border: 1px solid #38BDF8; border-radius: 12px;
            padding: 14px 16px; margin: 10px 0 14px 0; color: #F8FAFC; font-size: 16px; line-height: 1.9; }
.bac-card b { color: #FFD700; }
.bac-links { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 8px; direction: ltr; justify-content: center; }
.bac-links a { padding: 7px 15px; border-radius: 30px; color: white !important; text-decoration: none !important; font-weight: bold; }
.bac-wa { background: #16A34A; } .bac-fb { background: #1877F2; }
.bac-ig { background: linear-gradient(45deg, #f09433, #dc2743, #bc1888); }
/* stream and subject = tiles */
.stApp div.st-key-bac_box [data-testid="stRadio"], .stApp div.st-key-bac_box [data-testid="stRadio"] > div { width: 100% !important; }
.stApp div.st-key-bac_box div[role="radiogroup"] { direction: rtl; display: grid !important; grid-template-columns: 1fr 1fr; gap: 8px !important; width: 100%; }
.stApp div.st-key-bac_box [role="radiogroup"] label { width: 100%; margin: 0 !important; padding: 10px 6px !important; display: flex; justify-content: center; border-radius: 12px;
  background: rgba(8,18,28,.6) !important; border: 1px solid rgba(143,214,232,.3); }
.stApp div.st-key-bac_box [role="radiogroup"] label > div { background: none !important; }
.stApp div.st-key-bac_box [role="radiogroup"] label div:not([data-testid="stMarkdownContainer"]):not(:has([data-testid="stMarkdownContainer"])) { display: none; }
.stApp div.st-key-bac_box [role="radiogroup"] label p { color: #E9F1F4 !important; font-size: 15px !important; font-weight: 700; text-align: center; }
.stApp div.st-key-bac_box [role="radiogroup"] label:has(input:checked) { background: linear-gradient(135deg,#C98F2E,#F2C177) !important; border-color: #F2C177; }
.stApp div.st-key-bac_box [role="radiogroup"] label:has(input:checked) p { color: #0F172A !important; }
</style>"""


@st.cache_data
def _index():
    try:
        with open(os.path.join(DIR, "index.json"), encoding="utf-8") as f:
            return json.load(f)
    except OSError:
        return {}


@st.cache_data
def _pdf(pages):
    from PIL import Image
    imgs = [Image.open(os.path.join(DIR, p)).convert("RGB") for p in pages]
    buf = io.BytesIO()
    imgs[0].save(buf, "PDF", save_all=True, append_images=imgs[1:], resolution=110)
    return buf.getvalue()


def _year_label(key):
    return key[:4] + SESS.get(key[4:], "")


def contact_card():
    if st.session_state.get("act", {}).get("play"):      # Google Play: no way to order a paid file outside its own payment system
        return
    st.markdown(
        "<div class='bac-card'>🔒 <b>الحلول المفصّلة</b> موجودة في <b>الملف الشامل</b>.<br>"
        "للحصول عليه تواصل مع الأستاذ سوايسية هشام:"
        "<div class='bac-links'>"
        f"<a class='bac-wa' href='{WHATSAPP}' target='_blank'>WhatsApp</a>"
        f"<a class='bac-fb' href='{FACEBOOK}' target='_blank'>Facebook</a>"
        f"<a class='bac-ig' href='{INSTAGRAM}' target='_blank'>Instagram</a>"
        "</div></div>", unsafe_allow_html=True)


def render():
    index = _index()
    if not index:
        return
    st.markdown(CSS, unsafe_allow_html=True)
    import shell
    shell.hero("bac", "مواضيع البكالوريا", "تمارين الدوال: اختر السنة ثم الشعبة ثم الموضوع")
    with st.container(key="bac_box"):
        years = sorted(index, key=lambda k: (k[:4], k[4:]), reverse=True)
        shell.step(1, "اختر السنة")
        kw = dict(index=None, format_func=_year_label, placeholder="السنة", key="bac_year", label_visibility="collapsed")
        try:        # no phone keyboard over the list (older Streamlit: an ordinary list)
            year = st.selectbox("اختر السنة:", years, filter_mode=None, **kw)
        except TypeError:
            year = st.selectbox("اختر السنة:", years, **kw)
        if not year:
            return
        streams = [(c, n) for c, n in STREAMS if c in index[year]]
        shell.step(2, "اختر الشعبة")
        stream = st.radio("اختر الشعبة:", [c for c, _ in streams], index=None, horizontal=True, label_visibility="collapsed",
                          format_func=dict(streams).get, key=f"bac_stream_{year}")
        if not stream:
            return
        subjects = index[year][stream]
        shell.step(3, "اختر الموضوع")
        subj = st.radio("اختر الموضوع:", sorted(subjects), index=None, horizontal=True, label_visibility="collapsed",
                        format_func=SUBJ.get, key=f"bac_subj_{year}_{stream}")
        if not subj:
            return
        pages = tuple(subjects[subj]["pages"])
        contact_card()
        for p in pages:
            st.image(os.path.join(DIR, p), width="stretch")
        name = f"bac_{_year_label(year)}_{dict(STREAMS)[stream]}_{SUBJ[subj]}.pdf".replace(" ", "_")
        st.download_button("⬇️ تحميل الموضوع (PDF)", _pdf(pages), file_name=name, mime="application/pdf",
                           key=f"bac_dl_{year}_{stream}_{subj}")
        contact_card()
