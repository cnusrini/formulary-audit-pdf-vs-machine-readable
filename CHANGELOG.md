# Changelog

## 0.3.1

- Restore UHC, BCBS Texas and Cigna as the planned research cohort; keep the
  BSW, Harbor and AvMed producer files as supplementary import examples.
- Add a reproducible synthetic worked example with committed output evidence.
- State sample reconstruction bias and distinguish intersection claims from
  the engine denominator; clarify source tier labels versus positive ranks.
- Keep research verification, publication rights, affiliation confirmation and
  issued DOIs open; preserve the v0.3.0 archive unchanged.

## 0.3.0

- Add a read-only `sample-report` command for the loaded payer database, producing
  Markdown, payer/drug CSVs with source evidence, and provenance metadata.
- Move sample definitions and comparison rules to one plain SQL file; preserve
  the existing comparison semantics and public Python import function.
- Add a short reviewer walkthrough from original input through SQL to results.
- Reuse the existing CLI and output writers; add no runtime dependencies.

## 0.2.0

- Preserve three supplied payer JSON exports: BSW TX 2026, Harbor TX 2027,
  and AvMed standard FL 2027, totaling 150 selected two-source records.
- Add a validated, reproducible DuckDB sample importer with source hashes,
  raw values, provenance, supplied aggregate summaries, and sample label checks.
- Preserve tier 0 and AvMed's printed tier 9 without altering engine tier ranks.
- Keep producer-derived samples separate from the independent research fixture
  and three-source engine results; document cohort and denominator differences.

## 0.1.0

- Installable Python package, CLI/API, and normalized five-table validation.
- Versioned schemas and DuckDB comparison rules.
- Explicit conflicts, unknowns, incomplete plans, exclusions, and strict policy mode.
- Per-payer reports, portable evidence, and input hash provenance.
- Invented 39-unit example with independently specified labels; no real payer results.
- Tests, CI configuration, documentation, and publication-readiness checklist.
