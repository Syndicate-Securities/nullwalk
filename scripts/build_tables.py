"""
Full study: all 45 rules on all six indices.

For each index this builds ten score tables (three benchmarks x three periods,
plus the 0.10% cost check on the headline benchmark) and the real-data figures
for every rule, and saves:

    results/tables/<window>/<index>.npz   score tables, used by the website
    results/full/<index>.json             real-data figures and benchmark details

Scores are stored to 7 significant figures (float32), and every reported
p-value is computed from the stored tables, so the website and the report
always agree. Run scripts/report_full.py afterwards for the headline results.
"""
from __future__ import annotations

import json
import math
import os
import platform
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import config  # noqa: E402
from src.backtest import strategy_returns, summary  # noqa: E402
from src.data import load_index  # noqa: E402
from src.reality_check import build_score_table  # noqa: E402
from src.rules import PositionCalculator, all_rules  # noqa: E402

BENCHMARKS = {"shuffle": 0, "random_walk": 1, "turbulence": 2}
PERIODS = {"full": 0, "in_sample": 1, "confirmation": 2}
TABLES = [(b, p, False) for b in BENCHMARKS for p in PERIODS] + [("shuffle", "full", True)]
TABLE_DIR = ROOT / "results" / "tables" / config.window_label()
FULL_DIR = ROOT / "results" / "full"


def period_rows(prices: pd.DataFrame) -> dict:
    """For each period: (rows scored, (first, last + 1) rows simulated)."""
    T, W = len(prices), config.WARMUP_DAYS
    split = int(np.searchsorted(prices.index, pd.Timestamp(config.SPLIT_DATE)))
    return {"full": (slice(W, T), (1, T)),
            "in_sample": (slice(W, split), (1, split)),
            "confirmation": (slice(split, T), (split, T))}


def rules_for(benchmark: str) -> list:
    rules = all_rules()
    return [r for r in rules if not r.uses_high_low] if benchmark == "random_walk" else rules


def table_name(benchmark: str, period: str, high_cost: bool) -> str:
    return f"{benchmark}_{period}" + ("_cost010" if high_cost else "")


def build_one(job):
    ticker, benchmark, period, high_cost = job
    prices = load_index(ticker)
    scored, simulated = period_rows(prices)[period]
    seed = [config.RANDOM_SEED, list(config.INDICES.values()).index(ticker), BENCHMARKS[benchmark], PERIODS[period]]
    cost = config.COST_SENSITIVITY if high_cost else config.COST_PER_CHANGE
    table = build_score_table(rules_for(benchmark), prices, scored, benchmark, config.N_SIMULATIONS,
                              seed, cost, simulated)
    return ticker, table_name(benchmark, period, high_cost), table.scores.astype("float32"), \
        {"seed": seed, "cost": cost, **table.info}


def real_figures(ticker: str) -> dict:
    prices = load_index(ticker)
    h, l, c = (prices[k].to_frame(0) for k in ("High", "Low", "Close"))
    calc = PositionCalculator(h, l, c)
    rows = period_rows(prices)
    hold = pd.Series(1.0, index=prices.index)
    hold_ret = strategy_returns(hold.to_frame(0), c, 0.0)[0]
    figures = {"buy_and_hold": {k: summary(hold, hold_ret.iloc[r]) for k, (r, _) in rows.items()}, "rules": {}}
    for rule in all_rules():
        pos = calc.positions(rule)[0]
        ret = strategy_returns(pos.to_frame(0), c, config.COST_PER_CHANGE)[0]
        figures["rules"][rule.key] = {"label": rule.label, "indicator": rule.indicator,
                                      "uses_high_low": rule.uses_high_low,
                                      **{k: summary(pos, ret.iloc[r]) for k, (r, _) in rows.items()}}
    return {"first_day": str(prices.index[0].date()),
            "scored_from": str(prices.index[rows["full"][0].start].date()),
            "confirmation_starts": str(prices.index[rows["confirmation"][0].start].date()),
            "last_day": str(prices.index[-1].date()),
            "trading_days": len(prices), **figures}


def clean(x):
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, list):
        return [clean(v) for v in x]
    if isinstance(x, float) and math.isnan(x):
        return None
    return x


def main() -> None:
    t0 = time.time()
    tickers = list(config.INDICES.values())
    jobs = [(t, b, p, hc) for t in tickers for (b, p, hc) in TABLES]
    tables = {t: {} for t in tickers}
    details = {t: {} for t in tickers}
    with ProcessPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as pool:  # results do not depend on this
        futures = [pool.submit(build_one, j) for j in jobs]
        for i, fut in enumerate(as_completed(futures), 1):
            ticker, name, scores, info = fut.result()
            tables[ticker][name] = scores
            details[ticker][name] = info
            print(f"[{i}/{len(jobs)}] {ticker} {name} ({time.time() - t0:.0f}s)", flush=True)

    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    FULL_DIR.mkdir(parents=True, exist_ok=True)
    keys_all = np.array([r.key for r in all_rules()])
    keys_close = np.array([r.key for r in rules_for("random_walk")])
    for name, ticker in config.INDICES.items():
        stem = config.file_stem(ticker)
        np.savez_compressed(TABLE_DIR / f"{stem}.npz", keys_all=keys_all, keys_close_only=keys_close,
                            **tables[ticker])
        record = {"index": name, "ticker": ticker, **real_figures(ticker),
                  "n_simulations": config.N_SIMULATIONS, "tables": details[ticker],
                  "environment": {"python": platform.python_version(), "numpy": np.__version__,
                                  "pandas": pd.__version__}}
        (FULL_DIR / f"{stem}.json").write_text(json.dumps(clean(record), indent=2), encoding="utf-8")
    print(f"saved results/tables and results/full ({time.time() - t0:.0f}s)")


if __name__ == "__main__":
    main()
