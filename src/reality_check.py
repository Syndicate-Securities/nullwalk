"""
The score table and the p-value.

Row 0 of the score table holds each rule's Sharpe ratio on the real data;
rows 1..B hold the same rules' Sharpe ratios on B patternless paths. Every rule
is run on the SAME paths, so for any set of rules the best score on each path
can be read off the table.

p-value for a set of rules A:
    p = (1 + #{b : max_{k in A} S[b, k] >= max_{k in A} S[0, k]}) / (B + 1)
If no rule in A has predictive power, the real best is just one more draw among
B + 1 exchangeable values, so P(p <= alpha) <= alpha however many rules A holds.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from src import garch, nulls
from src.backtest import sharpe, strategy_returns
from src.rules import PositionCalculator, Rule


@dataclass
class ScoreTable:
    rules: list
    scores: np.ndarray  # shape (B + 1, number of rules); row 0 is the real data
    info: dict = field(default_factory=dict)

    def columns(self, keys=None) -> list[int]:
        if keys is None:
            return list(range(len(self.rules)))
        wanted = set(keys)
        return [i for i, r in enumerate(self.rules) if r.key in wanted]

    def p_value(self, keys=None) -> tuple[float, float]:
        """Adjusted p-value for the best of the given rules, and its standard error."""
        cols = self.columns(keys)
        best_real = self.scores[0, cols].max()
        best_null = self.scores[1:, cols].max(axis=1)
        B = len(best_null)
        p = (1 + np.count_nonzero(best_null >= best_real)) / (B + 1)
        return float(p), float(np.sqrt(p * (1 - p) / B))

    def summary(self, keys=None) -> dict:
        """p-value for the best of the given rules, with the luck distribution it is compared against."""
        p, se = self.p_value(keys)
        best = self.best_rule(keys)
        luck = self.scores[1:, self.columns(keys)].max(axis=1)
        return {"p": p, "se": se, "best_rule": best.key,
                "best_sharpe": float(self.scores[0, self.columns([best.key])[0]]),
                "luck_best_sharpe_median": float(np.median(luck)),
                "luck_best_sharpe_95th": float(np.percentile(luck, 95))}

    def best_rule(self, keys=None) -> Rule:
        cols = self.columns(keys)
        return self.rules[cols[int(np.argmax(self.scores[0, cols]))]]


def _scores(rules, high, low, close, eval_rows: slice, cost: float) -> np.ndarray:
    calc = PositionCalculator(high, low, close)
    out = np.empty((close.shape[1], len(rules)))
    for j, rule in enumerate(rules):
        returns = strategy_returns(calc.positions(rule), close, cost).iloc[eval_rows]
        out[:, j] = sharpe(returns)
    return out


def build_score_table(rules: list[Rule], prices: pd.DataFrame, eval_rows: slice, null: str,
                      n_sims: int, seed, cost: float, sim_rows: tuple[int, int | None],
                      chunk: int = 500) -> ScoreTable:
    """
    Score every rule on the real prices and on n_sims patternless paths.

    eval_rows  rows over which the Sharpe ratio is measured
    null       "shuffle", "random_walk" or "turbulence"
    sim_rows   (start, stop) rows that are shuffled or simulated
    """
    if null == "random_walk" and any(r.uses_high_low for r in rules):
        raise ValueError("the random-walk benchmark only supports rules that use closing prices")
    h, l, c = prices["High"], prices["Low"], prices["Close"]
    real = _scores(rules, h.to_frame(0), l.to_frame(0), c.to_frame(0), eval_rows, cost)

    info = {}
    if null == "turbulence":
        start, stop = sim_rows[0], len(c) if sim_rows[1] is None else sim_rows[1]
        log_ret = np.log(c.to_numpy()[1:] / c.to_numpy()[:-1])[start - 1:stop - 1]
        model = garch.fit(log_ret)
        info["garch"] = model.as_dict()

    rng = np.random.default_rng(seed)
    blocks, done = [real], 0
    while done < n_sims:
        k = min(chunk, n_sims - done)
        if null == "shuffle":
            H, L, C = nulls.shuffled_bars(h, l, c, k, rng, *sim_rows)
        elif null == "random_walk":
            H = L = None
            C = nulls.random_walk(c, k, rng, *sim_rows)
        elif null == "turbulence":
            H, L, C = nulls.turbulence(h, l, c, k, rng, model, *sim_rows)
        else:
            raise ValueError(f"unknown benchmark: {null}")
        blocks.append(_scores(rules, H, L, C, eval_rows, cost))
        done += k
    return ScoreTable(list(rules), np.vstack(blocks), info)
