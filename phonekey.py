"""The phone proves that it is the activated one (activation.py).

Before 2026-12-23 the phone's number and code were two texts: copied to another phone they opened the app there too.
Now the phone makes a key pair (ECDSA P-256, WebCrypto, private key NOT extractable: the browser signs with it but never
shows it). The number is computed here from the public key, and at each opening the phone signs a new random question.
A copied number and code are worth nothing without the key. No database: everything is checked by calculation.

Only the verification is here (public data, nothing secret), so no extra package is needed on the server or offline."""
import hashlib

ALPHA = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"
P = 0xFFFFFFFF00000001000000000000000000000000FFFFFFFFFFFFFFFFFFFFFFFF
N = 0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551
B = 0x5AC635D8AA3A93E7B3EBBD55769886BC651D06B0CC53B0F63BCE3C3E27D2604B
G = (0x6B17D1F2E12C4247F8BCE6E563A440F277037D812DEB33A0F4A13945D898C296,
     0x4FE342E2FE1A7F9B8EE7EB4A7C0F9E162BCE33576B315ECECBB6406837BF51F5)


def _add(p, q):
    if p is None:
        return q
    if q is None:
        return p
    if p[0] == q[0]:
        if (p[1] + q[1]) % P == 0:
            return None
        k = (3 * p[0] * p[0] - 3) * pow(2 * p[1], -1, P) % P
    else:
        k = (q[1] - p[1]) * pow(q[0] - p[0], -1, P) % P
    x = (k * k - p[0] - q[0]) % P
    return x, (k * (p[0] - x) - p[1]) % P


def _mul(k, p):
    r = None
    while k:
        if k & 1:
            r = _add(r, p)
        p = _add(p, p)
        k >>= 1
    return r


def _point(pub):
    """hex of 04 | x | y  ->  (x, y), or None when it is not a point of the curve"""
    try:
        raw = bytes.fromhex(pub)
    except (TypeError, ValueError):
        return None
    if len(raw) != 65 or raw[0] != 4:
        return None
    x, y = int.from_bytes(raw[1:33], "big"), int.from_bytes(raw[33:], "big")
    if x >= P or y >= P or (y * y - x * x * x + 3 * x - B) % P:
        return None
    return x, y


def signed(pub, sig, message):
    """sig (hex of r | s, as WebCrypto writes it) is the signature of message (SHA-256) by the owner of pub"""
    q = _point(pub)
    try:
        raw = bytes.fromhex(sig)
    except (TypeError, ValueError):
        return False
    if q is None or len(raw) != 64:
        return False
    r, s = int.from_bytes(raw[:32], "big"), int.from_bytes(raw[32:], "big")
    if not (0 < r < N and 0 < s < N):
        return False
    e, w = int.from_bytes(hashlib.sha256(message.encode()).digest(), "big"), pow(s, -1, N)
    pt = _add(_mul(e * w % N, G), _mul(r * w % N, q))
    return pt is not None and pt[0] % N == r


def _check(seven):
    return ALPHA[hashlib.sha256(("graphical-number|" + seven).encode()).digest()[0] & 31]


def _slow(key, salt, n):
    """PBKDF2-HMAC-SHA256, first block; written out for the Python of the browser, which has no OpenSSL"""
    if hasattr(hashlib, "pbkdf2_hmac"):
        return hashlib.pbkdf2_hmac("sha256", key, salt, n)
    if len(key) > 64:
        key = hashlib.sha256(key).digest()
    key = key.ljust(64, b"\0")
    inner, outer = hashlib.sha256(bytes(b ^ 0x36 for b in key)), hashlib.sha256(bytes(b ^ 0x5C for b in key))

    def mac(m):
        i, o = inner.copy(), outer.copy()
        i.update(m)
        o.update(i.digest())
        return o.digest()
    u = mac(salt + b"\0\0\0\1")
    t = int.from_bytes(u, "big")
    for _ in range(n - 1):
        u = mac(u)
        t ^= int.from_bytes(u, "big")
    return t.to_bytes(32, "big")


def number(pub):
    """The 8 characters shown to the pupil: 7 from the key (slow hash: looking for a key with a given number is too long),
    the last one tells such a number from the old random ones."""
    h = int.from_bytes(_slow(bytes.fromhex(pub), b"graphical-number", 60000)[:5], "big")
    seven = "".join(ALPHA[(h >> (5 * i)) & 31] for i in range(7))
    return seven + _check(seven)


def from_key(dev):
    """True for a number made by number(): it needs its key (an old random number passes by chance once in 32)"""
    return len(dev) == 8 and _check(dev[:7]) == dev[7]
