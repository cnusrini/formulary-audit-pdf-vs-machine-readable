# Producer supplied payer samples

These three public copies retain the supplied numerical values and source URLs.
Internal warehouse/system wording was replaced with neutral provenance text and
`pdf_flags_origin=producer_reconstructed` was added. Original private attachments
are not redistributed. SHA256SUMS now identifies the public annotated copies. Each contains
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
Tier comparisons retain the supplied numeric label, without changing the
engine's positive ordinal tier-rank schema. Printed values remain available separately.

Population percentages in each `summary` use the PDF/JSON intersection, not the
engine's union denominator. They are supplied aggregate claims and cannot be
recomputed from these selected 50-row samples. Sample fractions are selection
artifacts, not prevalence estimates. The planned three-source study follows these same payers and years, with a target
of 20 verified matches and 20 verified mismatches per payer. The current 30/20
selected rows require independent verification before serving as study evidence.

Load with `formulary-audit import-payer-samples data/payer_samples --db
analysis/payer_samples.duckdb`. See `analysis/README.md` for queries. SHA-256
checksums are in `SHA256SUMS`. The DB is generated locally and ignored by Git.

No additional license in issuer content is
asserted. See `data/LICENSE.txt` for the separation from project-created assets.

Sample schema 2.0.0 masks PA/ST/QL as NULL unless a row explicitly declares
`pdf_flags_origin=extracted`. Missing origins are unverified. The importer does
not infer origin from equal values or logged disagreements. Raw reported flags
remain in `original_row` and `reported_pdf_*` report columns. Stored group/field
label checks test parsing consistency only. `computed_match` may be unknown;
known tier disagreements can still prove nonmatching. Re-import into a new
database; reports reject databases using the older sample schema.
