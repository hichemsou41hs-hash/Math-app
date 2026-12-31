"""«مكتبة الأستاذ سوايسية هشام»: open it, browse every level/stream, open a preview, close it (Streamlit AppTest)."""
import json
import os

import pytest
from streamlit.testing.v1 import AppTest

APP = os.path.join(os.path.dirname(__file__), "..", "app.py")
CAT = json.load(open(os.path.join(os.path.dirname(__file__), "..", "library", "catalog.json"), encoding="utf-8"))


def test_catalog_previews_exist():
    lib = os.path.join(os.path.dirname(APP), "library")
    for lv in CAT["levels"]:
        assert len(lv["sample"]) == 2
        for s in lv["streams"]:
            assert s["lessons"] and s["packs"]
            for les in s["lessons"]:      # every lesson has its own 2-page preview
                assert len(les["preview"]) == 2
                assert all(os.path.exists(os.path.join(lib, p)) for p in les["preview"])
            plans = [pk for pk in s["packs"] if pk["name"] == "مذكرات الدروس"]
            assert not plans or "wahda10" not in plans[0]["preview"][0]   # plans preview: never space geometry
            for pk in s["packs"]:
                assert len(pk["preview"]) == 2
                assert all(os.path.exists(os.path.join(lib, p)) for p in pk["preview"])
            for f in [f for g in s["lessons"] + s["packs"] for f in g["files"]]:      # and every file its own two pages (teacher 2026-12-31)
                name = os.path.basename(f["f"])[:-4].lower()
                assert f["preview"] == [f"previews/{name}-1.webp", f"previews/{name}-2.webp"]
                assert all(os.path.exists(os.path.join(lib, p)) for p in f["preview"])


def test_library_browse():
    at = AppTest.from_file(APP, default_timeout=120)
    at.run()
    at.radio(key="nav").set_value("lib").run()
    for lv in CAT["levels"]:
        at.button(key=f"lib_lv_{lv['id']}").click().run()
        assert not at.exception, at.exception
        if len(lv["streams"]) > 1:
            for s in lv["streams"]:
                at.radio(key=f"lib_st_{lv['id']}").set_value(s["id"]).run()
                assert not at.exception, at.exception
        tg = [t.key for t in at.toggle if t.key.startswith("lib_pv_")]
        s = lv["streams"][-1]
        assert len(tg) == sum(len(g["files"]) for g in s["lessons"] + s["packs"])      # a preview under every file
        for k in (next(k for k in tg if "_les_" in k and k.endswith("_1")), next(k for k in tg if "_pk_" in k and k.endswith("_1"))):
            at.toggle(key=k).set_value(True).run()
            assert not at.exception, at.exception
            assert "معاينة لصفحتين فقط" in " ".join(m.value for m in at.markdown)
            at.toggle(key=k).set_value(False).run()
        assert "أريد شراء ملفات " + lv["name"] in at.code[0].value
        assert not at.get("download_button")      # previews only, never a download
    at.radio(key="nav").set_value("study").run()
    assert not at.exception, at.exception
    assert not any((b.key or "").startswith("lib_lv_") for b in at.button)


def test_magazines():
    """the teacher's magazines (2026-12-21): 3AS, every stream its own (تسيير واقتصاد 2026-12-23), inside their lesson, own 3-page preview, in the magazines offer and the full offer"""
    lib = os.path.join(os.path.dirname(APP), "library")
    seen = set()
    for lv in CAT["levels"]:
        for s in lv["streams"]:
            for les in s["lessons"]:
                mj = les.get("majalla")
                if not mj:
                    continue
                assert lv["id"] == "3as" and mj["preview"][0].endswith("_ge_3as-1.webp") == (s["id"] == "ge")
                assert mj["type"] == "مجلة الدرس" and mj["pages"] > 20 and len(mj["preview"]) == 3
                assert all(os.path.exists(os.path.join(lib, p)) for p in mj["preview"])
                seen.add(les["name"])
    assert {"الدالة الأسية", "الدالة اللوغاريتمية", "الاحتمالات", "الإحصاء"} <= seen
    ge = next(s for s in CAT["levels"][2]["streams"] if s["id"] == "ge")
    assert all(les.get("majalla") for les in ge["lessons"])
    at = AppTest.from_file(APP, default_timeout=120)
    at.run()
    at.radio(key="nav").set_value("lib").run()
    at.button(key="lib_lv_3as").click().run()
    at.radio(key="lib_st_3as").set_value("m").run()
    tg = [t for t in at.toggle if t.key.startswith("lib_mpv_3as_m_")]
    assert tg
    tg[0].set_value(True).run()
    assert not at.exception, at.exception
    page = " ".join(m.value for m in at.markdown)
    assert "مجلة الدرس" in page and f"كل المجلات بـ {CAT['prices']['maj']} دج" in page


@pytest.mark.parametrize("play", [False, True])
def test_magazines_button(play):
    """a button of their own at the top of the library (2026-12-23): all the covers, a 3-page preview, back; no price and no order in the Play version"""
    at = AppTest.from_file(APP, default_timeout=120)
    if play:
        at.session_state["act"] = {"dev": "", "code": "", "ok": False, "play": True}
    at.run()
    at.radio(key="nav").set_value("lib").run()
    at.button(key="lib_mag_btn").click().run()
    assert not at.exception, at.exception
    ids = [b.key for b in at.button if (b.key or "").startswith("lib_mag_") and b.key != "lib_mag_back"]
    assert len(ids) == 16 and ids[0] == "lib_mag_dawal" and sum(k.endswith("_ge") for k in ids) == 7
    page = " ".join(m.value for m in at.markdown if "<style>" not in m.value)
    assert ("دج" in page) != play and bool(at.code) != play and ("wa.me" in page) != play
    assert play or (CAT["prices"]["maj"] == 2000 and "كل المجلات (16): <b>2000 دج</b>" in page and "«كل المجلات» (2000 دج)" in at.code[0].value)
    for k in ids:
        at.button(key=k).click().run()
        assert not at.exception, at.exception
        page = " ".join(m.value for m in at.markdown if "<style>" not in m.value)
        assert "معاينة لـ 3 صفحات فقط" in page and ("دج" in page) != play
        assert at.session_state["lib_mag_ge"] == k.endswith("_ge")      # «رجوع» opens the tab of the same stream
        at.button(key="lib_mag_all").click().run()
    at.button(key="lib_mag_back").click().run()
    assert at.button(key="lib_lv_3as")
    at.button(key="lib_mag_btn").click().run()
    at.radio(key="nav").set_value("study").run()
    at.radio(key="nav").set_value("lib").run()
    assert at.button(key="lib_mag_btn")          # the section opens again on its first page
    assert not at.exception, at.exception
