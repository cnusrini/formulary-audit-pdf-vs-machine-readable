# Changelog

## 0.4.0 (release candidate)

- Keep LICENSE.txt as the single root code license; update links, packaging and
  CI after removing the duplicate LICENSE file. Apache-2.0 terms are unchanged.

- Add a repository submission-artifact checklist, local smoke-timing script,
  distribution hygiene checks and a main-only GitHub Pages workflow. Hosting
  and archival DOI remain pending; include governance metadata in source archives.

- Add a one-command synthetic quickstart and optional rx_arrow bundle membership
  example. Keep granular commands and the core runtime dependencies unchanged.
- Add README CI, measured statement coverage, docs, license and Python badges;
  CI checks the coverage value and exercises quickstart from the built wheel.

- Align the study cohort and invented demo IDs with the supplied BSW TX 2026,
  Harbor TX 2027 and AvMed Standard FL 2027 datasets (rules 1.1.1).
  Comparison logic and classifications are unchanged; real verification remains pending.

- Add explicit union/intersection result shares (rules 1.1.0; unit labels unchanged).
- Mask reconstructed/unverified sample restriction flags as unknown; retain raw
  reported values and separate parsing checks (sample schema 2.0.0).
- Add optional strict provenance validation, data-only stable CSVs, module CLI,
  tested dependency constraints, and actionable failed-database diagnostics.
- Remove local workflow notes from the public tree and neutralize internal
  producer annotations; preserve source numbers and regenerate public checksums.
- Historical tags and archives are unchanged; any history rewrite remains a
  separate maintainer decision. Real research evidence and DOI remain pending.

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
