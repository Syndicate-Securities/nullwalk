"""
Trading rules: each turns indicator values into a daily position.

A position is 1 (in the index) or 0 (in cash), decided at a day's close and
held for the next day. Every rule here is "long or flat"; none sells short.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from src import indicators as ind


@dataclass(frozen=True)
class Rule:
    key: str             # short unique id, e.g. "rsi_14_30_50"
    indicator: str       # indicator or tactic family, e.g. "RSI"
    label: str           # plain-English description of the rule
    uses_high_low: bool  # needs daily highs and lows (not just closes)
    params: tuple        # ((name, value), ...)
    uses_open: bool = False   # needs opening prices
    timing: str = "close"     # "close": decided at a close, held from the next day;
                              # "open_to_close": bought at an open and sold at that day's close
    family: str = "indicators"

    @property
    def closes_only(self) -> bool:
        return not (self.uses_high_low or self.uses_open)


def hold_between(enter: pd.DataFrame, exit_: pd.DataFrame) -> pd.DataFrame:
    """
    In the market from an entry signal until the next exit signal.

    On days with neither signal the previous position is kept. The rules below
    never fire both signals on the same day; if that ever happened, exit wins.
    """
    state = (enter.astype("float64") * np.nan).mask(enter, 1.0).mask(exit_, 0.0)
    return state.ffill().fillna(0.0)


def crossover(fast: pd.DataFrame, slow: pd.DataFrame) -> pd.DataFrame:
    """In the market while the fast line is above the slow line."""
    return (fast > slow).astype("float64")


class PositionCalculator:
    """Computes positions for many rules on the same price paths, reusing shared indicator values."""

    def __init__(self, high, low, close):
        self.high, self.low, self.close = high, low, close
        self._cache: dict = {}

    def _get(self, key, compute):
        if key not in self._cache:
            self._cache[key] = compute()
        return self._cache[key]

    def positions(self, rule: Rule) -> pd.DataFrame:
        p = dict(rule.params)
        c, h, l = self.close, self.high, self.low
        if rule.uses_high_low and (h is None or l is None):
            raise ValueError(f"{rule.label} needs daily highs and lows")

        if rule.indicator == "SMA crossover":
            fast = self._get(("sma", p["fast"]), lambda: ind.sma(c, p["fast"]))
            slow = self._get(("sma", p["slow"]), lambda: ind.sma(c, p["slow"]))
            return crossover(fast, slow)

        if rule.indicator == "EMA crossover":
            fast = self._get(("ema", p["fast"]), lambda: ind.ema(c, p["fast"]))
            slow = self._get(("ema", p["slow"]), lambda: ind.ema(c, p["slow"]))
            return crossover(fast, slow)

        if rule.indicator == "MACD":
            line, signal = ind.macd(c, p["fast"], p["slow"], p["signal"])
            return crossover(line, signal)

        if rule.indicator == "RSI":
            r = self._get(("rsi", p["n"]), lambda: ind.rsi(c, p["n"]))
            return hold_between(r < p["lower"], r > p["upper"])

        if rule.indicator == "Stochastic RSI":
            k = self._get(("stochrsi", p["n"]), lambda: ind.stoch_rsi(c, p["n"]))
            return hold_between(k < p["lower"], k > p["upper"])

        if rule.indicator == "Stochastic %K":
            k = self._get(("stoch", p["n"]), lambda: ind.stochastic_k(h, l, c, p["n"]))
            return hold_between(k < p["lower"], k > p["upper"])

        if rule.indicator == "Williams %R":
            w = self._get(("willr", p["n"]), lambda: ind.williams_r(h, l, c, p["n"]))
            return hold_between(w < p["lower"], w > p["upper"])

        if rule.indicator == "Ultimate Oscillator":
            u = self._get(("uo",), lambda: ind.ultimate_oscillator(h, l, c))
            return hold_between(u < p["lower"], u > p["upper"])

        if rule.indicator == "Bollinger Bands":
            lower_1sd, mid, _ = self._get(("bb", p["n"]), lambda: ind.bollinger(c, p["n"], 1.0))
            lower = mid - p["k"] * (mid - lower_1sd)
            return hold_between(c < lower, c > mid)

        if rule.indicator == "Elder-Ray":
            _, bear, e = ind.elder_ray(h, l, c, p["n"])
            ema_rising = e > e.shift(1)
            ema_falling = e < e.shift(1)
            bear_rising = bear > bear.shift(1)
            return hold_between(ema_rising & (bear < 0) & bear_rising, ema_falling)

        raise ValueError(f"unknown indicator: {rule.indicator}")


INDICATOR_ORDER = [
    "SMA crossover", "EMA crossover", "MACD", "RSI", "Stochastic RSI",
    "Stochastic %K", "Williams %R", "Ultimate Oscillator", "Bollinger Bands", "Elder-Ray",
]


def all_rules() -> list[Rule]:
    """The 45 rules tested: 10 indicators, each with a small fixed grid of settings."""
    rules: list[Rule] = []
    for f in (10, 20, 50):
        for s in (100, 200):
            rules.append(Rule(f"sma_{f}_{s}", "SMA crossover", f"In the market while SMA({f}) is above SMA({s})",
                              False, (("fast", f), ("slow", s))))
    for f in (12, 26):
        for s in (50, 100, 200):
            rules.append(Rule(f"ema_{f}_{s}", "EMA crossover", f"In the market while EMA({f}) is above EMA({s})",
                              False, (("fast", f), ("slow", s))))
    for f, s, g in ((12, 26, 9), (8, 17, 9), (5, 35, 5)):
        rules.append(Rule(f"macd_{f}_{s}_{g}", "MACD", f"In the market while MACD({f},{s}) is above its {g}-day signal line",
                          False, (("fast", f), ("slow", s), ("signal", g))))
    for n in (9, 14, 21):
        for lo, hi in ((30, 50), (30, 70), (20, 50)):
            rules.append(Rule(f"rsi_{n}_{lo}_{hi}", "RSI", f"RSI({n}): buy below {lo}, sell above {hi}",
                              False, (("n", n), ("lower", lo), ("upper", hi))))
    for lo in (0.1, 0.2):
        for hi in (0.5, 0.8):
            rules.append(Rule(f"stochrsi_{int(lo * 100)}_{int(hi * 100)}", "Stochastic RSI",
                              f"Stochastic RSI(14): buy below {lo}, sell above {hi}",
                              False, (("n", 14), ("lower", lo), ("upper", hi))))
    for n in (9, 14):
        for ex in (50, 80):
            rules.append(Rule(f"stoch_{n}_{ex}", "Stochastic %K", f"Stochastic %K({n}): buy below 20, sell above {ex}",
                              True, (("n", n), ("lower", 20), ("upper", ex))))
    for n in (10, 14):
        for ex in (-50, -20):
            rules.append(Rule(f"willr_{n}_{abs(ex)}", "Williams %R", f"Williams %R({n}): buy below -80, sell above {ex}",
                              True, (("n", n), ("lower", -80), ("upper", ex))))
    for en in (30, 35):
        for ex in (50, 70):
            rules.append(Rule(f"uo_{en}_{ex}", "Ultimate Oscillator",
                              f"Ultimate Oscillator(7,14,28): buy below {en}, sell above {ex}",
                              True, (("lower", en), ("upper", ex))))
    for k in (1.5, 2.0, 2.5):
        rules.append(Rule(f"bb_20_{int(k * 10)}", "Bollinger Bands",
                          f"Bollinger Bands(20, {k}): buy below the lower band, sell above the middle band",
                          False, (("n", 20), ("k", k))))
    for n in (13, 21):
        rules.append(Rule(f"elder_{n}", "Elder-Ray",
                          f"Elder-Ray({n}): buy when the EMA is rising and bear power is negative but rising; sell when the EMA falls",
                          True, (("n", n),)))
    return rules
