# SPDX-License-Identifier: Apache-2.0
"""Portable report snapshots and evidence views, independent of a live connection."""

import csv
import json
from pathlib import Path
from typing import TYPE_CHECKING, Any

from formulary_audit.engine.outcomes import RULES_VERSION, SCHEMA_VERSION
from formulary_audit.io.loaders import InputError

if TYPE_CHECKING:
    from formulary_audit.engine.engine import Audit

REPORTS = {
    "payer_stats": "payer_stats",
    "payer_outcomes": "payer_outcomes",
    "field_mismatches": "payer_field_mismatches",
    "exclusions": "load_exclusions",
}


def write_json(path: Path, data: Any) -> None:
    path.write_text(
        json.dumps(data, indent=2, default=str, allow_nan=False) + "\n", encoding="utf-8"
    )


def write_csv(path: Path, rows: list[dict[str, Any]], metadata: dict[str, Any]) -> None:
    # Repeat provenance in every data row; empty reports still have a companion JSON envelope.
    meta = {
        key: json.dumps(value, sort_keys=True) if isinstance(value, (dict, list)) else value
        for key, value in metadata.items()
    }
    fields = list(rows[0]) if rows else []
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields + list(meta))
        writer.writeheader()
        writer.writerows({**row, **meta} for row in rows)


def markdown(snapshot: dict[str, Any]) -> str:
    def cell(value: Any) -> str:
        return str(value if value is not None else "N/A").replace("|", "\\|").replace("\n", " ")

    meta = snapshot["metadata"]
    text = [
        "# Formulary consistency audit",
        "",
        "Counts refer to payer/formulary/RxNorm units, not unique drugs across formularies.",
        "Policy-missing results are separately identified. No clinical correctness is inferred.",
        "",
        "Run metadata: `" + json.dumps(meta, sort_keys=True) + "`",
        "",
    ]
    for name in REPORTS:
        text.extend(["## " + name.replace("_", " ").title(), ""])
        rows = snapshot[name]
        if rows:
            fields = list(rows[0])
            text.extend(
                ["| " + " | ".join(fields) + " |", "| " + " | ".join("---" for _ in fields) + " |"]
            )
            text.extend("| " + " | ".join(cell(row[k]) for k in fields) + " |" for row in rows)
        else:
            text.append("No rows.")
        text.append("")
    return "\n".join(text)


def write_stats(snapshot: dict[str, Any], folder: Path, formats: list[str]) -> None:
    if not formats or set(formats) - {"md", "csv", "json"}:
        raise InputError("Formats must be a comma-separated selection of md,csv,json")
    folder.mkdir(parents=True, exist_ok=True)
    if "md" in formats:
        (folder / "stats.md").write_text(markdown(snapshot), encoding="utf-8")
    for name in REPORTS:
        if "json" in formats:
            write_json(
                folder / f"{name}.json", {"metadata": snapshot["metadata"], "rows": snapshot[name]}
            )
        if "csv" in formats:
            write_csv(folder / f"{name}.csv", snapshot[name], snapshot["metadata"])


def write_audit(audit: "Audit", folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    snapshot: dict[str, Any] = {
        "metadata": audit.metadata,
        "units": audit.records("unit_result"),
        "sources": audit.tables,
        **{key: audit.records(view) for key, view in REPORTS.items()},
    }
    write_stats(snapshot, folder, ["md", "csv", "json"])
    write_csv(folder / "units.csv", snapshot["units"], audit.metadata)
    # Written last, this is the portable snapshot consumed by stats and explain.
    write_json(folder / "audit.json", snapshot)


def read_snapshot(folder: Path) -> dict[str, Any]:
    try:
        data = json.loads((folder / "audit.json").read_text(encoding="utf-8"))
        if (
            data["metadata"]["schema_version"] != SCHEMA_VERSION
            or data["metadata"]["rules_version"] != RULES_VERSION
        ):
            raise InputError("Snapshot schema/rules version differs from this package")
        if not isinstance(data.get("units"), list) or "sources" not in data:
            raise InputError("Invalid audit snapshot")
        for name in REPORTS:
            if not isinstance(data.get(name), list):
                raise InputError(f"Missing report in snapshot: {name}")
        return dict(data)
    except (KeyError, TypeError, json.JSONDecodeError) as exc:
        raise InputError("Invalid audit snapshot") from exc


def explain_snapshot(
    snapshot: dict[str, Any], payer: str, rxnorm: str, formulary: str | None = None
) -> list[dict[str, Any]]:
    explanations = []
    for unit in snapshot["units"]:
        if (
            unit["payer_id"] != payer
            or unit["rxnorm_id"] != rxnorm
            or (formulary is not None and unit["formulary_id"] != formulary)
        ):
            continue
        sources = snapshot["sources"]
        plans = {
            r["plan_id"]
            for r in sources["plan_set"]
            if r["payer_id"] == payer and r["formulary_id"] == unit["formulary_id"]
        }
        evidence: dict[str, Any] = {}
        for name in ("src_pdf", "src_json", "src_policy"):
            evidence[name] = [
                row
                for row in sources[name]
                if row["payer_id"] == payer
                and row["rxnorm_id"] == rxnorm
                and (
                    row["plan_id"] in plans
                    if name == "src_json"
                    else row["formulary_id"] == unit["formulary_id"]
                    or (name == "src_policy" and row["formulary_id"] is None)
                )
            ]
        explanations.append({"unit": unit, "evidence": evidence})
    return explanations
