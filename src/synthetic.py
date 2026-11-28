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


# ---- Extended study: harder made-up markets, with opening prices -------------------------------
# None of them has a predictable direction: each day's move (split into the night before the
# open and the day after it) is a fresh surprise with the same average. They differ in how
# their turbulence behaves. Each day's high and low reach beyond the open and close by the
# same standardised amounts as a real S&P 500 day drawn at random.

OVERNIGHT_SHARE = 0.3       # share of a day's variance that arrives before the open


def bar_extensions(prices: pd.DataFrame, fit: garch.GarchFit):
    """How far real highs and lows reached beyond the open and close, in units of that day's volatility."""
    o, h, l, c = (prices[k].to_numpy() for k in ("Open", "High", "Low", "Close"))
    _, s = garch.standardised_residuals(np.log(c[1:] / c[:-1]), fit)
    up = (np.log(h[1:]) - np.log(np.maximum(o[1:], c[1:]))) / s
    down = (np.log(np.minimum(o[1:], c[1:])) - np.log(l[1:])) / s
    return np.clip(up, 0, None), np.clip(down, 0, None)


def _shocks(rng, n, kind):
    if kind == "heavy_tails":                          # Student t with 4 degrees of freedom, variance 1
        return rng.standard_t(4, size=n) / np.sqrt(2.0)
    return rng.standard_normal(n)


def harder_market(prices: pd.DataFrame, fit: garch.GarchFit, kind: str, rng: np.random.Generator) -> pd.DataFrame:
    """
    kind  "long_memory"  two-component GARCH: a slow component lasting years plus a fast one
          "jumps"        GARCH(1,1) plus sudden jumps on about 1% of days (size 4%, either way)
          "heavy_tails"  GARCH(1,1) with Student t(4) surprises
    """
    T = len(prices)
    n = T - 1
    var0 = fit.long_run_variance
    z1, z2 = _shocks(rng, n, kind), _shocks(rng, n, kind)
    sig2 = np.empty(n)
    if kind == "long_memory":
        rho, phi, a, b = 0.999, 0.02, 0.06, 0.88
        q = np.empty(n); q[0] = var0; sig2[0] = var0
        eps_prev = 0.0
        for t in range(n):
            if t > 0:
                q[t] = var0 * (1 - rho) + rho * q[t - 1] + phi * (eps_prev ** 2 - sig2[t - 1])
                q[t] = max(q[t], 0.05 * var0)
                sig2[t] = q[t] + a * (eps_prev ** 2 - q[t - 1]) + b * (sig2[t - 1] - q[t - 1])
                sig2[t] = max(sig2[t], 0.05 * var0)
            eps_prev = np.sqrt(sig2[t]) * (np.sqrt(OVERNIGHT_SHARE) * z1[t] + np.sqrt(1 - OVERNIGHT_SHARE) * z2[t])
    else:
        a, g, b = fit.alpha, fit.gamma, fit.beta
        w = var0 * (1 - a - g / 2 - b)
        sig2[0] = var0
        eps_prev = 0.0
        for t in range(n):
            if t > 0:
                sig2[t] = w + (a + g * (eps_prev < 0)) * eps_prev ** 2 + b * sig2[t - 1]
            eps_prev = np.sqrt(sig2[t]) * (np.sqrt(OVERNIGHT_SHARE) * z1[t] + np.sqrt(1 - OVERNIGHT_SHARE) * z2[t])
    sd = np.sqrt(sig2)
    night = sd * np.sqrt(OVERNIGHT_SHARE) * z1
    day = sd * np.sqrt(1 - OVERNIGHT_SHARE) * z2
    if kind == "jumps":
        hit = rng.random(n) < 0.01
        day = day + hit * rng.choice([-0.04, 0.04], size=n)
    mu = fit.mu
    up, down = bar_extensions(prices, fit)
    pick = rng.integers(0, len(up), n)
    lc = np.log(prices["Close"].iloc[0]) + np.concatenate([[0.0], np.cumsum(mu + night + day)])
    lo = np.concatenate([[np.log(prices["Open"].iloc[0])], lc[:-1] + mu / 2 + night])
    lh = np.concatenate([[np.log(prices["High"].iloc[0])], np.maximum(lo[1:], lc[1:]) + sd * up[pick]])
    ll = np.concatenate([[np.log(prices["Low"].iloc[0])], np.minimum(lo[1:], lc[1:]) - sd * down[pick]])
    return pd.DataFrame({"Open": np.exp(lo), "High": np.exp(lh), "Low": np.exp(ll), "Close": np.exp(lc)}, index=prices.index)
