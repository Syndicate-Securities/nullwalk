"""
The two "no pattern" benchmarks.

shuffled_bars  Each day is described relative to the previous close (its high,
               low and close as ratios). Shuffling the order of the days keeps
               every real day's size and shape, including fat tails, but
               destroys any pattern over time.

random_walk    Daily log returns drawn from a normal distribution with the real
               mean and standard deviation. Because the real mean of log returns
               already equals mu - sigma^2/2, no separate drift correction is
               needed. Closing prices only, so it can test only rules that use
               closes.

turbulence     Calm and turbulent spells are kept, direction is random. Each
               real day's surprise is divided by the volatility a GJR-GARCH
               model expected that day; the resulting standardised days are
               put in a random order and the model is run forward, so
               volatility builds up after big moves (more after falls) and
               fades again, as in real markets.

Both shuffle or simulate only rows start..stop-1; earlier rows stay real (they
are used to warm up the indicators) and, because a product does not depend on
the order of its factors, prices after the segment are unchanged too.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src import garch


def shuffled_bars(high: pd.Series, low: pd.Series, close: pd.Series, n_paths: int,
                  rng: np.random.Generator, start: int = 1, stop: int | None = None):
    """Return (high, low, close) DataFrames with one column per shuffled path."""
    h, l, c = high.to_numpy(), low.to_numpy(), close.to_numpy()
    T = len(c)
    stop = T if stop is None else stop
    rel_c, rel_h, rel_l = c[1:] / c[:-1], h[1:] / c[:-1], l[1:] / c[:-1]

    order = np.tile(np.arange(T - 1), (n_paths, 1))           # row t uses ratio t-1
    segment = np.arange(start - 1, stop - 1)
    order[:, segment] = rng.permuted(np.tile(segment, (n_paths, 1)), axis=1)

    C = np.empty((T, n_paths))
    C[0] = c[0]
    C[1:] = c[0] * np.cumprod(rel_c[order].T, axis=0)
    H, L = np.empty_like(C), np.empty_like(C)
    H[0], L[0] = h[0], l[0]
    H[1:] = C[:-1] * rel_h[order].T
    L[1:] = C[:-1] * rel_l[order].T

    cols = pd.RangeIndex(n_paths)
    frame = lambda a: pd.DataFrame(a, index=close.index, columns=cols)
    return frame(H), frame(L), frame(C)


def random_walk(close: pd.Series, n_paths: int, rng: np.random.Generator,
                start: int = 1, stop: int | None = None) -> pd.DataFrame:
    """Return a DataFrame of closing prices, one column per simulated path."""
    c = close.to_numpy()
    T = len(c)
    stop = T if stop is None else stop
    log_ret = np.diff(np.log(c))
    seg = slice(start - 1, stop - 1)
    m, s = log_ret[seg].mean(), log_ret[seg].std(ddof=1)

    lr = np.tile(log_ret[:, None], (1, n_paths))
    lr[seg, :] = rng.normal(m, s, size=(stop - start, n_paths))
    C = np.empty((T, n_paths))
    C[0] = c[0]
    C[1:] = c[0] * np.exp(np.cumsum(lr, axis=0))
    return pd.DataFrame(C, index=close.index, columns=pd.RangeIndex(n_paths))


def turbulence(high: pd.Series, low: pd.Series, close: pd.Series, n_paths: int,
               rng: np.random.Generator, fit: garch.GarchFit, start: int = 1, stop: int | None = None):
    """
    Return (high, low, close) DataFrames with one column per simulated path.

    Rows start..stop-1 are simulated. Earlier rows stay real; later rows repeat
    the real day-to-day moves from the simulated level.
    """
    h, l, c = high.to_numpy(), low.to_numpy(), close.to_numpy()
    T = len(c)
    stop = T if stop is None else stop
    n = stop - start
    lc, lh, ll = np.log(c[1:] / c[:-1]), np.log(h[1:] / c[:-1]), np.log(l[1:] / c[:-1])  # row t uses t-1
    seg = slice(start - 1, stop - 1)

    z, s = garch.standardised_residuals(lc[seg], fit)
    zh, zl = (lh[seg] - fit.mu) / s, (ll[seg] - fit.mu) / s
    m, k = z.mean(), z.std()                 # shift and scale whole days so the shocks have
    z, zh, zl = (z - m) / k, (zh - m) / k, (zl - m) / k  # mean 0 and variance 1

    order = rng.permuted(np.tile(np.arange(n), (n_paths, 1)), axis=1).T   # days x paths
    r, vol = garch.simulate(fit, z[order])

    LC, LH, LL = (np.empty((T, n_paths)) for _ in range(3))
    LC[:start] = np.log(c[:start])[:, None]
    LH[:start] = np.log(h[:start])[:, None]
    LL[:start] = np.log(l[:start])[:, None]
    LC[start:stop] = LC[start - 1] + np.cumsum(r, axis=0)
    prev = LC[start - 1:stop - 1]
    LH[start:stop] = prev + fit.mu + vol * zh[order]
    LL[start:stop] = prev + fit.mu + vol * zl[order]
    if stop < T:
        LC[stop:] = LC[stop - 1] + np.cumsum(lc[stop - 1:])[:, None]
        prev = LC[stop - 1:T - 1]
        LH[stop:] = prev + lh[stop - 1:][:, None]
        LL[stop:] = prev + ll[stop - 1:][:, None]

    cols = pd.RangeIndex(n_paths)
    frame = lambda a: pd.DataFrame(np.exp(a), index=close.index, columns=cols)
    return frame(LH), frame(LL), frame(LC)
