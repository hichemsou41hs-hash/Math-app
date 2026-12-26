"""numerics.py against scipy (skipped where scipy is absent)"""
import math, random
import numpy as np, pytest
import numerics
signal, optimize = pytest.importorskip("scipy.signal"), pytest.importorskip("scipy.optimize")


def test_find_peaks():
    R = np.random.default_rng(1)
    for k in range(600):
        n = int(R.integers(3, 160))
        x = [R.normal(size=n), np.cumsum(R.normal(size=n)), np.round(R.normal(size=n)), np.sin(np.linspace(0, R.uniform(1, 30), n))][k % 4]
        for s in (x, -x):
            assert numerics.find_peaks(s, prominence=0.02)[0].tolist() == signal.find_peaks(s, prominence=0.02)[0].tolist()


def test_brentq():
    R = random.Random(1)
    for f in (math.sin, lambda t: t ** 3 - 2, lambda t: math.exp(t) - 5, lambda t: t * math.exp(-t) - .1, lambda t: math.atan(50 * (t - .3))):
        for _ in range(200):
            a = R.uniform(-3, 3); b = a + R.uniform(.01, 4)
            if f(a) * f(b) < 0:
                r = numerics.brentq(f, a, b, xtol=1e-12)
                assert abs(r - optimize.brentq(f, a, b, xtol=1e-12)) < 1e-9 or abs(f(r)) < 1e-14
    with pytest.raises(ValueError):
        numerics.brentq(math.cos, -.1, .1)
