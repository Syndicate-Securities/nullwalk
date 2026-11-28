"""
Pooled test: all 16 markets at once (DECISIONS.md, "Extended study").

Every market is put on one shared calendar (a day a market was closed is a
flat day for it). The statistic is the best rule by its average Sharpe ratio
across the markets. The patternless markets are made jointly, so links
between markets survive: shuffled days and turbulence kept use the same new
order of days for every market, and the wild bootstrap flips the same days in
every market. Asia-Pacific markets react to the US a day later, so for them
the pairing is shifted by one day: their day t+1 travels with day t elsewhere.

Run through scripts/run_extended.py pooled.
"""
from __future__ import annotations

import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import config  # noqa: E402
from src import engine, garch  # noqa: E402
from src.data import load_prices  # noqa: E402

OUT = ROOT / "results" / "extended" / "tables" / "pooled"
BLOCK = 100
POOLED_INDEX = 99
NULLS = ("turbulence", "shuffle", "wild")
LAG = {t: 1 for t in ("^KS11", "^STI", "^HSI", "^N225", "^AXJO", "000001.SS", "^NSEI", "^TWII")}
_cache: dict = {}


def markets():
    """Shared calendar, each market's prices on it, and its closed days."""
    if "m" in _cache:
        return _cache["m"]
    tickers = list(config.ALL_INDICES.values())
    px = {t: load_prices(t, "main") for t in tickers}
    dates = px[tickers[0]].index
    for t in tickers[1:]:
        dates = dates.union(px[t].index)
    data, closed = {}, {}
    for t in tickers:
        df = px[t].reindex(dates)
        shut = df["Close"].isna().to_numpy()
        c = df["Close"].ffill().bfill()
        o, h, l = (df[k].where(~shut, c) for k in ("Open", "High", "Low"))
        data[t] = tuple(x.to_numpy(dtype="float64") for x in (o, h, l, c))
        closed[t] = shut
    _cache["m"] = (tickers, dates, data, closed)
    return _cache["m"]


def turbulence_parts(t: str):
    """Each market's volatility model (fitted on its own trading days) and standardised days on the shared calendar."""
    key = "tp" + t
    if key in _cache:
        return _cache[key]
    tickers, dates, data, closed = markets()
    o, h, l, c = data[t]
    shut = closed[t][1:]
    lc, lh, ll, lo = (np.log(x[1:] / c[:-1]) for x in (c, h, l, o))
    fit = garch.fit(lc[~shut])
    z_open, s_open = garch.standardised_residuals(lc[~shut], fit)
    Z = np.zeros((4, len(lc)))
    for k, x in enumerate((lc, lh, ll, lo)):
        Z[k, ~shut] = z_open if k == 0 else (x[~shut] - fit.mu) / s_open
    m, sd = z_open.mean(), z_open.std()
    Z[:, ~shut] = (Z[:, ~shut] - m) / sd
    _cache[key] = (fit, Z, shut)
    return _cache[key]


def _turbulence(t, o, h, l, c, take):
    """Turbulence kept, on the shared calendar, with the days put in the order `take` (T-1, paths)."""
    fit, Z, shut = turbulence_parts(t)
    r, vol = garch.simulate(fit, Z[0][take])
    flat = shut[take]
    r[flat] = 0.0                                     # a closed day stays a flat day wherever it lands
    P = take.shape[1]
    LC = np.empty((len(c), P)); LC[0] = np.log(c[0])
    LC[1:] = LC[0] + np.cumsum(r, axis=0)
    prev = LC[:-1]
    out = []
    for k, x0 in ((3, o[0]), (1, h[0]), (2, l[0])):
        A = np.empty_like(LC); A[0] = np.log(x0)
        A[1:] = np.where(flat, prev, prev + fit.mu + vol * Z[k][take])
        out.append(A)
    LO, LH, LL = out
    LH = np.maximum(LH, np.maximum(LO, LC))           # keep every bar valid
    LL = np.minimum(LL, np.minimum(LO, LC))
    return np.exp(LO), np.exp(LH), np.exp(LL), np.exp(LC)


def _rebuild(o, h, l, c, take):
    """Rebuild prices from relative day bars picked by `take` (T-1, paths)."""
    rel_c, rel_h, rel_l, rel_o = c[1:] / c[:-1], h[1:] / c[:-1], l[1:] / c[:-1], o[1:] / c[:-1]
    P = take.shape[1]
    C = np.empty((len(c), P)); C[0] = c[0]
    C[1:] = c[0] * np.cumprod(rel_c[take], axis=0)
    H, L, O = np.empty_like(C), np.empty_like(C), np.empty_like(C)
    H[0], L[0], O[0] = h[0], l[0], o[0]
    H[1:] = C[:-1] * rel_h[take]
    L[1:] = C[:-1] * rel_l[take]
    O[1:] = C[:-1] * rel_o[take]
    return O, H, L, C


def _wild(o, h, l, c, flip, shut):
    lc, lh, ll, lo = (np.log(x[1:] / c[:-1]) for x in (c, h, l, o))
    open_day = ~shut[1:]
    mu = lc[open_day].mean()
    f = flip & open_day[:, None]                     # a closed (flat) day stays flat
    rc = np.where(f, 2 * mu - lc[:, None], lc[:, None])
    ro = np.where(f, 2 * mu - lo[:, None], lo[:, None])
    rh = np.where(f, 2 * mu - ll[:, None], lh[:, None])
    rl = np.where(f, 2 * mu - lh[:, None], ll[:, None])
    LC = np.empty((len(c), flip.shape[1])); LC[0] = np.log(c[0])
    LC[1:] = LC[0] + np.cumsum(rc, axis=0)
    out = [None, None, None, np.exp(LC)]
    for k, (x0, r) in enumerate(((o[0], ro), (h[0], rh), (l[0], rl))):
        A = np.empty_like(LC); A[0] = np.log(x0); A[1:] = LC[:-1] + r
        out[k] = np.exp(A)
    return tuple(out)


def score_block(null: str, block: int | None, n: int) -> tuple[int | None, np.ndarray]:
    """Sharpe ratios (paths, markets, rules) at the main cost; block None scores the real markets."""
    tickers, dates, data, closed = markets()
    rules = engine.all_rules_extended()
    T, W = len(dates), config.WARMUP_DAYS
    rows = slice(W, T)
    if block is not None:
        rng = np.random.default_rng([config.RANDOM_SEED, POOLED_INDEX, engine.BENCH_IDS[null], 0, block])
        if null in ("shuffle", "turbulence"):
            take = rng.permuted(np.tile(np.arange(T - 1), (n, 1)), axis=1).T
        elif null == "wild":
            flip = rng.integers(0, 2, size=(T - 1, n)).astype(bool)
        else:
            raise ValueError(null)
    out = np.full((1 if block is None else n, len(tickers), len(rules)), np.nan, dtype="float32")
    cols = pd.RangeIndex(out.shape[0])
    for m, t in enumerate(tickers):
        o, h, l, c = data[t]
        lag = LAG.get(t, 0)
        if block is None:
            arrays = tuple(x[:, None] for x in (o, h, l, c))
        elif null == "shuffle":
            arrays = _rebuild(o, h, l, c, (take + lag) % (T - 1))
        elif null == "turbulence":
            arrays = _turbulence(t, o, h, l, c, (take + lag) % (T - 1))
        else:
            arrays = _wild(o, h, l, c, np.roll(flip, lag, axis=0), closed[t])
        frames = [pd.DataFrame(a, index=dates, columns=cols) for a in arrays]
        avail = engine.available(rules, t, null)
        use = [r for r, a in zip(rules, avail) if a]
        s, _ = engine.score(use, *frames, rows, None, long_short=False)
        out[:, m, [i for i, a in enumerate(avail) if a]] = s[engine.MAIN]
    return block, out


def run_pooled(n_sims: int, workers: int, listing: bool = False) -> None:
    tickers, dates, data, closed = markets()
    keys = [r.key for r in engine.all_rules_extended()]
    for null in NULLS:
        path = OUT / f"{null}.npz"
        if path.exists():
            with np.load(path) as z:
                if json.loads(str(z["meta"]))["n_sims"] == n_sims:
                    print(f"pooled {null}: done", flush=True)
                    continue
        blocks = [(b, min(BLOCK, n_sims - b * BLOCK)) for b in range((n_sims + BLOCK - 1) // BLOCK)]
        if listing:
            print(f"pooled {null}: {len(blocks)} blocks to run")
            continue
        t0 = time.time()
        parts = {}
        with ProcessPoolExecutor(max_workers=workers) as pool:
            futs = [pool.submit(score_block, null, None, 1)] + [pool.submit(score_block, null, b, n) for b, n in blocks]
            for i, f in enumerate(as_completed(futs), 1):
                b, arr = f.result()
                parts[b] = arr
                print(f"  pooled {null} block {i}/{len(futs)} ({(time.time() - t0) / 60:.1f} min)", flush=True)
        per_market = np.concatenate([parts[None]] + [parts[b] for b, _ in blocks], axis=0)
        avg = np.nanmean(per_market, axis=1).astype("float32")
        meta = {"n_sims": n_sims, "null": null, "tickers": tickers, "keys": keys,
                "days_on_shared_calendar": int(len(dates)), "first": str(dates[0].date()), "last": str(dates[-1].date()),
                "flat_day_share": {t: round(float(closed[t].mean()), 4) for t in tickers}, "lag_one_day": sorted(LAG),
                "seed": f"[{config.RANDOM_SEED}, {POOLED_INDEX}, {engine.BENCH_IDS[null]}, 0, block]"}
        OUT.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp.npz")
        np.savez_compressed(tmp, avg=avg, per_market=per_market, meta=np.array(json.dumps(meta)))
        os.replace(tmp, path)
        print(f"pooled {null}: saved ({(time.time() - t0) / 60:.1f} min)", flush=True)
