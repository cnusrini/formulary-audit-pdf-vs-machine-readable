# SPDX-License-Identifier: Apache-2.0
"""Command-line entry point. Exit codes: 0 success, 1 differences, 2 invalid input, 3 I/O."""

import functools
import json
import shutil
from collections.abc import Callable
from importlib.resources import as_file, files
from pathlib import Path
from typing import Annotated, Any, TypeVar

import duckdb
import typer

from formulary_audit.engine.engine import Audit
from formulary_audit.engine.outcomes import RULES_VERSION, __version__
from formulary_audit.fixture import compare_fixture
from formulary_audit.io.loaders import InputError, load_tables
from formulary_audit.io.validate import validate_tables
from formulary_audit.reports.output import (
    explain_snapshot,
    read_snapshot,
    write_audit,
    write_json,
    write_stats,
)
from formulary_audit.reports.samples import report_samples
from formulary_audit.samples import import_samples

app = typer.Typer(
    no_args_is_help=True, help="Audit normalized formulary inputs across three sources."
)
fixture_app = typer.Typer(no_args_is_help=True, help="Check independently labeled fixtures.")
app.add_typer(fixture_app, name="fixture")
F = TypeVar("F", bound=Callable[..., Any])


def guarded(function: F) -> F:
    @functools.wraps(function)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        try:
            return function(*args, **kwargs)
        except (InputError, UnicodeError, duckdb.Error) as exc:
            typer.echo(f"Validation error: {exc}", err=True)
            raise typer.Exit(2) from exc
        except OSError as exc:
            typer.echo(f"I/O error: {exc}", err=True)
            raise typer.Exit(3) from exc

    from typing import cast

    return cast(F, wrapper)


@app.callback(invoke_without_command=True)
def version(
    rules_version: Annotated[
        bool,
        typer.Option(
            "--rules-version",
            is_eager=True,
            help="Print rules version; no value required.",
        ),
    ] = False,
    version: Annotated[
        bool,
        typer.Option(
            "--version",
            is_eager=True,
            help="Print package version; no value required.",
        ),
    ] = False,
) -> None:
    if rules_version or version:
        typer.echo(RULES_VERSION if rules_version else __version__)
        raise typer.Exit()


@app.command()
@guarded
def validate(folder: Path, require_provenance: bool = False) -> None:
    """Validate all five tables and their relationships without running a match."""
    tables, _ = load_tables(folder)
    validate_tables(tables, require_provenance=require_provenance)
    typer.echo("Valid normalized export: " + ", ".join(f"{k}={len(v)}" for k, v in tables.items()))


@app.command()
@guarded
def import_payer_samples(folder: Path, db: Annotated[Path, typer.Option("--db")]) -> None:
    """Load supplied two-source JSON samples into separate DuckDB analysis tables."""
    typer.echo(json.dumps(import_samples(folder, db), indent=2))


@app.command()
@guarded
def sample_report(db: Path, out: Annotated[Path, typer.Option("--out")]) -> None:
    """Review loaded payer samples: read-only database to Markdown, CSV, and provenance."""
    report = report_samples(db, out)
    total = sum(row["sample_units"] for row in report["payer_summary"])
    typer.echo(f"Wrote review of {total} selected records to {out / 'report.md'}")


@app.command()
@guarded
def load(
    folder: Path, db: Annotated[Path, typer.Option("--db")], require_provenance: bool = False
) -> None:
    """Validate, load, and create audit views in a new file-backed database."""
    with Audit.from_dir(folder, db=db, require_provenance=require_provenance):
        typer.echo(f"Loaded and created audit views: {db}")


@app.command(name="match")
@app.command(name="run")
@guarded
def run(
    folder: Path,
    out: Annotated[Path, typer.Option("--out")],
    db: Annotated[Path | None, typer.Option("--db")] = None,
    policy_missing_as_mismatch: bool = False,
    payers: str | None = None,
    require_provenance: bool = False,
) -> None:
    """Validate, match, and write results and all reports in one operation."""
    if (out / "audit.json").exists():
        raise InputError(f"Output snapshot already exists: {out}; choose a new directory")
    with Audit.from_dir(
        folder,
        db=db,
        require_provenance=require_provenance,
        policy_missing_as_mismatch=policy_missing_as_mismatch,
        payers=payers.split(",") if payers is not None else None,
    ) as audit:
        write_audit(audit, out)
        typer.echo(f"Wrote {len(audit.units())} units and per-payer reports to {out}")


@app.command()
@guarded
def stats(results: Path, format: str = "md,csv,json") -> None:
    """Render reports from a completed audit snapshot."""
    write_stats(read_snapshot(results), results, format.split(","))
    typer.echo(f"Wrote {format} statistics to {results}")


@app.command()
@guarded
def explain(
    results: Path,
    payer: Annotated[str, typer.Option()],
    rxnorm: Annotated[str, typer.Option()],
    formulary: str | None = None,
) -> None:
    """Print evidence for every matching formulary, or restrict using --formulary."""
    snapshot = read_snapshot(results)
    evidence = explain_snapshot(snapshot, payer, rxnorm, formulary)
    if not evidence:
        raise InputError("No matching audit unit")
    typer.echo(json.dumps({"metadata": snapshot["metadata"], "explanations": evidence}, indent=2))


@app.command()
@guarded
def demo(out: Annotated[Path, typer.Option("--out")]) -> None:
    """Copy the packaged, entirely invented example to a new directory."""
    if out.exists():
        raise InputError(f"Demo destination exists: {out}")
    with as_file(files("formulary_audit").joinpath("demo")) as source:
        shutil.copytree(source, out)
    typer.echo(f"Copied SYNTHETIC demo data to {out}; these are not payer facts")


@app.command()
@guarded
def quickstart(out: Annotated[Path, typer.Option("--out")]) -> None:
    """Copy invented inputs, audit, check expected labels, and save one explanation."""
    if out.exists():
        raise InputError(f"Quickstart destination exists: {out}; choose a new directory")
    out.mkdir(parents=True)
    inputs, results = out / "inputs", out / "results"
    demo(inputs)
    with Audit.from_dir(inputs) as audit:
        write_audit(audit, results)
        check = compare_fixture(audit, inputs / "expected_outcomes.csv")
    write_json(results / "fixture-check.json", check)
    snapshot = read_snapshot(results)
    write_json(
        results / "avmed-1004.json",
        {
            "metadata": snapshot["metadata"],
            "explanations": explain_snapshot(snapshot, "avmed_std_fl", "1004"),
        },
    )
    typer.echo(f"SYNTHETIC results: {results / 'stats.md'}")
    typer.echo(f"Fixture: {check['expected_units']} expected units; passed={check['passed']}")
    if not check["passed"]:
        raise typer.Exit(1)


@fixture_app.command("check")
@guarded
def fixture_check(
    folder: Path,
    expected: Path | None = None,
    policy_missing_as_mismatch: bool = False,
    require_provenance: bool = False,
) -> None:
    """Compare all unit and field outcomes to supplied expected_outcomes.csv labels."""
    with Audit.from_dir(
        folder,
        policy_missing_as_mismatch=policy_missing_as_mismatch,
        require_provenance=require_provenance,
    ) as audit:
        result = compare_fixture(audit, expected or folder / "expected_outcomes.csv")
    typer.echo(json.dumps(result, indent=2))
    if not result["passed"]:
        raise typer.Exit(1)


@fixture_app.command("producer-agreement")
@guarded
def producer_agreement(
    producer: Path, expected: Annotated[Path, typer.Option("--expected")]
) -> None:
    """Compare a producer's five-table export against hand-labeled expected outcomes."""
    with Audit.from_dir(producer) as audit:
        result = compare_fixture(audit, expected)
    typer.echo(json.dumps(result, indent=2))
    if not result["passed"]:
        raise typer.Exit(1)


if __name__ == "__main__":
    app()
