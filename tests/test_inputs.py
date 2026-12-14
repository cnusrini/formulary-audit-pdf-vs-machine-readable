# SPDX-License-Identifier: Apache-2.0
import json

import duckdb
import jsonschema
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from formulary_audit import Audit
from formulary_audit.io.loaders import InputError, load_tables
from formulary_audit.io.validate import validate_tables
from formulary_audit.schema.models import MODELS
from tests.conftest import ROOT, read_rows, write_rows


@pytest.mark.parametrize(
    "table,column,value,match",
    [
        ("src_pdf", "covered", "yes", "row"),
        ("src_pdf", "covered", "1", "row"),
        ("src_pdf", "rxnorm_id", "bad", "row"),
        ("src_pdf", "drug_name", "", "row"),
        ("src_pdf", "source_page", "0", "row"),
        ("src_pdf", "source_sha256", "abc", "row"),
        ("src_pdf", "state", "az", "row"),
        ("src_pdf", "plan_year", "2025", "mixed plan years"),
        ("src_pdf", "tier_raw", "unmapped", "unmapped"),
        ("src_pdf", "formulary_id", "unknown", "absent from plan_set"),
        ("src_json", "plan_id", "unknown", "does not cover"),
        ("src_policy", "formulary_id", "unknown", "unknown formulary"),
    ],
)
def test_invalid_values(export, table, column, value, match):
    rows = read_rows(export, table)
    rows[0][column] = value
    write_rows(export, table, rows)
    with pytest.raises(InputError, match=match):
        tables, _ = load_tables(export)
        validate_tables(tables)


@pytest.mark.parametrize("table", ["plan_set", "tier_map"])
def test_duplicate_mapping_key(export, table):
    rows = read_rows(export, table)
    write_rows(export, table, rows + [rows[0]])
    with pytest.raises(InputError, match="duplicate key"):
        Audit.from_dir(export)


def test_missing_and_ambiguous_tables(export):
    (export / "src_pdf.parquet").touch()
    with pytest.raises(InputError, match="exactly one"):
        load_tables(export)
    (export / "src_pdf.parquet").unlink()
    (export / "src_pdf.csv").unlink()
    (export / "src_pdf").mkdir()
    with pytest.raises(InputError, match="no Parquet"):
        load_tables(export)


def test_headers_empty_extra_and_duplicate(export):
    rows = read_rows(export, "src_pdf")
    columns = [k for k in rows[0] if k != "covered"]
    write_rows(export, "src_pdf", [], columns)
    with pytest.raises(InputError, match="missing required columns"):
        load_tables(export)
    write_rows(export, "src_pdf", rows, list(rows[0]))
    text = (export / "src_pdf.csv").read_text()
    (export / "src_pdf.csv").write_text(text.replace("payer_id,", "payer_id,payer_id,", 1))
    with pytest.raises(InputError, match="duplicate column"):
        load_tables(export)
    write_rows(
        export, "src_pdf", [{**r, "ignored": "anything"} for r in rows], list(rows[0]) + ["ignored"]
    )
    tables, _ = load_tables(export)
    assert "ignored" not in tables["src_pdf"][0]
    write_rows(export, "src_policy", [])
    with Audit.from_dir(export) as audit:
        assert len(audit.units()) == 39


@pytest.mark.parametrize("parts", [False, True])
def test_parquet_equivalence(export, parts):
    tables, _ = load_tables(export)
    with Audit.from_dir(export) as audit:
        expected = audit.records("unit_result")
    for table, rows in tables.items():
        dest = export / f"{table}.parquet"
        if parts:
            directory = export / table
            directory.mkdir()
            (directory / "_SUCCESS").touch()
            dest = directory / "part-00000.parquet"
        pq.write_table(pa.Table.from_pylist(rows), dest)
        (export / f"{table}.csv").unlink()
    with Audit.from_dir(export) as audit:
        assert audit.records("unit_result") == expected


def test_generated_json_schemas(export):
    tables, _ = load_tables(export)
    for name, model in MODELS.items():
        canonical = (ROOT / "src/formulary_audit/schema/json" / f"{name}.schema.json").read_text()
        assert canonical == (ROOT / "data/schema" / f"{name}.schema.json").read_text()
        schema = json.loads(canonical)
        assert schema["properties"] == model.model_json_schema()["properties"]
        for row in tables[name]:
            jsonschema.validate(json.loads(model.model_validate(row).model_dump_json()), schema)


def test_connection_closed_on_sql_failure(export, monkeypatch):
    from formulary_audit.engine import engine

    class BrokenSQL:
        def joinpath(self, _):
            return self

        def read_text(self):
            return "THIS IS NOT SQL"

    monkeypatch.setattr(engine, "files", lambda _: BrokenSQL())
    with pytest.raises(duckdb.Error):
        Audit.from_dir(export)


def test_malformed_parquet_and_csv(export):
    original = (export / "src_pdf.csv").read_bytes()
    (export / "src_pdf.csv").unlink()
    (export / "src_pdf.parquet").write_bytes(b"not parquet")
    with pytest.raises(InputError, match="invalid Parquet"):
        load_tables(export)
    (export / "src_pdf.parquet").unlink()
    (export / "src_pdf.csv").write_bytes(original + b"a,b,c,d,e,f,g,h,i,j,k,l,m,n,o,p,q,r\n")
    with pytest.raises(InputError, match="too many CSV"):
        load_tables(export)


def test_multiline_csv_preserved(export):
    rows = read_rows(export, "src_pdf")
    rows[0]["drug_name"] = "INVENTED\nMULTILINE"
    write_rows(export, "src_pdf", rows)
    tables, _ = load_tables(export)
    assert tables["src_pdf"][0]["drug_name"] == "INVENTED\nMULTILINE"


def test_boolean_is_not_a_tier_rank():
    from pydantic import ValidationError

    from formulary_audit.schema.models import TierMap

    with pytest.raises(ValidationError, match="cannot be booleans"):
        TierMap.model_validate(
            dict(
                payer_id="fake", formulary_id="fake", source="pdf", tier_raw="fake", tier_rank=True
            )
        )
