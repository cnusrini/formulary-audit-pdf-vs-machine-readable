# SPDX-License-Identifier: Apache-2.0
"""Reproduction gaps: evidence gates, unknown inputs, stable results and retries."""

import json
import runpy
import sys

import duckdb
import pytest
from typer.testing import CliRunner

from formulary_audit import Audit
from formulary_audit.cli import app
from formulary_audit.io.loaders import InputError
from formulary_audit.reports.output import write_audit
from formulary_audit.samples import import_samples
from tests.conftest import ROOT, read_rows, write_rows


def complete_provenance(folder):
    for table in ("src_pdf", "src_json", "src_policy"):
        rows = read_rows(folder, table)
        for row in rows:
            row.update(source_sha256="a" * 64, source_version="test-fixture-v1")
        write_rows(folder, table, rows)


@pytest.mark.parametrize(
    "table,field",
    [
        ("src_pdf", "source_url"),
        ("src_pdf", "source_page"),
        ("src_pdf", "source_sha256"),
        ("src_policy", "source_page"),
        ("src_policy", "source_version"),
        ("src_json", "source_url"),
    ],
)
def test_strict_evidence_gate(export, table, field):
    complete_provenance(export)
    rows = read_rows(export, table)
    rows[0][field] = ""
    write_rows(export, table, rows)
    with pytest.raises(InputError, match="required provenance"):
        Audit.from_dir(export, require_provenance=True)
    # Generic software inputs remain supported.
    with Audit.from_dir(export) as audit:
        assert len(audit.units()) == 39


def test_strict_cli_and_rank_mapping(export, tmp_path):
    complete_provenance(export)
    runner = CliRunner()
    for command in (
        ["validate", str(export), "--require-provenance"],
        ["run", str(export), "--require-provenance", "--out", str(tmp_path / "run")],
        ["fixture", "check", str(export), "--require-provenance"],
    ):
        result = runner.invoke(app, command)
        assert result.exit_code == 0, result.output
    tiers = read_rows(export, "tier_map")
    pdf = read_rows(export, "src_pdf")
    target = tiers[0]
    for row in pdf:
        if row["payer_id"] == target["payer_id"] and row["tier_raw"] == target["tier_raw"]:
            row["tier_raw"] = "0"
    target["tier_raw"] = "0"  # Source label 0 maps to positive rank 1.
    write_rows(export, "src_pdf", pdf)
    write_rows(export, "tier_map", tiers)
    with Audit.from_dir(export, require_provenance=True) as audit:
        assert audit.payer_stats()["matched_n"].tolist() == [3, 3, 3]


def test_csv_bytes_and_explicit_denominators(export, tmp_path):
    for name in ("a", "b"):
        with Audit.from_dir(export) as audit:
            write_audit(audit, tmp_path / name)
            for row in audit.records("payer_stats"):
                assert row["matched_pct_all_units"] == row["matched_pct"] == 27.3
                assert row["both_sources_units"] == 9
                assert row["matched_pct_both_sources"] == 33.3
    for name in ("units", "payer_stats", "payer_outcomes", "field_mismatches", "exclusions"):
        assert (tmp_path / "a" / f"{name}.csv").read_bytes() == (
            tmp_path / "b" / f"{name}.csv"
        ).read_bytes()
    assert json.loads((tmp_path / "a/audit.json").read_text())["metadata"]["input_sha256"]


@pytest.mark.parametrize(
    "origin", [None, "copied_from_json", "producer_reconstructed", "unverified", "extracted"]
)
def test_sample_unknown_origin_never_implies_agreement(tmp_path, origin):
    raw = json.loads((ROOT / "data/payer_samples/bsw_tx_2026.json").read_text())
    for group in ("matching_drugs", "not_matching_drugs"):
        for row in raw[group]:
            row.pop("pdf_flags_origin", None)
            if origin is not None:
                row["pdf_flags_origin"] = origin
    folder = tmp_path / "samples"
    folder.mkdir()
    (folder / "payer.json").write_text(json.dumps(raw))
    db = tmp_path / "samples.duckdb"
    result = import_samples(folder, db)
    with duckdb.connect(str(db)) as con:
        unknown = con.execute(
            "SELECT count(*) FROM sample_comparisons WHERE pdf_pa IS NULL"
        ).fetchone()[0]
    assert unknown == (0 if origin == "extracted" else 50)
    assert result["sample_stats"][0]["stored_matching_n"] == 30
    assert result["sample_stats"][0]["computed_matching_n"] == (30 if origin == "extracted" else 0)


def test_module_entry(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["formulary_audit", "--version"])
    with pytest.raises(SystemExit) as exc:
        runpy.run_module("formulary_audit", run_name="__main__")
    assert exc.value.code == 0
    assert capsys.readouterr().out.strip() == "0.4.0"


def test_failed_database_message_has_retry_path(export, tmp_path, monkeypatch):
    import formulary_audit.engine.engine as engine

    class BrokenSQL:
        def joinpath(self, *args):
            return self

        def read_text(self):
            return "THIS IS INVALID SQL"

    monkeypatch.setattr(engine, "files", lambda _: BrokenSQL())
    path = tmp_path / "diagnostic.duckdb"
    with pytest.raises(InputError, match="diagnostic database retained") as exc:
        Audit.from_dir(export, db=path)
    assert str(path) in str(exc.value)
    assert path.exists()
    with pytest.raises(duckdb.Error):
        Audit.from_dir(export)


def test_public_sample_checksums():
    import hashlib

    folder = ROOT / "data/payer_samples"
    for line in (folder / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split()
        assert hashlib.sha256((folder / name).read_bytes()).hexdigest() == digest


def test_strict_provenance_rejects_non_web_url(export):
    complete_provenance(export)
    rows = read_rows(export, "src_pdf")
    rows[0]["source_url"] = "local-document.pdf"
    write_rows(export, "src_pdf", rows)
    with pytest.raises(InputError, match="source_url"):
        Audit.from_dir(export, require_provenance=True)
