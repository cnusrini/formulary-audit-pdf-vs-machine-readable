# Formulary audit

[![CI](https://github.com/cnusrini/formulary-audit-pdf-vs-machine-readable/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/cnusrini/formulary-audit-pdf-vs-machine-readable/actions/workflows/ci.yml?query=branch%3Amain)
[![Coverage](https://img.shields.io/badge/coverage-99.85%25-brightgreen)](docs/reproducibility.md)
[![Docs](https://img.shields.io/badge/docs-repository-blue)](docs/index.md)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)
[![Python: 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](pyproject.toml)

Compare normalized records from formulary PDFs, CMS `drugs.json`, and
prior-authorization / step-therapy policy documents. A versioned DuckDB engine
reports disagreements by **payer, formulary, and RxNorm ID**, with source evidence.

**Status: v0.4.0 development revision; the planned research cohort is BSW TX 2026,
Harbor TX 2027 and AvMed Standard FL 2027, with independent three-source verification still pending.**
The supplied exports identify this cohort; their current selected records test the importer only.
No real payer accuracy result, prevalence estimate, journal submission or DOI is claimed.
This tool checks
source consistency; it does not establish clinical correctness or determine coverage.

**Reproduce the manuscript example:** follow [the synthetic walkthrough](docs/worked-example.md).

**Check submission artifacts and remaining gaps:** [repository checklist](docs/repository-checklist.md).

**Review the latest changes and release decisions:** [v0.4.0 review summary](docs/v0.4.0-review.md).

**Review the supplied sample import:** follow [the reviewer walkthrough](docs/reviewer-guide.md).
The supplied-data path is one JSON loader, one SQL file, and one read-only report
writer. No additional service or model is required.

## Install and run

Use new `synthetic-export` and `synthetic-results` directories each time; rename
existing directories before repeating the commands. Outputs are never overwritten.

Python 3.11–3.13 is the tested target. Install from a checkout; no PyPI release
has been published yet.

```sh
python -m venv .venv
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install .
formulary-audit quickstart --out demo_run
```

This copies invented inputs, runs the audit, checks all 39 expected labels and
saves an AvMed example explanation. Read `demo_run/results/stats.md`. Use a new
destination on each run. For individual steps:

```sh
formulary-audit demo --out synthetic-export
formulary-audit validate synthetic-export
formulary-audit run synthetic-export --out synthetic-results
formulary-audit stats synthetic-results --format md,csv,json
formulary-audit explain synthetic-results --payer avmed_std_fl --rxnorm 1004
formulary-audit fixture check synthetic-export
```

The demo contains **39 invented units across three payer labels**. Drug names,
numeric IDs, plan identifiers, and evidence URLs are fake. The constructed
27.3% default match share exercises outcome categories and is not meaningful
as payer prevalence. Expected unit and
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

## Supplied payer samples

The three publicly annotated JSON exports are in `data/payer_samples/`. They contain
selected PDF/JSON comparisons and producer aggregates, without policy records
or all required normalized engine fields. Load them into a separate analysis DB:

```sh
formulary-audit import-payer-samples data/payer_samples --db analysis/payer_samples.duckdb
formulary-audit sample-report analysis/payer_samples.duckdb --out results/payer-review
```

Numerical values, source URLs, tier 0 and printed tier 9 are retained. Internal
producer wording was removed from public annotations; checksums identify these
public copies. Reconstructed PDF PA/ST/QL flags are unknown in comparisons; raw
reported flags remain available separately for parsing checks. Re-import into a
new database for sample schema 2.0.0; older databases are not migrated in place.
If the database is already loaded, run only `sample-report`. It creates a short
Markdown summary, payer and drug-level CSVs, supplied population claims in a
separate CSV, and provenance metadata. The database is opened read-only.
It does not invent coverage or capture dates, or treat producer values as
independent ground truth. See [analysis queries](analysis/README.md) and
[sample provenance](data/payer_samples/README.md). The DB is local and reproducible.

## Optional rx_arrow integration

Use [rx_arrow](https://github.com/cnusrini/rx_arrow) to check whether input RxNorm
IDs occur in a pinned local terminology bundle before `Audit.from_dir(...)`. The
[optional example](docs/rx-arrow.md) saves names and bundle provenance alongside
the audit. Bundle membership does not validate drug-to-ID mapping or coverage.

## Python API

```python
from formulary_audit import Audit

with Audit.from_dir("synthetic-export") as audit:
    units = audit.units()  # pandas DataFrame
    stats = audit.payer_stats()  # pandas DataFrame
    evidence = audit.explain("avmed_std_fl", "1004")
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

See [the review response](docs/reproducibility-status.md),
[reproducibility](docs/reproducibility.md), [fixture protocol](docs/fixture.md),
and [publication readiness](docs/publication-readiness.md). Work on feature
branches from `dev` and open pull requests into `dev`. `main` holds reviewed
release code. Feature branches do not publish releases automatically.

## Licenses and citation

Code: Apache-2.0 in identical `LICENSE` and `LICENSE.txt` files. Project-created data assets:
CC BY 4.0, as described in [data/LICENSE.txt](data/LICENSE.txt). Issuer documents
are not redistributed. Supplied payer exports are preserved under their source
rights without a new project license grant. Publishing other derived real data requires a separate review
of source terms and rights.

Use [CITATION.cff](CITATION.cff) and include the version and repository URL. No
DOI exists yet. Disclose Prior Ath's relationship to the project and its role as
an input producer in resulting publications.

Author: Srinivas Babu Ratnam, Harvard University. Contact: cnu.srini@gmail.com.
The institution and contact details are supplied by the author; institutional
endorsement is not claimed.
