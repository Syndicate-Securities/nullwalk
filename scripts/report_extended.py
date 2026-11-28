"""
Summaries of the extended study, from the score tables in results/extended/tables/.

    python scripts/report_extended.py      writes results/extended/summary.json and summary.md

Verdicts follow DECISIONS.md: a family "beats luck" on an index only if the whole
p +- 2 standard errors range is below 5% against all three of turbulence kept,
shuffled days and the wild bootstrap. Across the 16 indices, "works somewhere"
needs p below 0.05 / 16.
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
from src.data import etf_quality, load_cash, load_prices  # noqa: E402

TABLES = ROOT / "results" / "extended" / "tables"
OUT = ROOT / "results" / "extended"
RULES = engine.all_rules_extended()
KEYS = [r.key for r in RULES]
LABEL = {r.key: r.label for r in RULES}
FAMILIES = {k: np.array(v) for k, v in engine.family_columns().items()}
ALPHA = config.ALPHA
STRICT = ("turbulence", "shuffle", "wild")


def load(study, ticker, null, period):
    p = TABLES / study / config.file_stem(ticker) / f"{null}__{period}.npz"
    if not p.exists():
        return None
    with np.load(p) as z:
        return {"long": z["long"], "ls": z["ls"] if "ls" in z.files else None, "meta": json.loads(str(z["meta"]))}


def verdict(p, se, alpha=ALPHA):
    if p + 2 * se < alpha:
        return "pass"
    if p - 2 * se > alpha:
        return "none"
    return "borderline"


def cols_of(table, fam):
    """Columns of a family that were scored (not left out) in this table."""
    return [int(c) for c in FAMILIES[fam] if not np.isnan(table[0, c])]


def best_of(table, fam):
    cols = cols_of(table, fam)
    if not cols:
        return None
    p, se, best = engine.p_value(table, cols)
    return {"p": round(p, 5), "se": round(se, 5), "best": KEYS[best], "best_sharpe": round(float(table[0, best]), 3),
            "rules": len(cols), "verdict": verdict(p, se)}


def single(table, col):
    """p-value of one rule chosen in advance."""
    x = table[:, col].astype("float64")
    B = len(x) - 1
    p = (1 + np.count_nonzero(x[1:] >= x[0])) / (B + 1)
    return {"p": round(p, 5), "se": round(float(np.sqrt(p * (1 - p) / B)), 5), "verdict": verdict(p, np.sqrt(p * (1 - p) / B)),
            "sharpe": round(float(x[0]), 3)}


def strict_p_line(B: int, alpha: float = ALPHA) -> float:
    """Largest p that still passes: p + 2 * sqrt(p (1 - p) / B) < alpha."""
    lo, hi = 0.0, alpha
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if mid + 2 * np.sqrt(mid * (1 - mid) / B) < alpha else (lo, mid)
    return lo


def detection_limit(tables, fam):
    """
    Smallest true Sharpe boost a rule needs to pass 4 times in 5: on each benchmark the pass line c
    (the luck quantile a strict pass must beat) minus the rule's typical luck score plus 0.84 of its
    spread; the largest over the benchmarks, then the median over the family's rules.
    """
    cols = cols_of(tables[0], fam)
    need = []
    for table in tables:
        sims = table[1:, cols].astype("float64")
        c = np.quantile(sims.max(axis=1), 1 - strict_p_line(len(sims)))
        need.append(c - np.median(sims, axis=0) + 0.84 * sims.std(axis=0, ddof=1))
    d = np.max(need, axis=0)
    return {"median": round(float(np.median(d)), 3), "smallest": round(float(d.min()), 3)}


def buy_and_hold(px, rows, cash=None):
    c = px["Close"].to_numpy()
    r = np.zeros(len(c)); r[1:] = c[1:] / c[:-1] - 1
    if cash is not None:
        r = r - cash
    x = r[rows]
    years = len(x) / config.TRADING_DAYS_PER_YEAR
    sd = x.std(ddof=1)
    return {"sharpe": round(float(x.mean() / sd * np.sqrt(config.TRADING_DAYS_PER_YEAR)), 3),
            "annual_return": round(float(np.prod(1 + x) ** (1 / years) - 1), 4)}


def break_even(sharpes, bh):
    """Cost per change of position at which the rule's Sharpe ratio falls to buy-and-hold's."""
    costs = np.array(engine.COSTS)
    s = np.array(sharpes)
    if s[0] <= bh:
        return 0.0
    if s[-1] > bh:
        return None                                   # still ahead at the largest cost tried
    k = int(np.argmax(s <= bh))
    c0, c1, s0, s1 = costs[k - 1], costs[k], s[k - 1], s[k]
    return round(float(c0 + (s0 - bh) * (c1 - c0) / (s0 - s1)), 5)


def index_study():
    out = {}
    for name, t in config.ALL_INDICES.items():
        tab = {(n, p): load("index", t, n, p) for n in ("turbulence", "shuffle", "wild", "random_walk")
               for p in ("full", "in_sample", "confirmation")}
        tab.update({("turbulence", e): load("index", t, "turbulence", e) for e in ("era0", "era1", "era2")})
        if any(v is None for v in tab.values()):
            continue
        px = load_prices(t)
        rows, _ = engine.period_rows(px.index, "index", "full")
        bh = buy_and_hold(px, rows)
        res = {"name": name, "buy_and_hold": bh, "families": {}}
        for fam in FAMILIES:
            main = {n: best_of(tab[(n, "full")]["long"][engine.MAIN], fam) for n in STRICT}
            rw = best_of(tab[("random_walk", "full")]["long"][engine.MAIN], fam)
            worst = max(main.values(), key=lambda x: x["p"])
            strict = "pass" if all(main[n]["verdict"] == "pass" for n in STRICT) else worst["verdict"]
            best_col = KEYS.index(main["turbulence"]["best"])
            cube = tab[("turbulence", "full")]["long"]
            sharpes = [float(cube[k, 0, best_col]) for k in range(len(engine.COSTS))]
            ins = tab[("turbulence", "in_sample")]["long"][engine.MAIN]
            chosen = int(cols_of(ins, fam)[int(np.argmax(ins[0, cols_of(ins, fam)]))])
            res["families"][fam] = {
                **{n: main[n] for n in STRICT}, "random_walk": rw,
                "strict": {"verdict": strict, "p": worst["p"], "se": worst["se"]},
                "best_rule": main["turbulence"]["best"], "best_label": LABEL[main["turbulence"]["best"]],
                "best_sharpe_by_cost": [round(x, 3) for x in sharpes],
                "break_even_cost": break_even(sharpes, bh["sharpe"]),
                "p_by_cost": [best_of(cube[k], fam)["p"] for k in range(len(engine.COSTS))],
                "long_short": best_of(tab[("turbulence", "full")]["ls"], fam),
                "choose_then_confirm": {"chosen": KEYS[chosen], "in_sample": best_of(ins, fam),
                                        **{n: single(tab[(n, "confirmation")]["long"][engine.MAIN], chosen) for n in STRICT}},
                "eras": {e: best_of(tab[("turbulence", e)]["long"][engine.MAIN], fam) for e in ("era0", "era1", "era2")},
                "detection_limit": detection_limit([tab[(n, "full")]["long"][engine.MAIN] for n in STRICT], fam),
            }
        out[t] = res
    return out


def realistic_study():
    out = {}
    for name, t in config.ALL_INDICES.items():
        q = etf_quality(t)
        if not q["usable"]:
            out[t] = {"name": name, "left_out": f"ETF data failed the quality test (correlation {q['correlation']})"}
            continue
        tab = {p: load("realistic", t, "turbulence", p) for p in ("full", "in_sample", "confirmation")}
        if any(v is None for v in tab.values()):
            continue
        px = load_prices(t, "main", "etf")
        rows, _ = engine.period_rows(px.index, "realistic", "full")
        cash = load_cash(t, px.index)
        etf = json.loads((ROOT / "data" / "manifests" / f"{config.etf_window_label()}.json").read_text(encoding="utf-8"))["etfs"][t]["etf"]
        res = {"name": name, "etf": etf, "buy_and_hold_excess": buy_and_hold(px, rows, cash),
               "cash_rate_annual": round(float(np.mean((1 + cash[rows]) ** config.TRADING_DAYS_PER_YEAR - 1)), 4), "families": {}}
        for fam in FAMILIES:
            full = tab["full"]["long"][engine.MAIN]
            ins = tab["in_sample"]["long"][engine.MAIN]
            cols = cols_of(ins, fam)
            chosen = int(cols[int(np.argmax(ins[0, cols]))])
            res["families"][fam] = {"turbulence": best_of(full, fam),
                                    "choose_then_confirm": {"chosen": KEYS[chosen],
                                                            "turbulence": single(tab["confirmation"]["long"][engine.MAIN], chosen)}}
        out[t] = res
    return out


def long_study():
    out = {}
    for name, t in config.ALL_INDICES.items():
        tab = {(n, p): load("long", t, n, p) for n in ("turbulence", "shuffle") for p in ("full", "in_sample", "confirmation")}
        if any(v is None for v in tab.values()):
            continue
        px = load_prices(t, "long")
        rows, _ = engine.period_rows(px.index, "long", "full")
        res = {"name": name, "first_date": str(px.index[0].date()), "buy_and_hold": buy_and_hold(px, rows), "families": {}}
        for fam in FAMILIES:
            ins = tab[("turbulence", "in_sample")]["long"][engine.MAIN]
            cols = cols_of(ins, fam)
            chosen = int(cols[int(np.argmax(ins[0, cols]))])
            res["families"][fam] = {
                **{n: best_of(tab[(n, "full")]["long"][engine.MAIN], fam) for n in ("turbulence", "shuffle")},
                "choose_then_confirm": {"chosen": KEYS[chosen], "chosen_label": LABEL[KEYS[chosen]],
                                        "in_sample": best_of(ins, fam),
                                        **{n: single(tab[(n, "confirmation")]["long"][engine.MAIN], chosen)
                                           for n in ("turbulence", "shuffle")}}}
        out[t] = res
    return out


def pooled():
    out = {}
    for null in STRICT:
        p = TABLES / "pooled" / f"{null}.npz"
        if not p.exists():
            continue
        with np.load(p) as z:
            avg, meta = z["avg"], json.loads(str(z["meta"]))
        out[null] = {fam: best_of(avg, fam) for fam in FAMILIES}
        out["days_on_shared_calendar"] = meta["days_on_shared_calendar"]
    if all(n in out for n in STRICT):
        out["strict"] = {}
        for fam in FAMILIES:
            xs = [out[n][fam] for n in STRICT]
            worst = max(xs, key=lambda x: x["p"])
            out["strict"][fam] = {"verdict": "pass" if all(x["verdict"] == "pass" for x in xs) else worst["verdict"],
                                  "p": worst["p"], "se": worst["se"]}
    return out


def across(index: dict) -> dict:
    """Is there any index where a family works, after allowing for 16 tries?"""
    res = {}
    line = ALPHA / len(config.ALL_INDICES)
    for fam in FAMILIES:
        rows = [(t, r["families"][fam]["strict"]) for t, r in index.items()]
        best_t, best = min(rows, key=lambda x: x[1]["p"])
        res[fam] = {"pass_line": round(line, 5), "lowest_strict_p": best["p"], "se": best["se"], "where": best_t,
                    "works_somewhere": bool(best["p"] + 2 * best["se"] < line),
                    "indices_beating_luck": [t for t, s in rows if s["verdict"] == "pass"],
                    "indices_borderline": [t for t, s in rows if s["verdict"] == "borderline"],
                    "main_benchmark_passes": [t for t, r in index.items() if r["families"][fam]["turbulence"]["verdict"] == "pass"]}
    return res


def fmt_p(x):
    if not x:
        return "n/a"
    d = 2 if x["p"] < 0.01 else 1
    return f"{x['p'] * 100:.{d}f}% ± {2 * x['se'] * 100:.{d}f}"


WORD = {"pass": "beats luck", "borderline": "too close to call", "none": "no evidence of an edge"}


def markdown(s: dict) -> str:
    L = ["# Extended study: results", "",
         f"16 indices, 64 rules (45 indicator rules and 19 trading tactics; the 2 gap-fade rules are tested on their own), 10 years to {config.END_DATE}, "
         f"{config.N_SIMULATIONS:,} patternless copies of every market per test. Written by `scripts/report_extended.py`.", ""]
    if s.get("across"):
        L += ["## Headline", ""]
        for fam, a in s["across"].items():
            L.append(f"- **{fam.capitalize()}:** beats luck on {len(a['indices_beating_luck'])} of 16 indices under the strict test "
                     f"(passes turbulence alone on {len(a['main_benchmark_passes'])}). Lowest strict p {a['lowest_strict_p'] * 100:.2f}% "
                     f"({a['where']}); the line after allowing for 16 indices is {a['pass_line'] * 100:.2f}%: "
                     f"{'works somewhere' if a['works_somewhere'] else 'not met'}.")
        L.append("")
    if s.get("index"):
        for fam in FAMILIES:
            L += [f"## Index study: {fam}", "",
                  "| Index | Best rule | Its Sharpe | Hold Sharpe | Turbulence | Shuffled | Wild | Strict verdict | Long/short | Confirmed (turbulence) | Break-even cost | Detectable boost |",
                  "|---|---|---|---|---|---|---|---|---|---|---|---|"]
            for t, r in s["index"].items():
                f = r["families"][fam]
                be = f["break_even_cost"]
                L.append(f"| {r['name']} | {f['best_rule']} | {f['turbulence']['best_sharpe']:.2f} | {r['buy_and_hold']['sharpe']:.2f} | "
                         f"{fmt_p(f['turbulence'])} | {fmt_p(f['shuffle'])} | {fmt_p(f['wild'])} | {WORD[f['strict']['verdict']]} | "
                         f"{fmt_p(f['long_short'])} | {f['choose_then_confirm']['chosen']}: {fmt_p(f['choose_then_confirm']['turbulence'])} | "
                         f"{'over 0.2%' if be is None else f'{be * 100:.2f}%'} | {f['detection_limit']['median']:.2f} |")
            L.append("")
    if s.get("realistic"):
        L += ["## Realistic study (ETFs with dividends, cash earning interest; turbulence kept)", "",
              "| Market | ETF | Cash rate | Hold excess Sharpe | Indicators | Tactics | All 66 |", "|---|---|---|---|---|---|---|"]
        for t, r in s["realistic"].items():
            if "left_out" in r:
                L.append(f"| {r['name']} | left out: {r['left_out']} | | | | | |")
                continue
            L.append(f"| {r['name']} | {r['etf']} | {r['cash_rate_annual'] * 100:.1f}% | {r['buy_and_hold_excess']['sharpe']:.2f} | " +
                     " | ".join(f"{fmt_p(r['families'][f]['turbulence'])} ({WORD[r['families'][f]['turbulence']['verdict']]})" for f in FAMILIES) + " |")
        L.append("")
    if s.get("long"):
        L += ["## Long study (30 years; rules chosen on the years to 2016, confirmed on the decade after)", "",
              "| Index | From | Family | Turbulence (30y) | Shuffled (30y) | Chosen to 2016 | Confirmed 2016-2026 (turbulence) |", "|---|---|---|---|---|---|---|"]
        for t, r in s["long"].items():
            for fam in FAMILIES:
                f = r["families"][fam]
                L.append(f"| {r['name']} | {r['first_date'][:4]} | {fam} | {fmt_p(f['turbulence'])} | {fmt_p(f['shuffle'])} | "
                         f"{f['choose_then_confirm']['chosen']} | {fmt_p(f['choose_then_confirm']['turbulence'])} |")
        L.append("")
    if s.get("pooled"):
        L += ["## Pooled test (all 16 markets together; Asia-Pacific lined up one day later)", "",
              "| Family | Turbulence kept | Shuffled days | Wild bootstrap | Strict verdict | Best rule by average Sharpe |", "|---|---|---|---|---|---|"]
        for fam in FAMILIES:
            xs = [s["pooled"].get(n, {}).get(fam) for n in STRICT]
            st = s["pooled"].get("strict", {}).get(fam)
            L.append(f"| {fam} | " + " | ".join(fmt_p(x) for x in xs) + f" | {WORD[st['verdict']] if st else 'n/a'} | "
                     f"{next((x['best'] for x in xs if x), 'n/a')} |")
        L.append("")
    if s.get("gap_fade"):
        g = s["gap_fade"]
        L += ["## The gap fade, tested on its own (funds; only the rest of each day is made patternless)", "",
              "| Market | Fund | Trades (0.5% / 1%) | Sharpe (0.5% / 1%) | Sign flip | Reshuffled | Verdict |", "|---|---|---|---|---|---|---|"]
        for t, x in g["markets"].items():
            if "left_out" in x:
                L.append(f"| {x['name']} | left out: {x['left_out']} | | | | | |")
                continue
            L.append(f"| {x['name']} | {x['etf']} | {x['trades']['gap_05']} / {x['trades']['gap_10']} | "
                     f"{x['sharpe']['gap_05']:.2f} / {x['sharpe']['gap_10']:.2f} | {fmt_p(x['sign_flip'])} | {fmt_p(x['reshuffled'])} | {WORD[x['strict']]} |")
        L += ["", f"Markets tested: {g['summary']['markets_tested']}; the line across them is {g['summary']['pass_line_across_markets'] * 100:.2f}%. "
              f"Below it on both: {', '.join(g['summary']['below_line_on_both']) or 'none'}.", ""]
    L += ["## Notes", "",
          "- The 0.31% line allows for 16 indices within one family and one study. Three families and several studies make more tests than that, so a single pass just under a line is weak evidence.",
          "- Long study: early opens of the S&P 500 (42% of days), ASX 200 (45%) and Dow (28%) simply repeat the previous close, so their candlestick results over 30 years mean less.",
          "- Detection limit: the Sharpe-ratio boost a rule would need to pass the strict test 4 times in 5 (median over the family's rules).", ""]
    if s.get("calibration"):
        L += ["## Harder calibration (false alarms; 5% is the promise)", "",
              "All 64 rules, p at or below 5%. The last two columns count a false alarm only when every benchmark named raised one "
              "(worked out from the same runs, in results/extended/calibration/tests.jsonl).", "",
              "| Made-up market | Turbulence kept | Shuffled days | Wild bootstrap | All three | Turbulence kept and shuffled days |",
              "|---|---|---|---|---|---|"]
        lines = OUT / "calibration" / "tests.jsonl"
        runs = [json.loads(x) for x in lines.read_text().splitlines() if x.strip()] if lines.exists() else []
        for kind, r in s["calibration"].items():
            rows = [x for x in runs if x["kind"] == kind]
            joint = lambda names: (f"{np.mean([all(x[n]['all'] <= ALPHA for n in names) for x in rows]) * 100:.1f}%" if rows else "n/a")
            L.append(f"| {kind.replace('_', ' ')} ({r['markets']}) | " +
                     " | ".join(f"{r[f'{n}/all']['false_alarm_rate'] * 100:.1f}% ± {2 * r[f'{n}/all']['se'] * 100:.1f}" for n in STRICT) +
                     f" | {joint(STRICT)} | {joint(('turbulence', 'shuffle'))} |")
        L.append("")
    return "\n".join(L) + "\n"


def main() -> int:
    s = {"index": index_study()}
    if len(s["index"]) == len(config.ALL_INDICES):
        s["across"] = across(s["index"])
    s["realistic"] = realistic_study()
    s["long"] = long_study()
    s["pooled"] = pooled()
    gap = OUT / "gap_fade.json"
    if gap.exists():
        s["gap_fade"] = json.loads(gap.read_text())
    cal = OUT / "calibration" / "summary.json"
    if cal.exists():
        s["calibration"] = json.loads(cal.read_text())
    (OUT / "summary.json").write_text(json.dumps(s, indent=1))
    (OUT / "summary.md").write_text(markdown(s))
    print(f"index {len(s['index'])}/16, realistic {len(s['realistic'])}, long {len(s['long'])}, pooled {list(s['pooled'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
