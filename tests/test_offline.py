"""The app without internet (offline.py): a pass opens the phone it was made for, with the public key only."""
import os
import sys

import pytest
from streamlit.testing.v1 import AppTest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, ROOT)
import activation  # noqa: E402
import offline  # noqa: E402
import phonekey  # noqa: E402

SECRET = "test-secret"
DEV = phonekey.number(offline.public("phone one"))
OTHER = phonekey.number(offline.public("phone two"))


@pytest.fixture
def phone(monkeypatch):
    monkeypatch.setattr(offline, "ON", True)
    monkeypatch.setattr(offline, "PUBLIC", offline.public(SECRET))
    monkeypatch.setattr(activation, "_secret", lambda: "")


def test_the_signature_is_the_standard_one():
    ec = pytest.importorskip("cryptography.hazmat.primitives.asymmetric.ec")
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.asymmetric.utils import encode_dss_signature
    one = offline.make(SECRET, DEV, "all")
    v = sum(offline.ALPHA.index(c) << (5 * i) for i, c in enumerate(one[1:])).to_bytes(64, "big")
    pub = ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), bytes.fromhex(offline.public(SECRET)))
    pub.verify(encode_dss_signature(int.from_bytes(v[:32], "big"), int.from_bytes(v[32:], "big")),
               offline._text(DEV, "all").encode(), ec.ECDSA(hashes.SHA256()))


def test_a_pass_opens_its_phone_and_its_offer_only(phone):
    for offer in activation.OFFERS:
        one = offline.make(SECRET, DEV, offer)
        assert len(one) == offline.SIZE and one == activation.norm(one)
        assert activation._bought(DEV, one) == {one: offer}
        assert activation._bought(OTHER, one) == {}
        assert activation._opens(DEV, one) == (offer != "maj")
        changed = offline.ALPHA[(offline.ALPHA.index(one[0]) + 1) % 6] + one[1:]      # the paid offer changed by hand
        assert activation._bought(DEV, changed) == {}
        assert activation._bought(DEV, one[:-1] + ("0" if one[-1] != "0" else "1")) == {}
    assert activation._bought(DEV, offline.make("another secret", DEV, "all")) == {}


def test_a_short_code_or_nonsense_does_not_open_the_phone(phone):
    for s in ("", "Z" * 104, "0" * 104, "Z" * 3000, activation.make_code(SECRET, DEV), activation.make_code("", DEV)):
        assert activation._bought(DEV, s) == {}


def test_several_passes_and_codes_together(phone, monkeypatch):
    a, b = offline.make(SECRET, DEV, "app"), offline.make(SECRET, DEV, "maj")
    assert activation._bought(DEV, a + b) == {a: "app", b: "maj"}
    monkeypatch.setattr(offline, "ON", False)      # the server reads both kinds
    monkeypatch.setattr(activation, "_secret", lambda: SECRET)
    c = activation.make_code(SECRET, DEV, "2as")
    assert activation._bought(DEV, c + a + b) == {c: "2as", a: "app", b: "maj"}
    assert activation._bought(DEV, a + c) == {a: "app", c: "2as"}


def test_the_public_key_in_the_app_is_a_point_and_no_secret_is_there():
    assert phonekey._point(offline.PUBLIC)
    src = open(os.path.join(ROOT, "offline.py"), encoding="utf-8").read()
    assert offline.PUBLIC in src and "HMAC" not in src.replace("import hmac", "")


def _server(monkeypatch, **kw):
    a = {"dev": DEV, "key": True, "to": "", "code": ""} | kw
    monkeypatch.setattr(activation, "_secret", lambda: SECRET)
    return a


def test_the_server_gives_the_pass_of_what_was_paid(monkeypatch):
    code = activation.make_code(SECRET, DEV, "3as") + activation.make_code(SECRET, DEV, "maj")
    got = activation._passes(_server(monkeypatch, code=code))
    assert got == offline.make(SECRET, DEV, "3as") + offline.make(SECRET, DEV, "maj")
    assert activation._passes(_server(monkeypatch, code=code, key=False)) == ""      # a copied number
    assert activation._passes(_server(monkeypatch, code=activation.make_code(SECRET, OTHER))) == ""


def test_a_subscriber_moves_to_one_new_app(monkeypatch):
    moved = activation._Moved()
    monkeypatch.setattr(activation, "_moved", lambda: moved)
    code = activation.make_code(SECRET, DEV)
    new, third = OTHER, phonekey.number(offline.public("phone three"))
    assert activation._passes(_server(monkeypatch, code=code, to=new)) == offline.make(SECRET, new, "app")
    assert activation._passes(_server(monkeypatch, code=code, to=new)) == offline.make(SECRET, new, "app")
    assert activation._passes(_server(monkeypatch, code=code, to=third)) == ""
    assert activation._passes(_server(monkeypatch, to=new)) == ""      # nothing paid


@pytest.mark.parametrize("passes, is_open", [("", False), ("app", True), ("maj", False)])
def test_pages_of_the_phone(phone, passes, is_open):
    code = offline.make(SECRET, DEV, passes) if passes else ""
    at = AppTest.from_file(os.path.join(ROOT, "app.py"), default_timeout=240)
    at.session_state["act"] = {"dev": DEV, "code": code, "ok": activation._opens(DEV, code), "play": False, "key": True}
    at.session_state["nav"] = "lib"
    at.run()
    assert not at.exception, at.exception
    text = "\n".join(m.value for m in at.markdown)
    assert ("النسخة الكاملة مفعّلة" in text) == is_open
