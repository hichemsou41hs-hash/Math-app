"""The Android app that works without internet (2026-12-25): the same pages, run by Python inside the phone.

ON = this copy runs inside that app. It holds no secret, so it cannot check a code of 8 signs by itself: the code is checked
once by the server, which answers with a «pass», kept in the phone. A pass = the signature (ECDSA P-256) of the phone's
number and of the offer; the app has only the PUBLIC key, enough to check a pass, not to make one. The private key is
calculated from ACTIVATION_SECRET, on the server or on the teacher's computer: no new secret to keep.
A pass copied to another phone opens nothing: the number comes from a key that never leaves the phone (phonekey.py)."""
import functools
import hashlib
import hmac
import os

import phonekey

ON = os.environ.get("GRAPHICAL_OFFLINE") == "1"
PUBLIC = "045e54ecc3430215c14bef1b32ab20c40c20a8d350ae859874f996d37e14541fda590fa83049c013474d589acc26f73323f668ab817d1cc887bb77632a79ab6686"
ALPHA = phonekey.ALPHA
IDS = ("app", "1as", "2as", "3as", "maj", "all")      # the place in this list is written in the pass: only add at the end
SIZE = 104             # one sign for the offer, 103 for the signature


@functools.lru_cache(maxsize=2)
def _private(secret):
    return int.from_bytes(hashlib.sha512(b"graphical-offline-key|" + secret.encode()).digest(), "big") % (phonekey.N - 1) + 1


def public(secret):
    x, y = phonekey._mul(_private(secret), phonekey.G)
    return "04" + x.to_bytes(32, "big").hex() + y.to_bytes(32, "big").hex()


def _text(dev, offer):
    return f"graphical-offline|{dev}|{offer}"


@functools.lru_cache(maxsize=256)
def make(secret, dev, offer):
    """the pass of this number for this offer (the same one each time: the random part comes from the secret, RFC 6979 style)"""
    d, m = _private(secret), _text(dev, offer).encode()
    e = int.from_bytes(hashlib.sha256(m).digest(), "big")
    k = int.from_bytes(hmac.new(d.to_bytes(32, "big"), b"k|" + m, hashlib.sha512).digest(), "big") % (phonekey.N - 1) + 1
    r = phonekey._mul(k, phonekey.G)[0] % phonekey.N
    s = pow(k, -1, phonekey.N) * (e + r * d) % phonekey.N
    v = int.from_bytes(r.to_bytes(32, "big") + s.to_bytes(32, "big"), "big")
    return ALPHA[IDS.index(offer)] + "".join(ALPHA[(v >> (5 * i)) & 31] for i in range(SIZE - 1))


@functools.lru_cache(maxsize=64)
def offer_of(dev, one, key=None):
    """the offer opened by this pass on this number, or None"""
    if len(one) != SIZE or any(c not in ALPHA for c in one) or ALPHA.index(one[0]) >= len(IDS):
        return None
    v = sum(ALPHA.index(c) << (5 * i) for i, c in enumerate(one[1:]))
    if v >> 512:
        return None
    offer = IDS[ALPHA.index(one[0])]
    return offer if phonekey.signed(key or PUBLIC, v.to_bytes(64, "big").hex(), _text(dev, offer)) else None

