# NullBench: calibration checks

Synthetic markets built from the S&P 500's real days, tested like the real data: all 45 rules, full period, 199 simulated markets per test. A market 'passes' if p ≤ 5%.

## False alarms: markets with no direction pattern

| Synthetic market | Benchmark | Markets | Passed (should be about 5%) |
|---|---|---|---|
| No pattern (real days in random order, drawn with replacement) | Shuffled days | 200 | 4.0% ± 2.8% |
| Turbulent spells, no direction pattern | Shuffled days | 200 | 12.0% ± 4.6% |
| Turbulent spells, no direction pattern | Turbulence kept | 200 | 6.0% ± 3.4% |

Passed, by indicator (best of that indicator's rules):

| Indicator | No pattern vs shuffled days | Turbulent spells, no direction pattern vs shuffled days | Turbulent spells, no direction pattern vs turbulence kept |
|---|---|---|---|
| SMA crossover | 3.0% | 20.0% | 7.0% |
| EMA crossover | 4.5% | 23.0% | 8.5% |
| MACD | 4.0% | 10.5% | 6.5% |
| RSI | 5.0% | 3.0% | 3.5% |
| Stochastic RSI | 7.5% | 1.5% | 2.0% |
| Stochastic %K | 4.0% | 2.5% | 3.5% |
| Williams %R | 7.5% | 2.5% | 3.5% |
| Ultimate Oscillator | 9.0% | 3.5% | 4.5% |
| Bollinger Bands | 7.5% | 3.5% | 5.5% |
| Elder-Ray | 3.0% | 17.0% | 8.0% |

## Detection: markets with a planted pattern (against shuffled days)

| Planted pattern | Strength | Markets | Detected |
|---|---|---|---|
| Trend spells: expected return wanders slowly | 20% a year (standard deviation) | 100 | 12% ± 6% |
| Trend spells: expected return wanders slowly | 30% a year (standard deviation) | 100 | 37% ± 10% |
| Trend spells: expected return wanders slowly | 50% a year (standard deviation) | 100 | 77% ± 8% |
| Next-day bounce: moves partly reverse the next day | correlation -0.10 | 100 | 4% ± 4% |
| Next-day bounce: moves partly reverse the next day | correlation -0.20 | 100 | 23% ± 8% |
| Next-day bounce: moves partly reverse the next day | correlation -0.40 | 100 | 80% ± 8% |

*Educational project. Not investment advice.*
