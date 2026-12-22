# SPDX-License-Identifier: Apache-2.0
"""Keep the README coverage badge tied to the tested statement coverage."""

import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
totals = json.loads((root / "coverage.json").read_text())["totals"]
percent = 100 * totals["covered_lines"] / totals["num_statements"]
if f"coverage-{percent:.2f}%25-brightgreen" not in (root / "README.md").read_text():
    raise SystemExit(f"Update the README statement coverage badge to {percent:.2f}%")
print(f"README coverage matches measured statements: {percent:.2f}%")
