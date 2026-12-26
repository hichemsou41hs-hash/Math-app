"""The two functions of scipy that the app used, written with numpy alone (2026-12-25): the Android version without internet
has no scipy. tests/test_numerics.py compares them with scipy when it is there."""
import numpy as np


def find_peaks(x, prominence=0.0):
    """Indices of the local maxima of x (middle of a flat top) that stand out by at least `prominence`; -> (indices, {})"""
    x = np.asarray(x, dtype=float)
    n, out, i = len(x), [], 1
    while i < n - 1:
        if x[i - 1] < x[i]:
            j = i
            while j < n - 1 and x[j + 1] == x[i]:
                j += 1
            if j < n - 1 and x[j + 1] < x[i]:
                p = (i + j) // 2
                if x[p] - max(_base(x, p, -1), _base(x, p, 1)) >= prominence:
                    out.append(p)
            i = j
        i += 1
    return np.array(out, dtype=int), {}


def _base(x, p, step):
    """lowest value from the peak p to the first higher point on this side (or a hole in the curve)"""
    side = x[p::-1] if step < 0 else x[p:]
    higher = np.nonzero(~(side <= x[p]))[0]
    return side[:higher[0]].min() if len(higher) else side.min()


def brentq(f, a, b, xtol=2e-12, maxiter=100):
    """Zero of f between a and b, where f changes sign (Brent's method)"""
    fa, fb = f(a), f(b)
    if fa == 0:
        return a
    if fb == 0:
        return b
    if not fa * fb < 0:
        raise ValueError("f(a) and f(b) must have different signs")
    if abs(fa) < abs(fb):
        a, b, fa, fb = b, a, fb, fa
    c, fc, d, slow = a, fa, a, True
    for _ in range(maxiter):
        if fa != fc and fb != fc:
            s = a * fb * fc / ((fa - fb) * (fa - fc)) + b * fa * fc / ((fb - fa) * (fb - fc)) + c * fa * fb / ((fc - fa) * (fc - fb))
        else:
            s = b - fb * (b - a) / (fb - fa)
        lo, hi = sorted(((3 * a + b) / 4, b))
        gap = abs(b - c) if slow else abs(c - d)
        if not lo < s < hi or abs(s - b) >= gap / 2 or gap < xtol:
            s, slow = (a + b) / 2, True
        else:
            slow = False
        fs = f(s)
        d, c, fc = c, b, fb
        if fa * fs < 0:
            b, fb = s, fs
        else:
            a, fa = s, fs
        if abs(fa) < abs(fb):
            a, b, fa, fb = b, a, fb, fa
        if fb == 0 or abs(b - a) <= xtol + 9e-16 * abs(b):
            return b
    return b
