"""
Version 1: the S&P 500 with RSI and Ultimate Oscillator rules.

Runs the full-period test, the choose-then-confirm test, a cost check and a
random-walk cross-check. Saves every number to results/v1/GSPC_rsi_uo.json and
a readable summary to results/v1/GSPC_rsi_uo.md.
"""
from __future__ import annotations

import json
import math
import platform
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import config  # noqa: E402
from src import nulls  # noqa: E402
from src.backtest import strategy_returns, summary  # noqa: E402
from src.data import load_index  # noqa: E402
from src.reality_check import build_score_table  # noqa: E402
from src.rules import PositionCalculator, all_rules  # noqa: E402

TICKER = "^GSPC"
INDICATORS = ("RSI", "Ultimate Oscillator")
OUT = ROOT / "results" / "v1"


def seed(*parts):
    """Random-number seed for one benchmark: (project seed, index, benchmark, period)."""
    return [config.RANDOM_SEED, list(config.INDICES.values()).index(TICKER), *parts]


def clean(x):
    """Make results JSON-safe: NaN becomes null."""
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, list):
        return [clean(v) for v in x]
    if isinstance(x, float) and math.isnan(x):
        return None
    return x


def test(table, keys=None) -> dict:
    p, se = table.p_value(keys)
    best = table.best_rule(keys)
    cols = table.columns(keys)
    luck = table.scores[1:, cols].max(axis=1)
    return {"p": p, "se": se, "best_rule": best.key,
            "best_sharpe": float(table.scores[0, table.columns([best.key])[0]]),
            "luck_best_sharpe_median": float(np.median(luck)),
            "luck_best_sharpe_95th": float(np.percentile(luck, 95))}


def in_market_profile(rules, high, low, close, rows) -> dict:
    """Mean return and volatility of the index on the days each rule held it (annualised)."""
    calc = PositionCalculator(high, low, close)
    ret = close.pct_change().iloc[rows]
    out = {}
    for rule in rules:
        held = calc.positions(rule).shift(1).iloc[rows].fillna(0.0).astype(bool)
        days = ret.where(held)
        out[rule.key] = (days.mean() * config.TRADING_DAYS_PER_YEAR,
                         days.std() * np.sqrt(config.TRADING_DAYS_PER_YEAR))
    return out


def main() -> None:
    t0 = time.time()
    prices = load_index(TICKER)
    T, W = len(prices), config.WARMUP_DAYS
    split = int(np.searchsorted(prices.index, pd.Timestamp(config.SPLIT_DATE)))
    N, cost = config.N_SIMULATIONS, config.COST_PER_CHANGE
    rules = [r for r in all_rules() if r.indicator in INDICATORS]
    rsi_keys = [r.key for r in rules if r.indicator == "RSI"]
    uo_keys = [r.key for r in rules if r.indicator == "Ultimate Oscillator"]
    print(f"{len(rules)} rules, {T} days; scored from {prices.index[W].date()}, split at {prices.index[split].date()}")

    # Benchmarks. Cost check reuses the main test's paths, so only the cost differs.
    full = build_score_table(rules, prices, slice(W, T), "shuffle", N, seed(0, 0), cost, (1, T))
    full_cost = build_score_table(rules, prices, slice(W, T), "shuffle", N, seed(0, 0),
                                  config.COST_SENSITIVITY, (1, T))
    rsi_rules = [r for r in rules if r.indicator == "RSI"]
    full_rw = build_score_table(rsi_rules, prices, slice(W, T), "random_walk", N, seed(1, 0), cost, (1, T))
    ins = build_score_table(rules, prices, slice(W, split), "shuffle", N, seed(0, 1), cost, (1, split))
    chosen = ins.best_rule()
    oos = build_score_table([chosen], prices, slice(split, T), "shuffle", N, seed(0, 2), cost, (split, T))
    print(f"benchmarks done ({time.time() - t0:.0f}s)")

    # Plain figures on the real data
    h, l, c = (prices[col].to_frame(0) for col in ("High", "Low", "Close"))
    calc = PositionCalculator(h, l, c)
    periods = {"full": slice(W, T), "in_sample": slice(W, split), "confirmation": slice(split, T)}
    hold = pd.Series(1.0, index=prices.index)
    hold_ret = strategy_returns(hold.to_frame(0), c, 0.0)[0]
    buy_and_hold = {k: summary(hold, hold_ret.iloc[s]) for k, s in periods.items()}

    # Descriptive check (not a test): what the index did on the days each rule held it
    real_profile = in_market_profile(rules, h, l, c, slice(W, T))
    H, L, C = nulls.shuffled_bars(prices["High"], prices["Low"], prices["Close"], 500,
                                  np.random.default_rng(seed(0, 9)))
    null_profile = in_market_profile(rules, H, L, C, slice(W, T))

    per_rule = []
    for rule in rules:
        pos = calc.positions(rule)[0]
        ret = strategy_returns(pos.to_frame(0), c, cost)[0].iloc[W:]
        p, se = full.p_value([rule.key])
        mu, sd = real_profile[rule.key]
        mu_n, sd_n = null_profile[rule.key]
        per_rule.append({"key": rule.key, "label": rule.label, "p_on_its_own": p, "p_on_its_own_se": se,
                         **summary(pos, ret),
                         "index_mean_when_held": float(mu.iloc[0]), "index_vol_when_held": float(sd.iloc[0]),
                         "shuffled_median_index_mean_when_held": float(np.nanmedian(mu_n)),
                         "shuffled_median_index_vol_when_held": float(np.nanmedian(sd_n))})

    chosen_pos = calc.positions(chosen)[0]
    chosen_ret = strategy_returns(chosen_pos.to_frame(0), c, cost)[0]
    changes = chosen_pos.diff().iloc[split:]
    trades = [{"date": str(d.date()), "action": "enter" if v > 0 else "exit"} for d, v in changes[changes != 0].items()]

    results = {
        "project": config.PROJECT_NAME,
        "index": TICKER,
        "data_window": [config.START_DATE, config.END_DATE],
        "scored_from": str(prices.index[W].date()),
        "confirmation_period_starts": str(prices.index[split].date()),
        "n_simulations": N,
        "cost_per_change": cost,
        "seed": config.RANDOM_SEED,
        "buy_and_hold": buy_and_hold,
        "rules": per_rule,
        "full_period": {"all_13_rules": test(full), "rsi_only": test(full, rsi_keys), "uo_only": test(full, uo_keys)},
        "cost_0_10_percent": test(full_cost),
        "random_walk_check_rsi": test(full_rw),
        "choose_then_confirm": {
            "chosen_rule": chosen.key,
            "in_sample": test(ins),
            "confirmation": test(oos),
            "chosen_rule_in_sample": summary(chosen_pos, chosen_ret.iloc[W:split]),
            "chosen_rule_confirmation": summary(chosen_pos, chosen_ret.iloc[split:]),
            "chosen_rule_confirmation_trades": trades,
            "position_at_start_of_confirmation": float(chosen_pos.iloc[split - 1]),
        },
        "environment": {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__},
        "runtime_seconds": round(time.time() - t0, 1),
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "GSPC_rsi_uo.json").write_text(json.dumps(clean(results), indent=2), encoding="utf-8")
    (OUT / "GSPC_rsi_uo.md").write_text(report(results), encoding="utf-8")
    print(f"saved results/v1 ({results['runtime_seconds']}s)")


def pct(x, signed=False):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "–"
    return f"{x:+.1%}" if signed else f"{x:.1%}"


def report(r: dict) -> str:
    bh = r["buy_and_hold"]
    label = {x["key"]: x["label"] for x in r["rules"]}
    ctc = r["choose_then_confirm"]

    def row(name, t):
        return (f"| {name} | {label[t['best_rule']]} | {t['best_sharpe']:.2f} | {t['luck_best_sharpe_median']:.2f} "
                f"| {t['luck_best_sharpe_95th']:.2f} | {t['p']:.1%} ± {2 * t['se']:.1%} |")

    lines = [
        f"# {r['project']} v1: S&P 500, RSI and the Ultimate Oscillator",
        "",
        f"Scored from {r['scored_from']} to {r['data_window'][1]} (the year before is used to warm up the indicators). "
        f"{len(r['rules'])} rules, {r['n_simulations']:,} patternless markets made by shuffling the real days, "
        f"cost {r['cost_per_change']:.2%} per change of position, random seed {r['seed']}.",
        "",
        "**p-value**: how often a patternless market produces a best rule at least as good as the best rule on the real data. "
        "A rule passes if this is below 5%. The ± range is two standard errors from using 2,000 simulations.",
        "",
        "## Main tests",
        "",
        "| Test | Best rule on real data | Its Sharpe | Best from luck: median | Best from luck: 95th percentile | p-value |",
        "|---|---|---|---|---|---|",
        row("All 13 rules", r["full_period"]["all_13_rules"]),
        row("RSI rules only", r["full_period"]["rsi_only"]),
        row("Ultimate Oscillator rules only", r["full_period"]["uo_only"]),
        row("All 13 rules, cost 0.10%", r["cost_0_10_percent"]),
        row("RSI rules, random-walk benchmark", r["random_walk_check_rsi"]),
        "",
        f"Buy and hold over the same period: Sharpe {bh['full']['sharpe']:.2f}, "
        f"{pct(bh['full']['annual_return'])} a year, largest fall {pct(bh['full']['max_drawdown'])}.",
        "",
        "## Choose, then confirm",
        "",
        f"The best rule up to {r['confirmation_period_starts']} was chosen, then tested on its own on the following four years.",
        "",
        "| Period | Rule's Sharpe | Buy and hold Sharpe | Time in market | p-value |",
        "|---|---|---|---|---|",
        f"| Choosing ({r['scored_from']} to {r['confirmation_period_starts']}), best of 13 | "
        f"{ctc['in_sample']['best_sharpe']:.2f} | {bh['in_sample']['sharpe']:.2f} | "
        f"{pct(ctc['chosen_rule_in_sample']['time_in_market'])} | {ctc['in_sample']['p']:.1%} ± {2 * ctc['in_sample']['se']:.1%} |",
        f"| Confirming ({r['confirmation_period_starts']} to {r['data_window'][1]}), chosen rule only | "
        f"{ctc['confirmation']['best_sharpe']:.2f} | {bh['confirmation']['sharpe']:.2f} | "
        f"{pct(ctc['chosen_rule_confirmation']['time_in_market'])} | {ctc['confirmation']['p']:.1%} ± {2 * ctc['confirmation']['se']:.1%} |",
        "",
        f"Chosen rule: {label[ctc['chosen_rule']]}. Changes of position during the confirmation period: "
        + (", ".join(f"{t['action']} {t['date']}" for t in ctc["chosen_rule_confirmation_trades"]) or "none") + ".",
        "",
        "## Every rule over the full period",
        "",
        "The p-value here treats each rule on its own, as if it were the only rule tested, so it is not adjusted for testing 13.",
        "",
        "| Rule | Sharpe | Return a year | Time in market | Changes | p-value on its own | Index return a year when held (real / shuffled) | Index volatility when held (real / shuffled) |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for x in r["rules"]:
        lines.append(
            f"| {x['label']} | {x['sharpe']:.2f} | {pct(x['annual_return'], True)} | {pct(x['time_in_market'])} | "
            f"{x['position_changes']} | {x['p_on_its_own']:.1%} | {pct(x['index_mean_when_held'], True)} / "
            f"{pct(x['shuffled_median_index_mean_when_held'], True)} | {pct(x['index_vol_when_held'])} / "
            f"{pct(x['shuffled_median_index_vol_when_held'])} |")
    env = r["environment"]
    lines += [
        "",
        "The last two columns describe the index on the days each rule held it; the shuffled figure is the median over "
        "500 shuffled markets. They are descriptive, not tests.",
        "",
        f"Python {env['python']}, NumPy {env['numpy']}, pandas {env['pandas']}.",
        "",
        "*Educational project. Not investment advice.*",
        "",
    ]
    return "\n".join(lines)


if __name__ == "__main__":
    main()
