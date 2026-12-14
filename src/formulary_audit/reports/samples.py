# SPDX-License-Identifier: Apache-2.0
"""One read-only path from an imported sample database to reviewable evidence."""

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import duckdb

from formulary_audit.engine.outcomes import __version__
from formulary_audit.io.loaders import InputError
from formulary_audit.reports.output import write_csv, write_json
from formulary_audit.samples import SAMPLE_SCHEMA_VERSION

# Explicit queries keep the report auditable without a query builder or framework.
QUERIES = {
    "payer_summary": "SELECT * FROM sample_payer_stats ORDER BY payer, state, plan_year, filename",
    "drug_comparisons": """
        SELECT c.payer, c.state, c.plan_year, c.plan_id, c.filename, c.rxnorm_id, c.drug_name,
               c.supplied_group, c.computed_match, c.computed_mismatched_fields,
               c.supplied_mismatched_fields, c.field_label_disagreement,
               c.stored_mismatched_fields, c.stored_values_match, c.pdf_flags_origin,
               c.reported_pdf_pa, c.reported_pdf_st, c.reported_pdf_ql,
               c.json_tier, c.json_tier_label, c.pdf_tier, c.pdf_tier_as_printed,
               c.json_pa, c.pdf_pa, c.json_st, c.pdf_st, c.json_ql, c.pdf_ql,
               c.pdf_page, p.document->>'$.source_document_id' AS pdf_document_id,
               p.document->>'$.url' AS pdf_url,
               j.document->>'$.source_document_id' AS json_document_id,
               j.document->>'$.url' AS json_url
        FROM sample_comparisons c
        JOIN source_documents p ON p.filename = c.filename AND p.source = 'pdf'
        JOIN source_documents j ON j.filename = c.filename AND j.source = 'json'
        ORDER BY c.payer, c.state, c.plan_year, c.filename, c.rxnorm_id
    """,
    "supplied_population": "SELECT * FROM supplied_population_stats ORDER BY payer, filename",
}


def report_samples(db: Path, out: Path) -> dict[str, Any]:
    """Read existing data, export three CSVs and a short report, and preserve provenance."""
    if not db.is_file():
        raise FileNotFoundError(f"Sample database not found: {db}")
    if out.exists():
        raise InputError(f"Report destination exists: {out}; choose a new directory")
    reports: dict[str, list[dict[str, Any]]] = {}
    with duckdb.connect(str(db), read_only=True) as con:
        raw = con.execute("SELECT metadata FROM import_metadata").fetchall()
        try:
            if len(raw) != 1:
                raise ValueError("expected one import metadata record")
            imported = json.loads(raw[0][0])
            if imported["sample_schema_version"] != SAMPLE_SCHEMA_VERSION:
                raise ValueError("unsupported sample schema")
            hashes = {row["filename"]: row["sha256"] for row in imported["files"]}
            import_version = imported["package_version"]
        except (ValueError, KeyError, TypeError) as exc:
            raise InputError(f"Invalid sample import metadata: {exc}") from exc
        for name, query in QUERIES.items():
            result = con.execute(query)
            columns = [column[0] for column in result.description]
            reports[name] = [dict(zip(columns, row, strict=True)) for row in result.fetchall()]

    metadata = {
        "report_package_version": __version__,
        "sample_schema_version": SAMPLE_SCHEMA_VERSION,
        "import_package_version": import_version,
        "input_sha256": hashes,
        "report_time_utc": datetime.now(UTC).isoformat(),
        "data_role": "producer_supplied_selected_two_source_samples",
    }
    out.mkdir(parents=True)
    for name, rows in reports.items():
        csv_rows = [
            {
                key: json.dumps(value) if isinstance(value, (list, dict)) else value
                for key, value in row.items()
            }
            for row in rows
        ]
        write_csv(out / f"{name}.csv", csv_rows)
    write_json(out / "provenance.json", {"report": metadata, "source_import": imported})

    lines = [
        "# Supplied payer sample review",
        "",
        "This report compares the supplied PDF and JSON values for selected records.",
        "It does not establish independent accuracy, policy agreement, or population prevalence.",
        "The preselected 30/20 groups must not be interpreted as observed prevalence.",
        "PDF restriction flags were copied from JSON unless producer differences were recorded.",
        "This dependence can inflate agreement; independent verification is required.",
        "Reconstructed or unverified PDF flags are NULL in comparisons; raw values are retained.",
        "Stored-label checks only test parsing consistency and do not establish source accuracy.",
        "Population claims use the PDF/JSON intersection; the engine uses the eligible union.",
        "Selected-record counts below describe only the 50 supplied records per payer.",
        "",
        "| Payer | Year | Samples | Known equal | Known different | Unknown |"
        " Stored equal (parsing only) | Tier | PA | ST | QL |"
        " Group label errors | Field label errors |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    keys = (
        "payer",
        "plan_year",
        "sample_units",
        "computed_matching_n",
        "computed_nonmatching_n",
        "comparison_unknown_n",
        "stored_matching_n",
        "tier_mismatch_n",
        "pa_mismatch_n",
        "st_mismatch_n",
        "ql_mismatch_n",
        "group_label_disagreements",
        "field_label_disagreements",
    )
    for row in reports["payer_summary"]:
        cells = [str(row[key]).replace("|", "\\|").replace("\n", " ") for key in keys]
        lines.append("| " + " | ".join(cells) + " |")
    lines.extend(
        [
            "",
            "Field counts can overlap: one drug can differ on several fields.",
            "Restriction difference counts use known values only; zero does not imply agreement.",
            "The payer CSV also reports pa_unknown_n, st_unknown_n and ql_unknown_n.",
            "",
            "- `payer_summary.csv`: selected-record counts and label checks.",
            "- `drug_comparisons.csv`: every record, compared values, source URLs and PDF pages.",
            "- `supplied_population.csv`: supplied aggregate claims, not recomputed results.",
            "- `provenance.json`: import metadata, exact input hashes, and report versions.",
            "",
            "Comparisons use normalized tiers; printed PDF tier values are preserved separately.",
            "Producer reconstruction notes remain in the DB. No missing coverage, capture date",
            "or policy data has been inferred. The source database was opened read-only.",
            "",
            "Report metadata: `" + json.dumps(metadata, sort_keys=True) + "`",
            "",
        ]
    )
    (out / "report.md").write_text("\n".join(lines), encoding="utf-8")
    return {"metadata": metadata, "payer_summary": reports["payer_summary"]}
