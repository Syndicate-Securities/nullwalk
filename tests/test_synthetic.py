"""Synthetic markets used by the calibration checks."""
import numpy as np
import pandas as pd

from src import synthetic


def real_like(n=3000, seed=12):
    rng = np.random.default_rng(seed)
    close = 100 * np.exp(np.cumsum(rng.standard_t(4, n) * 0.007))
    high = close * np.exp(np.abs(rng.normal(0, 0.004, n)))
    low = close * np.exp(-np.abs(rng.normal(0, 0.004, n)))
    return pd.DataFrame({"High": high, "Low": low, "Close": close})


def lag1(prices):
    r = np.diff(np.log(prices["Close"].to_numpy()))
    return np.corrcoef(r[:-1], r[1:])[0, 1]


def test_markets_have_valid_bars_and_real_volatility():
    prices = real_like()
    real_sd = np.diff(np.log(prices["Close"].to_numpy())).std()
    rng = np.random.default_rng(1)
    for market in (synthetic.no_pattern(prices, rng), synthetic.trend_spells(prices, rng, 0.2),
                   synthetic.next_day_bounce(prices, rng, -0.2)):
        assert len(market) == len(prices)
        assert (market["High"] >= market["Close"] - 1e-9).all() and (market["Low"] <= market["Close"] + 1e-9).all()
        sd = np.diff(np.log(market["Close"].to_numpy())).std()
        assert abs(sd / real_sd - 1) < 0.15


def test_next_day_bounce_has_the_planted_correlation():
    prices = real_like(n=20000)
    rng = np.random.default_rng(2)
    assert abs(lag1(synthetic.next_day_bounce(prices, rng, -0.2)) + 0.2) < 0.03
    assert abs(lag1(synthetic.no_pattern(prices, rng))) < 0.03
