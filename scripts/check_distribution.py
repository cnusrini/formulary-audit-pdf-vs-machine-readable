# SPDX-License-Identifier: Apache-2.0
"""Reject private inputs and development debris in wheel/source distributions."""

import sys
import tarfile
import zipfile
from pathlib import PurePosixPath

FORBIDDEN = {
    ".git",
    ".DS_Store",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".codex-attachments",
    ".venv",
    "AGENTS.md",
    ".env",
    "coverage.json",
}

for filename in sys.argv[1:]:
    if filename.endswith(".whl"):
        with zipfile.ZipFile(filename) as archive:
            names = archive.namelist()
    else:
        with tarfile.open(filename) as archive:
            names = archive.getnames()
    bad = [
        name
        for name in names
        if any(part in FORBIDDEN or part.startswith("._") for part in PurePosixPath(name).parts)
        or name.endswith((".pyc", ".pyo", ".duckdb", ".duckdb.wal"))
    ]
    if bad:
        raise SystemExit(f"{filename}: forbidden entries: {bad}")
    print(f"{filename}: {len(names)} entries; no private inputs or development debris")
