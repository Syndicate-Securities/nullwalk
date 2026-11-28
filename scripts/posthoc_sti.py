"""
Follow-up checks on the one result that stood out: the Straits Times Index over 30 years.

These checks were added AFTER the extended-study results were seen (DECISIONS.md, "Changes
after the extended-study results were seen"). They do not change any verdict; they help
read it.

1. The wild bootstrap, which the 30-year study did not plan to run, on the full 30 years
   (best of the 45 indicator rules) and on the decade after 2016 (the rule picked on the
   years before, tested alone).
2. Elder-Ray (21 days), the rule picked on 1996 to 2016, decade by decade against holding.
3. The day-to-day correlation of the index's moves, decade by decade, and of its fund's.
4. The same rule tested alone on the fund (ES3.SI) with dividends and interest, 2017 to 2026.

    python scripts/posthoc_sti.py        writes results/extended/posthoc_sti.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import config  # noqa: E402
from src import engine  # noqa: E402
from src.data import load_prices  # noqa: E402
from scripts import report_extended as rep  # noqa: E402

T = "^STI"
RULE = "elder_21"
DECADES = (("1996-11-26", "2006-11-25"), ("2006-11-26", "2016-11-25"), ("2016-11-26", "2026-11-25"))


def sharpe(x: np.ndarray) -> float:
    return float(x.mean() / x.std(ddof=1) * np.sqrt(config.TRADING_DAYS_PER_YEAR))


def main() -> int:
    keys = [r.key for r in engine.all_rules_extended()]
    col = keys.index(RULE)
    ind = [i for i, r in enumerate(engine.all_rules_extended()) if r.family == "indicators"]
    out = {"index": T, "rule": RULE, "note": "added after the results were seen; no verdict depends on it"}

    wild = {}
    for period in ("full", "confirmation"):
        res = engine.run_job({"study": "long", "ticker": T, "null": "wild", "period": period})
        table = res["long"][engine.MAIN]
        if period == "full":
            p, se, best = engine.p_value(table, ind)
            wild[period] = {"what": "best of the 45 indicator rules, 30 years", "p": p, "se": se, "best": keys[best]}
        else:
            s = rep.single(table, col)
            wild[period] = {"what": f"{RULE} alone, the decade after 2016", "p": float(s["p"]), "se": s["se"]}
    out["wild_bootstrap"] = wild

    px = load_prices(T, "long")
    calc = engine.Positions(*(px[k].to_frame(0) for k in ("Open", "High", "Low", "Close")))
    rule = engine.all_rules_extended()[col]
    pos = calc(rule)
    gross, trades = engine.daily_returns(rule, pos, px["Open"].to_numpy()[:, None], px["Close"].to_numpy()[:, None])
    net = (gross - config.COST_PER_CHANGE * trades)[:, 0]
    hold = px["Close"].pct_change().fillna(0.0).to_numpy()
    logr = np.log(px["Close"]).diff()
    out["by_decade"] = []
    for a, b in DECADES:
        m = (px.index >= a) & (px.index <= b)
        m &= np.arange(len(px)) >= config.WARMUP_DAYS          # the first year only warms up
        x = logr[a:b].dropna()
        out["by_decade"].append({"from": a, "to": b, "rule_sharpe": round(sharpe(net[m]), 3), "hold_sharpe": round(sharpe(hold[m]), 3),
                                 "time_in_market": round(float(pos[m, 0].mean()), 3),
                                 "day_to_day_correlation": round(float(x.autocorr(1)), 3)})
    etf = np.log(load_prices(T, "main", "etf")["Close"]).diff().dropna()
    out["fund_day_to_day_correlation_2016_2026"] = round(float(etf.autocorr(1)), 3)

    fund = rep.load("realistic", T, "turbulence", "full")["long"][engine.MAIN]
    s = rep.single(fund, col)
    out["fund_alone"] = {"what": f"{RULE} alone on ES3.SI with dividends and interest, stormy spells kept",
                         "p": float(s["p"]), "se": s["se"], "sharpe_above_cash": round(float(fund[0, col]), 3)}
    (ROOT / "results" / "extended" / "posthoc_sti.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
