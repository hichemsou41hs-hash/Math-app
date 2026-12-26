"""«تحميل» inside the app (teacher 2026-12-24): who paid downloads his files himself.

The PDFs are never in this public repository: they wait in a private one (FILES_REPO), read by the server only, with a
read-only key that is only in the Streamlit secrets (FILES_TOKEN). No key = no download button, the rest as before.
A file is given to a phone only when its code was made for an offer that holds the file (activation.owns).
Each copy says at the foot of its pages which phone took it, and is locked (reading and printing only).
"""
import datetime
import hashlib
import io
import os
import re
import secrets
import tempfile
import threading
import time
import urllib.parse
import urllib.request

import streamlit as st

import activation
import offline

REPO = "hichemsou41hs-hash/Math-files"
KEEP = 6 * 3600        # the server asks again for a file after 6 h: a corrected file reaches the pupils the same day
LIMIT = 40             # files per phone and per day
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "Amiri-Regular.ttf")


def _secret(name, default=""):
    try:
        return str(st.secrets[name]).strip()
    except Exception:
        return default


def enabled():
    if offline.ON:      # the files are too heavy for the app: they are downloaded once from the site, inside the app
        return True
    return activation.enabled() and bool(_secret("FILES_TOKEN"))


class _Shelf:
    """memory of the server: one file prepared at a time, and how many each phone took today"""
    def __init__(self):
        self.lock, self.day, self.taken = threading.Lock(), None, {}

    def take(self, dev):
        with self.lock:
            today = datetime.date.today()
            if self.day != today:
                self.day, self.taken = today, {}
            n = self.taken.get(dev, 0)
            if n >= LIMIT:
                return False
            self.taken[dev] = n + 1
            return True

    def give_back(self, dev):
        with self.lock:
            self.taken[dev] = max(0, self.taken.get(dev, 0) - 1)


@st.cache_resource(show_spinner=False)
def _shelf():
    return _Shelf()


@st.cache_resource(show_spinner=False)
def _press():
    return threading.Lock()


def _fetch(path):
    """the file as it is in the private repository"""
    req = urllib.request.Request(
        f"https://api.github.com/repos/{_secret('FILES_REPO', REPO)}/contents/{urllib.parse.quote(path)}",
        headers={"Authorization": "Bearer " + _secret("FILES_TOKEN"), "Accept": "application/vnd.github.raw+json",
                 "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "graph-app"})
    with urllib.request.urlopen(req, timeout=40) as r:
        data = r.read()
    if not data.startswith(b"%PDF"):
        raise ValueError("not a PDF: " + path)
    return data


def _original(path):
    """the same, kept on the server's disk; an old copy is better than nothing when GitHub does not answer"""
    if not re.fullmatch(r"[a-z0-9_]+(/[a-z0-9_]+)*\.pdf", path):
        raise ValueError("bad path")
    here = os.path.join(tempfile.gettempdir(), "graph_files", hashlib.sha256(path.encode()).hexdigest() + ".pdf")
    old = os.path.exists(here)
    if not old or time.time() - os.path.getmtime(here) > KEEP:
        try:
            data = _fetch(path)
        except Exception:
            if not old:
                raise
        else:
            os.makedirs(os.path.dirname(here), exist_ok=True)
            with open(here + ".part", "wb") as f:
                f.write(data)
            os.replace(here + ".part", here)
    with open(here, "rb") as f:
        return f.read()


def _foot(dev, w, h):
    """one transparent page with «نسخة خاصة بالجهاز XXXX-XXXX» at the bottom"""
    import arabic_reshaper
    from bidi.algorithm import get_display
    from fpdf import FPDF
    f = FPDF(unit="pt", format=(w, h))
    f.set_auto_page_break(False)
    f.add_page()
    f.add_font("A", "", FONT)
    f.set_font("A", "", 9)
    f.set_text_color(120)
    f.set_y(-16)
    f.cell(0, 10, get_display(arabic_reshaper.reshape("نسخة خاصة بالجهاز " + activation.dash(dev))), align="C")
    return bytes(f.output())


def personal(data, dev):
    """the copy of this phone: its number at the foot of every page, opens without a password, reading and printing only"""
    import pikepdf
    with pikepdf.open(io.BytesIO(data)) as pdf:
        feet = {}
        for p in pdf.pages:
            x0, y0, x1, y1 = (float(v) for v in p.mediabox)
            size = (round(x1 - x0, 2), round(y1 - y0, 2))
            if size not in feet:
                with pikepdf.open(io.BytesIO(_foot(dev, *size))) as one:
                    feet[size] = pdf.copy_foreign(one.pages[0].as_form_xobject())
            name = p.add_resource(feet[size], pikepdf.Name.XObject)
            p.contents_add(b"q\n", prepend=True)
            p.contents_add(f"\nQ q 1 0 0 1 {x0:g} {y0:g} cm {name} Do Q".encode())
        out = io.BytesIO()
        pdf.save(out, object_stream_mode=pikepdf.ObjectStreamMode.generate, encryption=pikepdf.Encryption(
            user="", owner=secrets.token_urlsafe(24), R=6, allow=pikepdf.Permissions(
                accessibility=True, extract=False, modify_annotation=False, modify_assembly=False, modify_form=False,
                modify_other=False, print_lowres=True, print_highres=True)))
    return out.getvalue()


def prepare(part, path):
    """-> (the copy, "") or (None, what to tell the pupil). The right to the file is checked here, not only by the button."""
    if not enabled() or not activation.owns(part):
        return None, "هذا الملف ليس ضمن اشتراكك."
    dev = activation.device()
    if not _shelf().take(dev):
        return None, f"وصلت إلى حد اليوم ({LIMIT} ملفًا). أكمل التحميل غدًا."
    try:
        with _press():
            return personal(_original(path), dev), ""
    except Exception as e:
        print("download failed:", path, type(e).__name__, getattr(e, "code", ""), flush=True)      # the server's log: no key, no number
        _shelf().give_back(dev)
        return None, "تعذّر تحضير الملف الآن. تحقق من الإنترنت وأعد المحاولة بعد قليل."


def button(part, path, file_name, key, label="📥 تحميل PDF"):
    """«تحميل» then «حفظ»: the copy is made only when it is asked for. Nothing is drawn for a phone without the right."""
    if not enabled() or not activation.owns(part):
        return
    if offline.ON:
        st.button(label, key=f"dl_{key}", width="stretch", on_click=activation.ask_server, args=("files",))
        return
    ready = st.session_state.get("dl_ready")
    if not ready or ready[0] != path:
        if not st.button(label, key=f"dl_{key}", width="stretch", type="primary"):
            return
        with st.spinner("نجهّز نسختك…"):
            data, why = prepare(part, path)
        if not data:
            st.error(why)
            return
        st.session_state.dl_ready = (path, data)      # one at a time: the server's memory is small
        st.rerun()
    if label != "📥 تحميل PDF":      # in a list of files the name stays above «حفظ»
        st.markdown(f"<div class='lib-got'>✅ {label.replace('📥 ', '')}</div>", unsafe_allow_html=True)
    st.download_button(f"💾 حفظ ({len(ready[1]) / 1e6:.1f} م.ب)", data=ready[1], file_name=file_name, mime="application/pdf",
                       key=f"dls_{key}", width="stretch", type="primary", on_click="ignore")
