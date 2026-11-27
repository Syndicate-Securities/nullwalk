"""
Synthetic markets for the calibration checks, built from a real index's days.

Each real day is kept as a shape: its close-to-close log return, and how far
its high and low were from its close. A synthetic market strings such days
together in a chosen way, so it has the real fat tails and daily ranges, plus
exactly the pattern we put in (or none).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src import garch, nulls


def day_shapes(prices: pd.DataFrame):
    h, l, c = (prices[k].to_numpy() for k in ("High", "Low", "Close"))
    log_ret = np.log(c[1:] / c[:-1])
    return log_ret, np.log(h[1:] / c[1:]), np.log(l[1:] / c[1:])


def assemble(prices: pd.DataFrame, log_ret: np.ndarray, gap_high: np.ndarray, gap_low: np.ndarray) -> pd.DataFrame:
    """Prices from day-by-day log returns and each day's high and low relative to its close."""
    c0 = prices["Close"].iloc[0]
    log_close = np.log(c0) + np.concatenate([[0.0], np.cumsum(log_ret)])
    high = np.exp(np.concatenate([[log_close[0]], log_close[1:] + gap_high]))
    low = np.exp(np.concatenate([[log_close[0]], log_close[1:] + gap_low]))
    return pd.DataFrame({"High": high, "Low": low, "Close": np.exp(log_close)}, index=prices.index)


def _draw(prices, rng):
    r, gh, gl = day_shapes(prices)
    pick = rng.integers(0, len(r), len(r))
    return r, r[pick], gh[pick], gl[pick]


def no_pattern(prices: pd.DataFrame, rng: np.random.Generator) -> pd.DataFrame:
    """Real days drawn at random with replacement: no pattern, no turbulent spells."""
    _, r, gh, gl = _draw(prices, rng)
    return assemble(prices, r, gh, gl)


def trend_spells(prices: pd.DataFrame, rng: np.random.Generator, drift_sd_per_year: float,
                 persistence: float = 0.99) -> pd.DataFrame:
    """
    The expected return wanders slowly: m(t) = persistence * m(t-1) + noise, with
    standard deviation drift_sd_per_year / 252 a day. Total daily variance is unchanged.
    """
    real, r, gh, gl = _draw(prices, rng)
    mu, var = real.mean(), real.var()
    sd = drift_sd_per_year / 252.0
    share = sd * sd / var
    m = np.empty(len(r))
    m[0] = rng.normal(0.0, sd)
    shocks = rng.normal(0.0, sd * np.sqrt(1 - persistence ** 2), len(r))
    for t in range(1, len(r)):
        m[t] = persistence * m[t - 1] + shocks[t]
    return assemble(prices, mu + m + np.sqrt(1 - share) * (r - mu), gh, gl)


def next_day_bounce(prices: pd.DataFrame, rng: np.random.Generator, rho: float) -> pd.DataFrame:
    """Day-to-day correlation rho (negative: moves partly reverse the next day). Variance unchanged."""
    real, r, gh, gl = _draw(prices, rng)
    mu = real.mean()
    e = (r - mu) * np.sqrt(1 - rho ** 2)
    x = np.empty(len(r))
    x[0] = r[0] - mu
    for t in range(1, len(r)):
        x[t] = rho * x[t - 1] + e[t]
    return assemble(prices, mu + x, gh, gl)


def turbulent(prices: pd.DataFrame, rng: np.random.Generator, fit: garch.GarchFit) -> pd.DataFrame:
    """Turbulent spells as in the real index, but no predictable direction."""
    H, L, C = nulls.turbulence(prices["High"], prices["Low"], prices["Close"], 1, rng, fit)
    return pd.DataFrame({"High": H[0], "Low": L[0], "Close": C[0]}, index=prices.index)
