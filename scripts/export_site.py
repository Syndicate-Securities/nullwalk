"""
Retired on 28 November 2026: the first study's own web page was merged into the current site
(docs/index.html covers its six indices and 45 rules), so run_full.bat no longer calls this script.
Kept for the record.

Export what the website needs into docs/data/.

docs/data/meta.json      rules, indices, dates, real-data figures and calibration figures
docs/data/<index>.json   the index's score tables, each as base64 of little-endian float32:
    turbulence_full          rows x 45   the main verdict
    shuffle_full             rows x 45   the simpler benchmark, shown for comparison
    turbulence_confirmation  rows x 45   did the winner hold up?
    in_sample_real           45          real scores on the choosing period (picks the rule to confirm)

Row 0 is the real market and rows 1..2000 the simulated markets; columns follow the
rule order in meta.json. The values are exactly those in results/tables, so the
website and the report always give identical p-values.
"""
from __future__ import annotations

import base64
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import config  # noqa: E402
from src.rules import INDICATOR_ORDER, all_rules  # noqa: E402

TABLE_DIR = ROOT / "results" / "tables" / config.window_label()
FULL_DIR = ROOT / "results" / "full"
OUT = ROOT / "docs" / "data"
SHORT = {"S&P 500": "S&P 500", "Nasdaq Composite": "Nasdaq", "Dow Jones Industrial Average": "Dow Jones",
         "FTSE 100": "FTSE 100", "KOSPI": "KOSPI", "Straits Times Index": "Straits Times"}   # buttons
SAY = {"S&P 500": "S&P 500", "Nasdaq Composite": "Nasdaq Composite", "Dow Jones Industrial Average": "Dow Jones",
       "FTSE 100": "FTSE 100", "KOSPI": "KOSPI", "Straits Times Index": "Straits Times Index"}  # sentences


def r4(x):
    return round(x, 4) if isinstance(x, float) else x


def pick(d: dict, keys) -> dict:
    return {k: r4(d[k]) for k in keys}


def b64(a: np.ndarray) -> str:
    return base64.b64encode(np.ascontiguousarray(a, dtype="<f4").tobytes()).decode("ascii")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rules = all_rules()
    keys = [r.key for r in rules]
    cal = json.loads((ROOT / "results" / "calibration" / "calibration.json").read_text(encoding="utf-8"))
    ma = cal["false_alarm_turbulent_vs_shuffle"]["pass_rate_by_indicator"]
    meta = {
        "project": config.PROJECT_NAME,
        "subtitle": config.SUBTITLE,
        "data_window": [config.START_DATE, config.END_DATE],
        "n_simulations": config.N_SIMULATIONS,
        "cost_per_change": config.COST_PER_CHANGE,
        "alpha": config.ALPHA,
        "rules": [{"key": r.key, "label": r.label, "indicator": r.indicator} for r in rules],
        "indicators": [{"name": ind, "rules": [i for i, r in enumerate(rules) if r.indicator == ind]}
                       for ind in INDICATOR_ORDER],
        "calibration": {
            "no_pattern": cal["false_alarm_no_pattern_vs_shuffle"]["pass_rate"],
            "turbulent_vs_shuffle": cal["false_alarm_turbulent_vs_shuffle"]["pass_rate"],
            "turbulent_vs_shuffle_moving_averages": max(ma["SMA crossover"], ma["EMA crossover"]),
            "turbulent_vs_turbulence": cal["false_alarm_turbulent_vs_turbulence"]["pass_rate"],
            "bounce_detection": {str(r["strength"]): r["pass_rate"] for r in cal.values()
                                 if r["kind"] == "next_day_bounce"},
        },
        "indices": [],
    }
    for name, ticker in config.INDICES.items():
        stem = config.file_stem(ticker)
        tables = np.load(TABLE_DIR / f"{stem}.npz")
        assert list(tables["keys_all"]) == keys
        fig = json.loads((FULL_DIR / f"{stem}.json").read_text(encoding="utf-8"))
        payload = {"rows": int(tables["turbulence_full"].shape[0]), "cols": len(keys),
                   "turbulence_full": b64(tables["turbulence_full"]),
                   "shuffle_full": b64(tables["shuffle_full"]),
                   "turbulence_confirmation": b64(tables["turbulence_confirmation"]),
                   "in_sample_real": b64(tables["shuffle_in_sample"][0])}
        (OUT / f"{stem}.json").write_text(json.dumps(payload), encoding="utf-8")
        bh = fig["buy_and_hold"]
        meta["indices"].append({
            "name": name, "short": SHORT[name], "say": SAY[name], "ticker": ticker, "file": f"{stem}.json",
            "scored_from": fig["scored_from"], "confirmation_starts": fig["confirmation_starts"],
            "last_day": fig["last_day"],
            "buy_and_hold": {"full": pick(bh["full"], ("sharpe", "annual_return", "max_drawdown")),
                             "in_sample": pick(bh["in_sample"], ("sharpe",)),
                             "confirmation": pick(bh["confirmation"], ("sharpe", "annual_return"))},
            "rules": [{"full": pick(fig["rules"][k]["full"],
                                    ("sharpe", "annual_return", "max_drawdown", "time_in_market", "position_changes")),
                       "in_sample": pick(fig["rules"][k]["in_sample"], ("sharpe",)),
                       "confirmation": pick(fig["rules"][k]["confirmation"],
                                            ("sharpe", "time_in_market", "position_changes"))}
                      for k in keys],
        })
    (OUT / "meta.json").write_text(json.dumps(meta, separators=(",", ":")), encoding="utf-8")
    sizes = sorted((p.name, p.stat().st_size) for p in OUT.iterdir())
    print("\n".join(f"{n:12s} {s / 1e6:.2f} MB" for n, s in sizes))


if __name__ == "__main__":
    main()
