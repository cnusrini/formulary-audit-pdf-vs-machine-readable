# SPDX-License-Identifier: Apache-2.0
import hashlib
import json
import shutil

import duckdb
import pytest
from typer.testing import CliRunner

from formulary_audit.cli import app
from formulary_audit.io.loaders import InputError
from formulary_audit.samples import import_samples
from tests.conftest import ROOT


def test_supplied_sample_import(tmp_path):
    source = ROOT / "data/payer_samples"
    db = tmp_path / "samples.duckdb"
    result = import_samples(source, db)
    assert len(result["metadata"]["files"]) == 3
    assert all(r["sample_units"] == 50 for r in result["sample_stats"])
    assert all(r["computed_matching_n"] == 0 for r in result["sample_stats"])
    assert all(
        r["computed_nonmatching_n"] + r["comparison_unknown_n"] == 50
        for r in result["sample_stats"]
    )
    assert all(r["group_label_disagreements"] == 0 for r in result["sample_stats"])
    assert all(r["field_label_disagreements"] == 0 for r in result["sample_stats"])
    with duckdb.connect(str(db), read_only=True) as con:
        assert con.sql("SELECT count(*) FROM sample_drugs").fetchone()[0] == 150
        assert con.sql("SELECT count(*) FROM source_documents").fetchone()[0] == 6
        assert con.sql("SELECT count(*) FROM producer_notes").fetchone()[0] == 16
        for name, digest, original in con.sql(
            "SELECT filename, sha256, original_json FROM sample_files"
        ).fetchall():
            raw = (source / name).read_bytes()
            assert digest == hashlib.sha256(raw).hexdigest()
            assert json.loads(original) == json.loads(raw)
        assert (
            con.sql(
                "SELECT count(*) FROM sample_drugs WHERE pdf_tier_as_printed = 9 AND pdf_tier = 0"
            ).fetchone()[0]
            > 0
        )
        assert (
            con.sql("SELECT sum(overlap_units) FROM supplied_population_stats").fetchone()[0]
            == 10981
        )
        tables = {row[0] for row in con.sql("SHOW TABLES").fetchall()}
        assert "src_policy" not in tables and "unit_result" not in tables
    before = db.read_bytes()
    with pytest.raises(InputError, match="already exists"):
        import_samples(source, db)
    assert db.read_bytes() == before


def test_sample_cli(tmp_path):
    result = CliRunner().invoke(
        app,
        [
            "import-payer-samples",
            str(ROOT / "data/payer_samples"),
            "--db",
            str(tmp_path / "cli.duckdb"),
        ],
    )
    assert result.exit_code == 0, result.output
    assert json.loads(result.output)["metadata"]["data_role"].startswith("producer_supplied")


@pytest.mark.parametrize(
    "kind,match",
    [
        ("missing", "No payer sample"),
        ("malformed", "invalid payer sample"),
        ("structure", "invalid payer sample"),
        ("duplicate_scope", "Duplicate payer"),
        ("duplicate_rxnorm", "duplicate RxCUI"),
        ("unknown_field", "unknown mismatch"),
    ],
)
def test_invalid_samples(tmp_path, kind, match):
    source = tmp_path / "input"
    source.mkdir()
    if kind != "missing":
        raw = json.loads((ROOT / "data/payer_samples/bsw_tx_2026.json").read_text())
        if kind == "structure":
            del raw["pdf_source"]
        if kind == "duplicate_rxnorm":
            raw["matching_drugs"].append(raw["matching_drugs"][0])
        if kind == "unknown_field":
            raw["not_matching_drugs"][0]["mismatched_fields"] = ["coverage"]
        path = source / "test.json"
        path.write_text("{" if kind == "malformed" else json.dumps(raw))
        if kind == "duplicate_scope":
            shutil.copyfile(path, source / "duplicate.json")
    with pytest.raises(InputError, match=match):
        import_samples(source, tmp_path / "bad.duckdb")
    assert not (tmp_path / "bad.duckdb").exists()


def test_inconsistent_labels_are_exposed_not_rewritten(tmp_path):
    raw = json.loads((ROOT / "data/payer_samples/bsw_tx_2026.json").read_text())
    raw["matching_drugs"][0]["pdf"]["pa"] = not raw["matching_drugs"][0]["json"]["pa"]
    source = tmp_path / "source"
    source.mkdir()
    (source / "test.json").write_text(json.dumps(raw))
    result = import_samples(source, tmp_path / "labels.duckdb")
    row = result["sample_stats"][0]
    assert row["group_label_disagreements"] == row["field_label_disagreements"] == 1
    assert row["supplied_matching_n"] == 30 and row["stored_matching_n"] == 29
