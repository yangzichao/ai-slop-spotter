#!/usr/bin/env python3
"""Check scripts/flags-to-sarif.py against the fixture in tests/fixtures."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = ROOT / "tests" / "fixtures"
SCRIPT = ROOT / "scripts" / "flags-to-sarif.py"


def check(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"FAIL: {message}")


with tempfile.TemporaryDirectory() as folder:
    out = Path(folder) / "sample.sarif"
    run = subprocess.run(
        [sys.executable, str(SCRIPT), "--source", str(FIXTURES / "sample.tex"),
         "--flags", str(FIXTURES / "sample-flags.json"), "--out", str(out)],
        capture_output=True, text=True,
    )
    # One fixture quote is missing on purpose, so the script must exit 1 and name it.
    check(run.returncode == 1, f"expected exit 1, got {run.returncode}: {run.stderr}")
    check("Wrote 3 of 4 flags" in run.stdout, f"unexpected summary: {run.stdout}")
    check("Not found: flag 4" in run.stdout, f"missing quote not reported: {run.stdout}")

    log = json.loads(out.read_text(encoding="utf-8"))
    results = log["runs"][0]["results"]
    regions = [result["locations"][0]["physicalLocation"]["region"] for result in results]

    # Flag 1 wraps across lines 4 and 5 of the fixture.
    check(regions[0] == {"startLine": 4, "startColumn": 1, "endLine": 5, "endColumn": 16},
          f"flag 1 region: {regions[0]}")
    # Flag 2 keeps its LaTeX markup and also wraps.
    check(regions[1]["startLine"] == 7 and regions[1]["endLine"] == 8, f"flag 2 region: {regions[1]}")
    # Flag 3 follows an emoji, which takes two UTF-16 code units.
    line_8 = (FIXTURES / "sample.tex").read_text(encoding="utf-8").splitlines()[7]
    code_points_before = line_8.index("That is the real win.")
    check(regions[2]["startColumn"] == code_points_before + 2, f"flag 3 column: {regions[2]}")
    check([result["level"] for result in results] == ["warning", "note", "warning"],
          "levels must be warning for §1 to §5 and note otherwise")
    rule_ids = [rule["id"] for rule in log["runs"][0]["tool"]["driver"]["rules"]]
    check(rule_ids == ["ai-tell-01", "ai-tell-02", "ai-tell-12"], f"rules: {rule_ids}")

print("flags-to-sarif.py passed")
