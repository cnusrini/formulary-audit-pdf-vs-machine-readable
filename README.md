# Formulary audit

Compare normalized records from formulary PDFs, CMS `drugs.json`, and
prior-authorization / step-therapy policy documents. A versioned DuckDB engine
reports disagreements by **payer, formulary, and RxNorm ID**, with source evidence.

**Status: v0.1.0, initial implementation with entirely invented demonstration
data.** No real payer fixture, producer validation, prevalence results, journal
submission, or DOI is claimed. Intended research payers are UnitedHealthcare,
BCBS of Texas, and Cigna; the engine accepts other payer IDs too. This tool checks
source consistency; it does not establish clinical correctness or determine coverage.

## Install and run

Python 3.11–3.13 is the tested target. Install from a checkout; no PyPI release
has been published yet.

```sh
python -m venv .venv
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install .
formulary-audit demo --out synthetic-export
formulary-audit validate synthetic-export
formulary-audit run synthetic-export --out synthetic-results
formulary-audit stats synthetic-results --format md,csv,json
formulary-audit explain synthetic-results --payer cigna --rxnorm 1004
formulary-audit fixture check synthetic-export
```

The demo contains **39 invented units across three payer labels**. Drug names,
numeric IDs, plan identifiers, and evidence URLs are fake. Expected unit and
field outcomes are manually specified independently of the engine. These commands
also work from an installed wheel outside the source checkout. Audit execution
requires no network or Databricks connection; installation needs dependencies.

## Inputs and interpretation

| Table | Purpose |
| --- | --- |
| `src_pdf` | Normalized records from formulary PDFs |
| `src_json` | Normalized machine-readable records per plan |
| `src_policy` | Normalized PA/ST policy statements |
| `plan_set` | Map JSON plans to formularies and plan years |
| `tier_map` | Map source-specific tier labels to ordinal ranks |

Supply each as `<table>.csv`, `<table>.parquet`, or `<table>/` containing Parquet
parts. Extra columns are ignored. CSV booleans are `true`, `false`, or blank.
See [the schema](docs/schema.md) for required fields and relational validation.
Downloading, extraction, OCR, drug-name mapping, and policy selection happen
upstream. Prior Ath's private gold layer is one possible producer; proprietary
code and real exports are not included.

- Coverage, tier, and QL compare PDF vs JSON. Policies participate only in PA/ST.
  QL compares the existence of a limit, not its quantity or duration.
- Source conflicts and mixed known/unknown PDF/JSON values remain missing.
  Missing a drug from any plan in its plan set makes JSON comparisons incomplete.
- Missing policy documents are separately reported and normally do not make
  otherwise agreeing PDF/JSON values a mismatch. Use
  `--policy-missing-as-mismatch` for the stricter interpretation.
- Policy-only drugs add no units. Missing RxNorm rows are counted and excluded.
  Confirmed noncoverage units are excluded from the headline denominator.
- Counts describe payer/formulary/RxNorm units, not distinct drugs across formularies.

Read [the exact rules](docs/match-rules.md). Reports include `audit.json` (snapshot
and evidence), `units.csv`, Markdown/CSV/JSON payer statistics, field mismatches,
outcome counts, and exclusions. Metadata records versions, input hashes, options,
selected payers, runtime, Python, and DuckDB versions. Reports contain normalized
input evidence; review them before sharing private data.

## Python API

```python
from formulary_audit import Audit

with Audit.from_dir("synthetic-export") as audit:
    units = audit.units()  # pandas DataFrame
    stats = audit.payer_stats()  # pandas DataFrame
    evidence = audit.explain("cigna", "1004")
    arrow = audit.con.sql("SELECT * FROM unit_result").to_arrow_table()
```

Pass `db="audit.duckdb"` to create a new file-backed database. Existing database
paths and completed result destinations are rejected. See [CLI/API](docs/cli.md).

## Development and research

```sh
python -m pip install -e '.[dev,docs]'
ruff check .
ruff format --check .
mypy
pytest --cov --cov-report=term-missing
python scripts/generate_schemas.py --check
mkdocs build --strict
python -m build
```

See [reproducibility](docs/reproducibility.md), [fixture protocol](docs/fixture.md),
and [publication readiness](docs/publication-readiness.md). Work on feature
branches from `dev` and open pull requests into `dev`. `main` holds reviewed
release code. Feature branches do not publish releases automatically.

## Licenses and citation

Code: Apache-2.0 in identical `LICENSE` and `LICENSE.txt` files. Data assets:
CC BY 4.0, as described in [data/LICENSE.txt](data/LICENSE.txt). Issuer documents
are not redistributed. Publishing derived real data requires a separate review
of source terms and rights.

Use [CITATION.cff](CITATION.cff) and include the version and repository URL. No
DOI exists yet. Disclose Prior Ath's relationship to the project and its role as
an input producer in resulting publications.
