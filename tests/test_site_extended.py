"""The extended website's own JavaScript gives exactly the same answers as the Python report."""
import json
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest

import config
from src import engine
from scripts import report_extended as rep

ROOT = Path(__file__).resolve().parents[1]
pytestmark = pytest.mark.skipif(shutil.which("node") is None or not (ROOT / "docs" / "x" / "meta.json").exists(),
                                reason="needs Node.js and the exported site data")


def test_extended_site_matches_python():
    meta = json.loads((ROOT / "docs" / "x" / "meta.json").read_text())
    rng = np.random.default_rng(1)
    C = len(meta["rules"])
    jobs = []
    for m, mk in enumerate(meta["markets"]):
        for mode in ("index", "etf") if mk["etf"] else ("index",):
            jobs.append({"market": m, "mode": mode, "cols": [c for c in range(C) if c not in meta["tested_separately"]]})
            jobs.append({"market": m, "mode": mode, "cols": sorted(rng.choice(C, int(rng.integers(1, 30)), replace=False).tolist())})
    jobs += [{"market": int(m), "mode": "index", "cols": [int(rng.integers(C))]} for m in rng.integers(0, len(meta["markets"]), 10)]
    got = json.loads(subprocess.run(["node", str(ROOT / "tests" / "site_check_x.js")], input=json.dumps(jobs),
                                    capture_output=True, text=True, check=True).stdout)
    keys = [r["key"] for r in meta["rules"]]
    checked = 0
    for job, js in zip(jobs, got):
        mk = meta["markets"][job["market"]]
        t, study = mk["ticker"], "index" if job["mode"] == "index" else "realistic"
        names = ("turbulence", "shuffle", "wild") if study == "index" else ("turbulence",)
        tab = {n: rep.load(study, t, n, "full")["long"][engine.MAIN] for n in names}
        cols = [c for c in job["cols"] if not np.isnan(tab["turbulence"][0, c]) and c not in meta["tested_separately"]]
        if not cols:                                   # no rule of this choice is run on this market
            assert js is None
            continue
        checked += 1
        assert js["cols"] == cols
        tests = [engine.p_value(tab[n], cols) for n in names]
        assert js["tests"] == [[p, keys[b]] for p, _, b in tests]
        worst = max(range(len(tests)), key=lambda k: (tests[k][0], -k))
        v = "pass" if all(rep.verdict(p, se) == "pass" for p, se, _ in tests) else rep.verdict(tests[worst][0], tests[worst][1])
        assert js["strict"] == [v, tests[worst][0]]
        ins = rep.load(study, t, "turbulence", "in_sample")["long"][engine.MAIN][0]
        chosen = cols[int(np.argmax(ins[cols]))]
        assert js["chosen"] == keys[chosen]
        conf = rep.load(study, t, "turbulence", "confirmation")["long"][engine.MAIN]
        assert js["conf"] == rep.single(conf, chosen)["p"] or abs(js["conf"] - rep.single(conf, chosen)["p"]) < 1e-5
        need = []
        for n in names:
            sims = tab[n][1:, cols].astype("float64")
            c = np.quantile(sims.max(axis=1), 1 - meta["strict_p_line"])
            need.append(c - np.median(sims, axis=0) + 0.84 * sims.std(axis=0, ddof=1))
        assert abs(js["detect"] - np.median(np.max(need, axis=0))) < 1e-9
    assert checked > 40
