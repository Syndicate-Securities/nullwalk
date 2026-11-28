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

## Extended study (recorded 27 November 2026, before any data for the new indices, windows or ETF prices was downloaded, and before any tactic was run)

### Scope

| Decision | Choice |
|---|---|
| Indices | The original six plus ten: Hang Seng (^HSI), Nikkei 225 (^N225), DAX (^GDAXI), CAC 40 (^FCHI), Euro Stoxx 50 (^STOXX50E), S&P/ASX 200 (^AXJO), Shanghai Composite (000001.SS), Nifty 50 (^NSEI), S&P/TSX Composite (^GSPTSE), Taiwan Weighted (^TWII). Index numbers for seeds follow the order in `config.py`; new indices are numbered 6 to 15 |
| Windows | Main: 26 Nov 2016 to 25 Nov 2026, as before. Long: 26 Nov 1996 to 25 Nov 2026, using whatever history Yahoo has; an index joins the long study only with at least 20 years of data |
| Rules | The 45 indicator rules plus 21 tactic rules (below), 66 in all, in two families reported separately |
| Benchmarks | Turbulence kept (main verdict), shuffled days, wild bootstrap (new: every real day keeps its size and date, its direction is flipped at random, the whole bar mirrored with it), random walk (closing-price rules only) |
| Costs | 0.05% per change of position; open-to-close tactics pay it on entry and exit each day they trade. Every score is also computed at 0%, 0.10% and 0.20% to give each rule's break-even cost |

### Studies

| Study | What it measures |
|---|---|
| Index study | Main window, index prices, cash earns 0%. All four benchmarks; full, choosing and confirming periods; three eras (to 2019, 2020 to 2021, 2022 on) as descriptive checks; a long/short version of every rule (short instead of cash) against turbulence kept |
| Realistic study | Main window, each index's ETF with dividend-adjusted prices, cash earning that currency's 3-month interest rate, Sharpe ratio measured on returns above that rate. Turbulence kept; full, choosing and confirming periods |
| Long study | Long window, index prices. Turbulence kept and shuffled days over the full period; rules chosen on the years to November 2016, then confirmed on the decade after |
| Pooled test | All 16 indices on one shared calendar (a day a market was closed counts as a flat day for it). Statistic: the best of the 66 rules by average Sharpe ratio across the markets. Benchmarks: shuffled days and wild bootstrap, applied to every market on the same dates so the links between markets survive |

### Verdicts

- **Per index and family:** best of the family over the full period. "Beats luck" only if the whole ± range of p is below 5% against all three of turbulence kept, shuffled days and wild bootstrap.
- **Across the 16 indices:** "works somewhere" needs p below 0.05 / 16 = 0.31%, per family.
- **The first study** (45 indicator rules, six indices, shuffled days) stays as recorded; the extended study is reported beside it.
- **Detection limit:** for every index, the smallest Sharpe-ratio boost the test catches 80% of the time, δ ≈ c − m + 0.84σ (c the pass line, m and σ the median and spread of a rule's luck scores).

### The 21 tactic rules (decided at each day's close unless stated)

| Tactic | Rule | Settings |
|---|---|---|
| Sell in May | In the market from 1 November to 30 April, in cash from May to October | one rule |
| Turn of the month | In the market for the last k trading days of each month and the first m of the next | (k, m) = (1, 3) and (2, 4) |
| Breakout | Buy when the close is above the highest high of the previous N days; sell when it is below the lowest low of the previous N/2 days | N = 20 (exit 10) and 55 (exit 20) |
| Breakout and retest | After a breakout above level B, buy if within 10 days a day's low comes within 1% of B and its close stays above B; sell if the close falls 2% below B or below the lowest low of the previous N/2 days | N = 20 and 55 |
| Higher highs, higher lows | A peak (trough) is the highest high (lowest low) within w days on each side, known only w days later. In the market while the last two known peaks and the last two known troughs both rise; out when the close breaks the last known trough | w = 3 and 5 |
| Fibonacci retracement | After a known trough L and the following known peak H with H at least 5% above L, buy when the close falls to H − r(H − L) while staying above L; sell at H or below L | r = 0.5 and 0.618, w = 5 |
| Candlestick patterns | Bullish engulfing, or hammer (lower shadow at least twice the body, upper shadow at most a quarter of the range), after three lower closes; buy at that close, sell five days later | two rules |
| Buy the dip | Buy when the close is at least d below the highest high of the past 252 days; sell when it regains that high | d = 10% and 20% |
| Trailing stop | Start in the market; sell when the close is s below its peak since entry; buy back when it is s above its trough since exit | s = 5% and 10% |
| Volatility timing | In the market when the standard deviation of the past n daily returns is at most its median over the past 252 days | n = 20 and 60 |
| Gap fade | If the open is at least g below the previous close, buy at the open and sell at that day's close | g = 0.5% and 1% |

Data rules for tactics: an index where more than half the opens equal the previous close (so far the FTSE 100) is left out of the candlestick and gap tactics. Before any study is run, every close is compared with a second source on common dates, and differences above 0.5% are listed in a data report.

### Calibration, frozen rules and seeds

- **Harder calibration:** made-up markets with long-lasting volatility (two-component GARCH), sudden jumps, and heavy-tailed days (Student t, 4 degrees of freedom), each tested against the three main benchmarks: 150 markets each, 199 simulations per test, all 66 rules.
- **Frozen rules:** all 66 rules are frozen as of 25 November 2026. Every quarter, results on data after that date are reported as genuinely out-of-sample.
- **Seeds:** [20261127, index number, benchmark number, period number]. Wild bootstrap is benchmark 3. Eras are periods 3 to 5. The realistic study adds 100 to the benchmark number and the long study adds 200. The pooled test uses index number 99.

## Extended study: data notes (recorded 27 November 2026, after the download and the data report, before any extended-study result was looked at)

- **Where the data came from.** Yahoo Finance for all index and ETF prices, as planned. FRED stopped answering scripted downloads (every request hung until it timed out) and Stooq refused CSV downloads ("Access denied", even in a web browser). The FRED files were therefore fetched with a web browser on FRED's own site; a SHA-256 hash of each response was computed in the browser and every file was rebuilt and checked against it (`scripts/import_browser_data.py`).
- **Cash rates.** The plan was each currency's OECD 3-month interbank rate. Where that series is missing or ends more than 92 days before the window end, the nearest available short-term rate of the same currency is used instead:

| Currency | Rate used | Why |
|---|---|---|
| US dollar | 3-month Treasury bill (DTB3) | as planned |
| Korean won, yen, Australian and Canadian dollar, yuan | OECD 3-month interbank rate | as planned |
| Pound | SONIA, overnight (Bank of England, via FRED) | OECD series ends January 2026 |
| Euro | ECB deposit facility rate (via FRED) | OECD series ends January 2026 |
| Indian rupee | call money rate (OECD, via FRED) | no OECD 3-month series |
| Hong Kong dollar | 3-month HIBOR fixing, month end (HKMA) | no OECD series |
| Singapore dollar | 3-month compounded SORA (MAS, via data.gov.sg) | no OECD series |
| Taiwan dollar | US 3-month Treasury bill | no Taiwan rate could be downloaded: the planned fallback |

- **Second source.** Available only from FRED, for the S&P 500, Nasdaq, Dow and Nikkei. They agree with Yahoo within 0.15% on every common day of the 10-year window (the Nikkei exactly). Over 30 years, the Nasdaq differs by more than 0.5% on 94 days, all in 2003 (largest 1.36%); those days are listed in the data report and left as they are. The other 12 indices are checked against their ETFs instead.
- **The largest daily move in the data is real.** KOSPI +17.91% on 31 July 2026 (its record one-day gain) was confirmed in news reports of that day.
- **ETF bad prints (new rule).** Some Yahoo ETF series contain mis-scaled prices (for example a price one hundredth of the true one for two days). A run of days on which the ETF moves more than 20 percentage points away from its index and then snaps back, within 10 trading days, is removed. An ETF is used in the realistic study only if, after that, its daily moves correlate with its index's at 0.95 or more. Removed: 1321.T (2 days, October 2026) and NIFTYBEES.NS (2 days, December 2019). The Shanghai ETF 510210.SS fails the test (correlation 0.78) and China is left out of the realistic study, which therefore covers 15 markets.
- **Long study.** The Euro Stoxx 50 and Nifty 50 have less than 20 years of history on Yahoo (from 2007) and are left out: 14 indices. Over 30 years, many early opens of the S&P 500 (42% of all days), ASX 200 (45%) and Dow (28%) simply repeat the previous close. The open-based tactics stay in for them (the rule is applied on the 10-year window, as planned) but their long-study results for those tactics mean less, and the report says so. The FTSE 100 stays out of them. On the 10-year window the S&P/ASX 200 also fails the opens test (71% of its opens repeat the previous close), so it joins the FTSE 100 outside the candlestick and gap tactics in every study.
- **Implementation details fixed by tests, before results.** Turn of the month uses the trading calendar, which is published in advance; for the first and last (incomplete) months of a data set, trading days are counted as weekdays. The pooled test draws its simulations in blocks of 100 on all available cores; block k uses the seed [20261127, 99, benchmark, period, k], so results do not depend on the number of cores.
- **Calibration seeds.** Made-up market m of kind k (long-lasting volatility 0, jumps 1, heavy tails 2) is drawn with seed [20261127, 300, k, m]; its test against benchmark b uses [20261127, 301, k, m, b].

## Extended study: changes after an independent review (recorded 27 November 2026, before any extended-study result was looked at)

An AI reviewer that had not written the code read it against this file (no look-ahead was found in any rule, and the engine and p-values were found correct). Its findings led to these changes, all made before any p-value of the extended study had been looked at:

- **The gap fade is tested on its own.** Every benchmark keeps each day's bar whole (shuffled days and turbulence kept move a day's gap together with the rest of that day; the wild bootstrap flips both together), so the link between a day's opening gap and the rest of that day survives in every patternless copy, and the benchmarks cannot judge a rule that trades within the day. The two gap-fade rules are therefore left out of the families everywhere: the families are 45 indicator rules, 19 tactics and 64 rules in all. The gap fade gets its own test (`scripts/gap_fade.py`) on funds, whose opens are real trades (index opens are often stale): the copies keep every real gap and change only the rest of each day, either by flipping each day's open-to-close move around its average at random or by reshuffling those moves across days. It passes only if p + 2 standard errors is below 5% on both, and "works somewhere" needs p below 0.05 divided by the number of markets tested. It is run only where the fund's opens can be checked against an index whose own opens are usable, and only if the fund's gaps and the rest of its days are not strongly opposed (correlation above −0.3; the Nifty fund's is −0.92, a sign of misprinted opens). A day on which the fund's opening gap differs from the index's by more than 5 percentage points is treated as a misprint: no trade that day. Seeds: [20261127, index number, 400 + k, 0], k = 0 for the sign flip and 1 for the reshuffle.
- **The pooled test gets a third benchmark and lines markets up across time zones.** Asian markets react to a US day on their next day, so copies that move every market's same-dated days together would make Asian and Western results look more independent than they are, and the test too easy to pass. For the Asia-Pacific markets (KOSPI, Straits Times, Hang Seng, Nikkei, ASX 200, Shanghai, Nifty, Taiwan) the pairing is shifted by one day, so their day t+1 travels with day t of the other markets. Shuffled days and the wild bootstrap can also flatter trend and stop rules (the first shuffled-days calibration raised 12% false alarms in stormy markets; the wild bootstrap loses the link between a fall and the storm that follows it), so a pooled turbulence-kept benchmark is added: each market keeps its own volatility model, and the standardised days of all markets are reordered together. The pooled verdict passes only if all three benchmarks pass.
- **The detection limit is computed for the strict verdict:** on each benchmark, the pass line is the luck quantile a strict pass must beat (p + 2 standard errors below 5% means p below about 4.1% with 2,000 copies), and the largest of the three requirements counts.
- **Rule details as implemented (unchanged, recorded for accuracy).** Breakout exits use the settings column (20-day high with a 10-day exit; 55-day high with a 20-day exit), not "N/2". A retest counts when a day's low falls to 1% above the breakout level or below, as long as the close stays above it. Volatility timing has no signal until its 252-day median exists, so it is out of the market for its first 19 (n = 20) or 59 (n = 60) scored days, and short in its long/short version. Rules already in the market when scoring starts pay no entry cost. The pooled test applies calendar tactics to the shared calendar. None of these differ between the real market and its copies.
- **What the 0.31% line covers.** It allows for 16 indices within one family and one study. Across three families and several studies, more tests are made; the report says so and does not claim more than each test supports.
- **Data note addition.** Eight days were removed from the Shanghai fund 510210.SS as bad prints before it failed the correlation test.

## Changes after the extended-study results were seen (recorded 27 November 2026)

No rule, benchmark, period, threshold or verdict was changed after the results were seen. These changes affect presentation only, or add checks that are labelled as added afterwards:

- **Report and website fixes (no number changed).** The realistic-study summary named the index instead of its fund; it now names the fund. A p-value below 0.1% (no copy, or almost none, did as well) is shown as "<0.1%" on the website and with two decimals in the report, instead of being rounded up to 0.1%. The website's chart now has a fixed height and its result panel stays in view on wide screens; two labels said "66" where the families hold 64 rules. The calibration's long/short table, which it never reads, was left filled with leftover memory; it is now left blank.
- **Follow-up checks on the Straits Times Index (added afterwards; no verdict depends on them).** Over 30 years, the Straits Times Index was the only market where a family clearly beat luck, so `scripts/posthoc_sti.py` looks closer: the wild bootstrap, which the 30-year study did not plan to run, on the full 30 years and on the decade after 2016; the rule picked on 1996 to 2016 (Elder-Ray, 21 days) decade by decade against holding; the day-to-day correlation of the index's moves; and that rule tested alone on the Singapore fund with dividends and interest. Results are in `results/extended/posthoc_sti.json` and are reported as follow-up checks, not as findings.
- **Fact-check of the write-up.** A second AI reviewer that had not written the report compared every claim in `README.md` and `LOG.md` with the result files. It found no wrong number in the main results, but several statements about the Straits Times Index were stronger than the evidence (the third benchmark, run afterwards, was left out of the summary sentence, and the decade-by-decade figures did not support blaming its early years); these were reworded. No result changed.

## Name and logo (recorded 28 November 2026)

The project was renamed from NullBench to Nullwalk, because several unrelated projects already use the name NullBench, and the logo changed from a zigzag line crossing a circle to the letter N built from chart bars. Nothing else changed: no rule, data, benchmark, result or verdict.

## Closing the content (recorded 28 November 2026)

The study's content is now closed: from here on, only the quarterly checks of the frozen rules on new data change results. This round changed no rule, data, benchmark, result or verdict. It added a Limitations section and a list of references, each citation checked against its publisher's record; recorded the exact library versions of the published run in `requirements-lock.txt`, while `requirements.txt` keeps version ranges, with upper limits, so the quarterly update still installs on newer Python versions; and added an MIT licence, with the full licence notice for the flag images in the page. A read of the Korean and Chinese text against the English found two sentences stronger than the original: the note on a rule that passes with stormy spells kept but fails the wild bootstrap ("by chance" had been added in both languages) and, in Chinese, the note on a winner that did not hold up ("shows" where the English says "suggests"). Both were corrected.

The website was reorganised and reworded at the same time: plainer, more formal wording in all three languages, with each index named by its common code (for example Hang Seng Index (HSI)), and the stormy-spells-kept and shuffled-days benchmarks called "volatility-preserving" and "day shuffle". The wordmark is now set in Inter Tight ExtraBold.

The first study's own web page was retired the same day. The extended study includes all six of its indices and all 45 of its rules, so `docs/original.html` now forwards visitors to the current site, `run_full.bat` no longer exports a website, and the test that compared that page's arithmetic with Python is skipped (the current page's arithmetic is still checked). The first study's results, report and calibration remain in `results/` exactly as published. On the website, the Singapore caution that it "is the same market that gave the only hint in the original study" now reads that Singapore "had already stood out before this test was designed": the same caution, without pointing to a page that no longer exists.
