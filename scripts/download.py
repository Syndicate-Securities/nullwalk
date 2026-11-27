"""
Download daily price data for the project's indices from Yahoo Finance.

Run this on your own computer (double-click download.bat).

It saves one CSV per index in data/raw/<date window>/ and writes a manifest
to data/manifests/<date window>.json recording when the data was downloaded,
the software versions used, basic quality checks, and a SHA-256 fingerprint
of every file, so the results can be reproduced exactly later.

Once a window has been downloaded it is treated as frozen: running the
script again does nothing unless you add --force.
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import yfinance as yf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import config  # noqa: E402

RAW_DIR = ROOT / "data" / "raw" / config.window_label()
MANIFEST = ROOT / "data" / "manifests" / f"{config.window_label()}.json"
COLUMNS = ["Open", "High", "Low", "Close", "Volume"]


def fetch(ticker: str, start: str, end_inclusive: str, attempts: int = 4) -> pd.DataFrame:
    """Download one ticker, retrying with a growing pause if Yahoo refuses."""
    end_exclusive = (date.fromisoformat(end_inclusive) + timedelta(days=1)).isoformat()
    last_error = "unknown error"
    for attempt in range(1, attempts + 1):
        try:
            df = yf.Ticker(ticker).history(
                start=start,
                end=end_exclusive,
                interval="1d",
                auto_adjust=False,
                actions=False,
            )
            if df is not None and not df.empty:
                return df
            last_error = "empty response"
        except Exception as exc:  # network errors, rate limits, etc.
            last_error = repr(exc)
        if attempt < attempts:
            wait = 15 * attempt
            print(f"    attempt {attempt} failed ({last_error}); waiting {wait} seconds...")
            time.sleep(wait)
    raise RuntimeError(f"could not download {ticker}: {last_error}")


def tidy(df: pd.DataFrame) -> pd.DataFrame:
    """Keep the price columns and use plain calendar dates as the index."""
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    missing = [c for c in COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"missing columns in download: {missing}")
    df = df[COLUMNS].copy()
    idx = pd.DatetimeIndex(df.index)
    if idx.tz is not None:
        idx = idx.tz_localize(None)
    df.index = idx.normalize()
    df.index.name = "Date"
    df = df[~df.index.duplicated(keep="last")].sort_index()
    return df


def _days(n: int) -> str:
    return f"{n} day" if n == 1 else f"{n} days"


def check(df: pd.DataFrame) -> dict:
    """Report data problems without changing anything."""
    warnings = []
    for col, n in df[["Open", "High", "Low", "Close"]].isna().sum().items():
        if n:
            warnings.append(f"{int(n)} missing values in {col}")
    n_nonpos = int((df["Close"] <= 0).sum())
    if n_nonpos:
        warnings.append(f"{_days(n_nonpos)} with a non-positive close")
    n_hl = int((df["High"] < df["Low"]).sum())
    if n_hl:
        warnings.append(f"{_days(n_hl)} with High below Low")
    n_out = int(((df["Close"] > df["High"]) | (df["Close"] < df["Low"])).sum())
    if n_out:
        warnings.append(f"{_days(n_out)} with Close outside the High-Low range")
    n_flat = int((df["High"] == df["Low"]).sum())
    if n_flat:
        warnings.append(f"{_days(n_flat)} with High equal to Low (no intraday range)")

    returns = df["Close"].pct_change().dropna()
    largest = None
    if not returns.empty:
        day = returns.abs().idxmax()
        largest = {"date": day.date().isoformat(), "change": round(float(returns.loc[day]), 4)}

    return {
        "rows": int(len(df)),
        "first_date": df.index.min().date().isoformat(),
        "last_date": df.index.max().date().isoformat(),
        "largest_daily_move": largest,
        "warnings": warnings,
    }


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            digest.update(chunk)
    return digest.hexdigest()


def already_frozen() -> bool:
    if not MANIFEST.exists():
        return False
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    files = [ROOT / entry["file"] for entry in manifest.get("indices", {}).values()]
    return bool(files) and all(f.exists() for f in files)


def main() -> int:
    force = "--force" in sys.argv
    if already_frozen() and not force:
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        print(f"Data for {config.window_label()} was already downloaded on "
              f"{manifest['downloaded_at_utc']} (UTC) and is frozen.")
        print("Nothing to do. To download it again anyway, run: download.py --force")
        return 0

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    print(f"Downloading daily data from {config.START_DATE} to {config.END_DATE}")
    print(f"Saving to {RAW_DIR}\n")

    entries, failures = {}, []
    for name, ticker in config.INDICES.items():
        print(f"- {name} ({ticker})")
        try:
            df = tidy(fetch(ticker, config.START_DATE, config.END_DATE))
        except Exception as exc:
            print(f"    FAILED: {exc}")
            failures.append(ticker)
            continue
        path = RAW_DIR / f"{config.file_stem(ticker)}.csv"
        df.to_csv(path, float_format="%.6f")
        report = check(df)
        entries[ticker] = {
            "name": name,
            "file": path.relative_to(ROOT).as_posix(),
            "sha256": sha256(path),
            **report,
        }
        print(f"    {report['rows']} rows, {report['first_date']} to {report['last_date']}")
        for warning in report["warnings"]:
            print(f"    note: {warning}")
        time.sleep(2)  # be gentle with Yahoo

    if failures:
        print(f"\nSome downloads failed: {', '.join(failures)}")
        print("Yahoo sometimes limits requests for a while. Wait 30 minutes and run download.bat again.")
        print("Nothing has been frozen yet.")
        return 1

    manifest = {
        "downloaded_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": "Yahoo Finance, via the yfinance Python package",
        "yfinance_version": yf.__version__,
        "pandas_version": pd.__version__,
        "python_version": sys.version.split()[0],
        "start_date": config.START_DATE,
        "end_date": config.END_DATE,
        "indices": entries,
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"\nAll done. Data saved in {RAW_DIR}")
    print(f"Summary saved in {MANIFEST}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
