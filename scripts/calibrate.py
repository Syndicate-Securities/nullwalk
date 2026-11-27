"""
Calibration checks: does NullBench raise false alarms at the promised rate,
and how strong must a real pattern be before it notices?

Synthetic markets are built from the S&P 500's real days (src/synthetic.py)
and tested exactly like the real data (all 45 rules, full period), with 199
simulated markets per test to keep the run time reasonable.

    python scripts/calibrate.py            full run, saves results/calibration/
    python scripts/calibrate.py --pilot    small run to choose detection strengths
"""
from __future__ import annotations

import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import config  # noqa: E402
from src import garch, synthetic  # noqa: E402
from src.data import load_index  # noqa: E402
from src.reality_check import build_score_table  # noqa: E402
from src.rules import INDICATOR_ORDER, all_rules  # noqa: E402

KINDS = {"no_pattern": 0, "turbulent": 1, "trend_spells": 2, "next_day_bounce": 3}
BENCHMARK_IDS = {"shuffle": 0, "turbulence": 2}
TREND_STRENGTHS = [0.20, 0.30, 0.50]      # standard deviation of the wandering expected return, per year
BOUNCE_STRENGTHS = [-0.10, -0.20, -0.40]  # day-to-day correlation
PILOT_TREND = [0.05, 0.10, 0.20, 0.40]
PILOT_BOUNCE = [-0.05, -0.10, -0.20, -0.30]
OUT = ROOT / "results" / "calibration"

_cache: dict = {}


def experiments(pilot: bool) -> list[dict]:
    if pilot:
        return ([dict(name=f"trend_{s}", kind="trend_spells", strength=s, benchmark="shuffle", markets=16)
                 for s in PILOT_TREND]
                + [dict(name=f"bounce_{s}", kind="next_day_bounce", strength=s, benchmark="shuffle", markets=16)
                   for s in PILOT_BOUNCE])
    return ([dict(name="false_alarm_no_pattern_vs_shuffle", kind="no_pattern", strength=None, benchmark="shuffle", markets=200),
             dict(name="false_alarm_turbulent_vs_shuffle", kind="turbulent", strength=None, benchmark="shuffle", markets=200),
             dict(name="false_alarm_turbulent_vs_turbulence", kind="turbulent", strength=None, benchmark="turbulence", markets=200)]
            + [dict(name=f"detect_trend_{s}", kind="trend_spells", strength=s, benchmark="shuffle", markets=100)
               for s in TREND_STRENGTHS]
            + [dict(name=f"detect_bounce_{s}", kind="next_day_bounce", strength=s, benchmark="shuffle", markets=100)
               for s in BOUNCE_STRENGTHS])


def sp500():
    if "prices" not in _cache:
        prices = load_index("^GSPC")
        _cache["prices"] = prices
        _cache["fit"] = garch.fit(np.diff(np.log(prices["Close"].to_numpy())))
    return _cache["prices"], _cache["fit"]


def make_market(kind, strength, rng):
    prices, fit = sp500()
    if kind == "no_pattern":
        return synthetic.no_pattern(prices, rng)
    if kind == "turbulent":
        return synthetic.turbulent(prices, rng, fit)
    if kind == "trend_spells":
        return synthetic.trend_spells(prices, rng, strength)
    if kind == "next_day_bounce":
        return synthetic.next_day_bounce(prices, rng, strength)
    raise ValueError(kind)


def run_one(job):
    exp, m, n_sims = job
    strength_id = 0 if exp["strength"] is None else int(round(abs(exp["strength"]) * 100))
    market = make_market(exp["kind"], exp["strength"],
                         np.random.default_rng([config.RANDOM_SEED, 100, KINDS[exp["kind"]], strength_id, m]))
    T, W = len(market), config.WARMUP_DAYS
    seed = [config.RANDOM_SEED, 101, KINDS[exp["kind"]], strength_id, m, BENCHMARK_IDS[exp["benchmark"]]]
    table = build_score_table(all_rules(), market, slice(W, T), exp["benchmark"], n_sims, seed,
                              config.COST_PER_CHANGE, (1, T), chunk=n_sims)
    by_indicator = {ind: table.p_value([r.key for r in table.rules if r.indicator == ind])[0]
                    for ind in INDICATOR_ORDER}
    return exp["name"], m, table.p_value()[0], by_indicator


def summarise(exp, ps, by_indicator):
    ps = np.array(ps)
    rate = float(np.mean(ps <= config.ALPHA))
    return {**exp, "pass_rate": rate, "pass_rate_se": float(np.sqrt(rate * (1 - rate) / len(ps))),
            "p_values": ps.tolist(),
            "p_histogram_10_bins": np.histogram(ps, bins=10, range=(0, 1))[0].tolist(),
            "pass_rate_by_indicator": {ind: float(np.mean(np.array(v) <= config.ALPHA)) for ind, v in by_indicator.items()}}


def report(results: dict) -> str:
    fa = [r for r in results.values() if r["name"].startswith("false_alarm")]
    det = [r for r in results.values() if r["name"].startswith("detect")]
    market_names = {"no_pattern": "No pattern (real days in random order, drawn with replacement)",
                    "turbulent": "Turbulent spells, no direction pattern"}
    bench_names = {"shuffle": "Shuffled days", "turbulence": "Turbulence kept"}
    lines = [
        f"# {config.PROJECT_NAME}: calibration checks",
        "",
        "Synthetic markets built from the S&P 500's real days, tested like the real data: all 45 rules, full period, "
        "199 simulated markets per test. A market 'passes' if p ≤ 5%.",
        "",
        "## False alarms: markets with no direction pattern",
        "",
        "| Synthetic market | Benchmark | Markets | Passed (should be about 5%) |",
        "|---|---|---|---|",
    ]
    for r in fa:
        lines.append(f"| {market_names[r['kind']]} | {bench_names[r['benchmark']]} | {r['markets']} | "
                     f"{r['pass_rate']:.1%} ± {2 * r['pass_rate_se']:.1%} |")
    lines += ["", "Passed, by indicator (best of that indicator's rules):", "",
              "| Indicator | " + " | ".join(f"{market_names[r['kind']].split(' (')[0]} vs {bench_names[r['benchmark']].lower()}"
                                           for r in fa) + " |",
              "|---|" + "---|" * len(fa)]
    for ind in INDICATOR_ORDER:
        lines.append(f"| {ind} | " + " | ".join(f"{r['pass_rate_by_indicator'][ind]:.1%}" for r in fa) + " |")
    lines += ["", "## Detection: markets with a planted pattern (against shuffled days)", "",
              "| Planted pattern | Strength | Markets | Detected |", "|---|---|---|---|"]
    for r in det:
        what = ("Trend spells: expected return wanders slowly", f"{r['strength']:.0%} a year (standard deviation)") \
            if r["kind"] == "trend_spells" else \
            ("Next-day bounce: moves partly reverse the next day", f"correlation {r['strength']:+.2f}")
        lines.append(f"| {what[0]} | {what[1]} | {r['markets']} | {r['pass_rate']:.0%} ± {2 * r['pass_rate_se']:.0%} |")
    lines += ["", "*Educational project. Not investment advice.*", ""]
    return "\n".join(lines)


def main() -> None:
    pilot = "--pilot" in sys.argv
    n_sims = 99 if pilot else 199
    exps = experiments(pilot)
    jobs = [(e, m, n_sims) for e in exps for m in range(e["markets"])]
    ps = {e["name"]: [] for e in exps}
    by_ind = {e["name"]: {ind: [] for ind in INDICATOR_ORDER} for e in exps}
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as pool:  # results do not depend on this
        futures = [pool.submit(run_one, j) for j in jobs]
        for i, fut in enumerate(as_completed(futures), 1):
            name, m, p, by = fut.result()
            ps[name].append(p)
            for ind, v in by.items():
                by_ind[name][ind].append(v)
            if i % 50 == 0 or i == len(jobs):
                print(f"[{i}/{len(jobs)}] {time.time() - t0:.0f}s", flush=True)
    results = {e["name"]: summarise(e, ps[e["name"]], by_ind[e["name"]]) for e in exps}
    if pilot:
        for r in results.values():
            print(f"{r['name']:22s} detected {r['pass_rate']:.0%}  median p {np.median(r['p_values']):.2f}")
        return
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "calibration.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    (OUT / "calibration.md").write_text(report(results), encoding="utf-8")
    print(report(results))


if __name__ == "__main__":
    main()
