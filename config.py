"""
Project settings: the single place where the design decisions live.

These values were fixed on 27 November 2026, before any results were seen.

To update the project with newer data (for example, to January 2027),
change START_DATE, SPLIT_DATE and END_DATE, then re-run the pipeline.
Data for each date window is stored in its own folder, so older versions
are never overwritten and every result can be reproduced.
"""

PROJECT_NAME = "Nullwalk"
SUBTITLE = "Do technical indicators beat a random walk?"

# Data window: ten years ending at the last US close before Thanksgiving 2026
# (US markets were closed on 26 November 2026).
START_DATE = "2016-11-26"
END_DATE = "2026-11-25"

# The first year of data is used only to warm up the indicators
# (the slowest one, a 200-day moving average, needs 200 days of history).
WARMUP_DAYS = 252

# Rules are chosen on the first six years and confirmed on the last four.
SPLIT_DATE = "2022-11-26"  # first day of the confirmation period

# Indices tested (display name -> Yahoo Finance ticker)
INDICES = {
    "S&P 500": "^GSPC",
    "Nasdaq Composite": "^IXIC",
    "Dow Jones Industrial Average": "^DJI",
    "FTSE 100": "^FTSE",
    "KOSPI": "^KS11",
    "Straits Times Index": "^STI",
}

# Extended study (recorded in DECISIONS.md on 27 November 2026). The first six
# indices keep their numbers 0-5; new indices are appended, never reordered.
EXTENDED_INDICES = {
    "Hang Seng Index": "^HSI",
    "Nikkei 225": "^N225",
    "DAX": "^GDAXI",
    "CAC 40": "^FCHI",
    "Euro Stoxx 50": "^STOXX50E",
    "S&P/ASX 200": "^AXJO",
    "Shanghai Composite": "000001.SS",
    "Nifty 50": "^NSEI",
    "S&P/TSX Composite": "^GSPTSE",
    "Taiwan Weighted": "^TWII",
}
ALL_INDICES = {**INDICES, **EXTENDED_INDICES}

# Long window: as much history as Yahoo has since 1996; at least 20 years to take part
LONG_START_DATE = "1996-11-26"
LONG_SPLIT_DATE = "2016-11-26"   # rules chosen on the years before, confirmed on the decade after
LONG_MIN_YEARS = 20

# Eras of the main window (descriptive checks)
ERAS = {"to 2019": ("2017-11-28", "2019-12-31"), "2020 to 2021": ("2020-01-01", "2021-12-31"),
        "2022 on": ("2022-01-01", "2026-11-25")}

# Every score is also computed at these costs, to find each rule's break-even cost
COST_GRID = (0.0, 0.0005, 0.0010, 0.0020)

# Realistic study: an ETF that tracks each index (first one that downloads is used;
# prices adjusted for dividends), and the FRED series for that currency's 3-month
# interest rate (first one that is up to date is used; the US Treasury bill otherwise)
ETFS = {
    "^GSPC": ["SPY"], "^IXIC": ["ONEQ"], "^DJI": ["DIA"], "^FTSE": ["ISF.L"], "^KS11": ["069500.KS"],
    "^STI": ["ES3.SI"], "^HSI": ["2800.HK"], "^N225": ["1321.T"], "^GDAXI": ["EXS1.DE"],
    "^FCHI": ["CAC.PA", "C40.PA"], "^STOXX50E": ["EXW1.DE", "FEZ"], "^AXJO": ["STW.AX"],
    "000001.SS": ["510210.SS", "510300.SS"], "^NSEI": ["NIFTYBEES.NS"], "^GSPTSE": ["XIC.TO"], "^TWII": ["0050.TW"],
}
US_RATE = "DTB3"
RATES = {
    "^GSPC": ["DTB3"], "^IXIC": ["DTB3"], "^DJI": ["DTB3"], "^FTSE": ["IR3TIB01GBM156N"],
    "^KS11": ["IR3TIB01KRM156N"], "^STI": ["IR3TIB01SGM156N"], "^HSI": ["IR3TIB01HKM156N"],
    "^N225": ["IR3TIB01JPM156N"], "^GDAXI": ["IR3TIB01EZM156N"], "^FCHI": ["IR3TIB01EZM156N"],
    "^STOXX50E": ["IR3TIB01EZM156N"], "^AXJO": ["IR3TIB01AUM156N"], "000001.SS": ["IR3TIB01CNM156N"],
    "^NSEI": ["IR3TIB01INM156N"], "^GSPTSE": ["IR3TIB01CAM156N"], "^TWII": ["IR3TIB01TWM156N"],
}

# Second source for cross-checking every close (FRED series, then Stooq symbols)
SECOND_SOURCE = {
    "^GSPC": [("fred", "SP500"), ("stooq", "^spx")], "^IXIC": [("fred", "NASDAQCOM"), ("stooq", "^ndq")],
    "^DJI": [("fred", "DJIA"), ("stooq", "^dji")], "^FTSE": [("stooq", "^ukx")], "^KS11": [("stooq", "^kospi")],
    "^STI": [("stooq", "^sti")], "^HSI": [("stooq", "^hsi")], "^N225": [("fred", "NIKKEI225"), ("stooq", "^nkx")],
    "^GDAXI": [("stooq", "^dax")], "^FCHI": [("stooq", "^cac")], "^STOXX50E": [("stooq", "^sx5e"), ("stooq", "^stoxx50e")],
    "^AXJO": [("stooq", "^xjo"), ("stooq", "^aor")], "000001.SS": [("stooq", "^shc")],
    "^NSEI": [("stooq", "^nifty"), ("stooq", "^nsei")], "^GSPTSE": [("stooq", "^tsx")], "^TWII": [("stooq", "^twse")],
}

# Backtest assumptions
COST_PER_CHANGE = 0.0005   # 0.05% each time the position changes
COST_SENSITIVITY = 0.0010  # re-run at 0.10% as a robustness check
TRADING_DAYS_PER_YEAR = 252

# Random-walk benchmark
N_SIMULATIONS = 2000
RANDOM_SEED = 20261127     # fixed before any results were seen
ALPHA = 0.05


def window_label(start: str = START_DATE, end: str = END_DATE) -> str:
    """Name of the folder that holds data for a date window (the main window by default)."""
    return f"{start}_to_{end}"


def long_window_label() -> str:
    return window_label(LONG_START_DATE, END_DATE)


def etf_window_label() -> str:
    return "etf_" + window_label()


def index_number(ticker: str) -> int:
    """Fixed number of an index, used in random seeds."""
    return list(ALL_INDICES.values()).index(ticker)


def file_stem(ticker: str) -> str:
    """'^GSPC' -> 'GSPC', used for file names."""
    return ticker.replace("^", "").replace(".", "_")
