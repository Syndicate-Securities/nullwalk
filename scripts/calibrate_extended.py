"""
Harder calibration for the extended study (DECISIONS.md, "Extended study").

Made-up markets with no predictable direction but harder turbulence: long-lasting
volatility (two-component GARCH), sudden jumps, and heavy-tailed days (Student t, 4
degrees of freedom). Each is tested like a real index against turbulence kept,
shuffled days and the wild bootstrap: all 66 rules, 199 simulations per test,
150 markets of each kind. A sound benchmark raises a false alarm (p at or below 5%)
on about 5% of them.

    python scripts/calibrate_extended.py [--markets 150] [--sims 199] [--workers N]

Results: results/extended/calibration/ (one line per market in tests.jsonl, and summary.json)
"""
from __future__ import annotations

import argparse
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
from src import engine, garch, synthetic  # noqa: E402
from src.data import load_prices  # noqa: E402

OUT = ROOT / "results" / "extended" / "calibration"
KINDS = {"long_memory": 0, "jumps": 1, "heavy_tails": 2}
NULLS = ("turbulence", "shuffle", "wild")
_cache: dict = {}


def base():
    if "b" not in _cache:
        px = load_prices("^GSPC")
        _cache["b"] = (px, garch.fit(np.diff(np.log(px["Close"].to_numpy()))))
    return _cache["b"]


def run_one(kind: str, m: int, n_sims: int) -> dict:
    px, fit = base()
    market = synthetic.harder_market(px, fit, kind, np.random.default_rng([config.RANDOM_SEED, 300, KINDS[kind], m]))
    rules = engine.all_rules_extended()
    fams = engine.family_columns()
    T, W = len(market), config.WARMUP_DAYS
    rows, sim_rows = slice(W, T), (1, T)
    out = {"kind": kind, "market": m, "n_sims": n_sims}
    for null in NULLS:
        model = engine.turbulence_model(market, sim_rows) if null == "turbulence" else None
        seed = [config.RANDOM_SEED, 301, KINDS[kind], m, engine.BENCH_IDS[null]]
        cube, _ = engine.score_cube(market, rules, [True] * len(rules), rows, sim_rows, null, n_sims, seed, model=model)
        table = cube[engine.MAIN]
        out[null] = {f: engine.p_value(table, cols)[0] for f, cols in fams.items()}
    return out


def summarise(lines: list[dict]) -> dict:
    res = {}
    for kind in KINDS:
        rows = [x for x in lines if x["kind"] == kind]
        if not rows:
            continue
        res[kind] = {"markets": len(rows)}
        for null in NULLS:
            for fam in ("all", "indicators", "tactics"):
                ps = np.array([x[null][fam] for x in rows])
                rate = float(np.mean(ps <= config.ALPHA))
                res[kind][f"{null}/{fam}"] = {"false_alarm_rate": round(rate, 4),
                                              "se": round(float(np.sqrt(max(rate * (1 - rate), 1e-12) / len(ps))), 4),
                                              "p_histogram_10_bins": np.histogram(ps, bins=10, range=(0, 1))[0].tolist()}
    return res


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--markets", type=int, default=150)
    ap.add_argument("--sims", type=int, default=199)
    ap.add_argument("--workers", type=int, default=os.cpu_count() or 1)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    log = OUT / "tests.jsonl"
    lines = [json.loads(x) for x in log.read_text().splitlines()] if log.exists() else []
    have = {(x["kind"], x["market"]) for x in lines if x["n_sims"] == a.sims}
    todo = [(k, m) for m in range(a.markets) for k in KINDS if (k, m) not in have]
    print(f"{len(KINDS) * a.markets} made-up markets, {len(have)} done, {len(todo)} to run on {a.workers} cores", flush=True)
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=a.workers) as pool, log.open("a") as f:
        futs = [pool.submit(run_one, k, m, a.sims) for k, m in todo]
        for i, fu in enumerate(as_completed(futs), 1):
            r = fu.result()
            f.write(json.dumps(r) + "\n"); f.flush()
            lines.append(r)
            if i % 10 == 0 or i == len(futs):
                print(f"  {i}/{len(futs)} ({(time.time() - t0) / 60:.1f} min)", flush=True)
    summary = summarise([x for x in lines if x["n_sims"] == a.sims])
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2))
    for kind, r in summary.items():
        print(kind, {k: v["false_alarm_rate"] for k, v in r.items() if isinstance(v, dict)})
    return 0


if __name__ == "__main__":
    sys.exit(main())
