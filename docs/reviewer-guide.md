# Reviewer walkthrough

For the manuscript example, start with [the synthetic walkthrough](worked-example.md).
The planned study follows the supplied BSW TX 2026, Harbor TX 2027 and AvMed
Standard FL 2027 datasets. Their current selected rows support importer review;
independent verification and complete three-source study inputs remain pending.

To inspect those supplied files, start with the supplied payer data. The complete path is a local JSON import,
SQL comparison, and a read-only report. No cloud account, download pipeline,
model, or web application is required.

## Run the supplied data

From a fresh checkout and a Python 3.11–3.13 environment:

```sh
python -m pip install .
formulary-audit import-payer-samples data/payer_samples --db analysis/payer_samples.duckdb
formulary-audit sample-report analysis/payer_samples.duckdb --out results/payer-review
```

If the database is already loaded, run only the second command. Use a fresh
output directory for each report. Read `results/payer-review/report.md` and
inspect any row in `drug_comparisons.csv` against the corresponding original
JSON record, using payer, filename, and RxNorm ID. Source URLs and PDF pages
are included as evidence pointers; the software does not fetch or verify them.

The stored labels are consistent with the stored values: this is a parsing
check, not a correctness check. The producer selected 30 labeled matching and
20 labeled nonmatching records per payer. PDF restriction flags are reconstructed,
so sample schema 2.0.0 excludes them from comparison unless explicitly marked
as extracted. Reports retain the raw flags, origin, known mismatches and unknown
comparison counts. Zero fully known matches does not mean zero real agreement;
it means independent PDF restriction evidence is unavailable.

## Read the implementation in this order

1. `src/formulary_audit/engine/sql/samples.sql`: tables, four field comparisons,
   origin-aware nullable equality, separate stored-label parsing checks, and payer aggregation. No weighting, fuzzy matching, or
   model decisions are hidden in the Python layer.
2. `src/formulary_audit/samples.py`: validates the JSON, preserves original
   records and hashes, loads parameters into DuckDB, and runs that SQL file.
3. `src/formulary_audit/reports/samples.py`: opens the existing DB read-only,
   selects results and evidence, and writes a Markdown report plus CSVs.
4. `tests/test_samples.py`: supplied data checks, deliberate disagreements,
   invalid inputs, and read-only report regression tests.

These are ordinary Python functions and SQL statements. There is no plugin
framework, ORM, background service, or separate database server. The existing
CLI is a thin wrapper; report writers are shared with the normalized audit.

## Understand the outputs

`payer_summary.csv` and `drug_comparisons.csv` are computed from the selected
records. `supplied_population.csv` contains the producer's existing aggregate
claims using a PDF/JSON intersection denominator. They cannot be regenerated
from the selected records and are intentionally separate. `provenance.json`
records input hashes, original import metadata, and report versions.

Normalized tier 0 and AvMed's printed PDF tier 9 are preserved separately.
The producer's `stored` values are not a third independent source. Policy
documents, explicit coverage flags, and capture dates are not available here.

## Review the three-source engine separately

The reusable three-source engine is already implemented for complete normalized
inputs. Read `docs/match-rules.md`, then the three numbered SQL files under
`src/formulary_audit/engine/sql/`. Its tests include all comparison truth tables
and a labeled invented demo. Run:

```sh
formulary-audit fixture check examples/synthetic
```

Do not feed the incomplete supplied samples into that contract by inventing
coverage, policy, or capture-date values. Independent hand verification and
complete applicable source exports remain requirements for the paper's study.
