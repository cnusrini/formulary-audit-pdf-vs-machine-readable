# SPDX-License-Identifier: Apache-2.0
"""DuckDB audit facade, with explicit connection ownership and input provenance."""

import platform
from datetime import UTC, datetime
from importlib.resources import files
from pathlib import Path
from typing import Any

import duckdb
import pandas as pd

from formulary_audit.engine.outcomes import RULES_VERSION, SCHEMA_VERSION, __version__
from formulary_audit.io.loaders import InputError, Tables, load_tables
from formulary_audit.io.validate import validate_tables


class Audit:
    """An audit snapshot. Prefer ``with Audit.from_dir(...) as audit: ...``."""

    def __init__(
        self, con: duckdb.DuckDBPyConnection, metadata: dict[str, Any], tables: Tables
    ) -> None:
        self.con = con
        self.metadata = metadata
        self.tables = tables

    @classmethod
    def from_dir(
        cls,
        folder: str | Path,
        *,
        db: str | Path | None = None,
        policy_missing_as_mismatch: bool = False,
        payers: list[str] | None = None,
        require_provenance: bool = False,
    ) -> "Audit":
        """Validate all inputs, then optionally select payers and run the versioned SQL."""
        tables, hashes = load_tables(Path(folder))
        validate_tables(tables, require_provenance=require_provenance)
        known = {r["payer_id"] for r in tables["plan_set"]}
        if payers is not None:
            if not payers or set(payers) - known:
                raise InputError(
                    f"Unknown or empty payer selection: {payers}; available: {sorted(known)}"
                )
            tables = {
                name: [r for r in rows if r["payer_id"] in payers] for name, rows in tables.items()
            }
        if db is not None and Path(db).exists():
            raise InputError(f"Database already exists: {db}; choose a new path")
        con = duckdb.connect(str(db) if db is not None else ":memory:")
        try:
            con.execute("BEGIN TRANSACTION")
            sql = files("formulary_audit.engine").joinpath("sql")
            con.execute(sql.joinpath("10_schema.sql").read_text())
            for name, rows in tables.items():
                if rows:
                    columns = list(rows[0])
                    # Identifiers come exclusively from the fixed row models, never user text.
                    identifiers = ", ".join(f'"{column}"' for column in columns)
                    placeholders = ", ".join("?" for _ in columns)
                    con.executemany(
                        f"INSERT INTO {name} ({identifiers}) VALUES ({placeholders})",
                        [[row[c] for c in columns] for row in rows],
                    )
            con.execute("INSERT INTO run_options VALUES (?)", [policy_missing_as_mismatch])
            con.execute(sql.joinpath("20_match.sql").read_text())
            con.execute(sql.joinpath("30_stats.sql").read_text())
            metadata = {
                "package_version": __version__,
                "rules_version": RULES_VERSION,
                "schema_version": SCHEMA_VERSION,
                "input_sha256": hashes,
                "run_time_utc": datetime.now(UTC).isoformat(),
                "python_version": platform.python_version(),
                "duckdb_version": duckdb.__version__,
                "policy_missing_as_mismatch": policy_missing_as_mismatch,
                "require_provenance": require_provenance,
                "payers": sorted(payers if payers is not None else known),
            }
            import json

            con.execute("CREATE TABLE run_metadata (metadata_json VARCHAR)")
            con.execute("INSERT INTO run_metadata VALUES (?)", [json.dumps(metadata)])
            con.execute("COMMIT")
            return cls(con, metadata, tables)
        except Exception as exc:
            con.close()
            if db is not None:
                raise InputError(
                    f"Audit failed; diagnostic database retained at {db}. "
                    f"Rename or remove it before retrying: {exc}"
                ) from exc
            raise

    def units(self) -> pd.DataFrame:
        """Return one row per unit, including exclusions and comparison evidence values."""
        return self.con.sql(
            "SELECT * FROM unit_result ORDER BY payer_id, formulary_id, rxnorm_id"
        ).df()

    def payer_stats(self) -> pd.DataFrame:
        """Return per-payer counts; percentages are null when the denominator is zero."""
        return self.con.sql("SELECT * FROM payer_stats ORDER BY payer_id").df()

    def records(self, view: str) -> list[dict[str, Any]]:
        """Materialize a known public result view as native Python values."""
        if view not in {
            "unit_result",
            "payer_stats",
            "payer_outcomes",
            "payer_field_mismatches",
            "load_exclusions",
        }:
            raise ValueError(f"Unknown result view: {view}")
        result = self.con.execute(f"SELECT * FROM {view} ORDER BY ALL")
        columns = [column[0] for column in result.description]
        return [dict(zip(columns, row, strict=True)) for row in result.fetchall()]

    def explain(
        self, payer: str, rxnorm: str, formulary: str | None = None
    ) -> list[dict[str, Any]]:
        from formulary_audit.reports.output import explain_snapshot

        return explain_snapshot(
            {"units": self.records("unit_result"), "sources": self.tables}, payer, rxnorm, formulary
        )

    def close(self) -> None:
        self.con.close()

    def __enter__(self) -> "Audit":
        return self

    def __exit__(self, *args: object) -> None:
        self.close()
