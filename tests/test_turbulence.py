"""The GJR-GARCH fit and the turbulence-kept benchmark."""
import numpy as np
import pandas as pd

from src import garch, nulls

TRUE = garch.GarchFit(mu=0.0004, omega=1e-4 * (1 - 0.03 - 0.05 - 0.90), alpha=0.03, gamma=0.10, beta=0.90, loglik=0.0)


def garch_market(n=2500, seed=7):
    """A market with turbulent spells but no predictable direction."""
    rng = np.random.default_rng(seed)
    r, s = garch.simulate(TRUE, rng.standard_normal((n, 1)))
    r, s = r[:, 0], s[:, 0]
    close = 100 * np.exp(np.concatenate([[0.0], np.cumsum(r)]))
    width = np.abs(rng.normal(0, 0.5, (2, n))) * s          # intraday range grows with volatility
    prev = close[:-1]
    high = np.concatenate([[close[0]], np.maximum(prev, close[1:]) * np.exp(width[0])])
    low = np.concatenate([[close[0]], np.minimum(prev, close[1:]) * np.exp(-width[1])])
    idx = pd.RangeIndex(n + 1)
    return pd.Series(high, idx), pd.Series(low, idx), pd.Series(close, idx)


def squared_return_autocorrelation(close: pd.DataFrame, lags=range(1, 6)) -> float:
    r2 = np.log(close).diff().iloc[1:] ** 2
    r2 = (r2 - r2.mean()) / r2.std()
    return float(np.mean([(r2 * r2.shift(k)).mean().mean() for k in lags]))


def test_fit_recovers_known_parameters():
    _, _, c = garch_market(n=5000, seed=11)
    f = garch.fit(np.diff(np.log(c.to_numpy())))
    assert abs(f.alpha - TRUE.alpha) < 0.03
    assert abs(f.gamma - TRUE.gamma) < 0.05
    assert abs(f.beta - TRUE.beta) < 0.04
    assert f.persistence < garch.MAX_PERSISTENCE


def test_turbulence_keeps_volatility_clusters_and_shuffling_does_not():
    h, l, c = garch_market()
    f = garch.fit(np.diff(np.log(c.to_numpy())))
    rng = np.random.default_rng(8)
    _, _, C_turb = nulls.turbulence(h, l, c, 40, rng, f)
    _, _, C_shuf = nulls.shuffled_bars(h, l, c, 40, rng)
    real = squared_return_autocorrelation(c.to_frame())
    turb = squared_return_autocorrelation(C_turb)
    shuf = squared_return_autocorrelation(C_shuf)
    assert real > 0.05 and turb > 0.05
    assert abs(shuf) < 0.01


def test_turbulence_paths_are_valid_and_realistic():
    h, l, c = garch_market()
    f = garch.fit(np.diff(np.log(c.to_numpy())))
    H, L, C = nulls.turbulence(h, l, c, 40, np.random.default_rng(9), f)
    assert (H.to_numpy() >= C.to_numpy() - 1e-9).all() and (L.to_numpy() <= C.to_numpy() + 1e-9).all()
    real_vol = np.log(c).diff().std()
    sim_vol = np.log(C).diff().std().median()
    assert abs(sim_vol / real_vol - 1) < 0.2


def test_turbulence_segment_leaves_other_rows_real():
    h, l, c = garch_market(n=600)
    f = garch.fit(np.diff(np.log(c.to_numpy()))[199:399])
    H, L, C = nulls.turbulence(h, l, c, 10, np.random.default_rng(10), f, start=200, stop=400)
    real = np.tile(c.to_numpy()[:200, None], (1, 10))
    np.testing.assert_allclose(C.iloc[:200].to_numpy(), real)
    ratios = (C / C.shift(1)).iloc[400:].to_numpy()
    np.testing.assert_allclose(ratios, np.tile((c / c.shift(1)).iloc[400:].to_numpy()[:, None], (1, 10)))
    assert not np.allclose(C.iloc[200:400].to_numpy(), np.tile(c.to_numpy()[200:400, None], (1, 10)))
