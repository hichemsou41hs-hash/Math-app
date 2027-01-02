"""Automated checks of the app on Bac-style functions: run `python -m pytest tests -q` before every deploy.
Each function is analysed by the real app (Streamlit AppTest); no exception and no error message allowed."""
import os
import pytest
from streamlit.testing.v1 import AppTest

APP = os.path.join(os.path.dirname(__file__), "..", "app.py")

BAC_FUNCTIONS = [
    "(x^2+1)/(x-1)", "x+1-exp(x)", "x*ln(x)", "sqrt(x^2-4)", "(2x+1)/(x+1)",
    "x^3-3x+1", "(x-1)*exp(2x)", "x-1+ln(x)/x", "exp(x)/x", "x+exp(-x)",
    "(x^2-3x+3)/(x-1)", "ln(x^2+1)", "(x^2+m*x+1)/(x-1)", "x^2*exp(-x)", "(x+1)*exp(-x)+x",
]
REJECTED = ["9^9^9", "x^1000000000", "abc", "__import__"]


def analyse(f):
    at = AppTest.from_file(APP, default_timeout=240)
    at.run()
    at.text_input(key="f_val").set_value(f)
    at.button[[b.label for b in at.button].index("✅ تأكيد ورسم الدالة")].click()
    at.run()
    return at


@pytest.mark.parametrize("f", BAC_FUNCTIONS)
def test_bac_function_is_analysed(f):
    at = analyse(f)
    assert not at.exception, [e.value for e in at.exception]
    assert not at.error, [e.value for e in at.error]


@pytest.mark.parametrize("f", REJECTED)
def test_dangerous_input_is_rejected_fast(f):
    at = analyse(f)
    assert not at.exception
    assert at.error, "expected a clear error message"



def test_answer_order_and_ln_m_discussion():
    """Teacher's order: study (limits, derivative, variations, asymptotes) -> Bac questions -> discussion.
    With y = ln(m) the discussion starts at m > 0 (no ]-inf;0] row)."""
    at = AppTest.from_file(APP, default_timeout=240)
    at.run()
    at.text_input(key="f_val").set_value("-x*ln(x)+x")
    at.text_input(key="g_val").set_value("ln(m)")
    at.button[[b.label for b in at.button].index("✅ تأكيد ورسم الدالة")].click()
    at.run()
    assert not at.exception and not at.error
    labels = [e.label for e in at.expander]
    study = next(i for i, l in enumerate(labels) if "الدراسة الكاملة للدالة" in l)
    bac = next(i for i, l in enumerate(labels) if "أسئلة مكمّلة" in l)
    assert study < bac
    md = " ".join(m.value for m in at.markdown)
    assert r"\infty ; 0]" not in md and "]0 ; 1]" in md
    texts = [m.value for m in at.markdown]
    disc = next(i for i, t in enumerate(texts) if "<em>3</em>المناقشة البيانية" in t)
    limits = next(i for i, t in enumerate(texts) if "حساب النهايات" in t)
    assert limits < disc


def test_no_photo_is_asked_or_sent():
    """Photo reading was stopped on 2026-12-23: the terms of the reading service exclude apps for pupils under 18."""
    import glob
    root = os.path.dirname(APP)
    src = "".join(open(p, encoding="utf-8").read() for p in glob.glob(os.path.join(root, "*.py")))
    assert not [w for w in ("generativelanguage", "GEMINI", "file_uploader", "camera_input", "قراءة الدالة من صورة") if w in src]


@pytest.mark.parametrize("params", [{}, {"tab": "lessons"}, {"tab": "lessons", "les": "suites"}, {"tab": "lib"}, {"tab": "bac"}])
def test_privacy_policy_is_linked_inside_the_app(params):
    """Google Play asks for the link in the store and inside the app"""
    at = AppTest.from_file(APP, default_timeout=240)
    for k, v in params.items():
        at.query_params[k] = v
    at.run()
    assert not at.exception and sum("Math-app/privacy.html" in m.value for m in at.markdown) == 1


@pytest.mark.parametrize("other", ["lessons", "bac", "lib"])
def test_function_is_kept_after_another_section(other):
    """the box of text must be sent again when it is drawn anew: it came back empty, and the next touch emptied the study"""
    at = analyse("x^2-3*x+1")
    at.radio(key="nav").set_value(other).run()
    at.radio(key="nav").set_value("study").run()
    box = at.text_input(key="f_val")
    assert not at.exception and box.value == "x^2-3*x+1"
    assert box.proto.set_value and box.proto.value == "x^2-3*x+1"
