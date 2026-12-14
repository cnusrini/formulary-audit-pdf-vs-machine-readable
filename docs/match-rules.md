# Comparison rules 1.1.1

Packaged SQL is the executable implementation. Semantic changes require a rule
version bump, tests, justified label updates, and a changelog entry. Agreement
does not establish which source is clinically correct.

## Grouping

Units are the union of PDF/JSON `(payer_id, formulary_id, rxnorm_id)` keys.
Policy-only drugs add no units. Missing RxNorm rows are excluded and counted.
Each payer has one plan year; different payers can have different years.

For PDF/JSON, a collapsed field is known only when every contributing row
supplies it and all values agree. Mixed null/known values remain unknown;
explicit contradictions set source conflict flags. JSON requires a drug to
occur in every plan of its plan set; otherwise all its comparisons are
`MISSING_VALUE` and `json_incomplete_plans` is true. Plan absence is not false.

Policies apply to their specified formulary or all payer formularies when scope
is null. Null policy fields mean not addressed and do not contradict explicit
values in other policies. Conflicting explicit policy values cause `MISSING_VALUE`
on that field and set `policy_internal_conflict`. An omitted policy year inherits
the selected payer scope; mixed explicit years fail validation.

## Fields

Coverage, mapped tier, and QL compare PDF/JSON: `AGREE`, `PDF_NE_JSON`, or
`MISSING_VALUE` if either value is unknown. QL is a boolean, not an amount.

PA/ST outcomes, in precedence order:

1. Unknown PDF/JSON or conflicting policy values: `MISSING_VALUE`.
2. No policy document and PDF/JSON differ: `PDF_NE_JSON`.
3. No policy and both true: `AGREE_POLICY_MISSING`.
4. No policy and both false: `AGREE_POLICY_NA`.
5. Policy field empty: `AGREE_POLICY_NA` if PDF/JSON agree, else `PDF_NE_JSON`.
6. All three equal: `AGREE_ALL3`.
7. PDF/JSON equal and policy differs: `PDF_JSON_NE_POLICY`.
8. PDF/policy equal and JSON differs: `JSON_NE_POLICY`.
9. JSON/policy equal and PDF differs: `PDF_NE_POLICY`.

`AGREE_ALL3` includes explicit agreement on false. An empty policy field does
not verify that field.

## Unit outcomes and denominator

Exclude `NOT_COVERED_BOTH` when both sources explicitly say false, or one says
false and the other has no record. JSON must be complete across its plan set.
Excluded units have `matched = null`, regardless of other fields.

Remaining primary-outcome precedence:

1. `MISSING_IN_PDF`
2. `MISSING_IN_JSON`
3. `PDF_NE_JSON` on any field
4. `JSON_NE_POLICY`
5. `PDF_NE_POLICY`
6. `PDF_JSON_NE_POLICY`
7. `MISSING_VALUE`
8. `MATCH_POLICY_MISSING` if either field lacks an expected policy document
9. `MATCH_ALL3` if at least one field has explicit three-source agreement
10. `MATCH_POLICY_NA`

Default matches are the three `MATCH_*` categories. Strict missing-policy mode
makes `MATCH_POLICY_MISSING` unmatched while retaining its diagnostic label.
Always consult `matched`, not the label alone. `policy_missing_n` includes units
with an `AGREE_POLICY_MISSING` field even if another field disagrees.

The denominator contains nonnull matched flags. Matched and unmatched counts
partition it. Percentages are rounded independently to one decimal and may not
sum to exactly 100. Zero denominators yield null percentages. Field mismatch
counts include two-source-present, nonexcluded units; missing-source units are
reported in the primary-outcome table.

## Clarifications from build guide v2

Initial rules explicitly exclude both-false units, preserve coverage/policy
conflicts and mixed null values, expose incomplete JSON plans, give policy-missing
precedence over `MATCH_ALL3`, and implement strict mode. These resolve draft SQL
gaps and are documented decisions, not claims of existing payer verification.

Version 1.1.0 adds explicit denominator fields without changing unit labels:
`matched_pct_all_units` uses `total_units` (the eligible PDF/JSON union);
`matched_pct_both_sources` uses `both_sources_units` (eligible keys in both).
The legacy `matched_pct` remains a compatibility alias for the union share.
Producer summary percentages remain unverified intersection claims, not these
engine-derived measures. The synthetic demo yields 27.3% union and 33.3% intersection.

Version 1.1.1 aligns invented fixture payer IDs and state/year labels with the
supplied BSW, Harbor and AvMed cohort. Comparison logic and expected classifications
are unchanged; these invented cases provide no real payer evidence.
