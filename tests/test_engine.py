"""Rules, backtest, benchmarks and the p-value."""
import numpy as np
import pandas as pd

from src import nulls
from src.backtest import sharpe, strategy_returns
from src.reality_check import ScoreTable
from src.rules import Rule, all_rules, hold_between


def test_45_rules_with_unique_keys():
    rules = all_rules()
    assert len(rules) == 45
    assert len({r.key for r in rules}) == 45


def test_hold_between_matches_a_simple_loop():
    rng = np.random.default_rng(2)
    x = rng.uniform(0, 100, (400, 3))
    enter, exit_ = pd.DataFrame(x < 25), pd.DataFrame(x > 60)
    fast = hold_between(enter, exit_).to_numpy()
    for col in range(3):
        pos, ref = 0.0, []
        for t in range(400):
            if pos == 0 and enter.iat[t, col]:
                pos = 1.0
            elif pos == 1 and exit_.iat[t, col]:
                pos = 0.0
            ref.append(pos)
        np.testing.assert_array_equal(fast[:, col], ref)


def test_strategy_returns_small_example():
    close = pd.DataFrame({0: [100.0, 110.0, 99.0, 99.0]})
    position = pd.DataFrame({0: [1.0, 1.0, 0.0, 0.0]})
    r = strategy_returns(position, close, cost=0.01)[0].to_numpy()
    np.testing.assert_allclose(r, [0.0, 0.10, -0.10 - 0.01, 0.0])


def test_sharpe_is_zero_without_variation():
    assert sharpe(pd.DataFrame({0: [0.0] * 10}))[0] == 0.0


def test_shuffle_keeps_each_day_and_the_end_price():
    rng = np.random.default_rng(3)
    T = 200
    c = pd.Series(100 * np.exp(np.cumsum(rng.normal(0, 0.01, T))))
    h, l = c * 1.01, c * 0.99
    H, L, C = nulls.shuffled_bars(h, l, c, 50, rng)
    real_ratios = np.sort(c.to_numpy()[1:] / c.to_numpy()[:-1])
    for p in range(50):
        path = C[p].to_numpy()
        np.testing.assert_allclose(np.sort(path[1:] / path[:-1]), real_ratios)
    np.testing.assert_allclose(C.iloc[-1].to_numpy(), c.iloc[-1])
    assert (H.to_numpy() >= L.to_numpy()).all()


def test_shuffle_segment_leaves_other_rows_real():
    rng = np.random.default_rng(4)
    c = pd.Series(100 * np.exp(np.cumsum(rng.normal(0, 0.01, 300))))
    _, _, C = nulls.shuffled_bars(c * 1.01, c * 0.99, c, 20, rng, start=100, stop=200)
    np.testing.assert_allclose(C.iloc[:100].to_numpy(), np.tile(c.iloc[:100].to_numpy()[:, None], (1, 20)))
    np.testing.assert_allclose(C.iloc[199:].to_numpy(), np.tile(c.iloc[199:].to_numpy()[:, None], (1, 20)))


def test_p_value_false_alarm_rate_is_controlled():
    # When the real score is exchangeable with the simulated ones, p <= 5% about 5% of the time.
    rng = np.random.default_rng(5)
    rules = [Rule(f"r{i}", "x", "x", False, ()) for i in range(10)]
    hits, trials, B = 0, 4000, 199
    for _ in range(trials):
        table = ScoreTable(rules, rng.normal(size=(B + 1, 10)))
        hits += table.p_value()[0] <= 0.05
    assert abs(hits / trials - 0.05) < 0.012


def test_every_rule_gives_valid_positions():
    from src.rules import PositionCalculator
    rng = np.random.default_rng(6)
    c = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0, 0.01, (500, 4)), axis=0)))
    calc = PositionCalculator(c * 1.01, c * 0.99, c)
    for rule in all_rules():
        pos = calc.positions(rule).to_numpy()
        assert set(np.unique(pos)) <= {0.0, 1.0}, rule.key
