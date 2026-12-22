"""The five kinds of the probability page: the solve button runs twice without an exception («العدّ» used one key twice)."""
import os
import sys

import pytest
from streamlit.testing.v1 import AppTest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
import proba  # noqa: E402


def _page():
    import proba
    proba.page()


@pytest.mark.parametrize("mode", list(proba.MODES))
def test_solve_button(mode):
    at = AppTest.from_function(_page, default_timeout=120)
    at.session_state["pb_mode"] = mode
    at.run()
    assert not at.exception, at.exception
    for _ in range(2):
        at.button(key="pb_go").click().run()
        assert not at.exception, at.exception
        assert not at.warning


def test_count_other_values():
    at = AppTest.from_function(_page, default_timeout=120)
    at.session_state["pb_mode"] = "count"
    at.run()
    at.number_input(key="pb_n").set_value(12)
    at.button(key="pb_go").click().run()
    assert not at.exception, at.exception
    assert at.number_input(key="pb_n").value == 12
