# Extended study: results

16 indices, 64 rules (45 indicator rules and 19 trading tactics; the 2 gap-fade rules are tested on their own), 10 years to 2026-11-25, 2,000 patternless copies of every market per test. Written by `scripts/report_extended.py`.

## Headline

- **Indicators:** beats luck on 0 of 16 indices under the strict test (passes turbulence alone on 1). Lowest strict p 5.50% (000001.SS); the line after allowing for 16 indices is 0.31%: not met.
- **Tactics:** beats luck on 0 of 16 indices under the strict test (passes turbulence alone on 0). Lowest strict p 35.08% (000001.SS); the line after allowing for 16 indices is 0.31%: not met.
- **All:** beats luck on 0 of 16 indices under the strict test (passes turbulence alone on 0). Lowest strict p 8.15% (000001.SS); the line after allowing for 16 indices is 0.31%: not met.

## Index study: indicators

| Index | Best rule | Its Sharpe | Hold Sharpe | Turbulence | Shuffled | Wild | Strict verdict | Long/short | Confirmed (turbulence) | Break-even cost | Detectable boost |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S&P 500 | ema_12_100 | 0.80 | 0.69 | 84.8% ± 1.6 | 78.0% ± 1.9 | 65.6% ± 2.1 | no evidence of an edge | 91.4% ± 1.3 | ema_12_100: 49.6% ± 2.2 | over 0.2% | 1.22 |
| Nasdaq Composite | ema_12_100 | 0.79 | 0.70 | 87.0% ± 1.5 | 85.6% ± 1.6 | 69.5% ± 2.1 | no evidence of an edge | 75.6% ± 1.9 | sma_10_200: 47.6% ± 2.2 | over 0.2% | 1.23 |
| Dow Jones Industrial Average | macd_5_35_5 | 0.63 | 0.55 | 93.1% ± 1.1 | 94.2% ± 1.1 | 84.1% ± 1.6 | no evidence of an edge | 80.8% ± 1.8 | macd_5_35_5: 68.0% ± 2.1 | 0.08% | 1.23 |
| FTSE 100 | rsi_9_30_70 | 0.58 | 0.33 | 72.2% ± 2.0 | 73.0% ± 2.0 | 65.1% ± 2.1 | no evidence of an edge | 27.1% ± 2.0 | rsi_9_30_70: 8.4% ± 1.2 | over 0.2% | 1.21 |
| KOSPI | ema_12_50 | 0.76 | 0.41 | 58.2% ± 2.2 | 51.8% ± 2.2 | 54.9% ± 2.2 | no evidence of an edge | 25.1% ± 1.9 | macd_8_17_9: 77.5% ± 1.9 | over 0.2% | 1.22 |
| Straits Times Index | macd_5_35_5 | 0.91 | 0.36 | 15.7% ± 1.6 | 16.3% ± 1.7 | 23.4% ± 1.9 | no evidence of an edge | 11.8% ± 1.4 | macd_5_35_5: 4.7% ± 0.9 | 0.19% | 1.22 |
| Hang Seng Index | rsi_9_20_50 | 0.60 | -0.03 | 37.0% ± 2.2 | 39.0% ± 2.2 | 43.3% ± 2.2 | no evidence of an edge | 47.1% ± 2.2 | rsi_14_20_50: 80.0% ± 1.8 | over 0.2% | 1.22 |
| Nikkei 225 | bb_20_25 | 0.73 | 0.59 | 83.3% ± 1.7 | 84.4% ± 1.6 | 70.9% ± 2.0 | no evidence of an edge | 87.9% ± 1.5 | uo_30_50: 67.3% ± 2.1 | over 0.2% | 1.25 |
| DAX | rsi_14_30_70 | 0.70 | 0.47 | 75.0% ± 1.9 | 73.8% ± 2.0 | 67.3% ± 2.1 | no evidence of an edge | 31.5% ± 2.1 | rsi_21_30_70: 92.5% ± 1.2 | over 0.2% | 1.21 |
| CAC 40 | rsi_14_30_70 | 0.59 | 0.34 | 75.6% ± 1.9 | 79.8% ± 1.8 | 68.1% ± 2.1 | no evidence of an edge | 34.1% ± 2.1 | macd_5_35_5: 22.6% ± 1.9 | over 0.2% | 1.18 |
| Euro Stoxx 50 | bb_20_25 | 0.52 | 0.39 | 91.7% ± 1.2 | 93.8% ± 1.1 | 83.7% ± 1.7 | no evidence of an edge | 85.3% ± 1.6 | uo_30_70: 85.3% ± 1.6 | over 0.2% | 1.20 |
| S&P/ASX 200 | rsi_21_30_70 | 0.30 | 0.35 | 99.5% ± 0.3 | 99.7% ± 0.2 | 95.2% ± 1.0 | no evidence of an edge | 99.2% ± 0.4 | stochrsi_20_50: 68.6% ± 2.1 | 0.00% | 1.18 |
| Shanghai Composite | uo_30_50 | 0.95 | 0.12 | 3.2% ± 0.8 | 2.5% ± 0.7 | 5.5% ± 1.0 | too close to call | 47.4% ± 2.2 | uo_35_50: 32.5% ± 2.1 | over 0.2% | 1.23 |
| Nifty 50 | ema_26_50 | 0.89 | 0.70 | 75.3% ± 1.9 | 72.0% ± 2.0 | 61.2% ± 2.2 | no evidence of an edge | 79.6% ± 1.8 | ema_26_50: 36.1% ± 2.1 | over 0.2% | 1.28 |
| S&P/TSX Composite | macd_5_35_5 | 0.84 | 0.61 | 61.9% ± 2.2 | 52.1% ± 2.2 | 47.9% ± 2.2 | no evidence of an edge | 91.4% ± 1.3 | macd_5_35_5: 53.9% ± 2.2 | 0.11% | 1.21 |
| Taiwan Weighted | macd_8_17_9 | 1.20 | 0.84 | 20.0% ± 1.8 | 11.4% ± 1.4 | 22.5% ± 1.9 | no evidence of an edge | 43.6% ± 2.2 | macd_8_17_9: 29.0% ± 2.0 | over 0.2% | 1.28 |

## Index study: tactics

| Index | Best rule | Its Sharpe | Hold Sharpe | Turbulence | Shuffled | Wild | Strict verdict | Long/short | Confirmed (turbulence) | Break-even cost | Detectable boost |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S&P 500 | dip_20 | 0.79 | 0.69 | 93.8% ± 1.1 | 72.3% ± 2.0 | 68.2% ± 2.1 | no evidence of an edge | 64.8% ± 2.1 | dip_20: 60.0% ± 2.2 | over 0.2% | 1.24 |
| Nasdaq Composite | brk_20 | 0.95 | 0.70 | 63.5% ± 2.2 | 36.2% ± 2.1 | 43.8% ± 2.2 | no evidence of an edge | 30.3% ± 2.1 | retest_20: 32.4% ± 2.1 | over 0.2% | 1.25 |
| Dow Jones Industrial Average | vol_60 | 0.64 | 0.55 | 96.3% ± 0.9 | 86.9% ± 1.5 | 81.9% ± 1.7 | no evidence of an edge | 58.9% ± 2.2 | tom_2_4: 59.7% ± 2.2 | over 0.2% | 1.23 |
| FTSE 100 | vol_60 | 0.53 | 0.33 | 82.3% ± 1.7 | 70.2% ± 2.0 | 64.4% ± 2.1 | no evidence of an edge | 74.2% ± 2.0 | dip_20: 43.0% ± 2.2 | over 0.2% | 1.19 |
| KOSPI | retest_20 | 0.69 | 0.41 | 75.9% ± 1.9 | 56.6% ± 2.2 | 56.8% ± 2.2 | no evidence of an edge | 74.1% ± 2.0 | trail_10: 77.4% ± 1.9 | over 0.2% | 1.22 |
| Straits Times Index | may | 0.57 | 0.36 | 85.5% ± 1.6 | 80.8% ± 1.8 | 72.0% ± 2.0 | no evidence of an edge | 35.1% ± 2.1 | may: 69.4% ± 2.1 | over 0.2% | 1.19 |
| Hang Seng Index | may | 0.41 | -0.03 | 63.4% ± 2.2 | 59.9% ± 2.2 | 62.8% ± 2.2 | no evidence of an edge | 17.9% ± 1.7 | may: 40.1% ± 2.2 | over 0.2% | 1.21 |
| Nikkei 225 | trail_10 | 0.67 | 0.59 | 92.9% ± 1.1 | 87.5% ± 1.5 | 74.8% ± 1.9 | no evidence of an edge | 65.5% ± 2.1 | engulf: 61.0% ± 2.2 | over 0.2% | 1.27 |
| DAX | dip_20 | 0.66 | 0.47 | 84.2% ± 1.6 | 71.9% ± 2.0 | 64.7% ± 2.1 | no evidence of an edge | 49.2% ± 2.2 | dip_20: 62.5% ± 2.2 | over 0.2% | 1.25 |
| CAC 40 | dip_10 | 0.57 | 0.34 | 80.0% ± 1.8 | 72.6% ± 2.0 | 62.7% ± 2.2 | no evidence of an edge | 18.2% ± 1.7 | retest_20: 99.7% ± 0.2 | over 0.2% | 1.21 |
| Euro Stoxx 50 | dip_20 | 0.67 | 0.39 | 69.8% ± 2.1 | 59.0% ± 2.2 | 55.4% ± 2.2 | no evidence of an edge | 12.7% ± 1.5 | dip_20: 61.9% ± 2.2 | over 0.2% | 1.19 |
| S&P/ASX 200 | dip_10 | 0.46 | 0.35 | 92.1% ± 1.2 | 86.4% ± 1.5 | 75.9% ± 1.9 | no evidence of an edge | 61.9% ± 2.2 | vol_60: 63.6% ± 2.2 | over 0.2% | 1.16 |
| Shanghai Composite | tom_1_3 | 0.60 | 0.12 | 28.2% ± 2.0 | 23.3% ± 1.9 | 35.1% ± 2.1 | no evidence of an edge | 19.5% ± 1.8 | tom_1_3: 10.4% ± 1.4 | over 0.2% | 1.22 |
| Nifty 50 | dip_10 | 0.80 | 0.70 | 92.2% ± 1.2 | 80.4% ± 1.8 | 72.8% ± 2.0 | no evidence of an edge | 37.8% ± 2.2 | vol_60: 84.8% ± 1.6 | over 0.2% | 1.24 |
| S&P/TSX Composite | trail_10 | 0.65 | 0.61 | 95.8% ± 0.9 | 83.9% ± 1.6 | 74.6% ± 1.9 | no evidence of an edge | 67.2% ± 2.1 | tom_2_4: 67.6% ± 2.1 | over 0.2% | 1.21 |
| Taiwan Weighted | brk_20 | 1.09 | 0.84 | 48.9% ± 2.2 | 21.4% ± 1.8 | 33.4% ± 2.1 | no evidence of an edge | 45.7% ± 2.2 | retest_20: 67.0% ± 2.1 | over 0.2% | 1.24 |

## Index study: all

| Index | Best rule | Its Sharpe | Hold Sharpe | Turbulence | Shuffled | Wild | Strict verdict | Long/short | Confirmed (turbulence) | Break-even cost | Detectable boost |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S&P 500 | ema_12_100 | 0.80 | 0.69 | 96.9% ± 0.8 | 89.6% ± 1.4 | 78.7% ± 1.8 | no evidence of an edge | 86.9% ± 1.5 | dip_20: 60.0% ± 2.2 | over 0.2% | 1.30 |
| Nasdaq Composite | brk_20 | 0.95 | 0.70 | 78.2% ± 1.8 | 61.5% ± 2.2 | 57.6% ± 2.2 | no evidence of an edge | 49.9% ± 2.2 | retest_20: 32.4% ± 2.1 | over 0.2% | 1.31 |
| Dow Jones Industrial Average | vol_60 | 0.64 | 0.55 | 98.9% ± 0.5 | 98.1% ± 0.6 | 92.0% ± 1.2 | no evidence of an edge | 84.3% ± 1.6 | macd_5_35_5: 68.0% ± 2.1 | over 0.2% | 1.29 |
| FTSE 100 | rsi_9_30_70 | 0.58 | 0.33 | 88.0% ± 1.5 | 86.3% ± 1.5 | 73.2% ± 2.0 | no evidence of an edge | 40.4% ± 2.2 | rsi_9_30_70: 8.4% ± 1.2 | over 0.2% | 1.26 |
| KOSPI | ema_12_50 | 0.76 | 0.41 | 79.2% ± 1.8 | 66.9% ± 2.1 | 64.5% ± 2.1 | no evidence of an edge | 39.8% ± 2.2 | macd_8_17_9: 77.5% ± 1.9 | over 0.2% | 1.27 |
| Straits Times Index | macd_5_35_5 | 0.91 | 0.36 | 25.7% ± 2.0 | 25.3% ± 1.9 | 30.2% ± 2.1 | no evidence of an edge | 19.3% ± 1.8 | macd_5_35_5: 4.7% ± 0.9 | 0.19% | 1.27 |
| Hang Seng Index | rsi_9_20_50 | 0.60 | -0.03 | 50.4% ± 2.2 | 50.4% ± 2.2 | 54.0% ± 2.2 | no evidence of an edge | 40.9% ± 2.2 | rsi_14_20_50: 80.0% ± 1.8 | over 0.2% | 1.27 |
| Nikkei 225 | bb_20_25 | 0.73 | 0.59 | 94.7% ± 1.0 | 93.4% ± 1.1 | 81.1% ± 1.8 | no evidence of an edge | 88.5% ± 1.4 | uo_30_50: 67.3% ± 2.1 | over 0.2% | 1.31 |
| DAX | rsi_14_30_70 | 0.70 | 0.47 | 91.0% ± 1.3 | 87.0% ± 1.5 | 76.6% ± 1.9 | no evidence of an edge | 47.2% ± 2.2 | dip_20: 62.5% ± 2.2 | over 0.2% | 1.29 |
| CAC 40 | rsi_14_30_70 | 0.59 | 0.34 | 90.7% ± 1.3 | 92.1% ± 1.2 | 76.9% ± 1.9 | no evidence of an edge | 33.9% ± 2.1 | macd_5_35_5: 22.6% ± 1.9 | over 0.2% | 1.26 |
| Euro Stoxx 50 | dip_20 | 0.67 | 0.39 | 86.7% ± 1.5 | 84.5% ± 1.6 | 71.9% ± 2.0 | no evidence of an edge | 24.0% ± 1.9 | dip_20: 61.9% ± 2.2 | over 0.2% | 1.25 |
| S&P/ASX 200 | dip_10 | 0.46 | 0.35 | 98.2% ± 0.6 | 98.5% ± 0.5 | 89.8% ± 1.4 | no evidence of an edge | 88.6% ± 1.4 | vol_60: 63.6% ± 2.2 | over 0.2% | 1.25 |
| Shanghai Composite | uo_30_50 | 0.95 | 0.12 | 4.7% ± 0.9 | 3.6% ± 0.8 | 8.1% ± 1.2 | no evidence of an edge | 40.6% ± 2.2 | uo_35_50: 32.5% ± 2.1 | over 0.2% | 1.28 |
| Nifty 50 | ema_26_50 | 0.89 | 0.70 | 92.0% ± 1.2 | 85.1% ± 1.6 | 72.1% ± 2.0 | no evidence of an edge | 62.7% ± 2.2 | ema_26_50: 36.1% ± 2.1 | over 0.2% | 1.30 |
| S&P/TSX Composite | macd_5_35_5 | 0.84 | 0.61 | 84.9% ± 1.6 | 68.6% ± 2.1 | 61.6% ± 2.2 | no evidence of an edge | 90.0% ± 1.3 | macd_5_35_5: 53.9% ± 2.2 | 0.11% | 1.26 |
| Taiwan Weighted | macd_8_17_9 | 1.20 | 0.84 | 36.8% ± 2.2 | 17.7% ± 1.7 | 29.7% ± 2.0 | no evidence of an edge | 55.7% ± 2.2 | macd_8_17_9: 29.0% ± 2.0 | over 0.2% | 1.32 |

## Realistic study (ETFs with dividends, cash earning interest; turbulence kept)

| Market | ETF | Cash rate | Hold excess Sharpe | Indicators | Tactics | All 66 |
|---|---|---|---|---|---|---|
| S&P 500 | SPY | 2.7% | 0.63 | 86.8% ± 1.5 (no evidence of an edge) | 92.8% ± 1.2 (no evidence of an edge) | 97.5% ± 0.7 (no evidence of an edge) |
| Nasdaq Composite | ONEQ | 2.7% | 0.64 | 86.5% ± 1.5 (no evidence of an edge) | 81.8% ± 1.7 (no evidence of an edge) | 93.5% ± 1.1 (no evidence of an edge) |
| Dow Jones Industrial Average | DIA | 2.7% | 0.51 | 92.3% ± 1.2 (no evidence of an edge) | 98.2% ± 0.6 (no evidence of an edge) | 98.7% ± 0.5 (no evidence of an edge) |
| FTSE 100 | ISF.L | 2.2% | 0.17 | 57.9% ± 2.2 (no evidence of an edge) | 86.7% ± 1.5 (no evidence of an edge) | 74.2% ± 2.0 (no evidence of an edge) |
| KOSPI | 069500.KS | 2.3% | 0.47 | 57.8% ± 2.2 (no evidence of an edge) | 68.3% ± 2.1 (no evidence of an edge) | 76.6% ± 1.9 (no evidence of an edge) |
| Straits Times Index | ES3.SI | 1.6% | 0.53 | 21.1% ± 1.8 (no evidence of an edge) | 93.6% ± 1.1 (no evidence of an edge) | 34.0% ± 2.1 (no evidence of an edge) |
| Hang Seng Index | 2800.HK | 2.5% | 0.02 | 13.0% ± 1.5 (no evidence of an edge) | 67.1% ± 2.1 (no evidence of an edge) | 17.9% ± 1.7 (no evidence of an edge) |
| Nikkei 225 | 1321.T | 0.2% | 0.67 | 86.9% ± 1.5 (no evidence of an edge) | 84.1% ± 1.6 (no evidence of an edge) | 94.3% ± 1.0 (no evidence of an edge) |
| DAX | EXS1.DE | 1.1% | 0.38 | 80.0% ± 1.8 (no evidence of an edge) | 72.6% ± 2.0 (no evidence of an edge) | 89.4% ± 1.4 (no evidence of an edge) |
| CAC 40 | CAC.PA | 1.1% | 0.43 | 79.8% ± 1.8 (no evidence of an edge) | 88.2% ± 1.4 (no evidence of an edge) | 94.7% ± 1.0 (no evidence of an edge) |
| Euro Stoxx 50 | EXW1.DE | 1.1% | 0.49 | 93.6% ± 1.1 (no evidence of an edge) | 87.2% ± 1.5 (no evidence of an edge) | 95.8% ± 0.9 (no evidence of an edge) |
| S&P/ASX 200 | STW.AX | 2.4% | 0.45 | 99.1% ± 0.4 (no evidence of an edge) | 78.7% ± 1.8 (no evidence of an edge) | 92.5% ± 1.2 (no evidence of an edge) |
| Shanghai Composite | left out: ETF data failed the quality test (correlation 0.783) | | | | | |
| Nifty 50 | NIFTYBEES.NS | 5.7% | 0.47 | 27.5% ± 2.0 (no evidence of an edge) | 66.9% ± 2.1 (no evidence of an edge) | 40.6% ± 2.2 (no evidence of an edge) |
| S&P/TSX Composite | XIC.TO | 2.2% | 0.66 | 35.4% ± 2.1 (no evidence of an edge) | 88.5% ± 1.4 (no evidence of an edge) | 58.3% ± 2.2 (no evidence of an edge) |
| Taiwan Weighted | 0050.TW | 2.7% | 0.92 | 23.8% ± 1.9 (no evidence of an edge) | 39.9% ± 2.2 (no evidence of an edge) | 40.2% ± 2.2 (no evidence of an edge) |

## Long study (30 years; rules chosen on the years to 2016, confirmed on the decade after)

| Index | From | Family | Turbulence (30y) | Shuffled (30y) | Chosen to 2016 | Confirmed 2016-2026 (turbulence) |
|---|---|---|---|---|---|---|
| S&P 500 | 1996 | indicators | 51.7% ± 2.2 | 31.8% ± 2.1 | willr_10_20 | 53.3% ± 2.2 |
| S&P 500 | 1996 | tactics | 73.6% ± 2.0 | 50.0% ± 2.2 | engulf | 92.4% ± 1.2 |
| S&P 500 | 1996 | all | 73.1% ± 2.0 | 48.4% ± 2.2 | willr_10_20 | 53.3% ± 2.2 |
| Nasdaq Composite | 1996 | indicators | 11.1% ± 1.4 | 3.7% ± 0.9 | ema_12_50 | 43.1% ± 2.2 |
| Nasdaq Composite | 1996 | tactics | 34.2% ± 2.1 | 16.7% ± 1.7 | retest_55 | 23.8% ± 1.9 |
| Nasdaq Composite | 1996 | all | 19.8% ± 1.8 | 6.5% ± 1.1 | ema_12_50 | 43.1% ± 2.2 |
| Dow Jones Industrial Average | 1996 | indicators | 90.1% ± 1.3 | 86.4% ± 1.5 | willr_10_50 | 47.5% ± 2.2 |
| Dow Jones Industrial Average | 1996 | tactics | 92.2% ± 1.2 | 80.1% ± 1.8 | may | 68.1% ± 2.1 |
| Dow Jones Industrial Average | 1996 | all | 97.3% ± 0.7 | 95.6% ± 0.9 | may | 68.1% ± 2.1 |
| FTSE 100 | 1996 | indicators | 71.6% ± 2.0 | 69.2% ± 2.1 | stoch_9_80 | 26.9% ± 2.0 |
| FTSE 100 | 1996 | tactics | 54.9% ± 2.2 | 37.0% ± 2.2 | may | 24.5% ± 1.9 |
| FTSE 100 | 1996 | all | 76.2% ± 1.9 | 68.4% ± 2.1 | may | 24.5% ± 1.9 |
| KOSPI | 1996 | indicators | 17.1% ± 1.7 | 8.9% ± 1.3 | ema_26_100 | 18.4% ± 1.7 |
| KOSPI | 1996 | tactics | 8.1% ± 1.2 | 1.6% ± 0.6 | tom_2_4 | 44.5% ± 2.2 |
| KOSPI | 1996 | all | 13.8% ± 1.5 | 4.5% ± 0.9 | tom_2_4 | 44.5% ± 2.2 |
| Straits Times Index | 1996 | indicators | 0.05% ± 0.10 | 0.05% ± 0.10 | elder_21 | 0.85% ± 0.41 |
| Straits Times Index | 1996 | tactics | 2.1% ± 0.6 | 0.65% ± 0.36 | trail_10 | 26.6% ± 2.0 |
| Straits Times Index | 1996 | all | 0.05% ± 0.10 | 0.05% ± 0.10 | elder_21 | 0.85% ± 0.41 |
| Hang Seng Index | 1996 | indicators | 9.6% ± 1.3 | 6.5% ± 1.1 | ema_12_50 | 62.1% ± 2.2 |
| Hang Seng Index | 1996 | tactics | 10.4% ± 1.4 | 6.6% ± 1.1 | tom_2_4 | 23.2% ± 1.9 |
| Hang Seng Index | 1996 | all | 13.6% ± 1.5 | 9.7% ± 1.3 | tom_2_4 | 23.2% ± 1.9 |
| Nikkei 225 | 1996 | indicators | 62.9% ± 2.2 | 61.2% ± 2.2 | ema_12_50 | 82.6% ± 1.7 |
| Nikkei 225 | 1996 | tactics | 56.8% ± 2.2 | 47.2% ± 2.2 | may | 76.3% ± 1.9 |
| Nikkei 225 | 1996 | all | 79.8% ± 1.8 | 76.5% ± 1.9 | may | 76.3% ± 1.9 |
| DAX | 1996 | indicators | 44.5% ± 2.2 | 32.1% ± 2.1 | stochrsi_10_80 | 59.7% ± 2.2 |
| DAX | 1996 | tactics | 37.4% ± 2.2 | 19.4% ± 1.8 | may | 28.1% ± 2.0 |
| DAX | 1996 | all | 56.0% ± 2.2 | 37.0% ± 2.2 | stochrsi_10_80 | 59.7% ± 2.2 |
| CAC 40 | 1996 | indicators | 82.3% ± 1.7 | 80.0% ± 1.8 | stochrsi_10_50 | 87.2% ± 1.5 |
| CAC 40 | 1996 | tactics | 29.3% ± 2.0 | 14.5% ± 1.6 | may | 18.1% ± 1.7 |
| CAC 40 | 1996 | all | 47.3% ± 2.2 | 33.7% ± 2.1 | stochrsi_10_50 | 87.2% ± 1.5 |
| S&P/ASX 200 | 1996 | indicators | 79.8% ± 1.8 | 78.2% ± 1.8 | uo_30_70 | 67.7% ± 2.1 |
| S&P/ASX 200 | 1996 | tactics | 72.7% ± 2.0 | 63.1% ± 2.2 | may | 43.2% ± 2.2 |
| S&P/ASX 200 | 1996 | all | 88.8% ± 1.4 | 86.5% ± 1.5 | uo_30_70 | 67.7% ± 2.1 |
| Shanghai Composite | 1997 | indicators | 5.8% ± 1.0 | 4.0% ± 0.9 | elder_21 | 90.9% ± 1.3 |
| Shanghai Composite | 1997 | tactics | 0.90% ± 0.42 | 0.55% ± 0.33 | brk_55 | 58.9% ± 2.2 |
| Shanghai Composite | 1997 | all | 2.5% ± 0.7 | 1.2% ± 0.5 | elder_21 | 90.9% ± 1.3 |
| S&P/TSX Composite | 1996 | indicators | 7.4% ± 1.2 | 3.5% ± 0.8 | sma_10_100 | 64.8% ± 2.1 |
| S&P/TSX Composite | 1996 | tactics | 52.8% ± 2.2 | 31.4% ± 2.1 | may | 50.3% ± 2.2 |
| S&P/TSX Composite | 1996 | all | 13.4% ± 1.5 | 5.6% ± 1.0 | sma_10_100 | 64.8% ± 2.1 |
| Taiwan Weighted | 1997 | indicators | 5.0% ± 1.0 | 2.9% ± 0.8 | ema_26_50 | 25.4% ± 1.9 |
| Taiwan Weighted | 1997 | tactics | 6.0% ± 1.1 | 2.2% ± 0.7 | may | 32.6% ± 2.1 |
| Taiwan Weighted | 1997 | all | 8.6% ± 1.3 | 3.7% ± 0.9 | may | 32.6% ± 2.1 |

## Pooled test (all 16 markets together; Asia-Pacific lined up one day later)

| Family | Turbulence kept | Shuffled days | Wild bootstrap | Strict verdict | Best rule by average Sharpe |
|---|---|---|---|---|---|
| indicators | 69.5% ± 2.1 | 47.2% ± 2.2 | 50.4% ± 2.2 | no evidence of an edge | macd_5_35_5 |
| tactics | 90.2% ± 1.3 | 79.3% ± 1.8 | 63.6% ± 2.2 | no evidence of an edge | dip_20 |
| all | 86.7% ± 1.5 | 74.3% ± 2.0 | 62.3% ± 2.2 | no evidence of an edge | macd_5_35_5 |

## The gap fade, tested on its own (funds; only the rest of each day is made patternless)

| Market | Fund | Trades (0.5% / 1%) | Sharpe (0.5% / 1%) | Sign flip | Reshuffled | Verdict |
|---|---|---|---|---|---|---|
| S&P 500 | SPY | 321 / 122 | -0.25 / 0.07 | 21.8% ± 1.8 | 8.3% ± 1.2 | no evidence of an edge |
| Nasdaq Composite | ONEQ | 397 / 182 | -0.43 / 0.17 | 8.8% ± 1.3 | 2.2% ± 0.7 | no evidence of an edge |
| Dow Jones Industrial Average | DIA | 306 / 107 | -0.29 / 0.17 | 16.7% ± 1.7 | 5.2% ± 1.0 | no evidence of an edge |
| FTSE 100 | left out: the index's own opens are stale, so the fund's opens cannot be checked | | | | | |
| KOSPI | 069500.KS | 409 / 202 | -0.91 / -0.69 | 88.8% ± 1.4 | 73.4% ± 2.0 | no evidence of an edge |
| Straits Times Index | ES3.SI | 117 / 33 | -1.30 / -0.65 | 93.5% ± 1.1 | 78.1% ± 1.8 | no evidence of an edge |
| Hang Seng Index | 2800.HK | 482 / 182 | -1.39 / -0.64 | 71.5% ± 2.0 | 63.5% ± 2.2 | no evidence of an edge |
| Nikkei 225 | 1321.T | 491 / 253 | -0.78 / -0.28 | 30.5% ± 2.1 | 11.9% ± 1.4 | no evidence of an edge |
| DAX | EXS1.DE | 362 / 145 | -0.49 / -0.35 | 60.8% ± 2.2 | 38.6% ± 2.2 | no evidence of an edge |
| CAC 40 | CAC.PA | 349 / 134 | -0.46 / -0.37 | 60.9% ± 2.2 | 34.8% ± 2.1 | no evidence of an edge |
| Euro Stoxx 50 | EXW1.DE | 352 / 147 | -0.58 / -0.38 | 60.7% ± 2.2 | 36.2% ± 2.1 | no evidence of an edge |
| S&P/ASX 200 | left out: the index's own opens are stale, so the fund's opens cannot be checked | | | | | |
| Shanghai Composite | left out: its fund's price data failed the quality check | | | | | |
| Nifty 50 | left out: its fund's opens look misprinted (gap and rest of day correlate -0.93) | | | | | |
| S&P/TSX Composite | XIC.TO | 219 / 70 | -0.46 / -0.14 | 48.7% ± 2.2 | 21.4% ± 1.8 | no evidence of an edge |
| Taiwan Weighted | 0050.TW | 381 / 195 | -1.39 / -0.64 | 76.4% ± 1.9 | 56.9% ± 2.2 | no evidence of an edge |

Markets tested: 12; the line across them is 0.42%. Below it on both: none.

## Notes

- The 0.31% line allows for 16 indices within one family and one study. Three families and several studies make more tests than that, so a single pass just under a line is weak evidence.
- Long study: early opens of the S&P 500 (42% of days), ASX 200 (45%) and Dow (28%) simply repeat the previous close, so their candlestick results over 30 years mean less.
- Detection limit: the Sharpe-ratio boost a rule would need to pass the strict test 4 times in 5 (median over the family's rules).

## Harder calibration (false alarms; 5% is the promise)

All 64 rules, p at or below 5%. The last two columns count a false alarm only when every benchmark named raised one (worked out from the same runs, in results/extended/calibration/tests.jsonl).

| Made-up market | Turbulence kept | Shuffled days | Wild bootstrap | All three | Turbulence kept and shuffled days |
|---|---|---|---|---|---|
| long memory (150) | 8.7% ± 4.6 | 10.0% ± 4.9 | 1.3% ± 1.9 | 1.3% | 8.0% |
| jumps (150) | 8.7% ± 4.6 | 12.7% ± 5.4 | 3.3% ± 2.9 | 3.3% | 8.7% |
| heavy tails (150) | 9.3% ± 4.8 | 18.0% ± 6.3 | 3.3% ± 2.9 | 3.3% | 9.3% |

