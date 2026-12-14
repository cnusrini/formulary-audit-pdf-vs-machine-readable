# Reproduce the manuscript example

The research cohort is **Baylor Scott & White Health Plan, Harbor Health and AvMed (standard 4-tier)**. This example
uses invented records under the short labels `bsw_tx`, `harbor_tx` and `avmed_std_fl`.
They do not describe real drugs, plans, issuer documents or observed payer rates.
These labels follow the supplied sample cohort: BSW TX 2026, Harbor TX 2027
and AvMed Standard FL 2027. The demo values remain entirely invented.

From a checkout, install the package and use new output directories:

```sh
python -m pip install .
formulary-audit demo --out synthetic-export
formulary-audit run synthetic-export --out synthetic-results
formulary-audit fixture check synthetic-export
formulary-audit explain synthetic-results --payer avmed_std_fl --rxnorm 1004
```

The demo command copies the same five input tables as `examples/synthetic/`.
The `run` command validates inputs, executes SQL and writes `audit.json`,
`stats.md`, payer statistics, outcomes, field mismatches and exclusions.
The fixture command agrees with all 39 independently specified invented labels.

## Results under the default policy option

| Synthetic payer label | All keyed units | Eligible denominator | Matched | Unmatched | Excluded noncoverage | Matched share |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| harbor_tx | 13 | 11 | 3 | 8 | 2 | 27.3% |
| avmed_std_fl | 13 | 11 | 3 | 8 | 2 | 27.3% |
| bsw_tx | 13 | 11 | 3 | 8 | 2 | 27.3% |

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
population summaries in the supplied sample files use the **PDF/JSON
intersection** instead and cannot be substituted for these engine statistics.

## Inspect one disagreement

For invented AvMed RxNorm ID `1004`, PDF PA is true, JSON PA is false and policy
PA is true. Coverage, mapped tier and QL agree; ST is false in PDF and JSON and
is not addressed in policy. The PA outcome and primary unit outcome are
`JSON_NE_POLICY`, with `matched=false`. The explanation retains the invented
PDF page 1, JSON plan `avmed_std_fl-FAKE-PLAN` and policy `FAKE-4`. All evidence URLs
are `example.invalid`; this is a worked software example only.

## Evidence and remaining study

Computed CSVs, metadata with input hashes, the fixture result and the AvMed
explanation are committed under `benchmarks/results/synthetic-v0.4.0/`.
Reruns retain semantic results but change timestamps and may record different
runtime dependency versions.

The real BSW/Harbor/AvMed study still needs complete normalized inputs,
applicable policy records, independently verified labels, checked plan/tier
mappings and source-rights review. The target fixture remains 20 verified matches
and 20 verified mismatches per payer. Publishing permissible normalized inputs
and the verification record is required for the planned study's reproducibility.
