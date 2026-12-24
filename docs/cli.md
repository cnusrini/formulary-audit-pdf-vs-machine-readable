# CLI and Python API

`formulary-audit sample-report analysis/payer_samples.duckdb --out results/payer-review`
reads the loaded sample database without modifying it and writes `report.md`,
`payer_summary.csv`, `drug_comparisons.csv`, `supplied_population.csv`, and
`provenance.json`. Use a new report directory. Input hashes and both import and
report versions are retained. Read the reviewer walkthrough before interpreting
the supplied population aggregates as research results.

`formulary-audit import-payer-samples data/payer_samples --db analysis/payer_samples.duckdb`
loads supplied two-source sample JSON into separate analysis tables and prints a
hash inventory and calculated sample counts. This is not the five-table engine
loader; coverage, capture dates, and policy records are not inferred. The command
validates input structure and duplicate scopes/RxCUIs before creating a new DB.
It preserves supplied summaries separately from computed sample checks. See
the repository's `analysis/README.md` for SQL queries and interpretation.

```sh
formulary-audit --version
formulary-audit --rules-version
formulary-audit demo --out synthetic-export
formulary-audit validate synthetic-export
formulary-audit load synthetic-export --db audit.duckdb
formulary-audit match synthetic-export --out results --payers bsw_tx,avmed_std_fl
formulary-audit run synthetic-export --out strict-results --policy-missing-as-mismatch
formulary-audit stats results --format md,csv,json
formulary-audit explain results --payer avmed_std_fl --rxnorm 1004 --formulary avmed_std_fl-SYNTHETIC
formulary-audit fixture check synthetic-export
```

`match` and `run` validate, load, compare, and write reports. Both also accept
`--db` for persistence. `load` creates the same views in a new database. Existing
database files or completed snapshots are rejected; choose new destinations.
All inputs are validated before payer selection filters the data.

`stats` and `explain` read `audit.json` without original inputs or a live database.
Schema/rule versions must match. Explanations include all matching formularies
unless `--formulary` is provided, with raw evidence retained in the snapshot.

`fixture check FOLDER --expected EXPECTED.csv` reads custom expected labels;
otherwise it uses `FOLDER/expected_outcomes.csv`. Add strict-policy mode only
when those labels use the same option. `fixture producer-agreement PRODUCER_FOLDER
--expected EXPECTED.csv` compares a producer's five-table export to independent
labels. Both print per-payer and field differences as JSON and exit 1 on any
difference. Synthetic labels are not real-world ground truth.

Exit codes: 0 success; 1 fixture differences; 2 invalid input/options or database
query failure; 3 filesystem I/O failure.

```python
from formulary_audit import Audit

with Audit.from_dir("synthetic-export", payers=["bsw_tx"]) as audit:
    units = audit.units()  # pandas DataFrame, includes excluded units
    stats = audit.payer_stats()
    evidence = audit.explain("bsw_tx", "1004", "bsw_tx-SYNTHETIC")
    mismatches = audit.records("payer_field_mismatches")
    arrow = audit.con.sql("SELECT * FROM unit_result").to_arrow_table()
```

Use the context manager or `close()`. `audit.metadata` exposes hashes and runtime
versions; `audit.con` provides DuckDB access. JSON evidence dates are ISO strings.
Result CSVs are data-only and use stable LF line endings. Metadata, timestamps
and hashes remain in audit.json and companion JSON envelopes (or provenance.json
for sample reports), rather than being repeated on every CSV row.

`python -m formulary_audit` supports the same CLI. `--version` and
`--rules-version` need no values. `validate`, `load`, `run`/`match` and
`fixture check` accept `--require-provenance`; the Python API accepts
`require_provenance=True`. Strict mode requires HTTP(S) source URLs, SHA-256
hashes and nonblank source versions on all source rows, plus pages on PDF and
policy rows. Valid capture dates remain required by the input models. This is
a structural evidence gate, not verification of the URL, hash or transcription.
Failed file-backed SQL runs identify the retained diagnostic DB path and explain
how to choose a new destination before retrying.

## One-command invented demonstration

```sh
formulary-audit quickstart --out demo_run
```

Writes `inputs/` and `results/`, including `stats.md`, the audit snapshot, CSV/JSON
reports, `fixture-check.json` and `avmed-1004.json`. It refuses an existing root
directory. A failed fixture check retains diagnostic outputs and exits 1.
The granular demo, validate, run, stats, explain and fixture commands remain available.
