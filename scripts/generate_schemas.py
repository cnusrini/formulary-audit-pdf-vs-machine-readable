# SPDX-License-Identifier: Apache-2.0
"""Generate the canonical JSON Schemas and exact dataset copies; --check detects drift."""

import argparse
import json
from pathlib import Path

from formulary_audit.schema.models import MODELS


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    for name, model in MODELS.items():
        schema = {
            "$schema": "https://json-schema.org/draft/2020-12/schema",
            **model.model_json_schema(),
        }
        text = json.dumps(schema, indent=2) + "\n"
        for destination in (root / "src/formulary_audit/schema/json", root / "data/schema"):
            path = destination / f"{name}.schema.json"
            if args.check:
                if not path.exists() or path.read_text(encoding="utf-8") != text:
                    raise SystemExit(f"Schema out of date: {path}")
            else:
                destination.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
