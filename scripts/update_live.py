"""
Quarterly check of the frozen rules on new data.

All 66 rules were frozen on 25 November 2026 (DECISIONS.md). This script downloads each
index's prices from Yahoo up to today, scores the frozen rules on the days after the
freeze only (the year before is used just to warm the indicators up), and measures luck
on those new days with shuffled days and the wild bootstrap. There are too few new days
to fit a volatility model, so the turbulence-kept benchmark is not used here.

    python scripts/update_live.py            (or double-click update_live.bat)

Writes results/live/live.json (shown on the website after export_site_extended.py) and
keeps every download in data/raw/live/ with a manifest, as for the main data.
"""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import config  # noqa: E402
from src import engine  # noqa: E402

FROZEN = "2026-11-25"
WARM_FROM = "2025-10-01"
MIN_NEW_DAYS = 40
LIVE_OFFSET = 300            # seeds: [20261127, index number, benchmark + 300, days since the freeze]
OUT = ROOT / "results" / "live"


def download(today: str) -> dict:
    from scripts.download import check, sha256
    from scripts.download_all import yahoo
    folder = ROOT / "data" / "raw" / "live" / today
    folder.mkdir(parents=True, exist_ok=True)
    manifest = {"downloaded_on": today, "source": "Yahoo Finance", "indices": {}}
    for name, t in config.ALL_INDICES.items():
        print(f"- {name}")
        df = yahoo(t, WARM_FROM, today, adjusted=False)
        path = folder / f"{config.file_stem(t)}.csv"
        df.to_csv(path, float_format="%.6f")
        manifest["indices"][t] = {"file": path.relative_to(ROOT).as_posix(), "sha256": sha256(path), **check(df)}
    (ROOT / "data" / "manifests" / f"live_{today}.json").write_text(json.dumps(manifest, indent=1, default=str))
    return manifest


def test_market(t: str, df: pd.DataFrame, rules) -> dict | None:
    px = df[["Open", "High", "Low", "Close"]].astype("float64")
    px = px[(px > 0).all(axis=1)]
    start = int(np.searchsorted(px.index, pd.Timestamp(FROZEN), side="right"))
    T = len(px)
    if T - start < MIN_NEW_DAYS:
        return None
    rows, sim_rows = slice(start, T), (start, T)
    fam = np.array([r.family for r in rules])
    out = {"new_days": T - start}
    for null in ("shuffle", "wild"):
        avail = engine.available(rules, t, null)
        seed = [config.RANDOM_SEED, config.index_number(t), engine.BENCH_IDS[null] + LIVE_OFFSET, T - start]
        cube, _ = engine.score_cube(px, rules, avail, rows, sim_rows, null, config.N_SIMULATIONS, seed)
        table = cube[engine.MAIN]
        for f in ("indicators", "tactics", "all"):
            cols = [i for i in range(len(rules)) if avail[i] and (f == "all" or fam[i] == f)]
            p, se, best = engine.p_value(table, cols)
            out.setdefault(f, {})[null] = {"p": round(p, 4), "se": round(se, 4), "best": rules[best].key,
                                           "best_sharpe": round(float(table[0, best]), 3)}
    c = px["Close"].to_numpy()
    r = c[start:] / c[start - 1:-1] - 1
    out["hold_sharpe"] = round(float(r.mean() / r.std(ddof=1) * np.sqrt(config.TRADING_DAYS_PER_YEAR)), 3)
    return out


def main() -> int:
    today = date.today().isoformat()
    manifest = download(today)
    rules = engine.all_rules_extended()
    res = {}
    for t, e in manifest["indices"].items():
        df = pd.read_csv(ROOT / e["file"], index_col=0, parse_dates=True)
        x = test_market(t, df, rules)
        if x:
            res[t] = x
            print(f"{t}: {x['new_days']} new days, all 66: shuffled {x['all']['shuffle']['p']:.1%}, wild {x['all']['wild']['p']:.1%}")
    if not res:
        print(f"Fewer than {MIN_NEW_DAYS} trading days since {FROZEN}; nothing to test yet.")
        return 0
    days = max(x["new_days"] for x in res.values())
    first = pd.Timestamp(FROZEN) + pd.Timedelta(days=1)
    passes = [t for t, x in res.items() if all(x["all"][n]["p"] < config.ALPHA for n in ("shuffle", "wild"))]
    summary = [f"On the new days, the best of the 66 frozen rules beat luck on both benchmarks in {len(passes)} of {len(res)} markets"
               + (f" ({', '.join(passes)})." if passes else "."),
               f"With {len(res)} markets, about {len(res) * config.ALPHA:.1f} would pass by luck alone in any one check."]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "live.json").write_text(json.dumps({"from": str(first.date()), "to": today, "days": days, "markets": res,
                                               "summary": summary, "frozen_on": FROZEN}, indent=1))
    print("\n".join(summary))
    return 0


if __name__ == "__main__":
    sys.exit(main())
