# SPDX-License-Identifier: Apache-2.0
"""Time installed quickstart and pytest locally; no dependency downloads are performed.

Usage: python benchmarks/run_smoke.py > smoke.json
Run from the repository root after installing .[dev]. This is a local smoke
measurement, not a real payer benchmark or a portable runtime guarantee.
"""

import json
import platform
import subprocess
import sys
import tempfile
import time
from importlib.metadata import version
from pathlib import Path

results = []
with tempfile.TemporaryDirectory(prefix="formulary-smoke-") as temporary:
    commands = [
        [
            sys.executable,
            "-m",
            "formulary_audit",
            "quickstart",
            "--out",
            str(Path(temporary) / "demo"),
        ],
        [sys.executable, "-m", "pytest", "-q"],
    ]
    for command in commands:
        started = time.perf_counter()
        process = subprocess.run(command, capture_output=True, text=True)
        results.append(
            {
                "command": command,
                "wall_seconds": time.perf_counter() - started,
                "returncode": process.returncode,
                "stdout": process.stdout,
                "stderr": process.stderr,
            }
        )
print(
    json.dumps(
        {
            "python": sys.version,
            "platform": platform.platform(),
            "commit": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
            "working_tree": subprocess.check_output(["git", "status", "--porcelain"], text=True),
            "versions": {
                name: version(name) for name in ["formulary-audit", "duckdb", "pyarrow", "pytest"]
            },
            "scope": (
                "Already-installed dependencies; no download commands; "
                "full pytest suite without coverage."
            ),
            "runs": results,
        },
        indent=2,
    )
)
raise SystemExit(1 if any(result["returncode"] for result in results) else 0)
