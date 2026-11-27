"""
Headline results of the full study, computed from the saved score tables.
Writes results/full/summary.json and results/full/summary.md.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import config  # noqa: E402
from src.reality_check import ScoreTable  # noqa: E402
from src.rules import INDICATOR_ORDER, all_rules  # noqa: E402

TABLE_DIR = ROOT / "results" / "tables" / config.window_label()
FULL_DIR = ROOT / "results" / "full"
RULES = {r.key: r for r in all_rules()}
BONFERRONI = config.ALPHA / len(config.INDICES)


def load(stem: str):
    data = np.load(TABLE_DIR / f"{stem}.npz")
    keys_all, keys_close = list(data["keys_all"]), list(data["keys_close_only"])
    tables = {}
    for name in data.files:
        if name.startswith("keys"):
            continue
        keys = keys_close if name.startswith("random_walk") else keys_all
        tables[name] = ScoreTable([RULES[k] for k in keys], data[name].astype("float64"))
    figures = json.loads((FULL_DIR / f"{stem}.json").read_text(encoding="utf-8"))
    return tables, figures


def analyse(name: str, ticker: str) -> dict:
    tables, fig = load(config.file_stem(ticker))
    chosen = tables["shuffle_in_sample"].best_rule()
    close_only = not chosen.uses_high_low
    by_indicator = {ind: tables["shuffle_full"].summary([k for k, r in RULES.items() if r.indicator == ind])
                    for ind in INDICATOR_ORDER}
    return {
        "index": name, "ticker": ticker,
        "scored_from": fig["scored_from"], "confirmation_starts": fig["confirmation_starts"], "last_day": fig["last_day"],
        "buy_and_hold": fig["buy_and_hold"],
        "headline": tables["shuffle_full"].summary(),
        "by_indicator": by_indicator,
        "robustness": {"turbulence_kept": tables["turbulence_full"].summary(),
                       "random_walk_closing_price_rules": tables["random_walk_full"].summary(),
                       "cost_0_10_percent": tables["shuffle_full_cost010"].summary()},
        "choose_then_confirm": {
            "chosen_rule": chosen.key,
            "choosing": tables["shuffle_in_sample"].summary(),
            "confirming": tables["shuffle_confirmation"].summary([chosen.key]),
            "confirming_turbulence_kept": tables["turbulence_confirmation"].summary([chosen.key]),
            "confirming_random_walk": tables["random_walk_confirmation"].summary([chosen.key]) if close_only else None,
            "chosen_rule_figures": {k: fig["rules"][chosen.key][k] for k in ("in_sample", "confirmation")},
        },
        "garch": {p: fig["tables"][f"turbulence_{p}"]["garch"] for p in ("full", "in_sample", "confirmation")},
    }


def fmt_p(t: dict) -> str:
    return f"{t['p']:.1%} ± {2 * t['se']:.1%}"


def report(results: list[dict]) -> str:
    label = lambda key: RULES[key].label
    best_p = min(r["headline"]["p"] for r in results)
    any_pass = best_p < BONFERRONI
    lines = [
        f"# {config.PROJECT_NAME}: full study",
        "",
        f"All 45 rules (10 indicators) on six indices. Data {config.START_DATE} to {config.END_DATE}; the first "
        f"{config.WARMUP_DAYS} trading days only warm up the indicators. {config.N_SIMULATIONS:,} simulated markets per "
        f"benchmark, cost {config.COST_PER_CHANGE:.2%} per change of position, random seed {config.RANDOM_SEED}.",
        "",
        "**p-value**: how often a market with no pattern produces a best rule at least as good as the best rule on the "
        "real data. The ± range is two standard errors from using a finite number of simulated markets.",
        "",
        "## Headline: best of 45 rules, against shuffled days",
        "",
        "| Index | Best rule | Its Sharpe | Buy and hold Sharpe | Best from luck: median | 95th percentile | p-value |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in results:
        h = r["headline"]
        lines.append(f"| {r['index']} | {label(h['best_rule'])} | {h['best_sharpe']:.2f} | "
                     f"{r['buy_and_hold']['full']['sharpe']:.2f} | {h['luck_best_sharpe_median']:.2f} | "
                     f"{h['luck_best_sharpe_95th']:.2f} | {fmt_p(h)} |")
    lines += [
        "",
        f"Across the six indices, the indicators would count as beating luck somewhere only if one index had p below "
        f"{BONFERRONI:.2%} (5% divided by 6). The lowest p-value is {best_p:.1%}, so "
        + ("**one or more indices pass**." if any_pass else "**no index passes**."),
        "",
        "## Robustness checks (best of the rules tested, full period)",
        "",
        "| Index | Turbulence kept (45 rules) | Random walk (31 closing-price rules) | Cost 0.10% (45 rules) |",
        "|---|---|---|---|",
    ]
    for r in results:
        rb = r["robustness"]
        lines.append(f"| {r['index']} | {fmt_p(rb['turbulence_kept'])} | "
                     f"{fmt_p(rb['random_walk_closing_price_rules'])} | {fmt_p(rb['cost_0_10_percent'])} |")
    lines += [
        "",
        "## Choose, then confirm",
        "",
        "The best of the 45 rules on the choosing period, tested on its own over the confirmation period.",
        "",
        "| Index | Chosen rule | Sharpe when choosing | Sharpe when confirming | Buy and hold when confirming | "
        "Time in market when confirming | p (shuffled days) | p (turbulence kept) |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in results:
        c = r["choose_then_confirm"]
        lines.append(f"| {r['index']} | {label(c['chosen_rule'])} | {c['choosing']['best_sharpe']:.2f} | "
                     f"{c['confirming']['best_sharpe']:.2f} | {r['buy_and_hold']['confirmation']['sharpe']:.2f} | "
                     f"{c['chosen_rule_figures']['confirmation']['time_in_market']:.0%} | {fmt_p(c['confirming'])} | "
                     f"{fmt_p(c['confirming_turbulence_kept'])} |")
    lines += ["", f"The same across-index rule applies here: with six confirmation tests, a pass somewhere needs p below "
              f"{BONFERRONI:.2%}."]
    refine = FULL_DIR / "STI_confirmation_20000.json"
    if refine.exists():
        x = json.loads(refine.read_text(encoding="utf-8"))
        lines += ["", f"Precision check, added after the results were seen (see DECISIONS.md): the Straits Times Index "
                  f"confirmation test rerun with {x['n_simulations']:,} simulated markets gives p = "
                  f"{x['shuffle']['p']:.2%} ± {2 * x['shuffle']['se']:.2%} against shuffled days and "
                  f"{x['turbulence']['p']:.2%} ± {2 * x['turbulence']['se']:.2%} with turbulence kept."]
    lines += [
        "",
        "## Each indicator on its own (best of its rules, full period, shuffled days)",
        "",
        "Adjusted for the rules within each indicator, but not for testing ten indicators.",
        "",
        "| Indicator | " + " | ".join(r["index"] for r in results) + " |",
        "|---|" + "---|" * len(results),
    ]
    for ind in INDICATOR_ORDER:
        lines.append(f"| {ind} | " + " | ".join(f"{r['by_indicator'][ind]['p']:.0%}" for r in results) + " |")
    lines += [
        "",
        "## Turbulence model fitted to each index (full period)",
        "",
        "| Index | α (reaction to a surprise) | γ (extra reaction after a fall) | β (persistence) | α + γ/2 + β |",
        "|---|---|---|---|---|",
    ]
    for r in results:
        g = r["garch"]["full"]
        lines.append(f"| {r['index']} | {g['alpha']:.3f} | {g['gamma']:.3f} | {g['beta']:.3f} | {g['persistence']:.3f} |")
    lines += ["", "*Educational project. Not investment advice.*", ""]
    return "\n".join(lines)


def main() -> None:
    results = [analyse(name, ticker) for name, ticker in config.INDICES.items()]
    (FULL_DIR / "summary.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    (FULL_DIR / "summary.md").write_text(report(results), encoding="utf-8")
    print(report(results))


if __name__ == "__main__":
    main()
