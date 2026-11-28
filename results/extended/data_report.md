# Data report

Written by `scripts/crosscheck.py` before any extended-study result was looked at. Nothing is changed in the data;
this report lists what a careful reader should know about it.

## 1. Second source (FRED)

| Index | Window | Common days | Largest difference | Days over 0.5% | Days only in Yahoo | Days only in FRED |
|---|---|---|---|---|---|---|
| ^GSPC | main | 2512 | 0.1189% | 0 | 0 | 0 |
| ^GSPC | long | 2512 | 0.1189% | 0 | 0 | 0 |
| ^IXIC | main | 2513 | 0.1529% | 0 | 0 | 1 |
| ^IXIC | long | 7547 | 1.3596% | 94 | 0 | 1 |
| ^DJI | main | 2513 | 0.0422% | 0 | 0 | 0 |
| ^DJI | long | 2513 | 0.0422% | 0 | 0 | 0 |
| ^N225 | main | 2439 | 0.0% | 0 | 1 | 1 |
| ^N225 | long | 7343 | 0.0003% | 0 | 5 | 4 |

^IXIC (long), days over 0.5% (Yahoo vs FRED, %): 2003-01-31 -0.76, 2003-02-03 -0.90, 2003-02-06 +0.79, 2003-02-11 +0.75, 2003-02-13 +1.24, 2003-02-19 +0.92, 2003-02-27 -0.59, 2003-03-19 +1.34, 2003-03-20 -0.61, 2003-03-25 -0.65, 2003-03-27 -0.59, 2003-03-31 -1.17, 2003-04-01 -0.59, 2003-04-03 -1.10, 2003-04-08 -0.69, 2003-04-21 +0.75, 2003-04-24 -0.59, 2003-04-29 +0.81, 2003-04-30 -0.57, 2003-05-06 -0.53, 2003-05-08 -0.95, 2003-05-13 -0.57, 2003-05-14 +0.57, 2003-05-15 +1.00, 2003-05-20 +0.74, 2003-05-21 +0.79, 2003-05-28 -0.55, 2003-05-29 -1.02, 2003-06-23 +0.58, 2003-07-09 -0.61, 2003-07-15 +0.64, 2003-07-16 +0.80, 2003-07-29 +1.06, 2003-07-31 -1.27, 2003-08-04 -0.53, 2003-08-06 -1.36, 2003-08-13 -0.54, 2003-08-21 +0.83, 2003-08-25 +0.70, 2003-09-30 -0.88

No second source could be downloaded for the other 12 indices (Stooq refused downloads, also in a web
browser), so they are checked against their ETFs below.

## 2. Index against its ETF (10-year window)

| Index | ETF | Common days | Correlation of daily moves | 99th percentile difference | Days over 2 points |
|---|---|---|---|---|---|
| ^GSPC | SPY | 2513 | 0.9984 | 0.178 points | 0 |
| ^IXIC | ONEQ | 2513 | 0.9957 | 0.406 points | 0 |
| ^DJI | DIA | 2513 | 0.9992 | 0.146 points | 0 |
| ^FTSE | ISF.L | 2523 | 0.9877 | 0.724 points | 0 |
| ^KS11 | 069500.KS | 2419 | 0.9878 | 0.828 points | 2 |
| ^STI | ES3.SI | 2508 | 0.9552 | 0.716 points | 0 |
| ^HSI | 2800.HK | 2458 | 0.9778 | 0.537 points | 8 |
| ^N225 | 1321.T | 2437 | 0.9819 | 1.322 points | 9 |
| ^GDAXI | EXS1.DE | 2536 | 0.9967 | 0.286 points | 0 |
| ^FCHI | CAC.PA | 2558 | 0.9957 | 0.306 points | 0 |
| ^STOXX50E | EXW1.DE | 2508 | 0.9961 | 0.339 points | 0 |
| ^AXJO | STW.AX | 2527 | 0.9816 | 0.739 points | 2 |
| 000001.SS | 510210.SS | 2416 | 0.783 | 3.011 points | 78 |
| ^NSEI | NIFTYBEES.NS | 2462 | 0.9723 | 0.601 points | 8 |
| ^GSPTSE | XIC.TO | 2508 | 0.9971 | 0.234 points | 0 |
| ^TWII | 0050.TW | 2428 | 0.963 | 1.194 points | 4 |

^KS11: 2026-07-31 index +17.91% / ETF +24.17%, 2026-08-03 index -5.12% / ETF -8.93%

^HSI: 2020-03-09 index -4.23% / ETF -0.19%, 2020-03-10 index +1.41% / ETF -3.78%, 2020-03-12 index -3.66% / ETF -0.78%, 2020-03-13 index -1.14% / ETF -3.72%, 2020-03-16 index -4.03% / ETF -0.81%, 2020-03-17 index +0.87% / ETF -4.30%, 2020-03-18 index -4.18% / ETF +1.07%, 2020-03-19 index -2.61% / ETF -6.78%

^N225: 2019-07-08 index -0.98% / ETF +1.10%, 2020-03-18 index -1.68% / ETF +2.40%, 2020-03-19 index -1.04% / ETF -4.79%, 2020-03-30 index -1.57% / ETF +0.71%, 2021-11-30 index -1.63% / ETF +0.38%, 2021-12-01 index +0.41% / ETF -1.71%, 2022-07-08 index +0.10% / ETF +2.16%, 2024-08-06 index +10.23% / ETF +7.49%, 2025-04-10 index +9.13% / ETF +7.02%

^AXJO: 2020-03-31 index -2.02% / ETF +0.10%, 2020-04-01 index +3.58% / ETF +0.96%

000001.SS: 2016-12-28 index -0.40% / ETF +1.96%, 2017-02-21 index +0.41% / ETF +3.96%, 2017-03-03 index -0.36% / ETF -2.63%, 2017-03-13 index +0.76% / ETF -2.32%, 2017-03-14 index +0.07% / ETF +2.69%, 2017-04-27 index +0.36% / ETF -1.96%, 2017-05-03 index -0.27% / ETF -2.41%, 2017-05-05 index -0.78% / ETF +1.73%, 2017-05-16 index +0.74% / ETF +2.83%, 2017-06-02 index +0.09% / ETF +2.30%, 2017-06-06 index +0.34% / ETF -1.86%, 2017-06-09 index +0.26% / ETF +2.47%, 2017-06-19 index +0.68% / ETF -1.48%, 2017-07-13 index +0.64% / ETF -1.49%, 2017-08-02 index -0.23% / ETF +2.31%, 2017-09-27 index +0.05% / ETF +2.27%, 2017-10-10 index +0.26% / ETF +3.31%, 2017-10-11 index +0.16% / ETF -2.47%, 2017-10-18 index +0.29% / ETF +2.43%, 2017-10-31 index +0.09% / ETF +4.29%, 2017-11-01 index +0.08% / ETF -2.94%, 2017-11-24 index +0.02% / ETF -3.16%, 2017-11-28 index +0.34% / ETF +2.56%, 2017-11-29 index +0.13% / ETF -2.48%, 2017-12-19 index +0.88% / ETF -2.41%, 2017-12-26 index +0.77% / ETF -1.55%, 2018-01-24 index +0.37% / ETF +2.94%, 2018-02-06 index -3.35% / ETF +3.47%, 2018-02-07 index -1.82% / ETF -4.80%, 2018-02-09 index -4.05% / ETF +0.21%

^NSEI: 2020-03-16 index -7.61% / ETF -3.75%, 2020-03-18 index -5.56% / ETF -3.15%, 2020-03-19 index -2.42% / ETF -6.88%, 2020-03-23 index -12.98% / ETF -10.16%, 2020-03-30 index -4.38% / ETF -2.29%, 2020-04-07 index +8.76% / ETF +6.72%, 2024-06-04 index -5.93% / ETF -2.97%, 2024-06-05 index +3.36% / ETF +0.33%

^TWII: 2020-07-27 index +2.31% / ETF +4.87%, 2024-08-06 index +3.38% / ETF +5.51%, 2026-05-29 index +2.51% / ETF +4.88%, 2026-07-31 index +7.98% / ETF +10.00%

## 3. ETF bad prints and the ETFs used in the realistic study

A bad print is a run of days on which the ETF moved more than 20% points away from its index and then
snapped back (a mis-scaled price). Those days are removed. An ETF is used only if, after that, its daily moves
correlate with the index's at 0.95 or more.

| Index | ETF | Days removed | Correlation | Used |
|---|---|---|---|---|
| ^GSPC | SPY | none | 0.9984 | yes |
| ^IXIC | ONEQ | none | 0.9957 | yes |
| ^DJI | DIA | none | 0.9992 | yes |
| ^FTSE | ISF.L | none | 0.9877 | yes |
| ^KS11 | 069500.KS | none | 0.9878 | yes |
| ^STI | ES3.SI | none | 0.9552 | yes |
| ^HSI | 2800.HK | none | 0.9778 | yes |
| ^N225 | 1321.T | 2026-10-05, 2026-10-06 | 0.9819 | yes |
| ^GDAXI | EXS1.DE | none | 0.9967 | yes |
| ^FCHI | CAC.PA | none | 0.9957 | yes |
| ^STOXX50E | EXW1.DE | none | 0.9961 | yes |
| ^AXJO | STW.AX | none | 0.9816 | yes |
| 000001.SS | 510210.SS | 2016-12-13, 2017-03-09, 2017-03-23, 2017-03-27, 2017-03-28, 2017-04-20, 2017-04-25, 2017-07-07 | 0.783 | no |
| ^NSEI | NIFTYBEES.NS | 2019-12-19, 2019-12-20 | 0.9723 | yes |
| ^GSPTSE | XIC.TO | none | 0.9971 | yes |
| ^TWII | 0050.TW | none | 0.963 | yes |

## 4. Internal checks

| Index | Window | Days | From | Impossible bars | Repeated dates | Gaps over 10 days | Moves over 15% | Opens equal to previous close |
|---|---|---|---|---|---|---|---|---|
| ^GSPC | main | 2513 | 2016-11-28 | 0 | 0 | 0 | 0 | 3.0% |
| ^GSPC | long | 7547 | 1996-11-26 | 0 | 0 | 0 | 0 | 41.6% |
| ^IXIC | main | 2513 | 2016-11-28 | 0 | 0 | 0 | 0 | 1.3% |
| ^IXIC | long | 7547 | 1996-11-26 | 0 | 0 | 0 | 0 | 1.9% |
| ^DJI | main | 2513 | 2016-11-28 | 0 | 0 | 0 | 0 | 3.3% |
| ^DJI | long | 7547 | 1996-11-26 | 0 | 0 | 0 | 0 | 27.5% |
| ^FTSE | main | 2524 | 2016-11-28 | 0 | 0 | 0 | 0 | 99.2% |
| ^FTSE | long | 7577 | 1996-11-26 | 0 | 0 | 0 | 0 | 90.8% |
| ^KS11 | main | 2446 | 2016-11-28 | 0 | 0 | 1 | 1 | 1.9% |
| ^KS11 | long | 7373 | 1996-12-11 | 0 | 0 | 1 | 1 | 1.6% |
| ^STI | main | 2509 | 2016-11-28 | 0 | 0 | 0 | 0 | 2.6% |
| ^STI | long | 7512 | 1996-11-26 | 0 | 0 | 0 | 0 | 18.9% |
| ^HSI | main | 2459 | 2016-11-28 | 0 | 0 | 0 | 0 | 1.4% |
| ^HSI | long | 7392 | 1996-11-26 | 0 | 0 | 0 | 1 | 1.5% |
| ^N225 | main | 2440 | 2016-11-28 | 0 | 0 | 1 | 0 | 1.2% |
| ^N225 | long | 7348 | 1996-11-26 | 0 | 0 | 1 | 0 | 1.2% |
| ^GDAXI | main | 2537 | 2016-11-28 | 0 | 0 | 0 | 0 | 3.5% |
| ^GDAXI | long | 7608 | 1996-11-26 | 0 | 0 | 0 | 0 | 3.2% |
| ^FCHI | main | 2558 | 2016-11-28 | 0 | 0 | 0 | 0 | 1.7% |
| ^FCHI | long | 7653 | 1996-11-26 | 0 | 0 | 0 | 0 | 1.2% |
| ^STOXX50E | main | 2511 | 2016-11-28 | 0 | 0 | 0 | 0 | 5.3% |
| ^STOXX50E | long | 4929 | 2007-03-30 | 0 | 0 | 0 | 0 | 4.1% |
| ^AXJO | main | 2528 | 2016-11-28 | 0 | 0 | 0 | 0 | 71.0% |
| ^AXJO | long | 7583 | 1996-11-26 | 0 | 0 | 0 | 0 | 45.1% |
| 000001.SS | main | 2425 | 2016-11-28 | 0 | 0 | 4 | 0 | 3.2% |
| 000001.SS | long | 7122 | 1997-07-02 | 0 | 0 | 15 | 0 | 3.7% |
| ^NSEI | main | 2465 | 2016-11-28 | 0 | 0 | 0 | 0 | 2.0% |
| ^NSEI | long | 4707 | 2007-09-17 | 0 | 0 | 0 | 1 | 6.7% |
| ^GSPTSE | main | 2508 | 2016-11-28 | 0 | 0 | 0 | 0 | 2.5% |
| ^GSPTSE | long | 7537 | 1996-11-26 | 0 | 0 | 0 | 0 | 6.7% |
| ^TWII | main | 2428 | 2016-11-28 | 0 | 0 | 6 | 0 | 3.2% |
| ^TWII | long | 7204 | 1997-07-02 | 0 | 0 | 21 | 0 | 2.1% |

^KS11 (main): gaps {'2017-10-10': 11}; moves over 15% {'2026-07-31': 17.91}

^KS11 (long): gaps {'2017-10-10': 11}; moves over 15% {'2026-07-31': 17.91}

^HSI (long): gaps none; moves over 15% {'1997-10-29': 18.82}

^N225 (main): gaps {'2019-05-07': 11}; moves over 15% none

^N225 (long): gaps {'2019-05-07': 11}; moves over 15% none

000001.SS (main): gaps {'2020-02-03': 11, '2023-10-09': 11, '2024-02-19': 11, '2026-02-24': 11}; moves over 15% none

000001.SS (long): gaps {'1998-02-09': 17, '1999-03-01': 20, '2000-02-14': 17, '2001-02-05': 17, '2002-02-25': 17, '2002-10-08': 11, '2003-02-10': 12, '2003-05-12': 12, '2004-01-29': 13, '2005-02-16': 12, '2006-02-06': 12, '2020-02-03': 11, '2023-10-09': 11, '2024-02-19': 11, '2026-02-24': 11}; moves over 15% none

^NSEI (long): gaps none; moves over 15% {'2009-05-18': 17.74}

^TWII (main): gaps {'2019-02-11': 12, '2021-02-17': 12, '2022-02-07': 12, '2023-01-30': 13, '2025-02-03': 12, '2026-02-23': 12}; moves over 15% none

^TWII (long): gaps {'1998-02-02': 11, '1999-02-22': 12, '2001-01-29': 11, '2002-02-18': 12, '2004-01-27': 11, '2005-02-14': 11, '2007-02-26': 12, '2008-02-12': 11, '2009-02-02': 12, '2010-02-22': 12, '2011-02-08': 11, '2012-01-30': 12, '2013-02-18': 12, '2015-02-24': 11, '2016-02-15': 12, '2019-02-11': 12, '2021-02-17': 12, '2022-02-07': 12, '2023-01-30': 13, '2025-02-03': 12, '2026-02-23': 12}; moves over 15% none
