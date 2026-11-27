"""
Project settings: the single place where the design decisions live.

These values were fixed on 27 November 2026, before any results were seen.

To update the project with newer data (for example, to January 2027),
change START_DATE, SPLIT_DATE and END_DATE, then re-run the pipeline.
Data for each date window is stored in its own folder, so older versions
are never overwritten and every result can be reproduced.
"""

PROJECT_NAME = "NullBench"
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

# Backtest assumptions
COST_PER_CHANGE = 0.0005   # 0.05% each time the position changes
COST_SENSITIVITY = 0.0010  # re-run at 0.10% as a robustness check
TRADING_DAYS_PER_YEAR = 252

# Random-walk benchmark
N_SIMULATIONS = 2000
RANDOM_SEED = 20261127     # fixed before any results were seen
ALPHA = 0.05


def window_label() -> str:
    """Name of the folder that holds data for the current date window."""
    return f"{START_DATE}_to_{END_DATE}"


def file_stem(ticker: str) -> str:
    """'^GSPC' -> 'GSPC', used for file names."""
    return ticker.replace("^", "").replace(".", "_")
