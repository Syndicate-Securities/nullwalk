"""Trading-tactic rules: hand-checked examples, and no rule may use tomorrow's prices."""
import numpy as np
import pandas as pd
import pytest

from src.engine import Positions, all_rules_extended
from src.tactics import TacticCalculator, all_tactics


def bars(closes, opens=None, dates=None, spread=0.005):
    c = pd.Series(np.asarray(closes, float))
    o = c.shift(1).fillna(c.iloc[0]) if opens is None else pd.Series(np.asarray(opens, float))
    h = np.maximum(o, c) * (1 + spread)
    l = np.minimum(o, c) * (1 - spread)
    idx = pd.bdate_range("2020-01-01", periods=len(c)) if dates is None else dates
    f = lambda s: pd.DataFrame({0: np.asarray(s, float)}, index=idx)
    return f(o), f(h), f(l), f(c)


CALENDAR = {"Sell in May", "Turn of the month"}


def rule(key):
    return next(r for r in all_tactics() if r.key == key)


def pos(key, *args, **kwargs):
    return TacticCalculator(*bars(*args, **kwargs)).positions(rule(key))[0].to_numpy()


def test_21_tactic_rules_and_66_in_all():
    assert len(all_tactics()) == 21
    keys = [r.key for r in all_rules_extended()]
    assert len(keys) == 66 and len(set(keys)) == 66


def test_sell_in_may_holds_from_november_to_april():
    dates = pd.bdate_range("2021-04-26", "2021-11-05")
    p = pos("may", np.linspace(100, 110, len(dates)), dates=dates)
    held_next = pd.Series(p, index=dates).shift(1)     # a position earns the next day's return
    assert held_next[dates.month == 5].eq(0).all()
    assert held_next[dates.month == 11].iloc[1:].eq(1).all()
    assert held_next[(dates.month == 4) & (dates.day >= 27)].eq(1).all()


def test_turn_of_the_month_window():
    dates = pd.bdate_range("2021-01-25", "2021-02-26")
    p = pd.Series(pos("tom_1_3", np.full(len(dates), 100.0), dates=dates), index=dates).shift(1).fillna(0)
    held = set(p[p == 1].index.strftime("%m-%d"))
    assert held == {"01-29", "02-01", "02-02", "02-03", "02-26"}


def test_trailing_stop_sells_and_buys_back():
    p = pos("trail_10", [100, 110, 105, 99, 95, 100, 104.6, 106])
    # in from the start; 99 is 10% below the peak 110 -> out; 104.6 is over 10% above the trough 95 -> back in
    assert p.tolist() == [1, 1, 1, 0, 0, 0, 1, 1]


def test_buy_the_dip_waits_for_the_old_high():
    closes = [100] * 252 + [95, 89, 92, 99, 100.5, 101]
    p = pos("dip_10", closes, spread=0.0)
    assert p[252:].tolist() == [0, 1, 1, 1, 0, 0]


def test_gap_fade_trades_only_after_a_gap_down():
    closes = [100, 100, 100, 100]
    opens = [100, 99.6, 98.9, 100.2]                 # gaps of -0.4%, -1.1%, +0.2%
    assert pos("gap_05", closes, opens).tolist() == [0, 0, 1, 0]
    assert pos("gap_10", closes, opens).tolist() == [0, 0, 1, 0]


def test_breakout_enters_on_a_new_high_and_leaves_on_a_new_low():
    closes = [100] * 25 + [103, 104, 102, 101] + [95]
    p = pos("brk_20", closes, spread=0.0)
    assert p[24] == 0 and p[25] == 1 and p[28] == 1 and p[29] == 0


def test_bullish_engulfing_after_three_lower_closes_holds_five_days():
    closes = [104, 103, 102, 101, 100, 102.5, 102.5, 102.5, 102.5, 102.5, 102.5, 102.5]
    opens = [104, 104, 103, 102, 101, 99.8, 102.5, 102.5, 102.5, 102.5, 102.5, 102.5]
    p = pos("engulf", closes, opens, spread=0.0)
    assert p.tolist() == [0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 0, 0]


@pytest.fixture(scope="module")
def market():
    from src.data import load_prices
    return load_prices("^GSPC")


@pytest.mark.parametrize("cut", [300, 900, 1700, 2400])
def test_no_rule_uses_future_prices(market, cut):
    """Positions up to day t must be the same whether or not later days exist."""
    full = Positions(*(market[k].to_frame(0) for k in ("Open", "High", "Low", "Close")))
    part = market.iloc[:cut + 1]
    short = Positions(*(part[k].to_frame(0) for k in ("Open", "High", "Low", "Close")))
    for r in all_rules_extended():
        if r.indicator in CALENDAR:
            continue                                 # these read only the published calendar (tested below)
        a, b = full(r)[:cut + 1, 0], short(r)[:, 0]
        assert np.array_equal(a, b), f"{r.key} changes its past positions when later days are added (cut {cut})"


def test_calendar_rules_ignore_prices(market):
    """Calendar tactics may look at future dates (published in advance) but never at prices."""
    noise = market * np.exp(np.random.default_rng(1).normal(0, 0.05, market.shape))
    a = Positions(*(market[k].to_frame(0) for k in ("Open", "High", "Low", "Close")))
    b = Positions(*(noise[k].to_frame(0) for k in ("Open", "High", "Low", "Close")))
    for r in all_rules_extended():
        if r.indicator in CALENDAR:
            assert np.array_equal(a(r), b(r)), r.key
