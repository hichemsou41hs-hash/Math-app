"""«تحميل»: one code per offer, the files only for the phone that paid them, each copy signed and locked."""
import io
import json
import os
import re
import sys

import pytest
from streamlit.testing.v1 import AppTest

ROOT = os.path.join(os.path.dirname(__file__), "..")
APP = os.path.join(ROOT, "app.py")
sys.path.insert(0, ROOT)
import activation  # noqa: E402
import downloads  # noqa: E402
import phonekey as pk  # noqa: E402
from test_phonekey import Phone, old_number, server  # noqa: E402,F401

SECRET, DEV = "test-secret", "AB12CD34"
pikepdf = pytest.importorskip("pikepdf")


def code(offer, dev=DEV):
    return activation.make_code(SECRET, dev, offer)


def pdf(pages=3):
    from fpdf import FPDF
    f = FPDF(format="A4")
    f.set_font("Helvetica", "", 12)
    for i in range(pages):
        f.add_page()
        f.cell(0, 10, f"page {i + 1}")
    return bytes(f.output())


# ---------------- codes ----------------
def test_one_code_per_offer():
    codes = [code(o) for o in activation.OFFERS]
    assert len(set(codes)) == 6 and code("app") == activation.make_code(SECRET, DEV)      # the codes already sold stay good


@pytest.mark.parametrize("offer, opens, parts", [("app", True, ""), ("1as", True, "1as"), ("3as", True, "3as"), ("maj", False, "maj"),
                                                 ("all", True, "1as 2as 3as maj")])
def test_what_an_offer_opens(server, offer, opens, parts):
    p = Phone(31)
    a = server(p, typed=code(offer, pk.number(p.pub)))
    assert a["ok"] == opens
    assert {k for k in ("1as", "2as", "3as", "maj") if activation.owns(k)} == set(parts.split())


def test_a_second_offer_is_added_and_stays(server):
    p = Phone(32)
    n = pk.number(p.pub)
    a = server(p, typed=code("maj", n))
    p.dev, p.code = a["dev"], a["code"]                     # the page keeps it although the app is not open
    a = server(p)
    assert not a["ok"] and activation.owns("maj") and not a["save"]
    a = server(p, typed=code("app", n))
    assert a["ok"] and activation.owns("maj") and len(a["code"]) == 16
    a = server(p, typed=code("app", n))                     # the same code twice is kept once
    assert len(a["code"]) == 16
    a = server(p, typed="AAAA-AAAA")                        # a wrong one takes nothing away
    assert a["ok"] and activation.owns("maj") and len(a["code"]) == 16


def test_wrong_code_is_refused_on_an_open_phone(server):
    p = Phone(33)
    a = server(p, typed=code("app", pk.number(p.pub)))
    assert not activation._open_with(a, "AAAA-AAAA") and not activation.owns("maj")


def test_page_that_keeps_twenty_signs_only(server):
    """a page of before the update cuts the codes: the whole ones still count"""
    p = Phone(34)
    n = pk.number(p.pub)
    p.dev, p.code = n, (code("app", n) + code("maj", n) + code("1as", n))[:20]
    a = server(p)
    assert a["ok"] and activation.owns("maj") and not activation.owns("1as")


def test_files_never_open_on_a_copied_code(server):
    p = Phone(35)
    server(p, typed=code("all", pk.number(p.pub)))
    thief = Phone(36, p.dev, p.code)
    assert not server(thief)["ok"] and not activation.owns("maj")
    server(thief, key=False)
    assert not activation.owns("maj")
    dev = old_number()                                      # an old number can be copied: it opens the app, never the files
    a = server(Phone(37, dev, code("all", dev)), key=False)
    assert a["ok"] and not activation.owns("maj")
    a = server(Phone(37, dev, code("all", dev)))
    assert a["ok"] and not activation.owns("maj")


# ---------------- the copy ----------------
def test_copy_is_signed_and_locked():
    data = downloads.personal(pdf(), DEV)
    with pikepdf.open(io.BytesIO(data)) as f:               # opens without a password
        assert len(f.pages) == 3 and f.is_encrypted
        assert f.allow.print_highres and not f.allow.extract and not f.allow.modify_other
        for p in f.pages:
            feet = [n for n, x in p.resources.XObject.items() if x.Subtype == "/Form"]
            assert len(feet) == 1 and feet[0].encode() in p.Contents[-1].read_bytes()
    assert downloads.personal(pdf(), "ZZZZZZZZ") != data


def test_paths(monkeypatch):
    monkeypatch.setattr(downloads, "_fetch", lambda p: pytest.fail("asked for " + p))
    for bad in ("../secret.pdf", "maj/..pdf", "/maj/ln.pdf", "maj/ln.tex", "maj/ln.pdf?ref=x"):
        with pytest.raises(ValueError):
            downloads._original(bad)


def test_old_copy_when_github_does_not_answer(monkeypatch, tmp_path):
    monkeypatch.setattr(downloads.tempfile, "gettempdir", lambda: str(tmp_path))
    calls = []
    monkeypatch.setattr(downloads, "_fetch", lambda p: calls.append(p) or b"%PDF one")
    assert downloads._original("maj/ln.pdf") == downloads._original("maj/ln.pdf") == b"%PDF one" and len(calls) == 1

    def down(p):
        raise OSError("no network")
    monkeypatch.setattr(downloads, "_fetch", down)
    monkeypatch.setattr(downloads, "KEEP", -1)
    assert downloads._original("maj/ln.pdf") == b"%PDF one"
    with pytest.raises(OSError):
        downloads._original("maj/exp.pdf")


def test_daily_limit():
    s = downloads._Shelf()
    assert all(s.take(DEV) for _ in range(downloads.LIMIT)) and not s.take(DEV) and s.take("OTHER123")
    s.give_back(DEV)
    assert s.take(DEV)


def test_prepare_checks_the_right_itself(monkeypatch):
    monkeypatch.setattr(downloads, "enabled", lambda: True)
    monkeypatch.setattr(activation, "owns", lambda part: False)
    monkeypatch.setattr(downloads, "_original", lambda p: pytest.fail("read without the right"))
    assert downloads.prepare("maj", "maj/ln.pdf")[0] is None


# ---------------- the pages ----------------
def app(codes="", ok=False, play=False, token=True, key=True):
    at = AppTest.from_file(APP, default_timeout=240)
    at.secrets["ACTIVATION_SECRET"] = SECRET
    if token:
        at.secrets["FILES_TOKEN"] = "test-token"
    at.session_state["act"] = {"dev": DEV, "code": codes, "ok": ok, "play": play, "key": key}
    at.session_state["nav"] = "lib"
    at.session_state["lib_mag"] = "all"
    at.run()
    assert not at.exception, at.exception
    return at


def dl(at):
    return [b.key for b in at.button if (b.key or "").startswith("dl_")]


def texts(at):
    return "\n".join([m.value for m in at.markdown] + [b.label for b in at.button] + [c.value for c in at.code] + [s.value for s in at.success])


def test_buttons_for_who_paid_only():
    assert len(dl(app(code("maj")))) == 16 and len(dl(app(code("all"), ok=True))) == 16
    for at in (app(), app(code("app"), ok=True), app(code("3as"), ok=True), app(code("maj"), key=False), app(code("maj", "AB12CD35"))):
        assert not dl(at) and any(b.key == "lib_files_code" for b in at.button)


def test_without_the_key_of_the_files_nothing_changes():
    at = app(code("all"), ok=True, token=False)
    assert not dl(at) and not any(b.key == "lib_files_code" for b in at.button)
    assert "رقم جهازي" not in app(token=False).code[0].value


@pytest.mark.parametrize("play", [False, True])
def test_buy_enter_the_code_and_download(monkeypatch, play):
    asked = []
    monkeypatch.setattr(downloads, "_original", lambda p: asked.append(p) or pdf())
    at = app(code("app"), ok=True, play=play)
    assert ("دج" in texts(at)) == (not play)
    if not play:
        assert "AB12-CD34" in at.code[0].value               # the order carries the number the code is made for
    at.button(key="lib_files_code").click().run()
    t = texts(at)
    assert not at.exception and "كود الملفات" in t and "AB12-CD34" in t and "دج" not in t and "wa.me" not in t
    send = lambda c: (at.text_input[0].set_value(c), next(b for b in at.button if b.label == "تفعيل").click().run())
    send(code("app"))
    assert "لا يشمل الملفات" in at.error[0].value
    send("AAAA-AAAA")
    assert "غير صحيح" in at.error[0].value
    send(activation.dash(code("maj")))
    assert not at.exception, at.exception
    assert "ملفاتك مفتوحة لك الآن: المجلات" in texts(at)
    at.radio(key="nav").set_value("lib").run()
    assert at.session_state["lib_mine"]                     # straight to «ملفاتي»
    assert len(dl(at)) == 16 and "دج" not in texts(at)
    at.button(key="dl_exp").click().run()
    assert not at.exception and not at.error and asked == ["maj/exp.pdf"]
    assert len(at.get("download_button")) == 1 and "حفظ" in at.get("download_button")[0].label
    assert len(dl(at)) == 15


def test_failure_is_said(monkeypatch):
    def down(p):
        raise OSError("no network")
    monkeypatch.setattr(downloads, "_original", down)
    at = app(code("maj"))
    at.button(key="dl_ln").click().run()
    assert not at.exception and "تعذّر" in at.error[0].value and not at.get("download_button")


def test_download_inside_the_lesson():
    at = app(code("all"), ok=True)
    at.session_state["lib_mag"] = None
    at.run()
    at.button(key="lib_lv_3as").click().run()
    at.radio(key="lib_st_3as").set_value("ge").run()
    assert not at.exception and len([k for k in dl(at) if k.startswith("dl_mj_")]) == 7
    assert len(dl(at)) == 7 + n_files("3as", "ge") and "الرسالة" not in texts(at)


# ---------------- the files of the levels ----------------
CAT = json.load(open(os.path.join(ROOT, "library", "catalog.json"), encoding="utf-8"))


def stream(lv, st):
    return next(s for x in CAT["levels"] if x["id"] == lv for s in x["streams"] if s["id"] == st)


def n_files(lv, st):
    return sum(len(g["files"]) for g in stream(lv, st)["lessons"] + stream(lv, st)["packs"])


def test_every_file_of_the_catalogue_has_its_place():
    all_ = {}
    for lv in CAT["levels"]:
        for s in lv["streams"]:
            for g in s["lessons"] + s["packs"]:
                assert g["files"], g["name"]
                for f in g["files"]:
                    assert re.fullmatch(lv["id"] + r"/[a-z0-9_]+\.pdf", f["f"]) and f["pages"] > 0 and f["type"]
                    assert all_.setdefault(f["f"], f["pages"]) == f["pages"]
    assert len(all_) == 241


def level_page(lv, st=None, **k):
    at = app(**k)
    at.session_state["lib_mag"] = None
    at.run()
    at.button(key=f"lib_lv_{lv}").click().run()
    if st:
        at.radio(key=f"lib_st_{lv}").set_value(st).run()
    assert not at.exception, at.exception
    return at


def test_a_level_opens_its_own_files_only():
    at = level_page("1as", codes=code("1as"), ok=True)
    assert len(dl(at)) == n_files("1as", "tc") and "مفتوحة لك" in texts(at) and not at.code      # nothing left to order
    at = level_page("2as", "m", codes=code("1as"), ok=True)
    assert not dl(at) and "3500" in texts(at) and any(b.key == "lib_files_code" for b in at.button)
    assert not dl(level_page("1as", codes=code("maj"))) and not dl(level_page("1as", codes=code("1as"), key=False))


@pytest.mark.parametrize("play", [False, True])
def test_my_files(monkeypatch, play):
    asked = []
    monkeypatch.setattr(downloads, "_original", lambda p: asked.append(p) or pdf())
    at = app(code("app") + code("1as") + code("3as"), ok=True, play=play)
    at.session_state["lib_mag"] = None
    at.run()
    at.button(key="lib_mine_btn").click().run()
    assert not at.exception and "ملفاتي" in texts(at) and "دج" not in texts(at)
    assert at.radio(key="lib_mine_part").options == ["أولى ثانوي", "ثالثة ثانوي"] and len(dl(at)) == n_files("1as", "tc")
    first = stream("1as", "tc")["lessons"][0]["files"][0]["f"]
    at.button(key="dl_my_1as_tc_1_0").click().run()
    assert not at.exception and not at.error and asked == [first] and len(at.get("download_button")) == 1
    at.radio(key="lib_mine_part").set_value("3as").run()
    assert not dl(at)                                       # the stream first
    at.radio(key="lib_mine_st_3as").set_value("m").run()
    assert not at.exception and len(dl(at)) == n_files("3as", "m")
    at.button(key="lib_mine_back").click().run()
    assert any(b.key == "lib_mine_btn" for b in at.button)


def test_my_files_with_everything_and_with_nothing():
    at = app(code("all"), ok=True)
    at.session_state["lib_mag"], at.session_state["lib_mine"] = None, True
    at.run()
    assert len(at.radio(key="lib_mine_part").options) == 4 and not any(b.key == "lib_files_code" for b in at.button)
    at.radio(key="lib_mine_part").set_value("maj").run()
    assert not at.exception and len(dl(at)) == 16
    at = app(code("app"), ok=True)
    at.session_state["lib_mag"], at.session_state["lib_mine"] = None, True      # nothing bought: the library as usual
    at.run()
    assert not at.exception and not any(b.key in ("lib_mine_btn", "lib_mine_back") for b in at.button)


def test_sheets_without_solutions_are_files_but_not_counted_twice():
    import library
    les = next(x for x in stream("3as", "se")["lessons"] if len(x["files"]) == 5)
    bila = [f for f in les["files"] if "بدون حلول" in f["type"]]
    assert len(bila) == 2 and all(f["f"].endswith("_bila_hulul.pdf") for f in bila)
    assert library._count_pages(les) == sum(f["pages"] for f in les["files"]) - sum(f["pages"] for f in bila)
    for lv in ("1as", "2as", "3as"):      # no file twice in a lesson, and none without the teacher's footer
        for st in next(x for x in library.catalog()["levels"] if x["id"] == lv)["streams"]:
            for g in st["lessons"]:
                assert len({f["type"] for f in g["files"]}) == len(g["files"]) and not any("tawasul" in f["f"] for f in g["files"])
