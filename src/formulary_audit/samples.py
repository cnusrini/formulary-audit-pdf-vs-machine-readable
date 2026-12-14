# SPDX-License-Identifier: Apache-2.0
"""Preserve producer-supplied two-source samples in an analysis database.

This import does not fabricate coverage, capture dates, policies, or independent
verification. Its views are separate from the normalized three-source engine.
"""

import hashlib
import json
from datetime import UTC, datetime
from importlib.resources import files
from pathlib import Path
from typing import Annotated, Any, Literal

import duckdb
from pydantic import BaseModel, ConfigDict, Field, StrictBool, ValidationError

from formulary_audit.engine.outcomes import __version__
from formulary_audit.io.loaders import InputError

SAMPLE_SCHEMA_VERSION = "2.0.0"


class Values(BaseModel):
    model_config = ConfigDict(extra="allow", strict=True)
    tier: Annotated[int, Field(ge=0)]
    pa: StrictBool
    st: StrictBool
    ql: StrictBool
    tier_label: str | None = None
    tier_as_printed_in_pdf: int | None = None


class Drug(BaseModel):
    model_config = ConfigDict(extra="allow", strict=True)
    drug_name: Annotated[str, Field(min_length=1)]
    rxcui: Annotated[str, Field(pattern=r"^[0-9]+$")]
    json_values: Values = Field(alias="json")
    pdf: Values
    stored: Values
    mismatched_fields: list[str]
    pdf_flags_origin: Literal[
        "extracted", "copied_from_json", "producer_reconstructed", "unverified"
    ] = "unverified"
    pdf_page: Annotated[int, Field(ge=1)]


class Source(BaseModel):
    model_config = ConfigDict(extra="allow", strict=True)
    source_document_id: str
    url: str


class PayerSample(BaseModel):
    model_config = ConfigDict(extra="allow", strict=True)
    payer: Annotated[str, Field(min_length=1)]
    state: Annotated[str, Field(pattern=r"^[A-Z]{2}$")]
    plan_year: Annotated[int, Field(ge=2000, le=2100)]
    plan_id: str
    pdf_source: Source
    json_source: Source
    summary: dict[str, Any]
    notes: list[str]
    matching_drugs: list[Drug]
    not_matching_drugs: list[Drug]


def import_samples(folder: Path, db: Path) -> dict[str, Any]:
    """Import JSON samples into a new database. Return a reproducible inventory."""
    if db.exists():
        raise InputError(f"Database already exists: {db}; choose a new path")
    paths = sorted(folder.glob("*.json"))
    if not paths:
        raise InputError(f"No payer sample JSON files in {folder}")
    documents: list[tuple[Path, bytes, dict[str, Any], PayerSample]] = []
    scopes: set[tuple[str, str, int, str]] = set()
    for path in paths:
        content = path.read_bytes()
        try:
            raw = json.loads(content)
            doc = PayerSample.model_validate(raw)
        except (json.JSONDecodeError, UnicodeError, ValidationError) as exc:
            raise InputError(f"{path.name}: invalid payer sample: {exc}") from exc
        scope = (doc.payer, doc.state, doc.plan_year, doc.plan_id)
        if scope in scopes:
            raise InputError(f"Duplicate payer sample scope: {scope}")
        scopes.add(scope)
        keys = [drug.rxcui for drug in doc.matching_drugs + doc.not_matching_drugs]
        if len(keys) != len(set(keys)):
            raise InputError(f"{path.name}: duplicate RxCUI in selected sample")
        for drug in doc.matching_drugs + doc.not_matching_drugs:
            if set(drug.mismatched_fields) - {"tier", "pa", "st", "ql"}:
                raise InputError(f"{path.name}: unknown mismatch field for {drug.rxcui}")
        documents.append((path, content, raw, doc))

    db.parent.mkdir(parents=True, exist_ok=True)
    imported_at = datetime.now(UTC).isoformat()
    with duckdb.connect(str(db)) as con:
        con.execute("BEGIN TRANSACTION")
        sql = files("formulary_audit.engine").joinpath("sql/samples.sql").read_text()
        con.execute(sql)
        for path, content, raw, doc in documents:
            filename = path.name
            con.execute(
                "INSERT INTO sample_files VALUES (?,?,?,?,?,?,?)",
                [
                    filename,
                    hashlib.sha256(content).hexdigest(),
                    doc.payer,
                    doc.state,
                    doc.plan_year,
                    doc.plan_id,
                    json.dumps(raw),
                ],
            )
            con.execute(
                "INSERT INTO producer_summaries VALUES (?,?)",
                [filename, json.dumps(raw["summary"])],
            )
            for source in ("pdf", "json"):
                con.execute(
                    "INSERT INTO source_documents VALUES (?,?,?)",
                    [filename, source, json.dumps(raw[f"{source}_source"])],
                )
            for index, note in enumerate(doc.notes, 1):
                con.execute("INSERT INTO producer_notes VALUES (?,?,?)", [filename, index, note])
            for group in ("matching_drugs", "not_matching_drugs"):
                for index, row in enumerate(raw[group], 1):
                    pdf, js, stored = row["pdf"], row["json"], row["stored"]
                    values = [
                        filename,
                        group,
                        index,
                        row["rxcui"],
                        row["drug_name"],
                        row["pdf_page"],
                        js["tier"],
                        js.get("tier_label"),
                        pdf["tier"],
                        pdf.get("tier_as_printed_in_pdf"),
                        stored["tier"],
                    ]
                    for field in ("pa", "st", "ql"):
                        values.extend(
                            [
                                js[field],
                                pdf[field] if row.get("pdf_flags_origin") == "extracted" else None,
                                stored[field],
                            ]
                        )
                    values.extend(
                        [
                            row.get("pdf_flags_origin", "unverified"),
                            json.dumps(row["mismatched_fields"]),
                            json.dumps(row),
                        ]
                    )
                    con.execute(
                        "INSERT INTO sample_drugs VALUES (" + ",".join("?" for _ in values) + ")",
                        values,
                    )
        metadata = {
            "package_version": __version__,
            "sample_schema_version": SAMPLE_SCHEMA_VERSION,
            "imported_at_utc": imported_at,
            "data_role": "producer_supplied_two_source_selected_samples",
            "independently_hand_verified": False,
            "policy_records_supplied": False,
            "files": [
                {
                    "filename": path.name,
                    "sha256": hashlib.sha256(content).hexdigest(),
                    "payer": doc.payer,
                    "state": doc.state,
                    "plan_year": doc.plan_year,
                    "matching_samples": len(doc.matching_drugs),
                    "nonmatching_samples": len(doc.not_matching_drugs),
                }
                for path, content, _, doc in documents
            ],
        }
        con.execute("INSERT INTO import_metadata VALUES (?)", [json.dumps(metadata)])
        con.execute("COMMIT")
        rows = con.execute("SELECT * FROM sample_payer_stats ORDER BY payer").fetchall()
        columns = [c[0] for c in con.description]
        return {
            "metadata": metadata,
            "sample_stats": [dict(zip(columns, row, strict=True)) for row in rows],
        }
