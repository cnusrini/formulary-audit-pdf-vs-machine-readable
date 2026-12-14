-- SPDX-License-Identifier: Apache-2.0
-- Run against the generated analysis/payer_samples.duckdb database.
SELECT * FROM sample_payer_stats ORDER BY payer;

-- Producer-supplied population claims; not recalculated from selected samples.
SELECT payer, state, plan_year, overlap_units, supplied_matching_n,
       supplied_nonmatching_n, supplied_matching_pct, percentage_basis
FROM supplied_population_stats ORDER BY payer;

-- Selected examples with differences and PDF page evidence.
SELECT payer, rxnorm_id, drug_name, pdf_page, json_tier, pdf_tier,
       pdf_tier_as_printed, computed_mismatched_fields
FROM sample_comparisons WHERE NOT computed_match ORDER BY payer, rxnorm_id;

-- Disagreement between supplied labels and the supplied values themselves.
SELECT * FROM sample_comparisons
WHERE stored_values_match <> (supplied_group = 'matching_drugs') OR field_label_disagreement;

SELECT filename, sha256 FROM sample_files ORDER BY filename;

-- Unknown comparisons remain visible and must not be counted as agreement.
SELECT payer, rxnorm_id, pdf_flags_origin, computed_match, reported_pdf_pa, pdf_pa
FROM sample_comparisons WHERE computed_match IS NULL ORDER BY payer, rxnorm_id;
