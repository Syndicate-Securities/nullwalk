"""
The gap fade, tested on its own (DECISIONS.md, changes after the independent review).

The gap fade buys at the open after a gap down and sells at that day's close. The main
benchmarks keep each day's bar whole, so they cannot judge it. Here the question is
exactly the one the rule bets on: does the rest of the day depend on the opening gap?
The patternless copies keep every real gap where it was and change only the rest of each day:

    sign flip     each day's open-to-close move is flipped around its average at random
    reshuffled    the open-to-close moves are put in a random order across days

It is run on funds (real trades at the open; index opens are often stale), with dividends
and cash earning interest as in the realistic study, on markets whose fund opens can be
checked against an index whose own opens are usable. Days on which the fund's opening gap
differs from the index's by more than 5 percentage points are treated as misprints: no trade.

    python scripts/gap_fade.py      writes results/extended/gap_fade.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import config  # noqa: E402
from src import engine  # noqa: E402
from src.data import etf_quality, load_cash, load_prices, opens_usable  # noqa: E402

OUT = ROOT / "results" / "extended" / "gap_fade.json"
GAPS = {"gap_05": 0.005, "gap_10": 0.010}
MISPRINT = 0.05
MIN_CORR = -0.3
TY = config.TRADING_DAYS_PER_YEAR


def sharpe(x: np.ndarray) -> np.ndarray:
    sd = x.std(axis=-1, ddof=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(sd > 0, x.mean(axis=-1) / sd * np.sqrt(TY), 0.0)


def market(t: str) -> dict:
    if not etf_quality(t)["usable"]:
        return {"left_out": "its fund's price data failed the quality check"}
    if not opens_usable(t):
        return {"left_out": "the index's own opens are stale, so the fund's opens cannot be checked"}
    e = load_prices(t, "main", "etf")
    i = load_prices(t)["Open"] / load_prices(t)["Close"].shift(1) - 1
    o, c = e["Open"].to_numpy(), e["Close"].to_numpy()
    gap = np.full(len(c), np.nan); gap[1:] = o[1:] / c[:-1] - 1
    rest = np.full(len(c), np.nan); rest[1:] = np.log(c[1:] / o[1:])
    ok = ~np.isnan(gap)
    corr = float(np.corrcoef(gap[ok], rest[ok])[0, 1])
    if corr < MIN_CORR:
        return {"left_out": f"its fund's opens look misprinted (gap and rest of day correlate {corr:.2f})"}
    igap = i.reindex(e.index).to_numpy()
    misprint = np.abs(gap - igap) > MISPRINT
    rows, _ = engine.period_rows(e.index, "realistic", "full")
    cash = load_cash(t, e.index)
    sl = rows
    g, r, mp, cs = gap[sl], rest[sl], misprint[sl], cash[sl]
    mu = np.nanmean(r)
    cost = engine.COSTS[engine.MAIN]

    def score(rest_paths: np.ndarray) -> np.ndarray:          # rest_paths: (paths, days) of log moves
        best = np.full(rest_paths.shape[0], -np.inf)
        each = {}
        for k, x in GAPS.items():
            pos = ((g <= -x) & ~mp).astype(float)
            ret = pos * (np.expm1(rest_paths) - cs) - 2 * cost * pos
            each[k] = sharpe(ret)
            best = np.maximum(best, each[k])
        return best, each

    real_best, real_each = score(r[None, :])
    out = {"etf": json.loads((ROOT / "data" / "manifests" / f"{config.etf_window_label()}.json").read_text())["etfs"][t]["etf"],
           "misprinted_days": int(mp.sum()), "gap_rest_correlation": round(corr, 3),
           "trades": {k: int(((g <= -x) & ~mp).sum()) for k, x in GAPS.items()},
           "sharpe": {k: round(float(v[0]), 3) for k, v in real_each.items()}}
    for k, null in enumerate(("sign_flip", "reshuffled")):
        rng = np.random.default_rng([config.RANDOM_SEED, config.index_number(t), 400 + k, 0])
        n = config.N_SIMULATIONS
        if null == "sign_flip":
            s = rng.choice([-1.0, 1.0], size=(n, len(r)))
            paths = mu + s * (r - mu)
        else:
            paths = r[rng.permuted(np.tile(np.arange(len(r)), (n, 1)), axis=1)]
        sim_best, _ = score(paths)
        cnt = int(np.count_nonzero(sim_best >= real_best[0]))
        p = (1 + cnt) / (n + 1)
        se = float(np.sqrt(p * (1 - p) / n))
        v = "pass" if p + 2 * se < config.ALPHA else ("none" if p - 2 * se > config.ALPHA else "borderline")
        out[null] = {"p": round(p, 5), "se": round(se, 5), "verdict": v}
    out["strict"] = "pass" if all(out[n]["verdict"] == "pass" for n in ("sign_flip", "reshuffled")) else \
        max((out[n] for n in ("sign_flip", "reshuffled")), key=lambda x: x["p"])["verdict"]
    return out


def main() -> int:
    res = {t: {"name": name, **market(t)} for name, t in config.ALL_INDICES.items()}
    tested = [t for t, x in res.items() if "left_out" not in x]
    line = config.ALPHA / max(1, len(tested))
    summary = {"markets_tested": len(tested), "pass_line_across_markets": round(line, 5),
               "strict_passes": [t for t in tested if res[t]["strict"] == "pass"],
               "below_line_on_both": [t for t in tested if max(res[t]["sign_flip"]["p"] + 2 * res[t]["sign_flip"]["se"],
                                                                res[t]["reshuffled"]["p"] + 2 * res[t]["reshuffled"]["se"]) < line]}
    OUT.write_text(json.dumps({"summary": summary, "markets": res}, indent=1))
    for t, x in res.items():
        print(t, x.get("left_out") or f"trades {x['trades']}, flagged {x['misprinted_days']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
