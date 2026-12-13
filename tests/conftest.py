# SPDX-License-Identifier: Apache-2.0
import csv
import shutil
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def export(tmp_path):
    folder = tmp_path / "export"
    shutil.copytree(ROOT / "examples/synthetic", folder)
    return folder


def read_rows(folder, table):
    with (folder / f"{table}.csv").open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def write_rows(folder, table, rows, columns=None):
    path = folder / f"{table}.csv"
    if columns is None:
        with path.open(newline="", encoding="utf-8") as stream:
            columns = next(csv.reader(stream))
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)
