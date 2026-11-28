"""
Turn the data fetched through a web browser on 27 November 2026 into the
project's data files and manifests (data/raw/rates, data/raw/crosscheck).

Why a browser: FRED stopped answering scripted downloads from the author's
connection (requests hung until they timed out), and Stooq refused CSV
downloads ("Access denied") even in a browser. The FRED files were fetched
with the browser's own fetch() on fred.stlouisfed.org, with a SHA-256 of
each response computed in the browser. This script rebuilds each response
exactly and checks it against that hash before using it.

    python scripts/import_browser_data.py
"""
from __future__ import annotations

import hashlib
import io
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import config  # noqa: E402

BROWSER = ROOT / "data" / "raw" / "browser"
RAW = ROOT / "data" / "raw"
MANIFESTS = ROOT / "data" / "manifests"
VIA = "web browser fetch() on the source's own site, 27 Nov 2026 (scripted downloads were refused)"

# Cash rate for each index (DECISIONS.md, data notes of 27 Nov 2026)
CHOSEN = {
    "^GSPC": ("DTB3", ""), "^IXIC": ("DTB3", ""), "^DJI": ("DTB3", ""),
    "^FTSE": ("IUDSOIA", "OECD 3-month rate for the UK ends Jan 2026; SONIA (overnight) used instead"),
    "^KS11": ("IR3TIB01KRM156N", ""),
    "^STI": ("MAS_SORA3M", "no OECD series for Singapore; 3-month compounded SORA (MAS) used instead"),
    "^HSI": ("HKMA_HIBOR3M", "no OECD series for Hong Kong; 3-month HIBOR fixing (HKMA, month end) used instead"),
    "^N225": ("IR3TIB01JPM156N", ""),
    "^GDAXI": ("ECBDFR", "OECD 3-month rate for the euro area ends Jan 2026; ECB deposit facility rate used instead"),
    "^FCHI": ("ECBDFR", "OECD 3-month rate for the euro area ends Jan 2026; ECB deposit facility rate used instead"),
    "^STOXX50E": ("ECBDFR", "OECD 3-month rate for the euro area ends Jan 2026; ECB deposit facility rate used instead"),
    "^AXJO": ("IR3TIB01AUM156N", ""),
    "000001.SS": ("IR3TIB01CNM156N", ""),
    "^NSEI": ("IRSTCI01INM156N", "no OECD 3-month series for India; call money rate (OECD) used instead"),
    "^GSPTSE": ("IR3TIB01CAM156N", ""),
    "^TWII": ("DTB3", "no Taiwan short-term rate could be downloaded; US Treasury bill used instead (planned fallback)"),
}
SECOND = {"^GSPC": "SP500", "^IXIC": "NASDAQCOM", "^DJI": "DJIA", "^N225": "NIKKEI225"}


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def rebuild(rec: dict, daily: bool) -> str:
    """Rebuild FRED's CSV text from the run-length coded values sent by the browser."""
    vals = []
    for tok in rec["v"].split(" "):
        v, _, n = tok.rpartition("*") if "*" in tok else (tok, "", "1")
        vals += [v] * int(n)
    if daily:
        dates = pd.bdate_range(rec["first"], rec["last"])
    else:
        dates = pd.date_range(rec["first"], rec["last"], freq="MS")
    assert len(dates) == len(vals) == rec["n"], (rec["header"], len(dates), len(vals), rec["n"])
    body = "".join(f"{d.date()},{v}\n" for d, v in zip(dates, vals))
    text = rec["header"] + "\n" + body
    assert sha(text.encode()) == rec["sha256"], f"rebuilt {rec['header']} does not match the browser's hash"
    return text


def tidy_fred(text: str) -> pd.DataFrame:
    df = pd.read_csv(io.StringIO(text))
    df.columns = ["Date", "Value"]
    df["Date"] = pd.to_datetime(df["Date"])
    df["Value"] = pd.to_numeric(df["Value"], errors="coerce")
    return df.dropna().set_index("Date")


def write(df: pd.DataFrame, path: Path) -> dict:
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, float_format="%.6f")
    return {"file": path.relative_to(ROOT).as_posix(), "sha256": sha(path.read_bytes()),
            "first_date": str(df.index.min().date()), "last_date": str(df.index.max().date()), "rows": int(len(df))}


def main() -> int:
    a = json.loads((BROWSER / "fred_rates_2026-11-27.json").read_text())
    b = json.loads((BROWSER / "fred_hkma_mas_2026-11-27.json").read_text())
    fetched = b["fetched_at_utc"]
    texts = {}
    for sid, rec in a.items():
        if rec["status"] == 200:
            texts[sid] = rebuild(rec, daily=(sid == "DTB3"))
    for sid, rec in b["fred"].items():
        assert rec["status"] == 200 and sha(rec["text"].encode()) == rec["sha256"], sid
        texts[sid] = rec["text"]

    series = {}
    for sid, text in texts.items():
        if sid in SECOND.values():
            continue
        src = RAW / "rates" / "source" / f"{sid}.csv"
        src.parent.mkdir(parents=True, exist_ok=True)
        src.write_bytes(text.encode())
        series[sid] = {**write(tidy_fred(text), RAW / "rates" / f"{sid}.csv"),
                       "source": "FRED, Federal Reserve Bank of St. Louis",
                       "source_url": f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}",
                       "raw_file": src.relative_to(ROOT).as_posix(), "raw_sha256": sha(text.encode()),
                       "downloaded_at_utc": fetched, "via": VIA}

    hk = b["other"]["hkma_hibor_fixing"]
    df = pd.DataFrame(hk["records"], columns=["month", "ir_3m", "ir_overnight"])
    df = df.dropna(subset=["ir_3m"])
    df["Date"] = pd.to_datetime(df["month"]) + pd.offsets.MonthEnd(0)
    raw = json.dumps(hk["records"]).encode()
    (RAW / "rates" / "source" / "HKMA_HIBOR3M.json").write_bytes(raw)
    series["HKMA_HIBOR3M"] = {**write(df.set_index("Date")[["ir_3m"]].rename(columns={"ir_3m": "Value"}).astype("float64"),
                                      RAW / "rates" / "HKMA_HIBOR3M.csv"),
                              "source": "Hong Kong Monetary Authority, HIBOR fixing, 3 months, end of month",
                              "source_url": hk["url"], "raw_file": "data/raw/rates/source/HKMA_HIBOR3M.json",
                              "raw_sha256": sha(raw), "downloaded_at_utc": fetched, "via": VIA}

    sg = b["other"]["sg"]
    row = next(r for r in sg["rows"] if r["DataSeries"].startswith("Compounded"))
    vals = {pd.to_datetime(k, format="%Y%b"): pd.to_numeric(v, errors="coerce")
            for k, v in row.items() if k[:2] in ("19", "20")}
    s = pd.Series(vals, dtype="float64").dropna().sort_index()
    raw = json.dumps(row).encode()
    (RAW / "rates" / "source" / "MAS_SORA3M.json").write_bytes(raw)
    series["MAS_SORA3M"] = {**write(s.rename("Value").rename_axis("Date").to_frame(), RAW / "rates" / "MAS_SORA3M.csv"),
                            "source": "Monetary Authority of Singapore via data.gov.sg, compounded SORA, 3 months, monthly",
                            "source_url": sg["url"], "raw_file": "data/raw/rates/source/MAS_SORA3M.json",
                            "raw_sha256": sha(raw), "downloaded_at_utc": fetched, "via": VIA}

    end = pd.Timestamp(config.END_DATE)
    chosen = {}
    for name, t in config.ALL_INDICES.items():
        sid, note = CHOSEN[t]
        info = series[sid]
        assert (end - pd.Timestamp(info["last_date"])).days <= 92, (t, sid, info["last_date"])
        assert pd.Timestamp(info["first_date"]) <= pd.Timestamp(config.START_DATE), (t, sid)
        chosen[t] = {"index": name, "series": sid, "note": note}
    unavailable = {sid: f"FRED answered {rec['status']}" for sid, rec in a.items() if rec["status"] != 200}
    unavailable.update({"IR3TIB01GBM156N": "ends 2026-01-01 (more than 92 days before the window end)",
                        "IR3TIB01EZM156N": "ends 2026-01-01 (more than 92 days before the window end)"})
    (MANIFESTS / "rates.json").write_text(json.dumps(
        {"source": "Annual percent rates; see each series", "chosen": chosen, "series": series,
         "not_used": unavailable}, indent=2))

    entries = {}
    for t, sid in SECOND.items():
        text = texts[sid]
        df = tidy_fred(text)
        df = df.loc[(df.index >= pd.Timestamp(config.LONG_START_DATE)) & (df.index <= end)]
        src = RAW / "crosscheck" / "source" / f"{sid}.csv"
        src.parent.mkdir(parents=True, exist_ok=True)
        src.write_bytes(text.encode())
        entries[t] = {"index": next(n for n, x in config.ALL_INDICES.items() if x == t), "source": "fred", "symbol": sid,
                      **write(df, RAW / "crosscheck" / f"{config.file_stem(t)}.csv"),
                      "raw_file": src.relative_to(ROOT).as_posix(), "raw_sha256": sha(text.encode()),
                      "downloaded_at_utc": fetched, "via": VIA}
    (MANIFESTS / "crosscheck.json").write_text(json.dumps(
        {"note": "Second source of daily closes, used only to cross-check the Yahoo data",
         "indices": entries,
         "no_second_source": {t: "Stooq refused downloads ('Access denied', also in a web browser); checked against its ETF instead"
                              for t in config.ALL_INDICES.values() if t not in SECOND}}, indent=2))
    for t, c in chosen.items():
        print(f"{t:10s} {c['series']:16s} {series[c['series']]['first_date']} .. {series[c['series']]['last_date']}")
    print("cross-check:", {t: (e["symbol"], e["first_date"], e["last_date"]) for t, e in entries.items()})
    return 0


if __name__ == "__main__":
    sys.exit(main())
