"""
Export what the website needs for the extended study into docs/x/.

docs/x/meta.json                  rules, groups, markets, real-data figures, study summaries
docs/x/<index>/<table>.bin        score tables, little-endian float32, (1 + 2000) rows x 66 columns:
    turbulence.bin  shuffle.bin  wild.bin    full period, index prices (the three benchmarks of the verdict)
    confirm.bin                              confirming period, turbulence kept (did the winner hold up?)
    etf.bin  etf_confirm.bin                 the same two for the realistic study (ETF, cash earning interest)
Row 0 is the real market, rows 1..2000 the patternless copies; NaN marks a rule left out
for that market. The values are exactly those in results/extended/tables, so the website
and the report always give identical p-values.

    python scripts/export_site_extended.py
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
from src.data import etf_quality, load_cash, load_prices  # noqa: E402
from src.rules import INDICATOR_ORDER  # noqa: E402
from src.tactics import TACTIC_ORDER  # noqa: E402

TABLES = ROOT / "results" / "extended" / "tables"
OUT = ROOT / "docs" / "x"
SHORT = {"S&P 500": "S&P 500", "Nasdaq Composite": "Nasdaq", "Dow Jones Industrial Average": "Dow Jones",
         "FTSE 100": "FTSE 100", "KOSPI": "KOSPI", "Straits Times Index": "Straits Times", "Hang Seng Index": "Hang Seng",
         "Nikkei 225": "Nikkei 225", "DAX": "DAX", "CAC 40": "CAC 40", "Euro Stoxx 50": "Euro Stoxx 50",
         "S&P/ASX 200": "ASX 200", "Shanghai Composite": "Shanghai", "Nifty 50": "Nifty 50",
         "S&P/TSX Composite": "TSX", "Taiwan Weighted": "Taiwan"}
REGION = {"^GSPC": "Americas", "^IXIC": "Americas", "^DJI": "Americas", "^GSPTSE": "Americas",
          "^FTSE": "Europe", "^GDAXI": "Europe", "^FCHI": "Europe", "^STOXX50E": "Europe",
          "^KS11": "Asia-Pacific", "^STI": "Asia-Pacific", "^HSI": "Asia-Pacific", "^N225": "Asia-Pacific",
          "^AXJO": "Asia-Pacific", "000001.SS": "Asia-Pacific", "^NSEI": "Asia-Pacific", "^TWII": "Asia-Pacific"}
TY = config.TRADING_DAYS_PER_YEAR


def r4(x):
    return None if x is None or not np.isfinite(x) else round(float(x), 4)


def table(study, ticker, null, period):
    with np.load(TABLES / study / config.file_stem(ticker) / f"{null}__{period}.npz") as z:
        return z["long"][engine.MAIN].astype("<f4"), json.loads(str(z["meta"]))


def stats(px, rules, avail, cash=None):
    """Each rule's figures on the real market: full and confirming periods, at the main cost."""
    o, h, l, c = (px[k].to_frame(0) for k in ("Open", "High", "Low", "Close"))
    O, C = o.to_numpy(), c.to_numpy()
    calc = engine.Positions(o, h, l, c)
    out = []
    periods = {p: engine.period_rows(px.index, "index", p)[0] for p in ("full", "in_sample", "confirmation")}
    for r, a in zip(rules, avail):
        if not a:
            out.append(None)
            continue
        pos = calc(r)
        gross, trades = engine.daily_returns(r, pos, O, C, cash)
        held = trades * 0.5 if r.timing == "open_to_close" else np.vstack([[0.0], pos[:-1]])
        net = (gross - engine.COSTS[engine.MAIN] * trades)[:, 0]
        res = {}
        for p, rows in periods.items():
            x = net[rows]
            yrs = len(x) / TY
            sd = x.std(ddof=1)
            wealth = np.cumprod(1 + x)
            z = (x - x.mean()) / sd if sd > 0 else np.zeros_like(x)
            res[p] = {"sharpe": r4(x.mean() / sd * np.sqrt(TY) if sd > 0 else 0.0),
                      "skew": r4((z ** 3).mean()), "kurtosis": r4((z ** 4).mean()), "days": int(len(x)),
                      "annual_return": r4(wealth[-1] ** (1 / yrs) - 1),
                      "max_drawdown": r4(1 - (wealth / np.maximum.accumulate(wealth)).min()),
                      "time_in_market": r4(held[rows, 0].mean()),
                      "trades_per_year": r4(trades[rows, 0].sum() / yrs)}
        out.append(res)
    return out


def hold(px, cash=None):
    c = px["Close"].to_numpy()
    r = np.zeros(len(c)); r[1:] = c[1:] / c[:-1] - 1
    if cash is not None:
        r = r - cash
    res = {}
    for p in ("full", "in_sample", "confirmation"):
        x = r[engine.period_rows(px.index, "index", p)[0]]
        w = np.cumprod(1 + x)
        res[p] = {"sharpe": r4(x.mean() / x.std(ddof=1) * np.sqrt(TY)), "annual_return": r4(w[-1] ** (TY / len(x)) - 1),
                  "max_drawdown": r4(1 - (w / np.maximum.accumulate(w)).min())}
    return res


def write_bin(path: Path, a: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(np.ascontiguousarray(a, dtype="<f4").tobytes())


def main() -> int:
    rules = engine.all_rules_extended()
    keys = [r.key for r in rules]
    summary = json.loads((ROOT / "results" / "extended" / "summary.json").read_text())
    rates = json.loads((ROOT / "data" / "manifests" / "rates.json").read_text())
    groups = ([{"name": g, "family": "indicators", "rules": [i for i, r in enumerate(rules) if r.indicator == g]} for g in INDICATOR_ORDER]
              + [{"name": g, "family": "tactics", "rules": [i for i, r in enumerate(rules) if r.indicator == g]} for g in TACTIC_ORDER])
    gap_cols = {keys.index(k) for k in engine.TESTED_SEPARATELY}
    hide = lambda avail: [bool(a) and i not in gap_cols for i, a in enumerate(avail)]
    from scripts.report_extended import strict_p_line
    gap_file = ROOT / "results" / "extended" / "gap_fade.json"
    meta = {"data_window": [config.START_DATE, config.END_DATE], "strict_p_line": strict_p_line(config.N_SIMULATIONS),
            "tested_separately": sorted(gap_cols),
            "gap_fade": json.loads(gap_file.read_text()) if gap_file.exists() else None, "split": config.SPLIT_DATE, "n_simulations": config.N_SIMULATIONS,
            "cost_per_change": config.COST_PER_CHANGE, "alpha": config.ALPHA, "frozen_on": "2026-11-25",
            "rules": [{"key": r.key, "label": r.label, "group": r.indicator, "family": r.family,
                       "closes_only": r.closes_only, "uses_open": r.uses_open} for r in rules],
            "groups": groups, "markets": [],
            "across": summary.get("across"), "pooled": summary.get("pooled"), "calibration": summary.get("calibration"),
            "long": {t: {"name": v["name"], "first_date": v["first_date"],
                         "families": {f: {"turbulence": x["turbulence"], "shuffle": x["shuffle"],
                                          "chosen": x["choose_then_confirm"]["chosen"],
                                          "confirm": x["choose_then_confirm"]["turbulence"]}
                                      for f, x in v["families"].items()}}
                     for t, v in summary.get("long", {}).items()},
            "index_summary": {t: {f: {"strict": x["strict"], "turbulence": x["turbulence"]["p"], "best": x["best_rule"],
                                      "detect": x["detection_limit"]["median"], "break_even": x["break_even_cost"]}
                                  for f, x in v["families"].items()} for t, v in summary.get("index", {}).items()},
            "realistic_summary": {t: ({"left_out": v["left_out"]} if "left_out" in v else
                                      {f: x["turbulence"] for f, x in v["families"].items()})
                                  for t, v in summary.get("realistic", {}).items()},
            "pooled_strict": summary.get("pooled", {}).get("strict")}
    cal = json.loads((ROOT / "results" / "calibration" / "calibration.json").read_text())
    meta["calibration_first"] = {
        "no_pattern_vs_shuffle": cal["false_alarm_no_pattern_vs_shuffle"]["pass_rate"],
        "turbulent_vs_shuffle": cal["false_alarm_turbulent_vs_shuffle"]["pass_rate"],
        "turbulent_vs_turbulence": cal["false_alarm_turbulent_vs_turbulence"]["pass_rate"],
        "bounce_detection": {str(r["strength"]): r["pass_rate"] for r in cal.values() if r.get("kind") == "next_day_bounce"}}
    runs_file = ROOT / "results" / "extended" / "calibration" / "tests.jsonl"
    if runs_file.exists():
        runs = [json.loads(x) for x in runs_file.read_text().splitlines() if x.strip()]
        meta["calibration_joint"] = {
            kind: {"all_three": round(float(np.mean([all(x[n]["all"] <= config.ALPHA for n in ("turbulence", "shuffle", "wild")) for x in rows])), 4),
                   "turbulence_shuffle": round(float(np.mean([all(x[n]["all"] <= config.ALPHA for n in ("turbulence", "shuffle")) for x in rows])), 4)}
            for kind in ("long_memory", "jumps", "heavy_tails") if (rows := [x for x in runs if x["kind"] == kind])}
    live = ROOT / "results" / "live" / "live.json"
    meta["live"] = json.loads(live.read_text()) if live.exists() else None
    for name, t in config.ALL_INDICES.items():
        stem = config.file_stem(t)
        px = load_prices(t)
        tabs = {n: table("index", t, n, "full") for n in ("turbulence", "shuffle", "wild")}
        conf, _ = table("index", t, "turbulence", "confirmation")
        ins, _ = table("index", t, "turbulence", "in_sample")
        for n, (a, _) in tabs.items():
            write_bin(OUT / stem / f"{n}.bin", a)
        write_bin(OUT / stem / "confirm.bin", conf)
        avail = hide(tabs["turbulence"][1]["available"])
        rows, _ = engine.period_rows(px.index, "index", "full")
        split = engine.period_rows(px.index, "index", "confirmation")[0].start
        m = {"name": name, "short": SHORT[name], "ticker": t, "stem": stem, "region": REGION[t],
             "scored_from": str(px.index[rows.start].date()), "confirmation_starts": str(px.index[split].date()),
             "last_day": str(px.index[-1].date()), "trading_days": int(rows.stop - rows.start),
             "available": avail, "in_sample_real": [r4(x) for x in ins[0]],
             "buy_and_hold": hold(px), "rules": stats(px, rules, avail), "etf": None}
        q = etf_quality(t)
        if q["usable"] and (TABLES / "realistic" / stem / "turbulence__confirmation.npz").exists():
            epx = load_prices(t, "main", "etf")
            cash = load_cash(t, epx.index)
            et, emeta = table("realistic", t, "turbulence", "full")
            ec, _ = table("realistic", t, "turbulence", "confirmation")
            ei, _ = table("realistic", t, "turbulence", "in_sample")
            write_bin(OUT / stem / "etf.bin", et)
            write_bin(OUT / stem / "etf_confirm.bin", ec)
            chosen = rates["chosen"][t]
            m["etf"] = {"symbol": json.loads((ROOT / "data" / "manifests" / f"{config.etf_window_label()}.json").read_text())["etfs"][t]["etf"],
                        "cash_series": chosen["series"], "cash_note": chosen["note"],
                        "cash_rate_annual": r4(np.mean((1 + cash) ** TY - 1)),
                        "in_sample_real": [r4(x) for x in ei[0]], "buy_and_hold": hold(epx, cash),
                        "rules": stats(epx, rules, emeta["available"], cash), "available": hide(emeta["available"]),
                        "removed_days": q["bad_print_days"]}
        else:
            m["etf_left_out"] = f"its ETF's price data failed the quality check (daily moves correlate {q['correlation']:.2f} with the index)"
        meta["markets"].append(m)
        print(f"{name}: done", flush=True)
    (OUT / "meta.json").write_text(json.dumps(meta, separators=(",", ":")))
    size = sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file())
    print(f"docs/x: {size / 1e6:.1f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
