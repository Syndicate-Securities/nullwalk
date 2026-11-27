# NullBench v1: S&P 500, RSI and the Ultimate Oscillator

Scored from 2017-11-28 to 2026-11-25 (the year before is used to warm up the indicators). 13 rules, 2,000 patternless markets made by shuffling the real days, cost 0.05% per change of position, random seed 20261127.

**p-value**: how often a patternless market produces a best rule at least as good as the best rule on the real data. A rule passes if this is below 5%. The ± range is two standard errors from using 2,000 simulations.

## Main tests

| Test | Best rule on real data | Its Sharpe | Best from luck: median | Best from luck: 95th percentile | p-value |
|---|---|---|---|---|---|
| All 13 rules | RSI(14): buy below 30, sell above 70 | 0.58 | 0.73 | 1.12 | 76.6% ± 1.9% |
| RSI rules only | RSI(14): buy below 30, sell above 70 | 0.58 | 0.69 | 1.07 | 69.6% ± 2.1% |
| Ultimate Oscillator rules only | Ultimate Oscillator(7,14,28): buy below 30, sell above 70 | 0.38 | 0.56 | 0.98 | 74.5% ± 1.9% |
| All 13 rules, cost 0.10% | RSI(21): buy below 30, sell above 70 | 0.57 | 0.71 | 1.09 | 75.2% ± 1.9% |
| RSI rules, random-walk benchmark | RSI(14): buy below 30, sell above 70 | 0.58 | 0.67 | 1.08 | 67.3% ± 2.1% |

Buy and hold over the same period: Sharpe 0.69, 12.0% a year, largest fall -33.9%.

## Choose, then confirm

The best rule up to 2022-11-28 was chosen, then tested on its own on the following four years.

| Period | Rule's Sharpe | Buy and hold Sharpe | Time in market | p-value |
|---|---|---|---|---|
| Choosing (2017-11-28 to 2022-11-28), best of 13 | 0.48 | 0.51 | 33.9% | 88.6% ± 1.4% |
| Confirming (2022-11-28 to 2026-11-25), chosen rule only | 1.00 | 1.03 | 7.9% | 13.1% ± 1.5% |

Chosen rule: RSI(21): buy below 30, sell above 70. Changes of position during the confirmation period: enter 2025-04-04, exit 2025-07-25, enter 2026-11-20.

## Every rule over the full period

The p-value here treats each rule on its own, as if it were the only rule tested, so it is not adjusted for testing 13.

| Rule | Sharpe | Return a year | Time in market | Changes | p-value on its own | Index return a year when held (real / shuffled) | Index volatility when held (real / shuffled) |
|---|---|---|---|---|---|---|---|
| RSI(9): buy below 30, sell above 50 | 0.37 | +4.0% | 12.8% | 63 | 39.7% | +39.5% / +12.9% | 35.5% / 18.1% |
| RSI(9): buy below 30, sell above 70 | 0.45 | +6.1% | 38.2% | 37 | 53.0% | +19.3% / +14.0% | 26.0% / 18.2% |
| RSI(9): buy below 20, sell above 50 | 0.04 | -0.2% | 3.6% | 13 | 70.1% | +13.1% / +15.8% | 56.2% / 17.6% |
| RSI(14): buy below 30, sell above 50 | 0.26 | +2.4% | 8.4% | 27 | 53.0% | +39.3% / +15.1% | 42.7% / 17.9% |
| RSI(14): buy below 30, sell above 70 | 0.58 | +8.1% | 37.3% | 21 | 32.2% | +24.6% / +14.4% | 25.7% / 18.2% |
| RSI(14): buy below 20, sell above 50 | 0.10 | +0.5% | 2.5% | 6 | 56.5% | +42.9% / +20.2% | 64.2% / 16.5% |
| RSI(21): buy below 30, sell above 50 | 0.23 | +1.9% | 3.7% | 9 | 52.8% | +68.7% / +17.0% | 57.2% / 17.6% |
| RSI(21): buy below 30, sell above 70 | 0.57 | +6.8% | 22.3% | 7 | 31.8% | +33.2% / +15.9% | 27.2% / 18.2% |
| RSI(21): buy below 20, sell above 50 | 0.00 | +0.0% | 0.0% | 0 | 92.9% | – / +24.9% | – / 15.7% |
| Ultimate Oscillator(7,14,28): buy below 30, sell above 50 | 0.18 | +1.3% | 5.7% | 31 | 48.9% | +34.9% / +14.1% | 42.5% / 17.4% |
| Ultimate Oscillator(7,14,28): buy below 30, sell above 70 | 0.38 | +4.4% | 23.6% | 25 | 48.5% | +22.8% / +14.6% | 28.2% / 18.2% |
| Ultimate Oscillator(7,14,28): buy below 35, sell above 50 | 0.07 | +0.2% | 10.9% | 51 | 69.4% | +10.8% / +14.3% | 36.4% / 18.0% |
| Ultimate Oscillator(7,14,28): buy below 35, sell above 70 | 0.29 | +3.4% | 37.4% | 33 | 75.8% | +12.7% / +13.6% | 26.1% / 18.2% |

The last two columns describe the index on the days each rule held it; the shuffled figure is the median over 500 shuffled markets. They are descriptive, not tests.

Python 3.15.2, NumPy 2.5.5, pandas 3.1.1.

*Educational project. Not investment advice.*
