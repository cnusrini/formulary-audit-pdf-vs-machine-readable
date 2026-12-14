# Normalized input schema 1.0.0

Supply exactly one representation per table: `<table>.csv`, `<table>.parquet`,
or `<table>/` containing Parquet part files. Parts are sorted by path; `_SUCCESS`
and other non-Parquet marker files are ignored. CSV uses UTF-8, optional BOM,
headers, comma delimiters, and standard quoting. Extra columns are ignored.
Missing required columns are rejected even for empty tables.

Canonical schemas under `src/formulary_audit/schema/json/` are generated from
Pydantic models. `data/schema/` contains exact copies checked in CI. They describe
typed rows, not raw CSV strings. Relational checks supplement row validation.

| Column | PDF | JSON | Policy | Meaning |
| --- | --- | --- | --- | --- |
| payer_id | required | required | required | Nonempty stable identifier |
| rxnorm_id | nullable | nullable | nullable | Digit string; absent values counted and excluded |
| plan_year | required | required | optional | Integer 2000–2100; one year per payer |
| state | optional | optional | unused | Uppercase two-letter code |
| formulary_id | required | unused | optional | Null policy scope applies to all payer formularies |
| plan_id | unused | required | unused | Plan-set identifier |
| drug_name | required | optional | required | Source name; not a join key |
| covered | required | required | unused | Boolean |
| tier_raw | optional | optional | unused | Trimmed label mapped through tier_map |
| pa / st / ql | optional | optional | optional | Boolean or unknown; policy QL is not compared |
| policy_id | unused | unused | required | Policy identifier |
| policy_title | unused | unused | optional | Display title |
| source_doc_id | required | required | required | Source identifier |
| source_url | optional | optional | optional | Evidence URL; never fetched |
| source_page | optional | optional | optional | Integer page starting at 1 |
| source_version | optional | optional | optional | Revision |
| source_sha256 | optional | optional | optional | 64 hexadecimal characters |
| as_of_date | required | required | required | ISO date YYYY-MM-DD |

CSV booleans accept `true` and `false` case-insensitively, with blank meaning
null. `0`, `1`, `yes`, and `no` are rejected. IDs are strings; whitespace is
trimmed. Nonempty invalid RxCUIs fail; absent RxCUIs count as exclusions. Blank
required values fail. Missing optional fields default to null.

`plan_set` requires `payer_id, formulary_id, plan_id, plan_year`; the first three
form its unique key. Every JSON plan and PDF formulary must be represented.
A plan may map to multiple formularies, producing separate units.

`tier_map` requires `payer_id, formulary_id, source, tier_raw, tier_rank`; the
first four form its unique key. Source is `pdf` or `json`; rank is a positive
integer with 1 lowest. Every supplied source tier must map. Real mappings need
documented evidence and review.

Duplicate source rows are collapsed; conflicting values become missing. Duplicate
mapping keys fail. Policies may have multiple documents per drug. There is no
automatic newest-document selection or specific-policy override: producers
must select applicable snapshots first. Evidence fields are permissive for generic
inputs; publication datasets should require sufficient source evidence through
their human verification protocol.

Source tier labels and ordinal ranks are different fields. A zero-cost source
label such as `"0"` is valid in `tier_raw`; `tier_rank` must be at least 1.
For a source ordered 0, 1, 2, 3, 4, an evidence-backed tier map may assign ranks
1, 2, 3, 4, 5 respectively. Map equivalent PDF and JSON labels to the same rank
only after checking their definitions. Do not silently replace source tier 0
with rank 0. The AvMed producer samples retain 0 and printed 9 in separate
sample tables; they are not a normalized engine export or an approved tier map.

Research exports should use `--require-provenance` as described in the CLI guide.
Generic inputs retain optional evidence fields for software testing and reuse.
The strict gate does not make reconstructed or unverified values independent.
