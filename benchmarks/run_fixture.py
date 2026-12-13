# SPDX-License-Identifier: Apache-2.0
"""Usage: python benchmarks/run_fixture.py FIXTURE > result.json"""

import json
import sys
from pathlib import Path

from formulary_audit import Audit
from formulary_audit.fixture import compare_fixture

folder = Path(sys.argv[1])
with Audit.from_dir(folder) as audit:
    result = compare_fixture(audit, folder / "expected_outcomes.csv")
print(json.dumps(result, indent=2))
raise SystemExit(0 if result["passed"] else 1)
