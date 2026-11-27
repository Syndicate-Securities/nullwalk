"""Turn positions into daily returns, and returns into scores."""
from __future__ import annotations

import numpy as np
import pandas as pd


def strategy_returns(position: pd.DataFrame, close: pd.DataFrame, cost: float) -> pd.DataFrame:
    """
    Daily strategy return.

    The position decided at day t-1's close earns day t's index return.
    A trading cost is charged on the day the position changes.
    """
    index_return = close.pct_change()
    held = position.shift(1)
    trades = position.diff().abs()
    return (held * index_return - cost * trades).fillna(0.0)


def sharpe(returns: pd.DataFrame, periods: int = 252) -> np.ndarray:
    """Annualised Sharpe ratio of each column (cash earns 0%). Zero if a column never varies."""
    mu = returns.mean(axis=0).to_numpy()
    sd = returns.std(axis=0, ddof=1).to_numpy()
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(sd > 0, mu / sd * np.sqrt(periods), 0.0)


def summary(position: pd.Series, returns: pd.Series, periods: int = 252) -> dict:
    """Plain performance figures for one rule on the real data (over the rows given)."""
    growth = (1.0 + returns).cumprod()
    years = len(returns) / periods
    held = position.shift(1).reindex(returns.index).fillna(0.0)
    sd = returns.std(ddof=1)
    return {
        "annual_return": float(growth.iloc[-1] ** (1.0 / years) - 1.0),
        "annual_volatility": float(sd * np.sqrt(periods)),
        "sharpe": float(returns.mean() / sd * np.sqrt(periods)) if sd > 0 else 0.0,
        "max_drawdown": float((growth / growth.cummax() - 1.0).min()),
        "time_in_market": float(held.mean()),
        "position_changes": int(position.diff().abs().reindex(returns.index).fillna(0.0).sum()),
    }
