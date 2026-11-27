"""Load the frozen price data, checking each file against its recorded fingerprint."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd

import config

ROOT = Path(__file__).resolve().parents[1]


def manifest() -> dict:
    path = ROOT / "data" / "manifests" / f"{config.window_label()}.json"
    return json.loads(path.read_text(encoding="utf-8"))


def load_index(ticker: str, verify: bool = True) -> pd.DataFrame:
    """Daily High, Low and Close for one index, as a DataFrame indexed by date."""
    entry = manifest()["indices"][ticker]
    path = ROOT / entry["file"]
    if verify:
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != entry["sha256"]:
            raise ValueError(
                f"{path.name} does not match its recorded fingerprint: the frozen data has changed."
            )
    df = pd.read_csv(path, index_col=0, parse_dates=True)
    return df[["High", "Low", "Close"]].astype("float64")
