"""Load the frozen price data, checking each file against its recorded fingerprint."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

import config

ROOT = Path(__file__).resolve().parents[1]


def manifest() -> dict:
    path = ROOT / "data" / "manifests" / f"{config.window_label()}.json"
    return json.loads(path.read_text(encoding="utf-8"))


def load_index(ticker: str, verify: bool = True) -> pd.DataFrame:
    """Daily High, Low and Close for one index, as a DataFrame indexed by date."""
    entry = manifest()["indices"][ticker]
    path = ROOT / entry["file"]
    if verify:
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != entry["sha256"]:
            raise ValueError(
                f"{path.name} does not match its recorded fingerprint: the frozen data has changed."
            )
    df = pd.read_csv(path, index_col=0, parse_dates=True)
    return df[["High", "Low", "Close"]].astype("float64")


# ---- Extended study -------------------------------------------------------------------------------

def _manifest(name: str) -> dict:
    return json.loads((ROOT / "data" / "manifests" / f"{name}.json").read_text(encoding="utf-8"))


def _read_verified(entry: dict, verify: bool) -> pd.DataFrame:
    path = ROOT / entry["file"]
    if verify and hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
        raise ValueError(f"{path.name} does not match its recorded fingerprint: the frozen data has changed.")
    return pd.read_csv(path, index_col=0, parse_dates=True)


def load_prices(ticker: str, window: str = "main", kind: str = "index", verify: bool = True) -> pd.DataFrame:
    """
    Daily Open, High, Low and Close.

    window  "main" (2016-2026) or "long" (since 1996)
    kind    "index" (index prices) or "etf" (the tracking ETF, adjusted for dividends; main window only)
    """
    if kind == "etf":
        entry = _manifest(config.etf_window_label())["etfs"][ticker]
    else:
        label = config.window_label() if window == "main" else config.long_window_label()
        entry = _manifest(label)["indices"][ticker]
    df = _read_verified(entry, verify)[["Open", "High", "Low", "Close"]].astype("float64")
    df = df[(df > 0).all(axis=1)]                     # drop days with missing or impossible prices
    if kind == "etf":
        df = df.drop(etf_bad_prints(ticker, df))
    return df


BAD_PRINT = 0.20       # an ETF day that moves 20 points away from its index, then snaps back
ETF_MIN_CORRELATION = 0.95


def etf_bad_prints(ticker: str, etf: pd.DataFrame | None = None) -> pd.DatetimeIndex:
    """
    Days on which the ETF's price is plainly wrong (DECISIONS.md, data notes of 27 Nov 2026):
    a run of days that starts with a move at least 20 points away from the index's move and
    ends, within 10 trading days, with a move at least 20 points away in the other direction.
    Such a run is a mis-scaled price (for example a split recorded on the wrong day).
    """
    if etf is None:
        entry = _manifest(config.etf_window_label())["etfs"][ticker]
        etf = _read_verified(entry, True)[["Open", "High", "Low", "Close"]].astype("float64")
        etf = etf[(etf > 0).all(axis=1)]
    idx = load_prices(ticker, "main", "index")["Close"]
    c = etf["Close"]
    common = c.index.intersection(idx.index)
    d = (c[common].pct_change() - idx[common].pct_change()).fillna(0.0)
    days, bad, i = d.index, [], 1
    while i < len(d):
        if abs(d.iloc[i]) > BAD_PRINT:
            for j in range(i + 1, min(i + 11, len(d))):
                if abs(d.iloc[j]) > BAD_PRINT and np.sign(d.iloc[j]) != np.sign(d.iloc[i]):
                    bad += list(days[i:j])
                    i = j
                    break
        i += 1
    return pd.DatetimeIndex(bad)


def etf_quality(ticker: str) -> dict:
    """Bad-print days removed, and how closely the cleaned ETF's daily moves follow the index."""
    etf = load_prices(ticker, "main", "etf")["Close"]
    idx = load_prices(ticker, "main", "index")["Close"]
    common = etf.index.intersection(idx.index)
    corr = float(etf[common].pct_change().corr(idx[common].pct_change()))
    bad = etf_bad_prints(ticker)
    return {"bad_print_days": [str(x.date()) for x in bad], "correlation": round(corr, 4),
            "usable": bool(corr >= ETF_MIN_CORRELATION)}


def opens_usable(ticker: str) -> bool:
    """False when most opens just repeat the previous close (then open-based tactics are left out)."""
    df = load_prices(ticker, "main", "index")
    same = (df["Open"] / df["Close"].shift(1) - 1).abs() < 1e-4
    return bool(same.mean() <= 0.5)


def load_cash(ticker: str, dates: pd.DatetimeIndex) -> np.ndarray:
    """Daily return of cash in the index's currency, from its 3-month interest rate (annual percent)."""
    rates = _manifest("rates")
    series = rates["chosen"][ticker]["series"]
    df = _read_verified(rates["series"][series], verify=True)
    annual = df.iloc[:, 0].astype("float64").sort_index()
    on_day = annual.reindex(annual.index.union(dates)).ffill().reindex(dates).bfill()
    return ((1.0 + on_day.to_numpy() / 100.0) ** (1.0 / config.TRADING_DAYS_PER_YEAR) - 1.0)
