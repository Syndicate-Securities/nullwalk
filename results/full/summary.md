# NullBench: full study

All 45 rules (10 indicators) on six indices. Data 2016-11-26 to 2026-11-25; the first 252 trading days only warm up the indicators. 2,000 simulated markets per benchmark, cost 0.05% per change of position, random seed 20261127.

**p-value**: how often a market with no pattern produces a best rule at least as good as the best rule on the real data. The ± range is two standard errors from using a finite number of simulated markets.

## Headline: best of 45 rules, against shuffled days

| Index | Best rule | Its Sharpe | Buy and hold Sharpe | Best from luck: median | 95th percentile | p-value |
|---|---|---|---|---|---|---|
| S&P 500 | In the market while EMA(12) is above EMA(100) | 0.80 | 0.69 | 0.91 | 1.19 | 78.0% ± 1.9% |
| Nasdaq Composite | In the market while EMA(12) is above EMA(100) | 0.79 | 0.70 | 0.94 | 1.22 | 85.6% ± 1.6% |
| Dow Jones Industrial Average | In the market while MACD(5,35) is above its 5-day signal line | 0.63 | 0.55 | 0.84 | 1.14 | 94.2% ± 1.0% |
| FTSE 100 | RSI(9): buy below 30, sell above 70 | 0.58 | 0.32 | 0.68 | 1.00 | 73.0% ± 2.0% |
| KOSPI | In the market while EMA(12) is above EMA(50) | 0.76 | 0.41 | 0.77 | 1.06 | 51.8% ± 2.2% |
| Straits Times Index | In the market while MACD(5,35) is above its 5-day signal line | 0.91 | 0.36 | 0.74 | 1.03 | 16.3% ± 1.7% |

Across the six indices, the indicators would count as beating luck somewhere only if one index had p below 0.83% (5% divided by 6). The lowest p-value is 16.3%, so **no index passes**.

## Robustness checks (best of the rules tested, full period)

| Index | Turbulence kept (45 rules) | Random walk (31 closing-price rules) | Cost 0.10% (45 rules) |
|---|---|---|---|
| S&P 500 | 84.8% ± 1.6% | 62.7% ± 2.2% | 74.4% ± 2.0% |
| Nasdaq Composite | 87.0% ± 1.5% | 67.5% ± 2.1% | 82.6% ± 1.7% |
| Dow Jones Industrial Average | 93.1% ± 1.1% | 75.0% ± 1.9% | 94.7% ± 1.0% |
| FTSE 100 | 72.2% ± 2.0% | 63.8% ± 2.1% | 70.1% ± 2.0% |
| KOSPI | 58.2% ± 2.2% | 46.6% ± 2.2% | 48.0% ± 2.2% |
| Straits Times Index | 15.7% ± 1.6% | 22.3% ± 1.9% | 48.8% ± 2.2% |

## Choose, then confirm

The best of the 45 rules on the choosing period, tested on its own over the confirmation period.

| Index | Chosen rule | Sharpe when choosing | Sharpe when confirming | Buy and hold when confirming | Time in market when confirming | p (shuffled days) | p (turbulence kept) |
|---|---|---|---|---|---|---|---|
| S&P 500 | In the market while EMA(12) is above EMA(100) | 0.71 | 0.92 | 1.03 | 86% | 33.1% ± 2.1% | 49.6% ± 2.2% |
| Nasdaq Composite | In the market while SMA(10) is above SMA(200) | 0.68 | 0.87 | 1.00 | 89% | 34.5% ± 2.1% | 47.6% ± 2.2% |
| Dow Jones Industrial Average | In the market while MACD(5,35) is above its 5-day signal line | 0.87 | 0.21 | 0.76 | 48% | 64.6% ± 2.1% | 68.0% ± 2.1% |
| FTSE 100 | RSI(9): buy below 30, sell above 70 | 0.40 | 1.06 | 0.79 | 40% | 9.5% ± 1.3% | 8.4% ± 1.2% |
| KOSPI | In the market while MACD(8,17) is above its 9-day signal line | 0.65 | 0.19 | 0.68 | 51% | 74.7% ± 1.9% | 77.5% ± 1.9% |
| Straits Times Index | In the market while MACD(5,35) is above its 5-day signal line | 0.79 | 1.15 | 0.97 | 48% | 4.6% ± 0.9% | 4.7% ± 0.9% |

The same across-index rule applies here: with six confirmation tests, a pass somewhere needs p below 0.83%.

Precision check, added after the results were seen (see DECISIONS.md): the Straits Times Index confirmation test rerun with 20,000 simulated markets gives p = 4.31% ± 0.29% against shuffled days and 4.82% ± 0.30% with turbulence kept.

## Each indicator on its own (best of its rules, full period, shuffled days)

Adjusted for the rules within each indicator, but not for testing ten indicators.

| Indicator | S&P 500 | Nasdaq Composite | Dow Jones Industrial Average | FTSE 100 | KOSPI | Straits Times Index |
|---|---|---|---|---|---|---|
| SMA crossover | 49% | 43% | 78% | 95% | 16% | 51% |
| EMA crossover | 30% | 34% | 78% | 94% | 8% | 76% |
| MACD | 34% | 60% | 24% | 43% | 28% | 1% |
| RSI | 70% | 52% | 61% | 41% | 53% | 75% |
| Stochastic RSI | 78% | 65% | 60% | 20% | 69% | 74% |
| Stochastic %K | 82% | 72% | 72% | 44% | 91% | 73% |
| Williams %R | 76% | 85% | 73% | 40% | 90% | 95% |
| Ultimate Oscillator | 75% | 93% | 55% | 83% | 94% | 84% |
| Bollinger Bands | 62% | 83% | 78% | 20% | 77% | 82% |
| Elder-Ray | 83% | 46% | 52% | 94% | 6% | 2% |

## Turbulence model fitted to each index (full period)

| Index | α (reaction to a surprise) | γ (extra reaction after a fall) | β (persistence) | α + γ/2 + β |
|---|---|---|---|---|
| S&P 500 | 0.044 | 0.212 | 0.824 | 0.975 |
| Nasdaq Composite | 0.024 | 0.169 | 0.868 | 0.977 |
| Dow Jones Industrial Average | 0.051 | 0.199 | 0.825 | 0.975 |
| FTSE 100 | 0.024 | 0.234 | 0.804 | 0.945 |
| KOSPI | 0.103 | 0.105 | 0.827 | 0.983 |
| Straits Times Index | 0.095 | 0.169 | 0.716 | 0.895 |

*Educational project. Not investment advice.*
