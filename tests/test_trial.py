"""Without subscription: ready examples open, 3 functions and 1 exercise per lesson of the pupil, no file (trial.py)."""
import importlib
import json
import os
import sys

import pytest
from streamlit.testing.v1 import AppTest

ROOT = os.path.join(os.path.dirname(__file__), "..")
APP = os.path.join(ROOT, "app.py")
sys.path.insert(0, ROOT)
import activation  # noqa: E402
import trial  # noqa: E402

PAGE = {"suites": ("suites", "su_mode"), "integ": ("primitives", "in_mode"), "proba": ("proba", "pb_mode"),
        "arith": ("arith", "ar_mode"), "cplx": ("complexes", "cx_mode"), "space": ("espace", "sp_mode")}


def app(lesson=None, dev="AB12CD34", play=False, f=None):
    at = AppTest.from_file(APP, default_timeout=240)
    at.secrets["ACTIVATION_SECRET"] = "test-secret"
    at.session_state["act"] = {"dev": dev, "code": "", "ok": False, "play": play}
    if f:
        at.session_state["f_val"] = f
    if lesson:
        at.query_params["tab"], at.query_params["les"] = "lessons", PAGE[lesson][0]
    at.run()
    assert not at.exception, at.exception
    return at


def text(at):
    return "\n".join([m.value for m in at.markdown] + [b.label for b in at.button])


def keys(at):
    return {b.key for b in at.button}


# ---------------------------------------------------------------- rules
def test_same_exercise_typed_again():
    assert trial.ident("suites", ("3/4 x+1", "1")) == trial.ident("suites", ["(3)/(4)*x+1", "1"])
    assert trial.ident("suites", "4x/(x+2)") == trial.ident("suites", "(4u_n)/(u_n+2)")          # the keyboard writes u_n
    assert trial.function("x+1+x*e^(-2*x)") == trial.function("x + 1+xe^(-2x)") != trial.function("x+1+x*e^(-3*x)")


def test_what_the_phone_kept():
    assert trial.read(trial.write({"fn": ["a", "b"]})) == {"fn": ["a", "b"]}
    for bad in (None, "", "x", "[]", "3", '{"fn": 5}', '{"other": ["a"]}', "{" * 5000, '{"fn": null}'):
        assert trial.read(bad) == {}
    many = trial.read(json.dumps({"fn": [str(i) for i in range(99)], "suites": ["a", "b"]}))
    assert len(many["fn"]) == 3 and many["suites"] == ["a"]          # a long list written by hand opens no more


def test_memory_of_the_server():
    m = trial.Memory()
    m.put("P", {"suites": ["a"]})
    assert trial.left(trial.merge(m.get("P"), {}), "suites") == 0 and m.get("Q") == {}
    m.MAX = 2
    for d in "QRS":
        m.put(d, {"fn": ["x"]})
    assert len(m.of) <= 2 and m.get("S") == {"fn": ["x"]}


def test_twenty_nine_examples():
    assert sum(len(v) for k, v in trial.EXAMPLES.items() if k != "fn") == 29 == sum(len(importlib.import_module(k).MODES) for k in PAGE)
    assert len(trial.EXAMPLES["fn"]) == 3


# ---------------------------------------------------------------- lessons
@pytest.mark.parametrize("lesson, mode", [(k, m) for k in PAGE for m in importlib.import_module(k).MODES])
def test_first_example_of_each_kind_is_open(lesson, mode):
    at = app(lesson)
    if at.radio(key=PAGE[lesson][1]).value != mode:
        at.radio(key=PAGE[lesson][1]).set_value(mode).run()
    t = text(at)
    assert not at.exception and "مثال مفتوح دائمًا" in t and "act_free" not in keys(at), t[-600:]
    assert "ls_pdf_go" not in keys(at) and "للمشتركين" in t


SECOND = {"suites": "su_ex_rec_ناطقة", "integ": "in_ex_prim_1", "proba": "pb_ex_urn_1", "arith": "ar_ex_eq_1", "cplx": "cx_ex_form_1", "space": "sp_ex_tri_1"}
THIRD = {"suites": "su_ex_rec_جذر", "integ": "in_ex_prim_2", "proba": "pb_ex_urn_2", "arith": "ar_ex_eq_2", "cplx": "cx_ex_form_3", "space": "sp_ex_tri_2"}


@pytest.mark.parametrize("lesson", list(PAGE))
def test_one_exercise_per_lesson(lesson):
    at = app(lesson)
    at.button(key=SECOND[lesson]).click().run()
    assert not at.exception and "act_free" in keys(at) and "🔒" in text(at)          # closed until the pupil wants it
    assert at.session_state["act"]["free"] == {}
    at.button(key="act_free").click().run()
    assert not at.exception and "حل مجاني لك" in text(at) and "act_free" not in keys(at) and "ls_pdf_go" not in keys(at)
    at.button(key=THIRD[lesson]).click().run()                                       # another exercise: subscription
    assert "act_free" not in keys(at) and "act_sub2" in keys(at) and "انتهى الحل المجاني" in text(at)
    at.button(key=SECOND[lesson]).click().run()                                      # the same one again: still open
    assert "حل مجاني لك" in text(at)
    assert len(at.session_state["act"]["free"][lesson]) == 1


# ---------------------------------------------------------------- functions
def test_ready_functions_are_open():
    at = app()
    for name, f, _ in trial.FUNCTIONS:
        at.button(key="fn_ex_" + name).click().run()
        t = text(at)
        assert not at.exception and at.session_state["active_f"] == f and "مثال مفتوح دائمًا" in t, name
        assert ("نموذج الملف (PDF)" in t) == (f == trial.FUNCTIONS[0][1]) and "LaTeX)\n" not in t + "\n"


def test_three_functions_of_the_pupil():
    at = app(f="x^2-3*x+1")
    for i, f in enumerate(("x^2-3*x+1", "x^3-3*x", "1/(x-2)")):
        at.text_input(key="f_val").set_value(f).run()
        assert "act_free" in keys(at), f
        at.button(key="act_free").click().run()
        assert not at.exception and "حل مجاني لك" in text(at) and len(at.session_state["act"]["free"]["fn"]) == i + 1
    at.text_input(key="f_val").set_value("x^2+5").run()
    assert "act_free" not in keys(at) and "act_sub2" in keys(at)
    at.text_input(key="f_val").set_value("x^3 - 3x").run()
    assert "حل مجاني لك" in text(at)


def test_sample_file_is_the_pdf_only():
    at = app()
    next(b for b in at.button if "نموذج الملف" in b.label).click().run()
    assert not at.exception and at.session_state["pdf_data"][1][:4] == b"%PDF" and at.session_state["study_files"][1] == {}


def test_google_play_end_of_the_trial_has_no_price():
    at = app("suites", play=True)
    at.button(key=SECOND["suites"]).click().run()
    at.button(key="act_free").click().run()
    at.button(key=THIRD["suites"]).click().run()
    t = text(at)
    assert "انتهى الحل المجاني" in t and "دج" not in t and "wa.me" not in t and "تفعيل التطبيق" in t


def test_subscriber_sees_no_trial_words():
    at = AppTest.from_file(APP, default_timeout=240)
    at.secrets["ACTIVATION_SECRET"] = "test-secret"
    at.session_state["act"] = {"dev": "AB12CD34", "code": activation.make_code("test-secret", "AB12CD34"), "ok": True, "play": False}
    at.run()
    t = text(at)
    assert "مفتوح دائمًا" not in t and "act_free" not in keys(at) and "حضّر الملف (PDF أو Word أو LaTeX)" in t


def test_free_solutions_survive_the_cleaning_of_the_page(monkeypatch):
    """the phone has its key but lost its notes: the server remembers"""
    from test_phonekey import Phone
    m, a = trial.Memory(), {}
    monkeypatch.setattr(activation, "_secret", lambda: "test-secret")
    monkeypatch.setattr(activation, "_memory", lambda: m)
    monkeypatch.setattr(activation, "_state", lambda: a)
    p = Phone(77)

    def visit(free=""):
        a.clear()
        a.update({"dev": "", "code": "", "ok": False, "play": False, "old": "", "why": "", "key": False, "nonce": os.urandom(8).hex(), "free": {}})
        activation._receive(p.answer(a["nonce"]) | {"free": free})
    visit()
    activation.use("suites", "aaaaaaaaaa")
    assert a["free"] == {"suites": ["aaaaaaaaaa"]}
    visit()
    activation.use("suites", "bbbbbbbbbb")
    assert a["free"] == {"suites": ["aaaaaaaaaa"]} and not activation.open_for("suites", "bbbbbbbbbb")
