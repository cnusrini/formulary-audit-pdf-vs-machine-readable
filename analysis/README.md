# Payer sample analysis database

Rebuild a fresh local DuckDB database from the committed JSON files:

```sh
formulary-audit import-payer-samples data/payer_samples --db analysis/payer_samples.duckdb
formulary-audit sample-report analysis/payer_samples.duckdb --out results/payer-review
```

Existing database paths are rejected to prevent accidental replacement. Choose a
different path for another snapshot. The generated DB is ignored by Git; source
files, checksums, loader, and queries are committed so it can be recreated.

For a database already loaded with sample schema 2.0.0, run only `sample-report`.
Older sample databases must be re-imported from the public annotated JSON into
a new destination; they are not migrated or silently reused. Start with
`results/payer-review/report.md`; the companion drug-level CSV contains source
URLs, PDF pages, and the compared values. The report opens the DB read-only.
See `docs/reviewer-guide.md` for the short source-code reading order.

```python
import duckdb

with duckdb.connect("analysis/payer_samples.duckdb", read_only=True) as con:
    print(con.sql("SELECT * FROM sample_payer_stats ORDER BY payer").df())
    print(con.sql("SELECT * FROM supplied_population_stats ORDER BY payer").df())
```

| Table or view | Contents |
| --- | --- |
| sample_files | File hash, payer, state/year, producer plan ID, complete original JSON |
| sample_drugs | 150 selected records with PDF/JSON/stored values and original row JSON |
| source_documents | Supplied source IDs, URLs, and notes (no downloads) |
| producer_notes | Ordered extraction and selection notes |
| producer_summaries | Complete supplied aggregate objects |
| import_metadata | Import time, package/sample-schema versions, file inventory |
| sample_comparisons | Origin-aware nullable comparisons plus separate stored-value parsing checks |
| sample_payer_stats | Selected-record counts and label disagreement counts |
| supplied_population_stats | Supplied overlap-population counts and percentages, not recomputed |

Queries use the supplied normalized PDF tier; AvMed's printed tier 9 is retained
separately. `stored` values are producer outputs, never policy evidence. Selected
records do not establish prevalence or independent accuracy. Population summary
claims use an intersection denominator and are separate from three-source engine
results. No coverage, capture dates, policy data, or HIOS IDs are fabricated.
