"""
Download everything the extended study needs. Run on your own computer
(double-click download_all.bat). Safe to run again: files that are already
downloaded and recorded are kept frozen, and only missing ones are fetched.

1. The ten new indices for the main window (as for the first six).
2. All 16 indices for the long window (since 1996, as far back as Yahoo goes).
3. An ETF for every index, with prices adjusted for dividends.
4. 3-month interest rates from FRED, one series per currency.
5. A second source of closing prices (FRED or Stooq) to cross-check every close.

Each group gets a manifest in data/manifests/ with dates, versions, quality
checks and a SHA-256 fingerprint of every file.
"""
from __future__ import annotations

import hashlib
import io
import json
import sys
import time
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import yfinance as yf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import config  # noqa: E402
from scripts.download import check, sha256, tidy  # noqa: E402

RAW = ROOT / "data" / "raw"
MANIFESTS = ROOT / "data" / "manifests"
HEADERS = {"User-Agent": "Mozilla/5.0 (Nullwalk research download)"}
STALE_DAYS = 92   # a monthly rate series must reach within this many days of the window end
VERSIONS = {"yfinance": yf.__version__, "pandas": pd.__version__, "python": sys.version.split()[0]}


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def load_manifest(name: str) -> dict:
    path = MANIFESTS / f"{name}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def save_manifest(name: str, manifest: dict) -> None:
    MANIFESTS.mkdir(parents=True, exist_ok=True)
    (MANIFESTS / f"{name}.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")


def frozen(entry: dict | None) -> bool:
    return bool(entry) and (ROOT / entry["file"]).exists() and sha256(ROOT / entry["file"]) == entry["sha256"]


def yahoo(ticker: str, start: str, end_inclusive: str, adjusted: bool, attempts: int = 4) -> pd.DataFrame:
    end = (date.fromisoformat(end_inclusive) + timedelta(days=1)).isoformat()
    error = "unknown error"
    for attempt in range(1, attempts + 1):
        try:
            df = yf.Ticker(ticker).history(start=start, end=end, interval="1d", auto_adjust=adjusted, actions=False)
            if df is not None and not df.empty:
                return tidy(df)
            error = "empty response"
        except Exception as exc:
            error = repr(exc)
        if attempt < attempts:
            print(f"    attempt {attempt} failed ({error}); waiting {15 * attempt} seconds...")
            time.sleep(15 * attempt)
    raise RuntimeError(error)


def http_csv(url: str) -> pd.DataFrame:
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=15) as response:
        text = response.read().decode("utf-8", errors="replace")
    df = pd.read_csv(io.StringIO(text))
    if df.empty or len(df.columns) < 2:
        raise RuntimeError(f"no data ({text[:80]!r})")
    return df


def fred(series: str) -> pd.DataFrame:
    df = http_csv(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}")
    df.columns = ["Date", "Value"]
    df["Date"] = pd.to_datetime(df["Date"])
    df["Value"] = pd.to_numeric(df["Value"], errors="coerce")
    return df.dropna().set_index("Date")


def stooq(symbol: str) -> pd.DataFrame:
    df = http_csv(f"https://stooq.com/q/d/l/?s={urllib.request.quote(symbol)}&i=d")
    if "Close" not in df.columns:
        raise RuntimeError("no Close column")
    df["Date"] = pd.to_datetime(df["Date"])
    return df.set_index("Date")[["Close"]].rename(columns={"Close": "Value"})


def save(df: pd.DataFrame, path: Path) -> dict:
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, float_format="%.6f")
    return {"file": path.relative_to(ROOT).as_posix(), "sha256": sha256(path)}


def open_quality(df: pd.DataFrame) -> float:
    """Share of days whose open equals the previous close (opens that carry no information)."""
    gap = df["Open"] / df["Close"].shift(1) - 1
    return round(float((gap.abs() < 1e-4).mean()), 4)


def index_group(label: str, start: str, tickers: dict, tally: dict) -> None:
    manifest = load_manifest(label)
    manifest.setdefault("source", "Yahoo Finance, via the yfinance Python package")
    manifest.setdefault("start_date", start)
    manifest.setdefault("end_date", config.END_DATE)
    entries = manifest.setdefault("indices", {})
    for name, ticker in tickers.items():
        if frozen(entries.get(ticker)):
            tally["kept"] += 1
            continue
        print(f"- {name} ({ticker}), {start} to {config.END_DATE}")
        try:
            df = yahoo(ticker, start, config.END_DATE, adjusted=False)
        except Exception as exc:
            print(f"    FAILED: {exc}")
            tally["failed"].append(f"{ticker} ({label})")
            continue
        entries[ticker] = {"name": name, **save(df, RAW / label / f"{config.file_stem(ticker)}.csv"), **check(df),
                           "opens_equal_previous_close": open_quality(df), "downloaded_at_utc": now(),
                           "versions": VERSIONS}
        print(f"    {len(df)} rows, {entries[ticker]['first_date']} to {entries[ticker]['last_date']}")
        tally["new"] += 1
        save_manifest(label, manifest)
        time.sleep(1.5)
    save_manifest(label, manifest)


def etf_group(tally: dict) -> None:
    label = config.etf_window_label()
    manifest = load_manifest(label)
    manifest.setdefault("source", "Yahoo Finance, prices adjusted for dividends and splits (auto_adjust=True)")
    entries = manifest.setdefault("etfs", {})
    for name, ticker in config.ALL_INDICES.items():
        if frozen(entries.get(ticker)):
            tally["kept"] += 1
            continue
        for etf in config.ETFS[ticker]:
            print(f"- ETF for {name}: {etf}")
            try:
                df = yahoo(etf, config.START_DATE, config.END_DATE, adjusted=True)
            except Exception as exc:
                print(f"    failed: {exc}")
                continue
            entries[ticker] = {"index": name, "etf": etf, **save(df, RAW / label / f"{config.file_stem(etf)}.csv"),
                               **check(df), "downloaded_at_utc": now(), "versions": VERSIONS}
            print(f"    {len(df)} rows, {entries[ticker]['first_date']} to {entries[ticker]['last_date']}")
            tally["new"] += 1
            break
        else:
            tally["failed"].append(f"ETF for {ticker}")
        save_manifest(label, manifest)
        time.sleep(1.5)


def rate_group(tally: dict) -> None:
    manifest = load_manifest("rates")
    manifest.setdefault("source", "FRED, Federal Reserve Bank of St. Louis (annual percent)")
    chosen = manifest.setdefault("chosen", {})
    series_info = manifest.setdefault("series", {})
    end = pd.Timestamp(config.END_DATE)

    tried: dict = {}

    def get(series: str) -> dict | None:
        if frozen(series_info.get(series)):
            return series_info[series]
        if series in tried:                        # each series is tried once per run
            return tried[series]
        if sum(1 for v in tried.values() if v is None) >= 2 and not any(tried.values()):
            tried[series] = None                   # FRED is not answering: stop asking it
            return None
        print(f"- interest rate series {series}")
        try:
            df = fred(series)
        except Exception as exc:
            print(f"    failed: {exc}")
            tried[series] = None
            if sum(1 for v in tried.values() if v is None) == 2 and not any(tried.values()):
                print("    FRED is not answering scripted downloads from this connection; skipping the rest.\n"
                      "    The rates can be fetched through a web browser instead: see scripts/import_browser_data.py.")
            return None
        info = {**save(df, RAW / "rates" / f"{series}.csv"), "first_date": str(df.index.min().date()),
                "last_date": str(df.index.max().date()), "downloaded_at_utc": now()}
        series_info[series] = info
        tally["new"] += 1
        tried[series] = info
        time.sleep(1)
        return info

    for name, ticker in config.ALL_INDICES.items():
        pick, note = None, ""
        for series in config.RATES[ticker]:
            info = get(series)
            if info and (end - pd.Timestamp(info["last_date"])).days <= STALE_DAYS \
                    and pd.Timestamp(info["first_date"]) <= pd.Timestamp(config.START_DATE):
                pick = series
                break
            note = f"{series} unavailable or out of date"
        if pick is None:
            if get(config.US_RATE) is None:
                tally["failed"].append(f"rate for {ticker}")
                continue
            pick, note = config.US_RATE, (note + "; " if note else "") + "US Treasury bill used instead"
        chosen[ticker] = {"index": name, "series": pick, "note": note}
    save_manifest("rates", manifest)


def crosscheck_group(tally: dict) -> None:
    manifest = load_manifest("crosscheck")
    manifest.setdefault("note", "Second source of daily closes, used only to cross-check the Yahoo data")
    entries = manifest.setdefault("indices", {})
    for name, ticker in config.ALL_INDICES.items():
        if frozen(entries.get(ticker)):
            tally["kept"] += 1
            continue
        for source, symbol in config.SECOND_SOURCE[ticker]:
            print(f"- second source for {name}: {source} {symbol}")
            try:
                df = fred(symbol) if source == "fred" else stooq(symbol)
                df = df.loc[(df.index >= pd.Timestamp(config.LONG_START_DATE)) & (df.index <= pd.Timestamp(config.END_DATE))]
                if df.empty:
                    raise RuntimeError("no data in the window")
            except Exception as exc:
                print(f"    failed: {exc}")
                time.sleep(1)
                continue
            entries[ticker] = {"index": name, "source": source, "symbol": symbol,
                               **save(df, RAW / "crosscheck" / f"{config.file_stem(ticker)}.csv"),
                               "first_date": str(df.index.min().date()), "last_date": str(df.index.max().date()),
                               "downloaded_at_utc": now()}
            tally["new"] += 1
            time.sleep(1)
            break
        else:
            tally["failed"].append(f"second source for {ticker}")
        save_manifest("crosscheck", manifest)


def main() -> int:
    tally = {"new": 0, "kept": 0, "failed": []}
    print("1/5 New indices, main window")
    index_group(config.window_label(), config.START_DATE, config.EXTENDED_INDICES, tally)
    print("\n2/5 All indices, long window")
    index_group(config.long_window_label(), config.LONG_START_DATE, config.ALL_INDICES, tally)
    print("\n3/5 ETFs")
    etf_group(tally)
    print("\n4/5 Interest rates")
    rates = load_manifest("rates")
    if set(rates.get("chosen", {})) >= set(config.ALL_INDICES.values()):
        print("- all 16 cash rates already in place (fetched 27 Nov 2026, see DECISIONS.md); kept")
        tally["kept"] += len(rates["series"])
    else:
        rate_group(tally)
    print("\n5/5 Second source for cross-checks")
    if load_manifest("crosscheck").get("indices"):
        print("- second-source files already in place (FRED, fetched 27 Nov 2026); kept")
    else:
        crosscheck_group(tally)

    print(f"\nDone: {tally['new']} files downloaded, {tally['kept']} already frozen and kept.")
    if tally["failed"]:
        print("Not downloaded: " + ", ".join(tally["failed"]))
        print("If these are Yahoo items, wait 30 minutes and run download_all.bat again; finished files are kept.")
        return 1
    print("Everything is in place.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
