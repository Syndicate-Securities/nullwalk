"""
Data report: checks every price file before the extended study is run.

1. Second source: Yahoo closes against FRED's (S&P 500, Nasdaq, Dow, Nikkei)
   on common dates; differences above 0.5% are listed.
2. ETF check (all 16 indices, 10-year window): each day's move in the index
   against the move in its ETF, a separate price feed. Differences above
   2 percentage points are listed; small ones are normal (tracking, fees).
3. Internal checks: impossible bars, repeated dates, long gaps, huge moves.

    python scripts/crosscheck.py      writes results/extended/data_report.md and .json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import config  # noqa: E402
from src.data import BAD_PRINT, ETF_MIN_CORRELATION, _manifest, _read_verified, etf_quality, load_prices  # noqa: E402

OUT = ROOT / "results" / "extended"
LIMIT_SECOND = 0.005
LIMIT_ETF = 0.02
HUGE_MOVE = 0.15


def second_source() -> dict:
    m = _manifest("crosscheck")
    out = {}
    for t, e in m["indices"].items():
        ref = _read_verified(e, verify=True)["Value"].astype("float64")
        res = {"source": f"FRED {e['symbol']}"}
        for window in ("main", "long"):
            y = load_prices(t, window)["Close"]
            common = y.index.intersection(ref.index)
            if len(common) == 0:
                continue
            diff = (y[common] / ref[common] - 1.0)
            big = diff[diff.abs() > LIMIT_SECOND]
            span = (max(y.index[0], ref.index[0]), min(y.index[-1], ref.index[-1]))
            in_y = y.index[(y.index >= span[0]) & (y.index <= span[1])]
            in_r = ref.index[(ref.index >= span[0]) & (ref.index <= span[1])]
            res[window] = {"common_days": int(len(common)), "max_abs_diff_pct": round(float(diff.abs().max() * 100), 4),
                           "days_over_limit": int(len(big)),
                           "listed": {str(d.date()): round(float(v * 100), 3) for d, v in big.head(40).items()},
                           "only_in_yahoo": int(len(in_y.difference(in_r))), "only_in_second_source": int(len(in_r.difference(in_y)))}
        out[t] = res
    return out


def etf_check() -> dict:
    out = {}
    for name, t in config.ALL_INDICES.items():
        idx = load_prices(t, "main")["Close"]
        etf = load_prices(t, "main", "etf")["Close"]   # bad prints already removed (see section 3)
        common = idx.index.intersection(etf.index)
        ri, re = idx[common].pct_change().dropna(), etf[common].pct_change().dropna()
        d = (ri - re).dropna()
        big = d[d.abs() > LIMIT_ETF]
        out[t] = {"etf": _manifest(config.etf_window_label())["etfs"][t]["etf"],
                  "common_days": int(len(common)), "correlation": round(float(ri.corr(re)), 4),
                  "p99_abs_diff_pct": round(float(d.abs().quantile(0.99) * 100), 3),
                  "days_over_limit": int(len(big)),
                  "listed": {str(k.date()): [round(float(ri[k] * 100), 2), round(float(re[k] * 100), 2)] for k in big.index[:30]},
                  **etf_quality(t)}
    return out


def internal() -> dict:
    out = {}
    for name, t in config.ALL_INDICES.items():
        for window in ("main", "long"):
            df = load_prices(t, window, verify=False)
            o, h, l, c = (df[k] for k in ("Open", "High", "Low", "Close"))
            bad_bar = (h < np.maximum(o, c) * (1 - 1e-9)) | (l > np.minimum(o, c) * (1 + 1e-9))
            gaps = df.index.to_series().diff().dt.days
            ret = c.pct_change()
            out.setdefault(t, {})[window] = {
                "days": int(len(df)), "first": str(df.index[0].date()), "last": str(df.index[-1].date()),
                "impossible_bars": int(bad_bar.sum()), "repeated_dates": int(df.index.duplicated().sum()),
                "gaps_over_10_days": {str(d.date()): int(g) for d, g in gaps[gaps > 10].items()},
                "moves_over_15pct": {str(d.date()): round(float(r * 100), 2) for d, r in ret[ret.abs() > HUGE_MOVE].items()},
                "opens_equal_previous_close": round(float(((o / c.shift(1) - 1).abs() < 1e-4).mean()), 4)}
    return out


def report(s: dict, e: dict, i: dict) -> str:
    lines = ["# Data report", "",
             "Written by `scripts/crosscheck.py` before any extended-study result was looked at. Nothing is changed in the data;",
             "this report lists what a careful reader should know about it.", "",
             "## 1. Second source (FRED)", "",
             "| Index | Window | Common days | Largest difference | Days over 0.5% | Days only in Yahoo | Days only in FRED |",
             "|---|---|---|---|---|---|---|"]
    for t, r in s.items():
        for w in ("main", "long"):
            if w in r:
                x = r[w]
                lines.append(f"| {t} | {w} | {x['common_days']} | {x['max_abs_diff_pct']}% | {x['days_over_limit']} | "
                             f"{x['only_in_yahoo']} | {x['only_in_second_source']} |")
    for t, r in s.items():
        for w in ("main", "long"):
            if w in r and r[w]["listed"]:
                lines.append(f"\n{t} ({w}), days over 0.5% (Yahoo vs FRED, %): " +
                             ", ".join(f"{d} {v:+.2f}" for d, v in r[w]["listed"].items()))
    lines += ["", "No second source could be downloaded for the other 12 indices (Stooq refused downloads, also in a web",
              "browser), so they are checked against their ETFs below.", "",
              "## 2. Index against its ETF (10-year window)", "",
              "| Index | ETF | Common days | Correlation of daily moves | 99th percentile difference | Days over 2 points |",
              "|---|---|---|---|---|---|"]
    for t, x in e.items():
        lines.append(f"| {t} | {x['etf']} | {x['common_days']} | {x['correlation']} | {x['p99_abs_diff_pct']} points | {x['days_over_limit']} |")
    for t, x in e.items():
        if x["listed"]:
            lines.append(f"\n{t}: " + ", ".join(f"{d} index {a:+.2f}% / ETF {b:+.2f}%" for d, (a, b) in x["listed"].items()))
    lines += ["", "## 3. ETF bad prints and the ETFs used in the realistic study", "",
              f"A bad print is a run of days on which the ETF moved more than {BAD_PRINT * 100:.0f} percentage points away from its index and then",
              f"snapped back (a mis-scaled price). Those days are removed. An ETF is used only if, after that, its daily moves",
              f"correlate with the index's at {ETF_MIN_CORRELATION} or more.", "",
              "| Index | ETF | Days removed | Correlation | Used |", "|---|---|---|---|---|"]
    for t, x in e.items():
        lines.append(f"| {t} | {x['etf']} | {', '.join(x['bad_print_days']) or 'none'} | {x['correlation']} | {'yes' if x['usable'] else 'no'} |")
    lines += ["", "## 4. Internal checks", "",
              "| Index | Window | Days | From | Impossible bars | Repeated dates | Gaps over 10 days | Moves over 15% | Opens equal to previous close |",
              "|---|---|---|---|---|---|---|---|---|"]
    for t, r in i.items():
        for w, x in r.items():
            lines.append(f"| {t} | {w} | {x['days']} | {x['first']} | {x['impossible_bars']} | {x['repeated_dates']} | "
                         f"{len(x['gaps_over_10_days'])} | {len(x['moves_over_15pct'])} | {x['opens_equal_previous_close']:.1%} |")
    for t, r in i.items():
        for w, x in r.items():
            if x["gaps_over_10_days"] or x["moves_over_15pct"]:
                lines.append(f"\n{t} ({w}): gaps {x['gaps_over_10_days'] or 'none'}; moves over 15% {x['moves_over_15pct'] or 'none'}")
    return "\n".join(lines) + "\n"


def main() -> int:
    s, e, i = second_source(), etf_check(), internal()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "data_report.json").write_text(json.dumps({"second_source": s, "etf": e, "internal": i}, indent=2))
    (OUT / "data_report.md").write_text(report(s, e, i))
    print(report(s, e, i))
    return 0


if __name__ == "__main__":
    sys.exit(main())
