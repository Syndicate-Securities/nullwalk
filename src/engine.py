"""
Engine of the extended study.

Scores any mix of indicator and tactic rules on a market and on patternless
copies of it, at several trading costs at once, long-only and long/short.
Cash earns nothing (index and long studies) or an interest rate (realistic
study, where the Sharpe ratio is measured on returns above that rate).

For the first six indices, the shuffled-days and turbulence-kept markets are
drawn exactly as in the first study (same seeds, same random numbers), so the
45 indicator rules score identically there.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

import config
from src import garch, nulls
from src.data import load_cash, load_prices, opens_usable
from src.rules import PositionCalculator, all_rules
from src.tactics import TacticCalculator, all_tactics

COSTS = tuple(config.COST_GRID)
MAIN = COSTS.index(config.COST_PER_CHANGE)
BENCH_IDS = {"shuffle": 0, "random_walk": 1, "turbulence": 2, "wild": 3}
STUDY_OFFSET = {"index": 0, "realistic": 100, "long": 200}
PERIOD_IDS = {"full": 0, "in_sample": 1, "confirmation": 2, "era0": 3, "era1": 4, "era2": 5}
CHUNK = 500


def all_rules_extended() -> list:
    return all_rules() + all_tactics()


# The gap fade trades within one day (buy at the open after a gap down, sell at the close). Every
# benchmark here keeps each day's bar whole, so the link between a day's gap and the rest of that
# day survives in every patternless copy and the benchmarks cannot judge it. It is left out of the
# families and tested on its own (scripts/gap_fade.py; DECISIONS.md, changes after the review).
TESTED_SEPARATELY = ("gap_05", "gap_10")


def family_columns() -> dict:
    rules = all_rules_extended()
    keep = [i for i, r in enumerate(rules) if r.key not in TESTED_SEPARATELY]
    return {"indicators": [i for i in keep if rules[i].family == "indicators"],
            "tactics": [i for i in keep if rules[i].family == "tactics"], "all": keep}


class Positions:
    def __init__(self, o, h, l, c):
        self.ind = PositionCalculator(h, l, c)
        self.tac = TacticCalculator(o, h, l, c)

    def __call__(self, rule) -> np.ndarray:
        calc = self.tac if rule.family == "tactics" else self.ind
        return np.nan_to_num(calc.positions(rule).to_numpy(dtype="float64"))


def _sharpe(x: np.ndarray) -> np.ndarray:
    mu = x.mean(axis=0)
    sd = x.std(axis=0, ddof=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(sd > 0, mu / sd * np.sqrt(config.TRADING_DAYS_PER_YEAR), 0.0)


def daily_returns(rule, pos: np.ndarray, O: np.ndarray, C: np.ndarray, cash=None):
    """Gross daily returns (above cash when cash is given) and the number of trades each day."""
    if rule.timing == "open_to_close":
        day = np.zeros_like(C)
        day[1:] = C[1:] / O[1:] - 1.0
        excess = day if cash is None else day - cash[:, None]
        return pos * excess, 2.0 * pos
    r = np.zeros_like(C)
    r[1:] = C[1:] / C[:-1] - 1.0
    excess = r if cash is None else r - cash[:, None]
    held = np.zeros_like(pos)
    held[1:] = pos[:-1]
    trades = np.zeros_like(pos)
    trades[1:] = np.abs(np.diff(pos, axis=0))
    return held * excess, trades


def score(rules, o, h, l, c, rows: slice, cash=None, long_short: bool = True):
    """Long-only Sharpe ratios at every cost, shape (costs, paths, rules); long/short at the main cost."""
    O, C = o.to_numpy(), c.to_numpy()
    P = C.shape[1]
    calc = Positions(o, h, l, c)
    out = np.empty((len(COSTS), P, len(rules)))
    ls_out = np.full((P, len(rules)), np.nan)          # filled only when long_short is True
    for j, rule in enumerate(rules):
        pos = calc(rule)
        gross, trades = daily_returns(rule, pos, O, C, cash)
        g, t = gross[rows], trades[rows]
        for k, cost in enumerate(COSTS):
            out[k, :, j] = _sharpe(g - cost * t)
        if long_short:
            if rule.timing == "open_to_close":       # a day trade has no short version: same as long
                ls_out[:, j] = out[MAIN, :, j]
            else:
                lg, lt = daily_returns(rule, 2.0 * pos - 1.0, O, C, None)
                ls_out[:, j] = _sharpe(lg[rows] - COSTS[MAIN] * lt[rows])
    return out, ls_out


def simulate(null: str, px: pd.DataFrame, k: int, rng, sim_rows, model=None):
    o, h, l, c = (px[x] for x in ("Open", "High", "Low", "Close"))
    if null == "shuffle":
        return nulls.shuffled_ohlc(o, h, l, c, k, rng, *sim_rows)
    if null == "turbulence":
        return nulls.turbulence_ohlc(o, h, l, c, k, rng, model, *sim_rows)
    if null == "wild":
        return nulls.wild_ohlc(o, h, l, c, k, rng, *sim_rows)
    if null == "random_walk":
        C = nulls.random_walk(c, k, rng, *sim_rows)
        return C, C, C, C              # only closing-price rules are scored on it
    raise ValueError(null)


def period_rows(dates: pd.DatetimeIndex, study: str, period: str):
    """(rows scored, (first, last + 1) rows simulated) for a period."""
    T, W = len(dates), config.WARMUP_DAYS
    split = int(np.searchsorted(dates, pd.Timestamp(config.LONG_SPLIT_DATE if study == "long" else config.SPLIT_DATE)))
    if period == "full":
        return slice(W, T), (1, T)
    if period == "in_sample":
        return slice(W, split), (1, split)
    if period == "confirmation":
        return slice(split, T), (split, T)
    a, b = list(config.ERAS.values())[int(period[-1])]
    start = max(int(np.searchsorted(dates, pd.Timestamp(a))), W)
    stop = int(np.searchsorted(dates, pd.Timestamp(b), side="right"))
    return slice(start, stop), (max(start, 1), stop)


def available(rules, ticker: str, null: str) -> list[bool]:
    usable = opens_usable(ticker)
    return [(r.closes_only or null != "random_walk") and (usable or not r.uses_open) for r in rules]


def market(study: str, ticker: str) -> pd.DataFrame:
    return load_prices(ticker, "long" if study == "long" else "main", "etf" if study == "realistic" else "index")


def score_cube(px: pd.DataFrame, rules, avail, rows: slice, sim_rows, null: str, n_sims: int, seed,
               cash=None, ls: bool = False, model=None):
    """Score table (costs, 1 + n_sims, rules) of a market and its patternless copies; NaN for rules left out."""
    use = [r for r, a in zip(rules, avail) if a]
    real = score(use, *(px[x].to_frame(0) for x in ("Open", "High", "Low", "Close")), rows, cash, ls)
    longs, shorts = [real[0]], [real[1]]
    rng = np.random.default_rng(seed)
    done = 0
    while done < n_sims:
        k = min(CHUNK, n_sims - done)
        sims = simulate(null, px, k, rng, sim_rows, model)
        s = score(use, *sims, rows, cash, ls)
        longs.append(s[0]); shorts.append(s[1])
        done += k
    cube_use = np.concatenate(longs, axis=1)                 # (costs, B + 1, used rules)
    ls_use = np.concatenate(shorts, axis=0)                  # (B + 1, used rules)
    cube = np.full(cube_use.shape[:2] + (len(rules),), np.nan, dtype="float32")
    lsc = np.full((cube_use.shape[1], len(rules)), np.nan, dtype="float32")
    idx = [i for i, a in enumerate(avail) if a]
    cube[:, :, idx] = cube_use
    lsc[:, idx] = ls_use
    return cube, lsc


def turbulence_model(px: pd.DataFrame, sim_rows):
    lc = np.log(px["Close"].to_numpy()[1:] / px["Close"].to_numpy()[:-1])
    return garch.fit(lc[sim_rows[0] - 1:sim_rows[1] - 1])


def run_job(job: dict) -> dict:
    """One score table: a study, an index, a benchmark and a period."""
    study, ticker, null, period = job["study"], job["ticker"], job["null"], job["period"]
    n_sims = job.get("n_sims", config.N_SIMULATIONS)
    px = market(study, ticker)
    rules = all_rules_extended()
    avail = available(rules, ticker, null)
    rows, sim_rows = period_rows(px.index, study, period)
    cash = load_cash(ticker, px.index) if study == "realistic" else None
    ls = study == "index"
    seed = [config.RANDOM_SEED, config.index_number(ticker), BENCH_IDS[null] + STUDY_OFFSET[study], PERIOD_IDS[period]]
    model = turbulence_model(px, sim_rows) if null == "turbulence" else None
    cube, lsc = score_cube(px, rules, avail, rows, sim_rows, null, n_sims, seed, cash, ls, model)
    return {"job": job, "keys": [r.key for r in rules], "available": avail, "long": cube,
            "ls": lsc if ls else None, "garch": model.as_dict() if model else None,
            "dates": [str(px.index[rows.start].date()), str(px.index[rows.stop - 1].date())],
            "trading_days": int(rows.stop - rows.start)}


# ---- p-values from a score table --------------------------------------------------------------

def p_value(table: np.ndarray, cols) -> tuple[float, float, int]:
    """(p, standard error, column of the best real rule) for the best of the given columns."""
    sub = table[:, cols].astype("float64")
    best = sub.max(axis=1)
    B = len(best) - 1
    p = (1 + np.count_nonzero(best[1:] >= best[0])) / (B + 1)
    return float(p), float(np.sqrt(p * (1 - p) / B)), int(cols[int(np.argmax(sub[0]))])
