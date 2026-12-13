# SPDX-License-Identifier: Apache-2.0
"""Preserve producer-supplied two-source samples in an analysis database.

This import does not fabricate coverage, capture dates, policies, or independent
verification. Its views are separate from the normalized three-source engine.
"""

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Annotated, Any

import duckdb
from pydantic import BaseModel, ConfigDict, Field, StrictBool, ValidationError

from formulary_audit.engine.outcomes import __version__
from formulary_audit.io.loaders import InputError

SAMPLE_SCHEMA_VERSION = "1.0.0"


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
        con.execute("""
            CREATE TABLE sample_files (
                filename VARCHAR PRIMARY KEY, sha256 VARCHAR, payer VARCHAR, state VARCHAR,
                plan_year INTEGER, plan_id VARCHAR, original_json JSON
            );
            CREATE TABLE producer_summaries (filename VARCHAR, summary JSON);
            CREATE TABLE source_documents (filename VARCHAR, source VARCHAR, document JSON);
            CREATE TABLE producer_notes (filename VARCHAR, note_index INTEGER, note VARCHAR);
            CREATE TABLE sample_drugs (
                filename VARCHAR, supplied_group VARCHAR, sample_index INTEGER,
                rxnorm_id VARCHAR, drug_name VARCHAR, pdf_page INTEGER,
                json_tier INTEGER, json_tier_label VARCHAR,
                pdf_tier INTEGER, pdf_tier_as_printed INTEGER, stored_tier INTEGER,
                json_pa BOOLEAN, pdf_pa BOOLEAN, stored_pa BOOLEAN,
                json_st BOOLEAN, pdf_st BOOLEAN, stored_st BOOLEAN,
                json_ql BOOLEAN, pdf_ql BOOLEAN, stored_ql BOOLEAN,
                supplied_mismatched_fields JSON, original_row JSON
            );
            CREATE TABLE import_metadata (metadata JSON);
        """)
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
                        values.extend([js[field], pdf[field], stored[field]])
                    values.extend([json.dumps(row["mismatched_fields"]), json.dumps(row)])
                    con.execute(
                        "INSERT INTO sample_drugs VALUES (" + ",".join("?" for _ in values) + ")",
                        values,
                    )
        con.execute("""
            CREATE VIEW sample_comparisons AS
            SELECT f.payer, f.state, f.plan_year, f.plan_id, d.*,
                   pdf_tier <> json_tier AS tier_mismatch,
                   pdf_pa <> json_pa AS pa_mismatch, pdf_st <> json_st AS st_mismatch,
                   pdf_ql <> json_ql AS ql_mismatch,
                   pdf_tier = json_tier AND pdf_pa = json_pa AND pdf_st = json_st
                       AND pdf_ql = json_ql AS computed_match,
                   list_filter([CASE WHEN pdf_tier <> json_tier THEN 'tier' END,
                       CASE WHEN pdf_pa <> json_pa THEN 'pa' END,
                       CASE WHEN pdf_st <> json_st THEN 'st' END,
                       CASE WHEN pdf_ql <> json_ql THEN 'ql' END], x -> x IS NOT NULL)
                       AS computed_mismatched_fields,
                   list_sort(computed_mismatched_fields) <>
                       list_sort(CAST(supplied_mismatched_fields AS VARCHAR[]))
                       AS field_label_disagreement
            FROM sample_drugs d JOIN sample_files f USING (filename);
            CREATE VIEW sample_payer_stats AS
            SELECT payer, state, plan_year, filename, count(*) AS sample_units,
                   count(*) FILTER (WHERE supplied_group = 'matching_drugs') AS supplied_matching_n,
                   count(*) FILTER (WHERE supplied_group = 'not_matching_drugs')
                       AS supplied_nonmatching_n,
                   count(*) FILTER (WHERE computed_match) AS computed_matching_n,
                   count(*) FILTER (WHERE NOT computed_match) AS computed_nonmatching_n,
                   count(*) FILTER (WHERE computed_match <> (supplied_group = 'matching_drugs'))
                       AS group_label_disagreements,
                   count(*) FILTER (WHERE field_label_disagreement) AS field_label_disagreements,
                   count(*) FILTER (WHERE tier_mismatch) AS tier_mismatch_n,
                   count(*) FILTER (WHERE pa_mismatch) AS pa_mismatch_n,
                   count(*) FILTER (WHERE st_mismatch) AS st_mismatch_n,
                   count(*) FILTER (WHERE ql_mismatch) AS ql_mismatch_n
            FROM sample_comparisons GROUP BY ALL;
            CREATE VIEW supplied_population_stats AS
            SELECT f.payer, f.state, f.plan_year, f.filename,
                s.summary->>'$.percentage_basis' AS percentage_basis,
                try_cast(s.summary->>'$.total_drugs_in_both_pdf_and_json' AS BIGINT)
                    AS overlap_units,
                try_cast(s.summary->>'$.matching_count' AS BIGINT) AS supplied_matching_n,
                try_cast(s.summary->>'$.not_matching_count' AS BIGINT) AS supplied_nonmatching_n,
                try_cast(s.summary->>'$.pct_matching' AS DOUBLE) AS supplied_matching_pct,
                try_cast(s.summary->>'$.pct_not_matching' AS DOUBLE) AS supplied_nonmatching_pct,
                s.summary AS original_summary
            FROM producer_summaries s JOIN sample_files f USING (filename);
        """)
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
