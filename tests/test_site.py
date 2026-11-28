"""The website's own JavaScript gives exactly the same answers as the Python report."""
import json
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest

import config
from src.reality_check import ScoreTable
from src.rules import INDICATOR_ORDER, all_rules

ROOT = Path(__file__).resolve().parents[1]
pytestmark = pytest.mark.skip(reason="the first study's own web page was retired on 28 November 2026 and now forwards to the current site; "
                                      "the current site's arithmetic is checked by test_site_extended.py")


def test_site_matches_python():
    rules = all_rules()
    rng = np.random.default_rng(0)
    jobs = [{"market": m, "indicators": list(range(10))} for m in range(len(config.INDICES))]
    jobs += [{"market": int(rng.integers(6)), "indicators": sorted(rng.choice(10, int(rng.integers(2, 10)), replace=False).tolist())}
             for _ in range(60)]
    got = json.loads(subprocess.run(["node", str(ROOT / "tests" / "site_check.js")], input=json.dumps(jobs),
                                    capture_output=True, text=True, check=True).stdout)
    for job, js in zip(jobs, got):
        ticker = list(config.INDICES.values())[job["market"]]
        data = np.load(ROOT / "results" / "tables" / config.window_label() / f"{config.file_stem(ticker)}.npz")
        keys = [r.key for r in rules if r.indicator in {INDICATOR_ORDER[k] for k in job["indicators"]}]
        table = lambda name: ScoreTable(rules, data[name].astype("float64"))
        main, shuf = table("turbulence_full"), table("shuffle_full")
        chosen = table("shuffle_in_sample").best_rule(keys)
        assert js["main"] == [main.p_value(keys)[0], main.best_rule(keys).key]
        assert js["shuf"] == [shuf.p_value(keys)[0], shuf.best_rule(keys).key]
        assert js["chosen"] == chosen.key
        assert js["conf"] == table("turbulence_confirmation").p_value([chosen.key])[0]
