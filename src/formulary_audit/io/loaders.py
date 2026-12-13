# SPDX-License-Identifier: Apache-2.0
"""Read local CSV or Parquet exports without downloading or interpreting documents."""

import csv
import hashlib
import io
from pathlib import Path
from typing import Any

import pyarrow as pa
import pyarrow.parquet as pq
from pydantic import ValidationError

from formulary_audit.schema.models import MODELS

Tables = dict[str, list[dict[str, Any]]]


class InputError(ValueError):
    """Input does not satisfy the normalized data contract."""


def table_files(folder: Path, table: str) -> list[Path]:
    candidates = [
        p
        for p in (folder / f"{table}.csv", folder / f"{table}.parquet", folder / table)
        if p.exists()
    ]
    if len(candidates) != 1:
        raise InputError(f"{table}: expected exactly one CSV, Parquet file, or part-file directory")
    path = candidates[0]
    files = sorted(path.rglob("*.parquet")) if path.is_dir() else [path]
    if not files:
        raise InputError(f"{table}: no Parquet part files")
    return files


def load_tables(folder: Path) -> tuple[Tables, dict[str, str]]:
    tables: Tables = {}
    hashes: dict[str, str] = {}
    for name, model in MODELS.items():
        rows: list[dict[str, Any]] = []
        required = {key for key, field in model.model_fields.items() if field.is_required()}
        for path in table_files(folder, name):
            # Hash and parse the same bytes so provenance identifies exactly what was validated.
            content = path.read_bytes()
            hashes[path.relative_to(folder).as_posix()] = hashlib.sha256(content).hexdigest()
            if path.suffix == ".csv":
                reader = csv.DictReader(io.StringIO(content.decode("utf-8-sig")))
                columns = set(reader.fieldnames or [])
                if reader.fieldnames and len(reader.fieldnames) != len(columns):
                    raise InputError(f"{name}: duplicate column names")
                raw_rows = list(reader)
            else:
                try:
                    arrow = pq.read_table(pa.BufferReader(content))
                except pa.ArrowException as exc:
                    raise InputError(f"{path.name}: invalid Parquet: {exc}") from exc
                columns = set(arrow.column_names)
                raw_rows = arrow.to_pylist()
            if missing := required - columns:
                raise InputError(f"{name}: missing required columns: {', '.join(sorted(missing))}")
            for number, raw in enumerate(raw_rows, 2):
                if None in raw:
                    raise InputError(f"{path.name}: row {number}: too many CSV values")
                clean: dict[str, Any] = {}
                for key, value in raw.items():
                    if key not in model.model_fields:
                        continue
                    if isinstance(value, str):
                        value = value.strip() or None
                    if key in {"covered", "pa", "st", "ql"} and isinstance(value, str):
                        value = {"true": True, "false": False}.get(value.lower(), value)
                    clean[key] = value
                try:
                    rows.append(model.model_validate(clean).model_dump())
                except ValidationError as exc:
                    raise InputError(f"{path.name}: row {number}: {exc}") from exc
        tables[name] = rows
    return tables, hashes
