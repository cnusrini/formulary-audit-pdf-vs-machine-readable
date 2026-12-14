# SPDX-License-Identifier: Apache-2.0
"""Compare actual unit and field outcomes to explicitly supplied expected labels."""

import csv
from pathlib import Path
from typing import Any

from formulary_audit.engine.engine import Audit
from formulary_audit.engine.outcomes import FIELDS, Outcome
from formulary_audit.io.loaders import InputError

KEY = ("payer_id", "formulary_id", "rxnorm_id")
CHECKS = ("primary_outcome", "matched", *(f"o_{field}" for field in FIELDS))


def compare_fixture(audit: Audit, expected: Path) -> dict[str, Any]:
    with expected.open(newline="", encoding="utf-8") as stream:
        reader = csv.DictReader(stream)
        if set(KEY + CHECKS) - set(reader.fieldnames or []):
            raise InputError(
                "Expected outcomes must include keys, matched, primary and all field outcomes"
            )
        rows = list(reader)
    if not rows:
        raise InputError("Expected outcomes cannot be empty")
    targets: dict[tuple[str, ...], dict[str, Any]] = {}
    for row in rows:
        key = tuple(row[k] for k in KEY)
        if key in targets:
            raise InputError(f"Duplicate expected unit: {key}")
        if row["primary_outcome"] not in set(Outcome):
            raise InputError(f"Invalid primary outcome: {row['primary_outcome']}")
        label = row["matched"].lower()
        if label not in {"true", "false", ""}:
            raise InputError(f"Invalid matched label: {label}")
        row["matched"] = {"true": True, "false": False, "": None}[label]
        targets[key] = row
    actual = {tuple(r[k] for k in KEY): r for r in audit.records("unit_result")}
    differences: list[dict[str, Any]] = []
    agreement: dict[str, dict[str, int]] = {}
    for key in sorted(targets.keys() | actual.keys()):
        wanted, found = targets.get(key), actual.get(key)
        stats = agreement.setdefault(key[0], {"units": 0, "agreed": 0})
        stats["units"] += 1
        if wanted is None or found is None:
            differences.append(
                {
                    "key": key,
                    "field": "presence",
                    "expected": wanted is not None,
                    "actual": found is not None,
                }
            )
            continue
        mismatch = False
        for field in CHECKS:
            if wanted[field] != found[field]:
                mismatch = True
                differences.append(
                    {"key": key, "field": field, "expected": wanted[field], "actual": found[field]}
                )
        stats["agreed"] += int(not mismatch)
    return {
        "metadata": audit.metadata,
        "expected_units": len(targets),
        "actual_units": len(actual),
        "per_payer": agreement,
        "passed": not differences,
        "differences": differences,
    }
