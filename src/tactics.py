"""
The 21 trading-tactic rules of the extended study (definitions in DECISIONS.md).

Like the indicator rules, every tactic turns prices into a daily position:
1 (in the index) or 0 (in cash), decided with information available at that
moment only. Prices are DataFrames with one row per day and one column per
market path, so the same code runs on the real market and on 2,000 simulated
ones at once. Rules that depend on their own history (stops, retests, swing
structure) step through the days with all paths updated together.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.rules import Rule

TACTIC_ORDER = [
    "Sell in May", "Turn of the month", "Breakout", "Breakout and retest", "Higher highs and higher lows",
    "Fibonacci retracement", "Candlestick patterns", "Buy the dip", "Trailing stop", "Volatility timing", "Gap fade",
]


def _t(key, family, label, hl, params, uses_open=False, timing="close"):
    return Rule(key, family, label, hl, tuple(params), uses_open, timing, "tactics")


def all_tactics() -> list[Rule]:
    r = [_t("may", "Sell in May", "Sell in May: in the market November to April, in cash May to October", False, ())]
    for k, m in ((1, 3), (2, 4)):
        r.append(_t(f"tom_{k}_{m}", "Turn of the month",
                    f"Turn of the month: in the market for the last {k} and first {m} trading days", False,
                    (("last", k), ("first", m))))
    for n, x in ((20, 10), (55, 20)):
        r.append(_t(f"brk_{n}", "Breakout", f"Breakout: buy above the {n}-day high, sell below the {x}-day low", True,
                    (("n", n), ("exit", x))))
    for n in (20, 55):
        r.append(_t(f"retest_{n}", "Breakout and retest",
                    f"Breakout and retest ({n} days): buy when a breakout level holds on a dip within 10 days", True,
                    (("n", n),)))
    for w in (3, 5):
        r.append(_t(f"hhhl_{w}", "Higher highs and higher lows",
                    f"Higher highs and higher lows (peaks and troughs over {w} days each side)", True, (("w", w),)))
    for ratio, key in ((0.5, "50"), (0.618, "618")):
        r.append(_t(f"fib_{key}", "Fibonacci retracement",
                    f"Fibonacci retracement: buy a {ratio:.1%} pullback after a rise of 5% or more", True,
                    (("r", ratio), ("w", 5), ("rise", 0.05))))
    r.append(_t("engulf", "Candlestick patterns", "Candlestick: bullish engulfing after three lower closes, hold 5 days",
                True, (("pattern", "engulfing"),), uses_open=True))
    r.append(_t("hammer", "Candlestick patterns", "Candlestick: hammer after three lower closes, hold 5 days",
                True, (("pattern", "hammer"),), uses_open=True))
    for d in (0.10, 0.20):
        r.append(_t(f"dip_{int(d * 100)}", "Buy the dip",
                    f"Buy the dip: buy {d:.0%} below the 252-day high, sell when it is regained", True, (("d", d),)))
    for s in (0.05, 0.10):
        r.append(_t(f"trail_{int(s * 100)}", "Trailing stop",
                    f"Trailing stop: sell {s:.0%} below the peak, buy back {s:.0%} above the trough", False, (("s", s),)))
    for n in (20, 60):
        r.append(_t(f"vol_{n}", "Volatility timing",
                    f"Volatility timing: in the market when {n}-day volatility is at or below its 1-year median",
                    False, (("n", n),)))
    for g, key in ((0.005, "05"), (0.01, "10")):
        r.append(_t(f"gap_{key}", "Gap fade", f"Gap fade: buy at an open {g:.1%} or more below the last close, sell at the close",
                    False, (("g", g),), uses_open=True, timing="open_to_close"))
    return r


def _frame(a, like: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame(a, index=like.index, columns=like.columns)


class TacticCalculator:
    """Positions for tactic rules on one set of market paths (days x paths)."""

    def __init__(self, open_, high, low, close):
        self.o, self.h, self.l, self.c = open_, high, low, close
        self.dates = close.index
        self._cache: dict = {}

    # ---------- shared pieces -------------------------------------------------------
    def _calendar_next(self) -> pd.DatetimeIndex:
        """Date of the next trading day (the day a position decided today is held)."""
        if "next" not in self._cache:
            d = self.dates
            self._cache["next"] = pd.DatetimeIndex(list(d[1:]) + [d[-1] + pd.Timedelta(days=1)])
        return self._cache["next"]

    def _swings(self, w: int):
        """Peaks and troughs confirmed w days later: (peak value or NaN, trough value or NaN) per day."""
        key = ("swings", w)
        if key not in self._cache:
            win = 2 * w + 1
            hmax = self.h.rolling(win, center=True, min_periods=win).max()
            lmin = self.l.rolling(win, center=True, min_periods=win).min()
            peak = self.h.where(self.h >= hmax)       # value at the peak day
            trough = self.l.where(self.l <= lmin)
            # known only w days later
            self._cache[key] = (peak.shift(w).to_numpy(), trough.shift(w).to_numpy())
        return self._cache[key]

    def _three_lower_closes(self) -> np.ndarray:
        c = self.c
        return ((c.shift(1) < c.shift(2)) & (c.shift(2) < c.shift(3)) & (c.shift(3) < c.shift(4))).to_numpy()

    # ---------- the rules ----------------------------------------------------------------
    def positions(self, rule: Rule) -> pd.DataFrame:
        p = dict(rule.params)
        f = rule.indicator
        c, h, l = self.c, self.h, self.l
        C = c.to_numpy()
        T, P = C.shape

        if f == "Sell in May":
            held = np.isin(self._calendar_next().month, [11, 12, 1, 2, 3, 4]).astype(float)
            return _frame(np.tile(held[:, None], (1, P)), c)

        if f == "Turn of the month":
            # Trading calendars are published in advance, so knowing which days end a month is
            # not hindsight. The first and last months of the data are usually cut short: for
            # them, weekdays are counted from the month's start or to its end instead.
            dates = self.dates
            d = pd.Series(np.arange(T), index=dates)
            month = dates.to_period("M")
            rank_start = d.groupby(month).rank(method="first").to_numpy().copy()
            rank_end = d.groupby(month).rank(method="first", ascending=False).to_numpy().copy()
            days = dates.values.astype("datetime64[D]")
            first = month == month[0]
            rank_start[first] = np.busday_count(np.datetime64(month[0].start_time.date()), days[first]) + 1
            last = month == month[-1]
            rank_end[last] = np.busday_count(days[last], np.datetime64((month[-1] + 1).start_time.date()))
            inside = (rank_end <= p["last"]) | (rank_start <= p["first"])
            held = np.append(inside[1:], False).astype(float)   # hold today if tomorrow is inside
            return _frame(np.tile(held[:, None], (1, P)), c)

        if f == "Breakout":
            hi = h.rolling(p["n"], min_periods=p["n"]).max().shift(1)
            lo = l.rolling(p["exit"], min_periods=p["exit"]).min().shift(1)
            return _hold(c > hi, c < lo)

        if f == "Breakout and retest":
            n = p["n"]
            hi = h.rolling(n, min_periods=n).max().shift(1).to_numpy()
            lo = l.rolling(n // 2, min_periods=n // 2).min().shift(1).to_numpy()
            L = l.to_numpy()
            pos = np.zeros((T, P))
            inpos = np.zeros(P, bool)
            level = np.full(P, np.nan)
            until = np.full(P, -1)
            entry = np.full(P, np.nan)
            for t in range(T):
                with np.errstate(invalid="ignore"):
                    out = inpos & ((C[t] < 0.98 * entry) | (C[t] < lo[t]))
                    inpos &= ~out
                    armed = ~inpos & (t <= until) & ~np.isnan(level)
                    go = armed & (L[t] <= level * 1.01) & (C[t] > level)
                    inpos |= go
                    entry = np.where(go, level, entry)
                    until = np.where(go, -1, until)
                    brk = ~inpos & (C[t] > hi[t])
                level = np.where(brk, hi[t], level)
                until = np.where(brk, t + 10, until)
                pos[t] = inpos
            return _frame(pos, c)

        if f == "Higher highs and higher lows":
            peaks, troughs = self._swings(p["w"])
            pos = np.zeros((T, P))
            pk1 = np.full(P, np.nan); pk0 = np.full(P, np.nan)     # last and previous known peak
            tr1 = np.full(P, np.nan); tr0 = np.full(P, np.nan)
            broken = np.zeros(P, bool)
            for t in range(T):
                newp = ~np.isnan(peaks[t])
                pk0 = np.where(newp, pk1, pk0); pk1 = np.where(newp, peaks[t], pk1)
                newt = ~np.isnan(troughs[t])
                tr0 = np.where(newt, tr1, tr0); tr1 = np.where(newt, troughs[t], tr1)
                broken &= ~newt                                         # a new trough restarts the structure
                with np.errstate(invalid="ignore"):
                    up = (pk1 > pk0) & (tr1 > tr0)
                    broken |= C[t] < tr1
                pos[t] = up & ~broken
            return _frame(pos, c)

        if f == "Fibonacci retracement":
            peaks, troughs = self._swings(p["w"])
            pos = np.zeros((T, P))
            last_tr = np.full(P, np.nan)
            low_ = np.full(P, np.nan); high_ = np.full(P, np.nan); level = np.full(P, np.nan)
            active = np.zeros(P, bool); inpos = np.zeros(P, bool)
            for t in range(T):
                newt = ~np.isnan(troughs[t])
                last_tr = np.where(newt, troughs[t], last_tr)
                newp = ~np.isnan(peaks[t])
                with np.errstate(invalid="ignore"):
                    setup = newp & ~inpos & (peaks[t] >= (1 + p["rise"]) * last_tr)
                low_ = np.where(setup, last_tr, low_)
                high_ = np.where(setup, peaks[t], high_)
                level = np.where(setup, high_ - p["r"] * (high_ - low_), level)
                active = np.where(newp & ~inpos, setup, active)
                with np.errstate(invalid="ignore"):
                    exit_ = inpos & ((C[t] >= high_) | (C[t] < low_))
                    inpos &= ~exit_
                    active &= ~exit_ & ~(C[t] < low_)
                    go = active & ~inpos & (C[t] <= level) & (C[t] > low_)
                inpos |= go
                active &= ~go
                pos[t] = inpos
            return _frame(pos, c)

        if f == "Candlestick patterns":
            o = self.o
            if p["pattern"] == "engulfing":
                sig = (c.shift(1) < o.shift(1)) & (c > o) & (o <= c.shift(1)) & (c >= o.shift(1))
            else:
                body = (c - o).abs()
                rng_ = h - l
                lower = np.minimum(o, c) - l
                upper = h - np.maximum(o, c)
                sig = (rng_ > 0) & (lower >= 2 * body) & (upper <= 0.25 * rng_)
            sig = sig.to_numpy() & self._three_lower_closes()
            held = pd.DataFrame(sig.astype(float), index=c.index, columns=c.columns).rolling(5, min_periods=1).max()
            return held

        if f == "Buy the dip":
            peak = h.rolling(252, min_periods=252).max().to_numpy()
            pos = np.zeros((T, P))
            inpos = np.zeros(P, bool)
            target = np.full(P, np.nan)
            for t in range(T):
                with np.errstate(invalid="ignore"):
                    out = inpos & (C[t] >= target)
                    inpos &= ~out
                    go = ~inpos & (C[t] <= (1 - p["d"]) * peak[t])
                target = np.where(go, peak[t], target)
                inpos |= go
                pos[t] = inpos
            return _frame(pos, c)

        if f == "Trailing stop":
            s = p["s"]
            pos = np.zeros((T, P))
            inpos = np.ones(P, bool)
            peak = C[0].copy(); trough = C[0].copy()
            for t in range(T):
                peak = np.where(inpos, np.maximum(peak, C[t]), peak)
                trough = np.where(~inpos, np.minimum(trough, C[t]), trough)
                sell = inpos & (C[t] <= (1 - s) * peak)
                buy = ~inpos & (C[t] >= (1 + s) * trough)
                trough = np.where(sell, C[t], trough)
                peak = np.where(buy, C[t], peak)
                inpos = (inpos & ~sell) | buy
                pos[t] = inpos
            return _frame(pos, c)

        if f == "Volatility timing":
            n = p["n"]
            vol = np.log(c).diff().rolling(n, min_periods=n).std()
            med = vol.rolling(252, min_periods=252).median()
            return (vol <= med).astype(float)

        if f == "Gap fade":
            # decided at the open of day t from the open and the previous close; held until t's close
            return (self.o <= (1 - p["g"]) * c.shift(1)).astype(float)

        raise ValueError(f"unknown tactic: {f}")


def _hold(enter: pd.DataFrame, exit_: pd.DataFrame) -> pd.DataFrame:
    state = (enter.astype("float64") * np.nan).mask(enter, 1.0).mask(exit_, 0.0)
    return state.ffill().fillna(0.0)
