# NullBench

**Do technical indicators beat a random walk?**

NullBench tests ten popular technical indicators (45 trading rules) on six stock indices over ten years, then asks how often a market with no patterns at all would have produced a result at least as good.

## Findings (data to 25 November 2026)

- **No index passes.** Testing the best of 45 rules against shuffled days gives p-values from 16% (Straits Times Index) to 94% (Dow Jones). Claiming that the indicators work on at least one of the six indices would need p below 0.83% (5% divided by 6). Keeping turbulence in the benchmark gives the same picture.
- **The best rule always looks good.** On every index the best rule beat buy-and-hold; on the KOSPI its Sharpe ratio was 0.76 against 0.41. But in markets with no pattern, the best of 45 rules typically does as well (median 0.77 on the KOSPI). Tested alone, the KOSPI's best rule would look significant (p = 3%); picking the best of 45 is what makes it look good.
- **One lead, not a finding.** On the Straits Times Index, the rule chosen on 2017 to 2022, MACD(5,35,5), held up over 2022 to 2026: Sharpe 1.15 against 0.97 for buy-and-hold, p = 4.3%. But it is one of six confirmation tests, so it would need p below 0.83%, and with trading costs of 0.10% instead of 0.05% it falls behind buy-and-hold (Sharpe 0.89).
- **Calibration.** In synthetic markets with no pattern, NullBench raised false alarms 4% of the time, as promised. When the markets also had calm and turbulent spells, the shuffled-days benchmark raised false alarms 12% of the time, mostly through trend-following rules; the turbulence-kept benchmark brought this back to 6%. Patterns must be strong to show up in ten years of data: a next-day reversal with correlation -0.2 was detected in 23% of markets, and one of -0.4 in 80%.

In short: if these indicators have an edge on these indices, it is too small to tell apart from luck in ten years of daily data.

Full tables: [`results/full/summary.md`](results/full/summary.md) (full study), [`results/calibration/calibration.md`](results/calibration/calibration.md) (calibration checks) and [`results/v1/GSPC_rsi_uo.md`](results/v1/GSPC_rsi_uo.md) (first study).

## How it works

1. **Rules.** Each indicator becomes a simple long-or-flat rule: in the index or in cash. A signal at one day's close sets the position for the next day, and a 0.05% cost is charged on every change of position.
2. **Score.** Each rule's annualised Sharpe ratio on ten years of real daily data (the first year only warms up the indicators).
3. **Patternless benchmarks.** The same rules run on 2,000 simulated versions of each market with the patterns removed:
   - *Shuffled days* (the headline benchmark): each real day's high, low and close, measured relative to the previous close, put into a random order. This keeps every real day's size and shape but destroys any pattern over time.
   - *Turbulence kept*: a GJR-GARCH volatility model is fitted to the index, each real day's move is divided by the volatility the model expected that day, and these standardised days are put into a random order while the model rebuilds calm and turbulent spells. Direction is random; turbulence behaves as in the real market.
   - *Random walk*: normal daily returns with the real mean and volatility (for indicators that use only closing prices).
4. **Adjusted p-value.** When several rules are tested, NullBench compares the best real result with the best result in each simulated market. This keeps the chance of a false alarm at no more than 5%, however many rules are tested.
5. **Choose, then confirm.** The best rule is chosen using data up to November 2022, then tested on its own on the four years after.
6. **Calibration.** Synthetic markets with no pattern, and with patterns of known strength, check that false alarms happen at the promised rate and show how strong a pattern must be before NullBench notices it.

Every design decision was recorded in [`DECISIONS.md`](DECISIONS.md) before the results were seen, and every change made afterwards is listed there.

## Data

Daily prices from Yahoo Finance for the S&P 500, Nasdaq Composite, Dow Jones, FTSE 100, KOSPI and Straits Times Index, 26 Nov 2016 to 25 Nov 2026. The raw files are not redistributed. `data/manifests/` records exactly what was downloaded, including a SHA-256 fingerprint of every file.

## Reproducing the results

On Windows, double-click in this order:

1. `download.bat` fetches and freezes the data.
2. `run_tests.bat` runs the automated checks, including every indicator against a line-by-line reference version.
3. `run_v1.bat` runs the first study (S&P 500, RSI and the Ultimate Oscillator), in under a minute.
4. `run_full.bat` runs all 45 rules on all six indices (several minutes).
5. `run_calibration.bat` runs the calibration checks (10 to 30 minutes).
6. `run_site.bat` opens the website on your own computer.

With the same data and random seed, the numbers come out identical.

## Website

The website lives in `docs/`. It is a single web page that reads the precomputed score tables in `docs/data/` and does the counting in the visitor's browser, so it needs no server, never goes to sleep, and gives the same answer every time for the same choice. Its main verdict uses the turbulence-kept benchmark, because the calibration showed it keeps its 5% promise in markets with calm and stormy spells; the shuffled-days figure is shown beside it.

- To view it on your computer, double-click `run_site.bat`.
- To publish it, turn on GitHub Pages for this repository: Settings, Pages, deploy from the `main` branch and the `/docs` folder.
- `run_full.bat` refreshes the site's data whenever the results are rebuilt.

## Project structure

| Path | Contents |
|---|---|
| `config.py` | Every setting: dates, indices, costs, number of simulations, random seed |
| `DECISIONS.md` | Design decisions, and every change made after results were seen |
| `LOG.md` | Working log |
| `src/indicators.py` | The ten indicators |
| `src/rules.py` | The 45 trading rules |
| `src/backtest.py` | Returns, Sharpe ratio, performance summary |
| `src/nulls.py` | The three patternless benchmarks |
| `src/garch.py` | The volatility model behind the turbulence-kept benchmark |
| `src/reality_check.py` | Score tables and adjusted p-values |
| `src/synthetic.py` | Synthetic markets for the calibration checks |
| `scripts/` | Download, studies, report and calibration scripts |
| `tests/` | Automated checks |
| `results/` | Saved results; `results/tables/` holds every score table |
| `docs/` | The website; `docs/data/` holds the score tables it reads, exported by `scripts/export_site.py` |

## Authorship

By Hyunsang Yoo. The research question, design decisions, interpretation and write-up are my own. The code was written by an AI assistant (Claude, by Anthropic) under my direction and checked with the automated tests in `tests/`.

*Educational project. Not investment advice.*
