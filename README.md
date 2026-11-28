<h1>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/x/logo-dark.svg">
    <img src="docs/x/logo-light.svg" alt="Nullwalk" height="64">
  </picture>
</h1>

**Do trading rules beat luck?**

Nullwalk tests 64 popular trading rules on 16 stock markets over ten years, then asks how often markets with no pattern at all would have produced a result at least as good. 45 of the rules are built from ten technical indicators (moving averages, MACD, RSI and others). The other 19 are well-known tactics that use no indicator: Sell in May, the turn of the month, breakouts, breakout-and-retest, higher highs and higher lows, Fibonacci retracements, candlestick patterns, buying the dip, trailing stops and volatility timing.

The name joins the null hypothesis and the random walk: every rule is measured against copies of its market in which prices only wander by chance.

Website: <https://syndicate-securities.github.io/nullwalk/>

## Findings (data to 25 November 2026)

- **No market beats luck over ten years.** On all 16 markets, the best of the 64 rules beat simply holding the index. But in patternless copies of each market, the best of the same rules typically did just as well: on the S&P 500 the best real rule scored a Sharpe ratio of 0.80 against 0.69 for holding, while the best of 64 rules in a market with no pattern typically scores 1.10. Under the strict test (all three benchmarks), no family of rules beats luck on any market. The closest call is the 45 indicator rules on the Shanghai Composite: p is 3.2% with stormy spells kept, 2.5% with shuffled days and 5.5% with the wild bootstrap, so it is too close to call. Claiming an edge somewhere among 16 markets would need p below 0.31%.
- **The tactics do no better than the indicators.** Sell in May, the turn of the month, breakouts, retests, Fibonacci levels, candlesticks, buying the dip, trailing stops and volatility timing: on no market does the best of the 19 come within reach of luck's bar (lowest strict p 35%, on the Shanghai Composite). The gap fade, tested on its own on 12 funds, passes nowhere either: its best showing, on the Nasdaq fund, passes one of its two tests (p 2.2%) but not the other (8.8%).
- **The realistic version agrees.** With each market's fund, dividends included and cash earning a short-term interest rate (the local one where it could be found; the US rate for Taiwan), no market beats luck with stormy spells kept (15 markets; lowest p 13%, the Hang Seng's fund). Tested all at once on one shared calendar, the 16 markets show no rule that does well on average either (p from 47% to 90%, depending on the benchmark and the family).
- **Picking on the past rarely carries over.** For every market and family, the rule picked on the years to November 2022 was tested alone on the four years after. None clearly beat luck. The closest was again the Straits Times Index, where MACD(5,35,5), the same rule as in the original study, scored a Sharpe ratio of 1.15 and luck matched it 4.7% of the time with stormy spells kept (7.5% with the wild bootstrap): too close to call.
- **One lead, over 30 years: Singapore.** The 30-year study (14 markets with at least 20 years of prices) runs two benchmarks, stormy spells kept and shuffled days. On both, the best indicator rule on the Straits Times Index, Elder-Ray (21 days), did better than every one of the 2,000 patternless copies (p below 0.1%), the only result in the project below the line for testing many markets. Picked using the years to 2016 only, it then beat luck alone over the decade after (p 0.85% and 0.70%). Checks added after the results were seen point the same way, a little less strongly: with the wild bootstrap, 7 of the 2,000 copies matched it over the 30 years (p 0.40%) and 3.0% in the decade after, and on the Singapore fund with dividends and interest, luck matched it 2.7% of the time (2017 to 2026). Its Sharpe ratio beat holding the index by about 0.6 in each of the first two decades and by 0.3 in the last. The index's daily moves carried over to the next day more in 1996 to 2006 (correlation +0.13) than later (+0.04, then +0.02), which can flatter trend rules on paper; but the rule's lead was just as large in 2006 to 2016, so that does not explain it away. Cautions: it is one market out of 14, and allowing for that, the decade-after test would need p below 0.36%, which it misses; the wild bootstrap's 30-year result misses that line too; and it is the same market that gave the only hint in the original study. The Shanghai Composite's tactics also beat luck over 30 years on both benchmarks (p 0.90% and 0.55%), but not by enough to clear the line, and the rules picked there on the years to 2016 did nothing in the decade after. Singapore is a lead to keep testing on new data, not proof of an edge.
- **Only strong edges can be seen in ten years.** To be caught four times in five by the strict test on one market, a family's best rule would typically need a Sharpe ratio about 1.2 to 1.3 above what luck gives it. A smaller edge could exist and go unnoticed, so "no evidence of an edge" is not proof that none exists.
- **The strict test keeps its promise; a single benchmark does not always.** On 450 made-up markets with no pattern in direction but harder storms than real ones (150 each with volatility lasting years, sudden jumps, or very heavy-tailed days), each benchmark on its own was fooled more or less often than the promised 5% (all 64 rules, p at or below 5%): stormy spells kept 9% of the time, shuffled days 10% to 18%, the wild bootstrap 1% to 3%. Requiring all three, as the strict verdict does, was fooled 1% to 3% of the time. Requiring only the first two, as the 30-year study does, was fooled 8% to 9% of the time: one more reason to read the 30-year results with care.

In short: across 16 markets and 64 popular rules, the "winning" rules look like winners chosen by luck. The one exception worth watching is a trend rule on Singapore's index over 30 years: it beat luck on the two benchmarks planned for that test, but falls short of the strictest bar. It will be checked again every quarter on data none of the rules was chosen on.

Full tables: [`results/extended/summary.md`](results/extended/summary.md) (extended study and its calibration), [`results/extended/gap_fade.json`](results/extended/gap_fade.json) (gap fade) and [`results/extended/data_report.md`](results/extended/data_report.md) (data checks). The original study (six markets, 45 indicator rules) is kept as published: [`results/full/summary.md`](results/full/summary.md), [`results/calibration/calibration.md`](results/calibration/calibration.md) and [`results/v1/GSPC_rsi_uo.md`](results/v1/GSPC_rsi_uo.md).

## What is tested

| | |
|---|---|
| **Markets** | S&P 500 (SPX), Nasdaq Composite (IXIC), Dow Jones Industrial Average (DJIA), S&P/TSX Composite, FTSE 100 (UKX), DAX, CAC 40, Euro Stoxx 50 (SX5E), KOSPI, Straits Times Index (STI), Hang Seng Index (HSI), Nikkei 225 (N225), S&P/ASX 200 (XJO), Shanghai Composite (SSEC), Nifty 50, Taiwan Weighted Index (TAIEX) |
| **Period** | 26 November 2016 to 25 November 2026; the first year only warms the indicators up. A 30-year version (from 1996) covers the 14 markets with at least 20 years of prices |
| **Rules** | 45 indicator rules and 19 tactics, every one fixed in [`DECISIONS.md`](DECISIONS.md) before it was run. Two more, the gap fade (buy at the open after a fall overnight, sell at that day's close), trade within the day and are tested on their own |
| **Prices** | Index prices, with cash earning nothing. As a realistic check, each index's fund (ETF) with dividends reinvested and cash earning that currency's short-term interest rate (15 markets: the Shanghai fund's data failed the checks) |

## How it works

1. **Rules.** Each rule is either in the market or in cash. A signal at one day's close sets the position for the next day, and a 0.05% cost is charged on every change of position. Every result is also worked out at 0%, 0.10% and 0.20% to find each rule's break-even cost, and in a long/short version (short instead of cash).
2. **Score.** Each rule's annualised Sharpe ratio: yearly return divided by its yearly ups and downs.
3. **Patternless copies.** The same rules run on 2,000 copies of each market with every pattern in direction removed, made three different ways:
   - *Stormy spells kept* (the main benchmark; called "volatility-preserving" on the website): a volatility model (GJR-GARCH) is fitted to the market, each real day's move is divided by the volatility the model expected that day, and these standardised days are put in a random order while the model rebuilds calm and stormy spells.
   - *Shuffled days* ("day shuffle" on the website): the real days, each kept whole (open, high, low and close relative to the day before), in a random order.
   - *Wild bootstrap*: every real day stays on its own date with its own size; only its direction is flipped at random, the whole day mirrored with it.
   - A plain *random walk* is also run for rules that use only closing prices.
4. **Adjusted p-value.** When several rules are tested, Nullwalk compares the best real result with the best result in each copy. This keeps the chance of a false alarm at 5%, however many rules are tested. With 2,000 copies, each p-value has a margin of about ± 2 standard errors from the simulation itself.
5. **Strict verdict.** A set of rules "beats luck" on a market only if p, plus its margin, is below 5% on all three benchmarks. Testing 16 markets gives luck 16 chances, so "works somewhere" needs p below 0.31% (5% divided by 16).
6. **Choose, then confirm.** The best rule is picked on the first six years only, then tested on its own on the four years after. In the 30-year version it is picked on the years to November 2016 and tested on the decade after.
7. **All markets at once.** A pooled test puts all 16 markets on one shared calendar and asks whether any rule does well on average across all of them. Its copies move every market together, so the links between markets survive, and Asian markets are lined up a day later because they react to the US day before.
8. **Calibration.** Made-up markets with no pattern, but with long-lasting volatility, sudden jumps or very heavy-tailed days, check that each benchmark raises false alarms at the promised 5%.
9. **Detection limit.** For every market, the smallest edge the test would catch four times in five, so a "no" can be read for what it is: no evidence of an edge that large.

Every design decision was recorded in [`DECISIONS.md`](DECISIONS.md) before the results were seen, and every change made afterwards is listed there. An AI reviewer that had not written the code checked it against that file before any extended-study result was looked at; its findings and the changes they led to are recorded there too.

## Limitations

- **No evidence of an edge is not proof that none exists.** Ten years of data reveal only large edges; every result reports the smallest edge the test would catch four times in five.
- **Fixed settings.** Each rule is tested with the settings fixed in [`DECISIONS.md`](DECISIONS.md). Tuned versions were not tested, and tuning would raise the bar that luck sets.
- **Simplified trading.** Trading happens at the daily close with a flat cost of 0.05% per change of position, also checked at 0%, 0.10% and 0.20%. Real spreads, taxes and slippage vary by market.
- **Index prices.** The main study uses index prices, which cannot be traded directly and exclude dividends, with idle cash earning nothing. The fund check covers 15 of the 16 markets: the Shanghai fund's data failed the checks, and Taiwan's cash return uses the US Treasury bill rate.
- **One rule at a time.** Each rule is either in the market or in cash, with a long/short version as a robustness check. Combinations of rules, position sizing and leverage are out of scope.
- **"Luck" is defined by the benchmarks.** If real markets carry a kind of randomness that none of the three reproduces, the p-values could be off; the calibration checks show how far each benchmark can be misled.
- **One main data source.** Prices come from Yahoo Finance, cross-checked against FRED for four indices and against each index's fund.
- **The 30-year study** uses two of the three benchmarks, which together were fooled 8% to 9% of the time in calibration.
- **The 0.31% line** allows for 16 markets within one family of rules and one study, not for every family and study combined.
- **The past.** All results describe the past; markets change, and a pattern that once existed can fade.

## Data

Daily prices from Yahoo Finance: index prices from 26 November 1996 (or the earliest available) to 25 November 2026, and each index's fund with dividend-adjusted prices for the last ten years. Cash rates come from FRED (Federal Reserve Bank of St. Louis), the Hong Kong Monetary Authority and the Monetary Authority of Singapore; the rate used for each currency, and why, is listed in [`DECISIONS.md`](DECISIONS.md). Every close was checked against a second source where one could be downloaded (FRED, for four indices) and against each index's fund; the findings are in [`results/extended/data_report.md`](results/extended/data_report.md). The raw files are not redistributed: `data/manifests/` records exactly what was downloaded, with a SHA-256 fingerprint of every file.

## Reproducing the results

On Windows, double-click in this order:

1. `download_all.bat` fetches and freezes the data (finished files are kept if it is run again).
2. `run_tests.bat` runs the automated checks: every indicator against a line-by-line reference version, every rule against look-ahead, the tactics on hand-worked examples and, where Node.js is installed, the website's own arithmetic against the Python report.
3. `run_extended.bat` runs the whole extended study, its calibration, the report and the website data (several hours; it uses every CPU core and picks up where it stopped if interrupted). `scripts/fingerprint.py --check` then compares every score table with the fingerprints in `results/extended/fingerprints.json`: with the same data and random seeds, the numbers come out identical.
4. `run_site.bat` opens the website on your own computer.
5. Every quarter, `update_live.bat` tests the frozen rules on the days since 25 November 2026: data none of them was chosen on.

Every published number was computed with Python 3.13.18, numpy 2.5.3 and pandas 3.0.5; each result file records these under `environment`. `requirements.txt` gives the version ranges the code works with; to reproduce the published numbers digit for digit, install `requirements-lock.txt` instead. With other versions the random draws, and so the last digits of some p-values, can differ.

The original study is reproduced with `run_v1.bat`, `run_full.bat` and `run_calibration.bat`.

## Website

The website lives in `docs/`. It is a single web page, in English, Korean and Chinese, that reads the precomputed score tables in `docs/x/` and does the counting in the visitor's browser, so it needs no server and gives the same answer every time for the same choice. It has six sections: **About**; **The software**, where visitors choose an index and any mix of rules and get a plain-language verdict; **Findings**, the results for every index; **Method**, which works through the visitor's current result step by step with its own numbers (the score, the 2,000 patternless copies, the p-value formula, the three benchmarks, whether the rule picked on the early years held up, the smallest edge the test could have caught, and a running count of every rule the visitor has looked at, so that searching through rules is charged for too), followed by the full method, the 66 rules and the limitations; **Q&A**; and **References**.

- To view it on your computer, double-click `run_site.bat`.
- To publish it, turn on GitHub Pages for this repository: Settings, Pages, deploy from the `main` branch and the `/docs` folder.

## Project structure

| Path | Contents |
|---|---|
| `config.py` | Every setting: dates, markets, funds, cash rates, costs, number of simulations, random seed |
| `requirements.txt`, `requirements-lock.txt` | The library ranges the code works with, and the exact versions the published results were computed with |
| `LICENSE` | MIT licence |
| `DECISIONS.md` | Design decisions, data notes, and every change made after results were seen |
| `LOG.md` | Working log |
| `src/indicators.py`, `src/rules.py` | The ten indicators and the 45 indicator rules |
| `src/tactics.py` | The 21 tactic rules (19 tested together, the gap fade apart) |
| `src/engine.py` | Scores every rule on a market and its patternless copies, at every cost |
| `src/nulls.py`, `src/garch.py` | The patternless benchmarks and the volatility model behind "stormy spells kept" |
| `src/data.py` | Loads and checks prices, funds and cash rates |
| `src/synthetic.py` | Made-up markets for the calibration checks |
| `scripts/` | Download, study, report, calibration and website-export scripts |
| `tests/` | Automated checks |
| `results/extended/` | Extended-study results; the score tables themselves are rebuilt by `run_extended.bat` and checked by their fingerprints |
| `docs/` | The website; `docs/x/` holds the score tables it reads, the icons and the logo |

## References

- Brock, W., Lakonishok, J., & LeBaron, B. (1992). Simple technical trading rules and the stochastic properties of stock returns. *The Journal of Finance*, 47(5), 1731–1764. https://doi.org/10.1111/j.1540-6261.1992.tb04681.x
- Sullivan, R., Timmermann, A., & White, H. (1999). Data-snooping, technical trading rule performance, and the bootstrap. *The Journal of Finance*, 54(5), 1647–1691. https://doi.org/10.1111/0022-1082.00163
- White, H. (2000). A reality check for data snooping. *Econometrica*, 68(5), 1097–1126. https://doi.org/10.1111/1468-0262.00152
- Harvey, C. R., Liu, Y., & Zhu, H. (2016). … and the cross-section of expected returns. *The Review of Financial Studies*, 29(1), 5–68. https://doi.org/10.1093/rfs/hhv059
- Bailey, D. H., & López de Prado, M. (2014). The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality. *The Journal of Portfolio Management*, 40(5), 94–107. https://doi.org/10.3905/jpm.2014.40.5.094
- Glosten, L. R., Jagannathan, R., & Runkle, D. E. (1993). On the relation between the expected value and the volatility of the nominal excess return on stocks. *The Journal of Finance*, 48(5), 1779–1801. https://doi.org/10.1111/j.1540-6261.1993.tb05128.x
- Barone-Adesi, G., Giannopoulos, K., & Vosper, L. (1999). VaR without correlations for portfolios of derivative securities. *Journal of Futures Markets*, 19(5), 583–602.
- Wu, C. F. J. (1986). Jackknife, bootstrap and other resampling methods in regression analysis. *The Annals of Statistics*, 14(4), 1261–1295. https://doi.org/10.1214/aos/1176350142
- Liu, R. Y. (1988). Bootstrap procedures under some non-i.i.d. models. *The Annals of Statistics*, 16(4), 1696–1708. https://doi.org/10.1214/aos/1176351062
- Bouman, S., & Jacobsen, B. (2002). The Halloween indicator, "Sell in May and go away": Another puzzle. *American Economic Review*, 92(5), 1618–1635. https://doi.org/10.1257/000282802762024683
- Ariel, R. A. (1987). A monthly effect in stock returns. *Journal of Financial Economics*, 18(1), 161–174.
- Lakonishok, J., & Smidt, S. (1988). Are seasonal anomalies real? A ninety-year perspective. *The Review of Financial Studies*, 1(4), 403–425. https://doi.org/10.1093/rfs/1.4.403
- Harris, C. R., et al. (2020). Array programming with NumPy. *Nature*, 585, 357–362. https://doi.org/10.1038/s41586-020-2649-2
- McKinney, W. (2010). Data structures for statistical computing in Python. *Proceedings of the 9th Python in Science Conference*, 56–61. https://doi.org/10.25080/Majora-92bf1922-00a

## Licence

The code and text are released under the [MIT licence](LICENSE), © 2026 Hyunsang Yoo. The price data are not included and remain subject to their providers' terms. The website's flag images come from flag-icons by Panayiotis Lipiridis (MIT licence; its notice is kept in `docs/index.html`), and its typefaces (Geist, Geist Mono, Inter Tight, Noto Sans KR and Noto Sans SC) are served by Google Fonts under the SIL Open Font License.

## Authorship

By Hyunsang Yoo. The research question, design decisions, interpretation and write-up are my own. The code was written by an AI assistant (Claude, by Anthropic) under my direction and checked with the automated tests in `tests/`.

*Educational project. Not investment advice.*
