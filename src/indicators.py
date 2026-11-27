"""
Technical indicators.

Every function accepts pandas DataFrames whose rows are trading days and whose
columns are price paths (column 0 can be the real index, the others simulated
paths). Working on all paths at once is what makes thousands of simulations fast.
Values that cannot be computed yet (the warm-up period) are NaN.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def sma(x: pd.DataFrame, n: int) -> pd.DataFrame:
    """Simple moving average over the last n days."""
    return x.rolling(n, min_periods=n).mean()


def ema(x: pd.DataFrame, n: int) -> pd.DataFrame:
    """Exponential moving average with span n (weight 2/(n+1) on the newest value)."""
    return x.ewm(span=n, adjust=False, min_periods=n).mean()


def wilder_mean(x: pd.DataFrame, n: int) -> pd.DataFrame:
    """
    Wilder's smoothing, as used in the original RSI.

    Row 0 of x is expected to be NaN (x comes from a day-to-day difference).
    The first average (row n) is the simple mean of rows 1..n; after that
    avg_t = avg_{t-1} + (x_t - avg_{t-1}) / n.
    """
    out = x * np.nan
    seed = x.iloc[1 : n + 1].mean()
    tail = x.iloc[n:].copy()
    tail.iloc[0] = seed
    out.iloc[n:] = tail.ewm(alpha=1.0 / n, adjust=False).mean().to_numpy()
    return out


def rsi(close: pd.DataFrame, n: int = 14) -> pd.DataFrame:
    """Relative Strength Index (Wilder), 0 to 100."""
    delta = close.diff()
    avg_gain = wilder_mean(delta.clip(lower=0.0), n)
    avg_loss = wilder_mean((-delta).clip(lower=0.0), n)
    out = 100.0 - 100.0 / (1.0 + avg_gain / avg_loss)
    out = out.where(avg_loss != 0.0, 100.0)  # no losses in the window: RSI is 100
    return out.where(avg_gain.notna())


def stoch_rsi(close: pd.DataFrame, n: int = 14, smooth: int = 3) -> pd.DataFrame:
    """Stochastic RSI: where RSI sits within its own n-day range, smoothed. 0 to 1."""
    r = rsi(close, n)
    lo = r.rolling(n, min_periods=n).min()
    hi = r.rolling(n, min_periods=n).max()
    raw = ((r - lo) / (hi - lo)).where(hi != lo)
    return raw.rolling(smooth, min_periods=smooth).mean()


def stochastic_k(high, low, close, n: int = 14, smooth: int = 3) -> pd.DataFrame:
    """Slow stochastic %K: where the close sits within the n-day high-low range, smoothed. 0 to 100."""
    hh = high.rolling(n, min_periods=n).max()
    ll = low.rolling(n, min_periods=n).min()
    fast = (100.0 * (close - ll) / (hh - ll)).where(hh != ll)
    return fast.rolling(smooth, min_periods=smooth).mean()


def williams_r(high, low, close, n: int = 14) -> pd.DataFrame:
    """Williams %R: -100 (close at the n-day low) to 0 (close at the n-day high)."""
    hh = high.rolling(n, min_periods=n).max()
    ll = low.rolling(n, min_periods=n).min()
    return (-100.0 * (hh - close) / (hh - ll)).where(hh != ll)


def ultimate_oscillator(high, low, close, short: int = 7, medium: int = 14, long: int = 28):
    """
    Ultimate Oscillator (Larry Williams), 0 to 100.

    Buying pressure BP = close - min(low, previous close)
    True range      TR = max(high, previous close) - min(low, previous close)
    UO = 100 * (4*A_short + 2*A_medium + A_long) / 7, where A_n = sum(BP, n) / sum(TR, n).
    """
    prev_close = close.shift(1)
    true_low = np.minimum(low, prev_close)
    true_high = np.maximum(high, prev_close)
    bp = close - true_low
    tr = true_high - true_low

    def average(n: int) -> pd.DataFrame:
        return bp.rolling(n, min_periods=n).sum() / tr.rolling(n, min_periods=n).sum()

    return 100.0 * (4.0 * average(short) + 2.0 * average(medium) + average(long)) / 7.0


def bollinger(close: pd.DataFrame, n: int = 20, k: float = 2.0):
    """Bollinger Bands: (lower, middle, upper), using the population standard deviation."""
    mid = sma(close, n)
    sd = close.rolling(n, min_periods=n).std(ddof=0)
    return mid - k * sd, mid, mid + k * sd


def macd(close: pd.DataFrame, fast: int = 12, slow: int = 26, signal: int = 9):
    """MACD line (fast EMA minus slow EMA) and its signal line (EMA of the MACD line)."""
    line = ema(close, fast) - ema(close, slow)
    return line, line.ewm(span=signal, adjust=False, min_periods=signal).mean()


def elder_ray(high, low, close, n: int = 13):
    """Elder-Ray: (bull power, bear power, EMA) where bull = high - EMA and bear = low - EMA."""
    e = ema(close, n)
    return high - e, low - e, e
