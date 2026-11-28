"""
Run the extended study (see DECISIONS.md, "Extended study").

    python scripts/run_extended.py index        16 indices: 4 benchmarks x 3 periods, plus 3 eras
    python scripts/run_extended.py realistic    ETFs with dividends, cash earning interest
    python scripts/run_extended.py long         30 years (indices with 20+ years of data)
    python scripts/run_extended.py pooled       all 16 markets tested together
    python scripts/run_extended.py all          everything, in that order

Options: --workers N (default: every CPU core), --sims N (default 2000),
         --only TICKER (one index), --list (show the jobs without running them)

Each finished score table is saved in results/extended/tables/ and skipped
when the script runs again, so an interrupted run picks up where it stopped.
The tables are large and can be rebuilt, so they are not kept in git;
results/extended/fingerprints.json records a hash of every one.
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
from src import engine  # noqa: E402

OUT = ROOT / "results" / "extended"
TABLES = OUT / "tables"
NULLS = ("turbulence", "shuffle", "wild", "random_walk")
PERIODS = ("full", "in_sample", "confirmation")
ERAS = ("era0", "era1", "era2")


def long_tickers() -> list[str]:
    """Indices with at least LONG_MIN_YEARS of data in the long window."""
    from src.data import load_prices
    end = np.datetime64(config.END_DATE)
    keep = []
    for t in config.ALL_INDICES.values():
        first = load_prices(t, "long").index[0].to_datetime64()
        if (end - first).astype("timedelta64[D]").astype(int) >= 365.25 * config.LONG_MIN_YEARS:
            keep.append(t)
    return keep


def jobs_for(part: str, only: str | None, n_sims: int) -> list[dict]:
    tickers = list(config.ALL_INDICES.values())
    if part == "long":
        tickers = long_tickers()
    if part == "realistic":
        from src.data import etf_quality
        tickers = [t for t in tickers if etf_quality(t)["usable"]]     # China's ETF fails the data test
    if only:
        tickers = [t for t in tickers if t == only]
    jobs = []
    for t in tickers:
        if part == "index":
            jobs += [dict(study="index", ticker=t, null=n, period=p) for n in NULLS for p in PERIODS]
            jobs += [dict(study="index", ticker=t, null="turbulence", period=e) for e in ERAS]
        elif part == "realistic":
            jobs += [dict(study="realistic", ticker=t, null="turbulence", period=p) for p in PERIODS]
        elif part == "long":
            jobs += [dict(study="long", ticker=t, null=n, period=p) for n in ("turbulence", "shuffle") for p in PERIODS]
    for j in jobs:
        j["n_sims"] = n_sims
    return jobs


def table_path(job: dict) -> Path:
    return TABLES / job["study"] / config.file_stem(job["ticker"]) / f"{job['null']}__{job['period']}.npz"


def done(job: dict) -> bool:
    p = table_path(job)
    if not p.exists():
        return False
    try:
        with np.load(p, allow_pickle=False) as z:
            return json.loads(str(z["meta"]))["job"]["n_sims"] == job["n_sims"]
    except Exception:
        return False


def cost(job: dict) -> float:
    """Rough relative run time, used to start the longest jobs first."""
    years = {"full": 10, "in_sample": 6, "confirmation": 4, "era0": 2.1, "era1": 2, "era2": 4.9}[job["period"]]
    if job["study"] == "long":
        years = {"full": 30, "in_sample": 20, "confirmation": 10}[job["period"]]
    return years * (0.6 if job["null"] == "random_walk" else 1.0)


def run_and_save(job: dict) -> tuple[dict, float]:
    t0 = time.time()
    res = engine.run_job(job)
    p = table_path(job)
    p.parent.mkdir(parents=True, exist_ok=True)
    meta = {k: res[k] for k in ("job", "keys", "available", "garch", "dates", "trading_days")}
    arrays = {"long": res["long"], "meta": np.array(json.dumps(meta))}
    if res["ls"] is not None:
        arrays["ls"] = res["ls"]
    tmp = p.with_suffix(".tmp.npz")
    np.savez_compressed(tmp, **arrays)
    os.replace(tmp, p)
    return job, time.time() - t0


def run_jobs(jobs: list[dict], workers: int) -> None:
    todo = sorted([j for j in jobs if not done(j)], key=cost, reverse=True)
    print(f"{len(jobs)} score tables, {len(jobs) - len(todo)} already done, {len(todo)} to run on {workers} cores", flush=True)
    if not todo:
        return
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(run_and_save, j) for j in todo]
        for i, f in enumerate(as_completed(futures), 1):
            job, secs = f.result()
            print(f"  [{i}/{len(todo)}] {job['study']} {job['ticker']} {job['null']} {job['period']}: "
                  f"{secs:.0f}s (elapsed {(time.time() - t0) / 60:.1f} min)", flush=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("part", choices=["index", "realistic", "long", "pooled", "all"])
    ap.add_argument("--workers", type=int, default=os.cpu_count() or 1)
    ap.add_argument("--sims", type=int, default=config.N_SIMULATIONS)
    ap.add_argument("--only")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    parts = ["index", "realistic", "long", "pooled"] if a.part == "all" else [a.part]
    for part in parts:
        print(f"\n== {part} study ==", flush=True)
        if part == "pooled":
            from scripts.pooled import run_pooled
            run_pooled(a.sims, a.workers, listing=a.list)
            continue
        jobs = jobs_for(part, a.only, a.sims)
        if a.list:
            for j in jobs:
                print(("done  " if done(j) else "to do ") + f"{j['ticker']} {j['null']} {j['period']}")
            continue
        run_jobs(jobs, a.workers)
    return 0


if __name__ == "__main__":
    sys.exit(main())
