# Reproduce the manuscript example

The research cohort is **UnitedHealthcare, BCBS Texas and Cigna**. This example
uses invented records under the short labels `uhc`, `bcbstx` and `cigna`.
They do not describe real drugs, plans, issuer documents or observed payer rates.
The supplementary BSW/Harbor/AvMed files are not part of this study cohort.

From a checkout, install the package and use new output directories:

```sh
python -m pip install .
formulary-audit demo --out synthetic-export
formulary-audit run synthetic-export --out synthetic-results
formulary-audit fixture check synthetic-export
formulary-audit explain synthetic-results --payer cigna --rxnorm 1004
```

The demo command copies the same five input tables as `examples/synthetic/`.
The `run` command validates inputs, executes SQL and writes `audit.json`,
`stats.md`, payer statistics, outcomes, field mismatches and exclusions.
The fixture command agrees with all 39 independently specified invented labels.

## Results under the default policy option

| Synthetic payer label | All keyed units | Eligible denominator | Matched | Unmatched | Excluded noncoverage | Matched share |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| bcbstx | 13 | 11 | 3 | 8 | 2 | 27.3% |
| cigna | 13 | 11 | 3 | 8 | 2 | 27.3% |
| uhc | 13 | 11 | 3 | 8 | 2 | 27.3% |

The manuscript headline uses `matched_pct_all_units`; the additional
`matched_pct_both_sources` is 33.3% on 9 eligible shared keys for each label.
Neither percentage is a real payer result.

The denominator is the **PDF/JSON union of payer/formulary/RxNorm keys after
excluding confirmed noncoverage units**. Policy-only rows do not add units;
missing-RxNorm rows are excluded before forming keys. Each synthetic payer has
one additional PDF row without RxNorm, reported separately. One of the three
matched units has a missing expected policy and is matched under the default
option; strict missing-policy mode would classify it as unmatched.

These repeated counts were constructed to exercise rules. They are not a
prevalence estimate or an independent payer accuracy result. The producer
population summaries in the supplementary sample files use the **PDF/JSON
intersection** instead and cannot be substituted for these engine statistics.

## Inspect one disagreement

For invented Cigna RxNorm ID `1004`, PDF PA is true, JSON PA is false and policy
PA is true. Coverage, mapped tier and QL agree; ST is false in PDF and JSON and
is not addressed in policy. The PA outcome and primary unit outcome are
`JSON_NE_POLICY`, with `matched=false`. The explanation retains the invented
PDF page 1, JSON plan `cigna-FAKE-PLAN` and policy `FAKE-4`. All evidence URLs
are `example.invalid`; this is a worked software example only.

## Evidence and remaining study

Computed CSVs, metadata with input hashes, the fixture result and the Cigna
explanation are committed under `benchmarks/results/synthetic-v0.3.1/`.
Reruns retain semantic results but change timestamps and may record different
runtime dependency versions.

The real UHC/BCBS Texas/Cigna study still needs complete normalized inputs,
applicable policy records, independently verified labels, checked plan/tier
mappings and source-rights review. The target fixture remains 20 verified matches
and 20 verified mismatches per payer. Publishing permissible normalized inputs
and the verification record is required for the planned study's reproducibility.
