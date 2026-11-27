"""Each fast indicator is checked against a slow, line-by-line reference version."""
import numpy as np
import pandas as pd

from src import indicators as ind


def random_ohlc(n=300, paths=3, seed=1):
    rng = np.random.default_rng(seed)
    close = 100 * np.exp(np.cumsum(rng.normal(0, 0.01, (n, paths)), axis=0))
    high = close * (1 + np.abs(rng.normal(0, 0.005, (n, paths))))
    low = close * (1 - np.abs(rng.normal(0, 0.005, (n, paths))))
    f = lambda a: pd.DataFrame(a)
    return f(high), f(low), f(close)


def reference_rsi(c, n):
    out = [np.nan] * len(c)
    gains = [max(c[i] - c[i - 1], 0.0) for i in range(1, len(c))]
    losses = [max(c[i - 1] - c[i], 0.0) for i in range(1, len(c))]
    avg_g, avg_l = sum(gains[:n]) / n, sum(losses[:n]) / n
    for t in range(n, len(c)):
        if t > n:
            avg_g = (avg_g * (n - 1) + gains[t - 1]) / n
            avg_l = (avg_l * (n - 1) + losses[t - 1]) / n
        out[t] = 100.0 if avg_l == 0 else 100 - 100 / (1 + avg_g / avg_l)
    return np.array(out)


def reference_uo(h, l, c):
    T = len(c)
    bp = [np.nan] + [c[t] - min(l[t], c[t - 1]) for t in range(1, T)]
    tr = [np.nan] + [max(h[t], c[t - 1]) - min(l[t], c[t - 1]) for t in range(1, T)]
    out = np.full(T, np.nan)
    for t in range(28, T):
        a = lambda n: sum(bp[t - n + 1 : t + 1]) / sum(tr[t - n + 1 : t + 1])
        out[t] = 100 * (4 * a(7) + 2 * a(14) + a(28)) / 7
    return out


def reference_stochastic_k(h, l, c, n, smooth=3):
    T = len(c)
    fast = np.full(T, np.nan)
    for t in range(n - 1, T):
        hh, ll = max(h[t - n + 1 : t + 1]), min(l[t - n + 1 : t + 1])
        fast[t] = 100 * (c[t] - ll) / (hh - ll)
    out = np.full(T, np.nan)
    for t in range(n - 1 + smooth - 1, T):
        out[t] = fast[t - smooth + 1 : t + 1].mean()
    return out


def test_rsi_matches_reference():
    _, _, c = random_ohlc()
    for n in (9, 14, 21):
        fast = ind.rsi(c, n)
        for col in c.columns:
            np.testing.assert_allclose(fast[col].to_numpy(), reference_rsi(c[col].to_numpy(), n),
                                       rtol=1e-10, equal_nan=True)


def test_rsi_is_100_when_prices_only_rise():
    c = pd.DataFrame({0: np.arange(1.0, 50.0)})
    assert (ind.rsi(c, 14).iloc[14:, 0] == 100).all()


def test_ultimate_oscillator_matches_reference():
    h, l, c = random_ohlc()
    fast = ind.ultimate_oscillator(h, l, c)
    for col in c.columns:
        ref = reference_uo(h[col].to_numpy(), l[col].to_numpy(), c[col].to_numpy())
        np.testing.assert_allclose(fast[col].to_numpy(), ref, rtol=1e-10, equal_nan=True)


def test_stochastic_k_matches_reference():
    h, l, c = random_ohlc()
    for n in (9, 14):
        fast = ind.stochastic_k(h, l, c, n)
        for col in c.columns:
            ref = reference_stochastic_k(h[col].to_numpy(), l[col].to_numpy(), c[col].to_numpy(), n)
            np.testing.assert_allclose(fast[col].to_numpy(), ref, rtol=1e-10, equal_nan=True)


def test_williams_r_range():
    h, l, c = random_ohlc()
    w = ind.williams_r(h, l, c, 14).stack()
    assert w.min() >= -100 - 1e-9 and w.max() <= 1e-9


def test_ema_recursion():
    _, _, c = random_ohlc(paths=1)
    e = ind.ema(c, 10)[0].to_numpy()
    x, a = c[0].to_numpy(), 2 / 11
    ref = np.empty(len(x)); ref[0] = x[0]
    for t in range(1, len(x)):
        ref[t] = a * x[t] + (1 - a) * ref[t - 1]
    np.testing.assert_allclose(e[9:], ref[9:], rtol=1e-12)
    assert np.isnan(e[:9]).all()


def test_bollinger_bands():
    _, _, c = random_ohlc(paths=1)
    lower, mid, upper = ind.bollinger(c, 20, 2.0)
    window = c[0].to_numpy()[100:120]
    assert np.isclose(mid[0].iloc[119], window.mean())
    assert np.isclose(upper[0].iloc[119] - mid[0].iloc[119], 2 * window.std(ddof=0))
