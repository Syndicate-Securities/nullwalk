# Project log

One dated entry per working day: what was done, what you learned, what went wrong, what changed.

## 27 November 2026
- Created the project folder and fixed the design decisions in `DECISIONS.md` before seeing any data or results.
- Data window set to 26 Nov 2016 to 25 Nov 2026: ten years ending at the last US close before Thanksgiving.
- Download script (`scripts/download.py`) and launcher (`download.bat`) written by an AI assistant (Claude) to my specification.
- Built the testing engine (indicators, trading rules, backtest, patternless benchmarks, adjusted p-value), written by Claude to the design in `DECISIONS.md`. All 15 automated checks pass on my computer.
- First study: 13 RSI and Ultimate Oscillator rules on the S&P 500, scored from November 2017 to November 2026 (the first year only warms up the indicators). No rule beat luck. The best, RSI(14) "buy below 30, sell above 70", had a Sharpe ratio of 0.58, below simply holding the index (0.69). Luck alone produces a best rule at least this good 77% of the time.
- What surprised me: the rules did catch real rebounds. On the days they held the index, it rose 24.6% a year, against about 14% in shuffled markets. But those days were also far more volatile, because big falls and big rebounds come in clusters. After allowing for that risk, the advantage was small compared with how much results vary by luck over nine years.
- What I got wrong at first: I expected the p-value to be close to 100% in an efficient market. In fact, if the rules have no edge, the p-value is equally likely to fall anywhere between 0 and 1, so 77% is exactly what "no evidence" looks like. A low p-value is evidence of an edge; a high one is not extra evidence of efficiency. The result also doesn't prove the S&P 500 is a random walk, only that these rules show no sign of beating one.
- One change made after seeing the results is recorded in `DECISIONS.md`.
- Key takeaway from the full study, in plain words: I tested 45 popular chart-reading trading rules (built from 10 indicators) on six stock markets over ten years. On every market, the best rule looked better than simply buying and holding. But when I made 2,000 copies of each market with every pattern removed, the best of the 45 rules looked just as good there. So the "winners" won by luck: if you try enough rules, one of them will always look good.
- The only hint of something real was Singapore's Straits Times Index, where the rule picked on 2017 to 2022 kept doing well from 2022 to 2026. But it was one of six markets, it only just crossed the line, and with slightly higher trading costs it fell behind buy-and-hold, so I don't count it.
- I also tested my tester. On made-up markets with no pattern, it raised false alarms about 5% of the time, as intended. Real markets have calm and stormy spells, though, and my first benchmark let trend-following rules look good just by sitting out the stormy spells (false alarms 12%). My second benchmark keeps the stormy spells and brought this back to 6%, so the website uses it for its main verdict.
- The limit: the tester only catches strong patterns, so a small edge could still go unnoticed in ten years of data. What I can say is that any edge these indicators have on these markets is too small to tell apart from luck.
