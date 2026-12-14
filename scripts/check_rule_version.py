# SPDX-License-Identifier: Apache-2.0
"""Pin the rule version to the independently specified synthetic fixture."""

import hashlib
import json
import os
import subprocess
from pathlib import Path

from formulary_audit.engine.outcomes import RULES_VERSION

root = Path(__file__).resolve().parents[1]
reference = json.loads((root / "tests/rules-baseline.json").read_text())
if reference["rules_version"] != RULES_VERSION:
    raise SystemExit("Update the reviewed rule baseline when changing RULES_VERSION")

digest = hashlib.sha256(
    (root / "examples/synthetic/expected_outcomes.csv").read_bytes()
).hexdigest()
if digest != reference["expected_sha256"]:
    raise SystemExit(
        "Fixture labels changed: review outcomes, bump rule version, and update baseline"
    )

# In PRs, changing labels cannot bypass the version gate by updating the digest
# while retaining the same rules version. Initial bootstrapping has no baseline.
base = os.environ.get("GITHUB_BASE_REF")
if base:
    previous = subprocess.run(
        ["git", "show", f"origin/{base}:tests/rules-baseline.json"],
        capture_output=True,
        text=True,
        check=False,
    )
    if previous.returncode == 0:
        old = json.loads(previous.stdout)
        if old["expected_sha256"] != digest and old["rules_version"] == RULES_VERSION:
            raise SystemExit("Fixture outcomes changed without a rules version bump")
