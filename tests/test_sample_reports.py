# SPDX-License-Identifier: Apache-2.0
import csv
import hashlib
import json

import duckdb
import pytest
from typer.testing import CliRunner

from formulary_audit import __version__
from formulary_audit.cli import app
from formulary_audit.io.loaders import InputError
from formulary_audit.reports.samples import report_samples
from formulary_audit.samples import import_samples
from tests.conftest import ROOT


@pytest.fixture
def sample_db(tmp_path):
    db = tmp_path / "samples.duckdb"
    import_samples(ROOT / "data/payer_samples", db)
    return db


def test_report_preserves_database_and_reproduces_supplied_values(sample_db, tmp_path):
    before = hashlib.sha256(sample_db.read_bytes()).hexdigest()
    out = tmp_path / "review"
    report = report_samples(sample_db, out)
    assert hashlib.sha256(sample_db.read_bytes()).hexdigest() == before
    assert {p.name for p in out.iterdir()} == {
        "report.md",
        "payer_summary.csv",
        "drug_comparisons.csv",
        "supplied_population.csv",
        "provenance.json",
    }
    assert len(report["payer_summary"]) == 3
    assert all(row["sample_units"] == 50 for row in report["payer_summary"])
    assert all(row["computed_matching_n"] == 0 for row in report["payer_summary"])
    with (out / "drug_comparisons.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 150
    for row in rows:
        doc = json.loads((ROOT / "data/payer_samples" / row["filename"]).read_text())
        drug = next(d for d in doc[row["supplied_group"]] if d["rxcui"] == row["rxnorm_id"])
        assert row["pdf_url"] == doc["pdf_source"]["url"]
        assert int(row["pdf_page"]) == drug["pdf_page"]
        assert int(row["pdf_tier"]) == drug["pdf"]["tier"]
        assert json.loads(row["stored_mismatched_fields"]) == drug["mismatched_fields"]
        assert row["pdf_pa"] == row["pdf_st"] == row["pdf_ql"] == ""
        assert row["pdf_flags_origin"] == "producer_reconstructed"
    assert any(r["pdf_tier_as_printed"] == "9" and r["pdf_tier"] == "0" for r in rows)
    meta = json.loads((out / "provenance.json").read_text())
    assert meta["report"]["report_package_version"] == __version__
    assert len(meta["report"]["input_sha256"]) == 3
    text = (out / "report.md").read_text()
    assert "not be interpreted as observed prevalence" in text
    assert "read-only" in text
    with pytest.raises(InputError, match="destination exists"):
        report_samples(sample_db, out)


def test_report_cli(sample_db, tmp_path):
    out = tmp_path / "cli-review"
    result = CliRunner().invoke(app, ["sample-report", str(sample_db), "--out", str(out)])
    assert result.exit_code == 0, result.output
    assert "150 selected records" in result.output
    assert (out / "report.md").is_file()


def test_missing_database(tmp_path):
    with pytest.raises(FileNotFoundError, match="not found"):
        report_samples(tmp_path / "absent.duckdb", tmp_path / "review")
    assert not (tmp_path / "review").exists()


@pytest.mark.parametrize(
    "metadata",
    [
        [],
        [{}],
        ["null"],
        ["{}"],
        [{"sample_schema_version": "unsupported"}],
        [{"sample_schema_version": "2.0.0", "files": None}],
        [{"sample_schema_version": "2.0.0", "files": []}],
    ],
)
def test_invalid_metadata_fails_before_writing(sample_db, tmp_path, metadata):
    with duckdb.connect(str(sample_db)) as con:
        con.execute("DELETE FROM import_metadata")
        for row in metadata:
            con.execute(
                "INSERT INTO import_metadata VALUES (?)",
                [row if isinstance(row, str) else json.dumps(row)],
            )
    with pytest.raises(InputError, match="Invalid sample import metadata"):
        report_samples(sample_db, tmp_path / "review")
    assert not (tmp_path / "review").exists()


def test_previous_import_version_remains_in_provenance(sample_db, tmp_path):
    with duckdb.connect(str(sample_db)) as con:
        meta = json.loads(con.execute("SELECT metadata FROM import_metadata").fetchone()[0])
        meta["package_version"] = "0.2.0"
        con.execute("UPDATE import_metadata SET metadata = ?", [json.dumps(meta)])
    report = report_samples(sample_db, tmp_path / "review")
    assert report["metadata"]["import_package_version"] == "0.2.0"
    assert report["metadata"]["report_package_version"] == __version__
