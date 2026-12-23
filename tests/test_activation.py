"""«الاشتراك»: the graph is free, the study needs the code of this phone; nothing is locked without the secret."""
import os
import sys
import urllib.parse

import pytest
from streamlit.testing.v1 import AppTest

ROOT = os.path.join(os.path.dirname(__file__), "..")
APP = os.path.join(ROOT, "app.py")
sys.path.insert(0, ROOT)
import activation  # noqa: E402

SECRET, DEV = "test-secret", "AB12CD34"


OWN = "x^2-3*x+1"      # a function of the pupil: the one shown first is a ready example, open to everybody (trial.py)


def app(code="", ok=False, play=False, secret=True):
    at = AppTest.from_file(APP, default_timeout=240)
    at.session_state["f_val"] = OWN
    if secret:
        at.secrets["ACTIVATION_SECRET"] = SECRET
        at.session_state["act"] = {"dev": DEV, "code": code, "ok": ok, "play": play}
    at.run()
    assert not at.exception, at.exception
    return at


def texts(at):
    return "\n".join([m.value for m in at.markdown] + [b.label for b in at.button] + [c.value for c in at.code])


def is_open(at):
    return any("PDF" in b.label for b in at.button)


def test_code_is_tied_to_the_phone():
    c = activation.make_code(SECRET, DEV)
    assert len(c) == 8 and c == activation.make_code(SECRET, "ab12-cd34")
    assert c != activation.make_code(SECRET, "AB12CD35") and c != activation.make_code("other", DEV)
    assert activation.norm("o0-il1 u") == "00111V"


def test_without_secret_everything_is_open():
    at = app(secret=False)
    assert is_open(at) and "الاشتراك" not in texts(at)


def test_free_phone_sees_the_graph_only():
    at = app()
    assert not is_open(at)
    assert any(b.key == "act_sub" for b in at.button) and any(b.key == "act_free" for b in at.button)
    assert "تشغيل المناقشة" not in texts(at)


def test_subscription_page_and_code():
    at = app()
    at.button(key="act_sub").click().run()
    for oid, price in (("app", 2000), ("1as", 3000), ("2as", 3500), ("3as", 4000), ("all", 5000)):
        at.button(key=f"act_of_{oid}").click().run()
        assert not at.exception, at.exception
        t = texts(at)
        assert f"{price} دج" in t and "wa.me" in t and activation.dash(DEV) in t
    at.button(key="act_of_maj").click().run()      # all the magazines: files only, so the message asks for no code (teacher 2026-12-23)
    t = texts(at)
    assert not at.exception and "2000 دج" in t and urllib.parse.quote("«كل المجلات» (2000 دج)") in t and urllib.parse.quote("رقم جهازي") not in t
    at.text_input[0].set_value("AAAA-AAAA")
    next(b for b in at.button if b.label == "تفعيل").click().run()
    assert at.error and not at.session_state["act"]["ok"]
    at.text_input[0].set_value(activation.dash(activation.make_code(SECRET, DEV)).lower())
    next(b for b in at.button if b.label == "تفعيل").click().run()
    assert not at.exception, at.exception
    assert at.session_state["act"]["ok"] and is_open(at)


def test_activated_phone_is_open():
    assert is_open(app(code=activation.make_code(SECRET, DEV), ok=True))


def test_google_play_version_has_no_price():
    at = app(play=True)
    at.button(key="act_sub").click().run()
    t = texts(at)
    assert "دج" not in t and "wa.me" not in t and activation.dash(DEV) in t


def test_google_play_library_shows_files_without_price():
    """teacher 2026-12-21: the library exists in the phone app too, as a catalogue with free previews; no price, no order (Play payments policy)"""
    at = app(play=True)
    assert "المكتبة" in at.radio(key="nav").options       # options = the shown names
    at.radio(key="nav").set_value("lib").run()
    at.button(key="lib_lv_1as").click().run()          # one stream: the lessons show at once
    t = texts(at)
    assert not at.exception, at.exception
    for bad in ("دج", "wa.me", "m.me", "طريقة الطلب"):
        i = t.find(bad)
        assert i < 0, (bad, t[max(0, i - 400):i + 60])
    assert "صفحة" in t


def test_activate_button_goes_to_the_code_box():
    """«لديك كود؟ فعّل التطبيق»: the device number and the code box, no offers"""
    at = app()
    at.button(key="act_code").click().run()
    t = texts(at)
    assert not at.exception and "تفعيل التطبيق" in t and activation.dash(DEV) in t and "دج" not in t
    assert not any((b.key or "").startswith("act_of_") for b in at.button)
    at.text_input[0].set_value(activation.dash(activation.make_code(SECRET, DEV)))
    next(b for b in at.button if b.label == "تفعيل").click().run()
    assert at.session_state["act"]["ok"] and is_open(at)


def test_google_play_bac_page_has_no_order_link():
    at = app(play=True, code=activation.make_code(SECRET, DEV), ok=True)
    at.radio(key="nav").set_value("bac").run()
    at.selectbox(key="bac_year").set_value("2024").run()
    at.radio(key="bac_stream_2024").set_value("SE").run()
    at.radio(key="bac_subj_2024_SE").set_value("1").run()
    assert not at.exception, at.exception
    assert "الملف الشامل" not in texts(at)
