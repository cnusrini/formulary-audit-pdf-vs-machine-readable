# SPDX-License-Identifier: Apache-2.0
"""Usage: python benchmarks/payer_stats.py FULL_EXPORT NEW_RESULTS_DIRECTORY"""

import sys
from pathlib import Path

from formulary_audit import Audit
from formulary_audit.reports.output import write_audit

destination = Path(sys.argv[2])
if destination.exists():
    raise SystemExit("Use a new output directory")
with Audit.from_dir(sys.argv[1]) as audit:
    write_audit(audit, destination)
