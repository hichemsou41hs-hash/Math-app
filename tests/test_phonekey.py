"""A number and a code copied to another phone do not open it."""
import datetime
import hashlib
import os
import sys

import pytest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, ROOT)
import activation  # noqa: E402
import phonekey as pk  # noqa: E402

SECRET = "test-secret"
# made by a browser engine (WebCrypto), message «graphical|test-question»
PUB = "043a9a730b342b73bf3d3b5d55a4f4e8791d27c613176e222081c8d9f32592b795c005b79b3962c214bde376ce4770c04caf5729c00682dd125ea23a5b58874e07"
SIG = "aca3b39834a71e75e8552fdfcbde3c103ce9276324f1c8d8295436cbfd2abcb700365f716eb4c57c96e3f9d25b3dff67ab9294a9f8dd7c75320dcad71f116a0d"


class Phone:
    """what the page keeps (dev, code) + the key that cannot be copied"""
    def __init__(self, private, dev="", code=""):
        self.d, (x, y) = private, pk._mul(private, pk.G)
        self.pub = "04%064x%064x" % (x, y)
        self.dev, self.code = dev or "AAAAAAAA", code

    def answer(self, nonce, key=True):
        out = {"dev": self.dev, "code": self.code, "play": False}
        if key:
            e = int.from_bytes(hashlib.sha256(("graphical|" + nonce).encode()).digest(), "big")
            k = int.from_bytes(hashlib.sha256(b"k%d" % e).digest(), "big") % pk.N
            r = pk._mul(k, pk.G)[0] % pk.N
            s = pow(k, -1, pk.N) * (e + r * self.d) % pk.N
            out.update(pub=self.pub, sig="%064x%064x" % (r, s))
        return out


@pytest.fixture
def server(monkeypatch):
    """opens the app on a phone -> its state; the phone keeps what the app gives it, as the page does"""
    state, moved = {}, activation._Moved()
    monkeypatch.setattr(activation, "_secret", lambda: SECRET)
    monkeypatch.setattr(activation, "_moved", lambda: moved)
    monkeypatch.setattr(activation, "_state", lambda: state["a"])

    def visit(phone, key=True, typed=None, got=None):
        a = state["a"] = {"dev": "", "code": "", "ok": False, "play": False, "old": "", "why": "", "key": False, "nonce": os.urandom(16).hex()}
        a["save"] = activation._receive(got or phone.answer(a["nonce"], key))
        if typed:
            activation._open_with(a, typed)
        if a["ok"]:
            phone.dev, phone.code = a["dev"], a["code"]
        return a
    return visit


def old_number(n=0):
    return next(d for d in ("AB12CD%02d" % i for i in range(n, 100)) if not pk.from_key(d))


def test_signature_of_a_real_browser():
    assert pk.signed(PUB, SIG, "graphical|test-question")
    assert not pk.signed(PUB, SIG, "graphical|other-question")
    assert not pk.signed(Phone(5).pub, SIG, "graphical|test-question")


@pytest.mark.parametrize("pub, sig", [("", ""), (None, None), ("04", SIG), (PUB, "00" * 64), (PUB, SIG[:-2]), ("04" + "00" * 64, SIG),
                                      (PUB[:-2] + "00", SIG), ("zz" * 65, SIG), (PUB, "ff" * 64), (PUB, "00" * 32 + SIG[64:])])
def test_wrong_keys_and_signatures(pub, sig):
    assert not pk.signed(pub, sig, "graphical|test-question")


def test_number_of_a_key():
    n = pk.number(PUB)
    assert len(n) == 8 and n == pk.number(PUB) == activation.norm(n) and pk.from_key(n) and n != pk.number(Phone(5).pub)


def test_code_opens_its_phone_and_stays(server):
    p = Phone(11)
    a = server(p)
    assert not a["ok"] and a["dev"] == pk.number(p.pub)
    assert server(p, typed=activation.make_code(SECRET, a["dev"]))["ok"]
    assert server(p)["ok"]                                   # next opening: nothing to type


def test_copied_number_and_code_do_not_open_another_phone(server):
    p = Phone(11)
    server(p, typed=activation.make_code(SECRET, pk.number(p.pub)))
    thief = Phone(12, p.dev, p.code)
    a = server(thief)
    assert not a["ok"] and a["why"] == "other"
    assert not server(thief, typed=p.code)["ok"]
    assert server(thief, key=False)["why"] == "nokey"        # «my browser has no key» is refused too
    stolen = p.answer("an old question")                     # an answer recorded on the good phone
    assert not server(thief, got=stolen)["ok"]
    assert server(p)["ok"]


def test_old_phone_moves_to_its_key_once(server):
    dev = old_number()
    p, q = Phone(21, dev, activation.make_code(SECRET, dev)), Phone(22, dev, activation.make_code(SECRET, dev))
    a = server(p)
    assert a["ok"] and a["save"] and p.dev == pk.number(p.pub) and p.code == activation.make_code(SECRET, p.dev)
    a = server(p)
    assert a["ok"] and not a["save"]
    a = server(q)                                            # the same old pair on a second phone
    assert not a["ok"] and a["why"] == "used"


def test_code_of_the_old_number_typed_after_the_update(server):
    dev = old_number()
    assert server(Phone(23, dev), typed=activation.make_code(SECRET, dev))["ok"]


def test_old_numbers_end(server, monkeypatch):
    dev = old_number()
    monkeypatch.setattr(activation, "OLD_UNTIL", datetime.date(2020, 1, 1))
    a = server(Phone(24, dev, activation.make_code(SECRET, dev)))
    assert not a["ok"] and a["why"] == "old"
    assert not server(Phone(24, dev, activation.make_code(SECRET, dev)), key=False)["ok"]


def test_the_two_pages_have_the_same_key_code():
    def key(path):
        t = open(os.path.join(ROOT, path), encoding="utf-8").read()
        t = t[t.index("const hex ="):]
        return [ln.strip() for ln in t[:t.index("const late =")].splitlines() if ln.strip()]
    assert key("index.html") == key("gate/index.html")


def test_the_number_without_openssl(monkeypatch):
    """the Python of the browser (Pyodide) has no hashlib.pbkdf2_hmac: same number, written out"""
    import offline, phonekey  # noqa: E401
    pub = offline.public("a phone")
    want = phonekey.number(pub)
    monkeypatch.delattr(phonekey.hashlib, "pbkdf2_hmac")
    assert phonekey.number(pub) == want
