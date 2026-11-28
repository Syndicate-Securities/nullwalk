"""
Fingerprints of the extended study: a SHA-256 hash of every score table's numbers.

    python scripts/fingerprint.py           write results/extended/fingerprints.json
    python scripts/fingerprint.py --check   compare this computer's tables with the saved fingerprints

The tables themselves are too large for git; if a rerun on another computer gives the
same fingerprints, it produced exactly the same numbers.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "results" / "extended" / "tables"
CAL = ROOT / "results" / "extended" / "calibration" / "tests.jsonl"
OUT = ROOT / "results" / "extended" / "fingerprints.json"


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with np.load(path) as z:
        for name in sorted(z.files):
            a = z[name]
            h.update(name.encode())
            h.update(str(a).encode() if a.dtype.kind in "US" else np.ascontiguousarray(a).tobytes())
    return h.hexdigest()


def fingerprints() -> dict:
    out = {p.relative_to(TABLES).as_posix(): digest(p) for p in sorted(TABLES.rglob("*.npz")) if ".tmp" not in p.name}
    if CAL.exists():
        rows = sorted(CAL.read_text().splitlines())
        out["calibration/tests.jsonl"] = hashlib.sha256("\n".join(rows).encode()).hexdigest()
    return out


def main() -> int:
    now = fingerprints()
    if "--check" in sys.argv:
        saved = json.loads(OUT.read_text())
        same = [k for k in saved if now.get(k) == saved[k]]
        differ = [k for k in saved if k in now and now[k] != saved[k]]
        missing = [k for k in saved if k not in now]
        print(f"{len(same)} tables identical, {len(differ)} different, {len(missing)} not computed here")
        for k in differ[:20]:
            print("  differs:", k)
        return 1 if differ else 0
    OUT.write_text(json.dumps(now, indent=1))
    print(f"{len(now)} fingerprints written to {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
