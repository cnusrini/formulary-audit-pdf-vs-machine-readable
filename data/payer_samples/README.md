# Producer supplied payer samples

These three user-supplied JSON files are preserved byte for byte. Each contains
30 selected matching and 20 selected nonmatching PDF/JSON drug records, producer
summary counts, source identifiers/URLs, and processing notes. They are not raw
CMS drugs.json files or the independent hand-verified research fixture.

| File | Payer | State | Plan year | Selected records |
| --- | --- | --- | --- | --- |
| bsw_tx_2026.json | Baylor Scott & White Health Plan | TX | 2026 | 50 |
| harbor_tx_2027.json | Harbor Health | TX | 2027 | 50 |
| avmed_std_fl_2027.json | AvMed standard 4-tier | FL | 2027 | 50 |

The supplied plan IDs are producer IDs, not validated HIOS IDs. The exports
do not include capture dates, coverage booleans, or PA/ST policy records.
Do not fill those values by assumption to pass the normalized engine schema.
The database import timestamp is not a source capture date.

The notes say PDF flags were reconstructed from producer checks: PDF values
equal JSON unless a stored difference is present. This reconstruction makes the PDF and JSON flags dependent and can inflate
apparent agreement. They cannot support source accuracy or agreement estimates
until independently verified. These are producer-derived comparisons, not
independent re-extraction or hand verification. `stored` is a
producer output, not a third source or policy document.

AvMed retains both normalized tier 0 and printed PDF tier 9 where supplied.
Analysis comparisons use the supplied normalized tier, without changing the
engine's positive tier-rank schema. Printed values remain available separately.

Population percentages in each `summary` use the PDF/JSON intersection, not the
engine's union denominator. They are supplied aggregate claims and cannot be
recomputed from these selected 50-row samples. Sample fractions are selection
artifacts, not prevalence estimates. These payers are supplementary import examples. The planned three-source study
remains UHC, BCBS Texas and Cigna, using a target of 20 verified matches and 20
verified mismatches per payer. These 30/20 samples are excluded from that study.

Load with `formulary-audit import-payer-samples data/payer_samples --db
analysis/payer_samples.duckdb`. See `analysis/README.md` for queries. SHA-256
checksums are in `SHA256SUMS`. The DB is generated locally and ignored by Git.

Files are preserved as supplied; no additional license in issuer content is
asserted. See `data/LICENSE.txt` for the separation from project-created assets.
