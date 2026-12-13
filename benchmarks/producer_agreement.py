# SPDX-License-Identifier: Apache-2.0
"""Usage: python benchmarks/producer_agreement.py EXPORT EXPECTED.csv > result.json"""

import json
import sys
from pathlib import Path

from formulary_audit import Audit
from formulary_audit.fixture import compare_fixture

with Audit.from_dir(sys.argv[1]) as audit:
    result = compare_fixture(audit, Path(sys.argv[2]))
print(json.dumps(result, indent=2))
raise SystemExit(0 if result["passed"] else 1)
