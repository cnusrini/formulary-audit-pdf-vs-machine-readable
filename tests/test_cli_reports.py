# SPDX-License-Identifier: Apache-2.0
import json
import shutil

import pytest
from typer.testing import CliRunner

from formulary_audit import Audit
from formulary_audit.cli import app
from formulary_audit.fixture import compare_fixture
from formulary_audit.io.loaders import InputError
from formulary_audit.reports.output import read_snapshot, write_audit, write_stats
from tests.conftest import read_rows, write_rows

runner = CliRunner()


def invoke(args, code=0):
    result = runner.invoke(app, [str(arg) for arg in args])
    assert result.exit_code == code, result.output + str(result.exception)
    return result


def test_complete_cli(export, tmp_path):
    invoke(["--version"])
    invoke(["--rules-version"])
    invoke(["validate", export])
    invoke(["load", export, "--db", tmp_path / "persistent.duckdb"])
    output = tmp_path / "results"
    invoke(["run", export, "--out", output])
    invoke(["run", export, "--out", output], 2)
    invoke(["stats", output])
    assert "AvMed" not in (output / "stats.md").read_text()  # stable payer IDs, no name guesses
    snapshot = read_snapshot(output)
    assert len(snapshot["units"]) == 39
    assert "input_sha256" not in (output / "units.csv").read_text()
    assert snapshot["metadata"]["input_sha256"]
    result = invoke(["explain", output, "--payer", "avmed_std_fl", "--rxnorm", "1004"])
    assert json.loads(result.output)["explanations"][0]["evidence"]["src_policy"]
    invoke(
        [
            "explain",
            output,
            "--payer",
            "avmed_std_fl",
            "--rxnorm",
            "1004",
            "--formulary",
            "avmed_std_fl-SYNTHETIC",
        ]
    )
    invoke(["explain", output, "--payer", "bad", "--rxnorm", "1004"], 2)
    invoke(["fixture", "check", export])
    invoke(
        ["fixture", "producer-agreement", export, "--expected", export / "expected_outcomes.csv"]
    )
    invoke(["fixture", "check", export, "--policy-missing-as-mismatch"], 1)
    invoke(
        ["fixture", "producer-agreement", export, "--expected", export / "expected_outcomes.csv"], 0
    )
    strict = tmp_path / "strict"
    invoke(
        [
            "match",
            export,
            "--out",
            strict,
            "--policy-missing-as-mismatch",
            "--payers",
            "avmed_std_fl",
        ]
    )
    assert read_snapshot(strict)["payer_stats"][0]["matched_n"] == 2
    invoke(["stats", output, "--format", "xml"], 2)
    invoke(["stats", tmp_path / "absent"], 3)
    invoke(["validate", tmp_path / "absent"], 2)


def test_demo_and_io(export, tmp_path, monkeypatch):
    demo = tmp_path / "demo"
    invoke(["demo", "--out", demo])
    invoke(["validate", demo])
    invoke(["demo", "--out", demo], 2)
    (export / "src_pdf.csv").write_bytes(b"\xff\xff")
    invoke(["validate", export], 2)

    def denied(*args, **kwargs):
        raise PermissionError("test denied")

    monkeypatch.setattr(shutil, "copytree", denied)
    invoke(["demo", "--out", tmp_path / "unwritable"], 3)


def test_producer_differences(export):
    rows = read_rows(export, "src_pdf")
    rows[0]["pa"] = "false"
    write_rows(export, "src_pdf", rows)
    invoke(
        ["fixture", "producer-agreement", export, "--expected", export / "expected_outcomes.csv"], 1
    )


@pytest.mark.parametrize(
    "change,match",
    [
        ("missing_column", "include keys"),
        ("empty", "cannot be empty"),
        ("duplicate", "Duplicate expected"),
        ("invalid_primary", "Invalid primary"),
        ("invalid_matched", "Invalid matched"),
    ],
)
def test_invalid_expected(export, change, match):
    rows = read_rows(export, "expected_outcomes")
    columns = list(rows[0])
    if change == "missing_column":
        columns.remove("o_pa")
        rows = [{k: r[k] for k in columns} for r in rows]
    elif change == "empty":
        rows = []
    elif change == "duplicate":
        rows += [rows[0]]
    elif change == "invalid_primary":
        rows[0]["primary_outcome"] = "nonsense"
    else:
        rows[0]["matched"] = "yes"
    write_rows(export, "expected_outcomes", rows, columns)
    with Audit.from_dir(export) as audit, pytest.raises(InputError, match=match):
        compare_fixture(audit, export / "expected_outcomes.csv")


def test_missing_actual_and_extra_actual(export):
    expected = read_rows(export, "expected_outcomes")
    expected[0]["rxnorm_id"] = "7654321"
    write_rows(export, "expected_outcomes", expected)
    with Audit.from_dir(export) as audit:
        result = compare_fixture(audit, export / "expected_outcomes.csv")
        assert len([d for d in result["differences"] if d["field"] == "presence"]) == 2


@pytest.mark.parametrize(
    "content",
    ["{", "null", "{}", '{"metadata":{"schema_version":"wrong","rules_version":"wrong"}}'],
)
def test_invalid_snapshots(tmp_path, content):
    (tmp_path / "audit.json").write_text(content)
    with pytest.raises(InputError):
        read_snapshot(tmp_path)


def test_snapshot_structure_and_empty_reports(export, tmp_path):
    with Audit.from_dir(export) as audit:
        write_audit(audit, tmp_path)
    snapshot = read_snapshot(tmp_path)
    invalid = {**snapshot, "units": None}
    (tmp_path / "audit.json").write_text(json.dumps(invalid))
    with pytest.raises(InputError, match="Invalid audit"):
        read_snapshot(tmp_path)
    invalid = {**snapshot, "payer_stats": None}
    (tmp_path / "audit.json").write_text(json.dumps(invalid))
    with pytest.raises(InputError, match="Missing report"):
        read_snapshot(tmp_path)
    for name in ["payer_stats", "payer_outcomes", "field_mismatches", "exclusions"]:
        snapshot[name] = []
    write_stats(snapshot, tmp_path, ["md", "json", "csv"])
    assert "No rows." in (tmp_path / "stats.md").read_text()


def test_quickstart_matches_granular_pipeline(tmp_path):
    out = tmp_path / "demo_run"
    invoke(["quickstart", "--out", out])
    check = json.loads((out / "results/fixture-check.json").read_text())
    assert check["passed"] and check["expected_units"] == 39
    evidence = json.loads((out / "results/avmed-1004.json").read_text())
    assert evidence["explanations"][0]["unit"]["primary_outcome"] == "JSON_NE_POLICY"
    granular = tmp_path / "granular"
    invoke(["run", out / "inputs", "--out", granular])
    for name in ["units", "payer_stats", "payer_outcomes", "field_mismatches", "exclusions"]:
        assert (out / f"results/{name}.csv").read_bytes() == (granular / f"{name}.csv").read_bytes()
    before = (out / "results/audit.json").read_bytes()
    invoke(["quickstart", "--out", out], 2)
    assert (out / "results/audit.json").read_bytes() == before


def test_quickstart_reports_fixture_failure(tmp_path, monkeypatch):
    from formulary_audit import cli

    original = cli.compare_fixture

    def failed(audit, expected):
        result = original(audit, expected)
        return {**result, "passed": False, "differences": [{"field": "injected_failure"}]}

    monkeypatch.setattr(cli, "compare_fixture", failed)
    out = tmp_path / "failed_run"
    invoke(["quickstart", "--out", out], 1)
    assert not json.loads((out / "results/fixture-check.json").read_text())["passed"]
