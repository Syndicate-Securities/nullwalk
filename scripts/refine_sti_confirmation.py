"""
Precision check, added after the results were seen (see DECISIONS.md): the
Straits Times Index confirmation test, extended from 2,000 to 20,000 simulated
markets with the same seed. Only the Monte Carlo error changes, not the test.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import config  # noqa: E402
from scripts.build_tables import BENCHMARKS, PERIODS, period_rows  # noqa: E402
from src.data import load_index  # noqa: E402
from src.reality_check import build_score_table  # noqa: E402
from src.rules import all_rules  # noqa: E402

TICKER, RULE, N = "^STI", "macd_5_35_5", 20_000


def main() -> None:
    prices = load_index(TICKER)
    scored, simulated = period_rows(prices)["confirmation"]
    rule = [r for r in all_rules() if r.key == RULE]
    out = {"index": TICKER, "rule": RULE, "n_simulations": N}
    for bench in ("shuffle", "turbulence"):
        seed = [config.RANDOM_SEED, list(config.INDICES.values()).index(TICKER), BENCHMARKS[bench], PERIODS["confirmation"]]
        table = build_score_table(rule, prices, scored, bench, N, seed, config.COST_PER_CHANGE, simulated)
        first = table.scores[:2001].astype("float32").astype("float64")  # as stored in the main run
        p_first = (1 + (first[1:, 0] >= first[0, 0]).sum()) / 2001
        p, se = table.p_value()
        out[bench] = {"p": p, "se": se, "p_first_2000": float(p_first)}
        print(f"{bench:10s} p = {p:.2%} ± {2 * se:.2%} (first 2,000 markets: {p_first:.2%})")
    path = ROOT / "results" / "full" / "STI_confirmation_20000.json"
    path.write_text(json.dumps(out, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
