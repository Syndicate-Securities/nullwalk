# Design decisions

Fixed on 27 November 2026, before any results were seen. The values used by the code live in `config.py`.

| Decision | Choice | Reason |
|---|---|---|
| Question | Do popular technical indicators beat a random walk on major stock indices? | |
| Indices | S&P 500 (^GSPC), Nasdaq Composite (^IXIC), Dow Jones (^DJI), FTSE 100 (^FTSE), KOSPI (^KS11), STI (^STI) | Major global markets, plus Singapore and Korea |
| Data | Daily open, high, low, close from Yahoo Finance; price indices (dividends not included) | Free and widely used |
| Window | 26 Nov 2016 to 25 Nov 2026 (ten years), frozen | Ten full years; the report and the website match |
| Warm-up | The first 252 trading days are used only to warm up the indicators and are not scored | The slowest indicator (200-day moving average) needs 200 days of history |
| Split | Rules chosen on 26 Nov 2016 to 25 Nov 2022 (scored after the warm-up); confirmed on 26 Nov 2022 to 25 Nov 2026 | Out-of-sample check |
| Positions | Long or flat (in the index, or in cash earning 0%) | No short-selling complications; the 0% cash assumption is listed as a limitation |
| Timing | Signal at day t's close; the position earns day t+1's return | No look-ahead |
| Costs | 0.05% per position change; re-run at 0.10% | Realistic for index funds, plus a sensitivity check |
| Score | Annualised Sharpe ratio of daily strategy returns | One comparable number per rule |
| Benchmarks | Shuffled daily bars (default, all indicators); simulated random walk (closing-price indicators only) | Shuffling keeps real daily ranges and fat tails but destroys any pattern |
| Simulations | 2,000 per benchmark, fixed random seed | Standard error of about 0.005 at p = 0.05 |
| Threshold | 5%, always reported as p plus or minus two standard errors | |
| Indicators | SMA crossover, EMA crossover, MACD, RSI, Stochastic RSI, Stochastic %K, Williams %R, Ultimate Oscillator, Bollinger Bands, Elder-Ray Bull/Bear Power (45 rules) | Widely used; volume-based indicators excluded because free index volume data is unreliable |

## Updating the data later

Change the dates in `config.py` and re-run the pipeline. Each date window is stored separately, so earlier versions are never overwritten. Which window is the headline result for the application must be decided before the new results are seen.

## Data notes (recorded 27 November 2026, after the download, before any results)

- All six files match their recorded fingerprints. Extreme KOSPI moves in 2026 were checked against news reports and are genuine (for example, -10.84% to 6,023.66 on 28 July 2026).
- KOSPI has two days (12 Sep 2024 and 29 Jun 2026) where Yahoo records only a closing price (open = high = low = close). They are kept as recorded; this affects only indicators that use daily highs and lows, on 2 of 2,446 days.

## Changes after the first results were seen

- 27 Nov 2026: The 0.10% cost check now runs on the same 2,000 shuffled markets as the main test, as planned, so that only the cost differs. The first run used a fresh set by mistake. Its p-value moved from 77.3% to 75.2%; no conclusion changed.
- 27 Nov 2026: Added a descriptive table to the version 1 report: the index's return and volatility on the days each rule held it. It helps explain the result and is not a test.

## Full study (recorded 27 November 2026, before any results for the other 32 rules, the other five indices or the third benchmark)

| Decision | Choice | Reason |
|---|---|---|
| Headline test, per index | Best of all 45 rules over the full scored period, against shuffled days. Passes if p < 5% | One answer per market, adjusted for testing 45 rules |
| Across the six indices | "The indicators beat luck somewhere" needs p < 0.05 / 6 = 0.83% on at least one index (Bonferroni) | Six markets give six chances of a false alarm |
| Confirmation, per index | The best of the 45 rules on the choosing period, tested alone on the confirmation period against shuffled confirmation days. Passes if p < 5% | Out-of-sample check of the rule a trader would have picked |
| Third benchmark: turbulence kept | Daily log returns modelled as a constant mean plus GJR-GARCH(1,1) volatility: s²(t) = ω + (α + γ·[previous day fell])·e²(t-1) + β·s²(t-1). Fitted separately to each period being simulated, by maximum likelihood (grid search), with ω set so the long-run variance equals the sample variance. Each simulated day reuses a real day's close, high and low (relative to the previous close, divided by that day's estimated volatility) in random order, rescaled to the simulated volatility. All 45 rules | Shuffling single days also erases calm and turbulent spells, so a rule that sits out turbulent spells can beat shuffled markets without predicting direction. This benchmark keeps turbulence and randomises only direction. Shuffling blocks of days was considered and rejected: blocks keep short-term direction patterns as well as turbulence, so they cannot separate the two explanations |
| Robustness checks | Turbulence-kept benchmark (45 rules); random walk (31 closing-price rules); 0.10% costs on the same simulated markets as the headline | Reported alongside the headline, not instead of it |
| Seeds | [20261127, index number, benchmark number, period number]. Benchmark 0 = shuffled days, 1 = random walk, 2 = turbulence kept. Period 0 = full, 1 = choosing, 2 = confirming. Index numbers follow the order in `config.py`, starting at 0 | Every simulated market can be regenerated exactly |

## Calibration checks (recorded before running them)

Synthetic markets are built from the S&P 500's real days (each day's return, and its high and low relative to its close), the same length as the real data. Each is tested like the real data: all 45 rules, full period, but with 199 simulated markets per test to keep the run time reasonable. A market "passes" if p ≤ 5%.

| Check | Synthetic market | Benchmark | Markets | What a good result looks like |
|---|---|---|---|---|
| False alarms | Real days drawn at random with replacement: no pattern, no turbulent spells | Shuffled days | 200 | Passes in about 5% of markets |
| False alarms | Turbulence-kept simulation of the S&P 500: turbulent spells, no direction pattern | Shuffled days | 200 | Shows how much turbulence alone raises false alarms |
| False alarms | The same turbulent markets | Turbulence kept | 200 | Passes in about 5% of markets |
| Detection | No-pattern markets plus an expected return that wanders slowly (persistence 0.99 a day), at three strengths | Shuffled days | 100 each | Detection rises with strength |
| Detection | No-pattern markets where each day's move partly reverses the next day (negative day-to-day correlation), at three strengths | Shuffled days | 100 each | Detection rises with strength |

The detection strengths are chosen after a small pilot (16 markets each, 99 simulated markets per test), so that they span patterns that are rarely detected to patterns that usually are. Pilot results are not reported as findings.

Pilot (16 markets per strength): trend spells were detected in about 6% of markets at 5%, 10% and 20% a year and in 69% at 40%; the next-day bounce in 0%, 6%, 31% and 56% of markets at correlations of -0.05, -0.10, -0.20 and -0.30. Strengths chosen for the full check: trend spells 20%, 30% and 50% a year; next-day bounce -0.10, -0.20 and -0.40.

## Changes after the full-study results were seen

- 27 Nov 2026: The Straits Times Index confirmation test came out at 4.6% ± 0.9%, a range that straddles the 5% threshold. To pin down the p-value itself (not to change the test), the same simulation was extended from 2,000 to 20,000 simulated markets for this one test, with the same seed, so the first 2,000 markets are the original ones. The extended run is `scripts/refine_sti_confirmation.py`.

## Website (recorded 27 November 2026, after the full-study and calibration results were seen)

| Decision | Choice | Reason |
|---|---|---|
| Format | A static web page that reads the precomputed score tables and does the counting in the visitor's browser, hosted free on GitHub Pages from the `docs/` folder | Always on (no server that falls asleep), answers instantly, and the same choice always gives the same answer |
| Main verdict | Best of the selected rules over the full period, against the turbulence-kept benchmark | In the calibration, markets with calm and turbulent spells made shuffled days raise false alarms 12% of the time (moving-average rules up to 23%), while turbulence kept stayed near 5%. The report's headline stays shuffled days, as fixed before the results; the site shows it as a second figure |
| Verdict wording | "Beats luck" if the whole ± range of p is below 5%; "No evidence of an edge" if it is all at or above 5%; otherwise "Too close to call" | Simulation noise can never flip a verdict |
| Did it hold up? | The best of the selected rules on the choosing period, tested alone on the confirmation period (turbulence kept), shown under the verdict | Shows whether the winner kept working on data it was not chosen on |
| Many tries | The site counts every rule the visitor has seen on each market during the visit, and reports the p-value for the best of all of them | Trying combinations until one passes is the data snooping the project measures |
| Minimum selection | At least two indicators | As originally specified |
| Explanations | Fixed sentences chosen by rules, no AI model at run time | Free, and always the same for the same result; they describe the method and never give trading advice |
