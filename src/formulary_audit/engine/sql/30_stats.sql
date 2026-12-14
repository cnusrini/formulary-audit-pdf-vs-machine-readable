-- SPDX-License-Identifier: Apache-2.0
CREATE VIEW payer_stats AS
SELECT payer_id, min(plan_year) AS plan_year, count(DISTINCT formulary_id) AS formularies,
       count(*) FILTER (WHERE matched IS NOT NULL) AS total_units,
       count(DISTINCT rxnorm_id) FILTER (WHERE matched IS NOT NULL) AS distinct_rxnorm_ids,
       count(*) FILTER (WHERE matched) AS matched_n,
       round(100.0 * count(*) FILTER (WHERE matched) /
             nullif(count(*) FILTER (WHERE matched IS NOT NULL), 0), 1) AS matched_pct,
       count(*) FILTER (WHERE NOT matched) AS not_matched_n,
       round(100.0 * count(*) FILTER (WHERE NOT matched) /
             nullif(count(*) FILTER (WHERE matched IS NOT NULL), 0), 1) AS not_matched_pct,
       matched_pct AS matched_pct_all_units,
       count(*) FILTER (WHERE in_pdf AND in_json AND matched IS NOT NULL)
           AS both_sources_units,
       round(100.0 * count(*) FILTER (WHERE matched AND in_pdf AND in_json) /
             nullif(count(*) FILTER (WHERE in_pdf AND in_json AND matched IS NOT NULL), 0), 1)
           AS matched_pct_both_sources,
       count(*) FILTER (WHERE primary_outcome = 'MATCH_ALL3') AS match_all3_n,
       count(*) FILTER (WHERE primary_outcome = 'MATCH_POLICY_NA') AS match_policy_na_n,
       count(*) FILTER (WHERE policy_missing) AS policy_missing_n,
       count(*) FILTER (WHERE primary_outcome = 'NOT_COVERED_BOTH') AS not_covered_both_n,
       count(*) FILTER (WHERE has_policy AND matched IS NOT NULL) AS units_with_policy_n
FROM unit_result GROUP BY payer_id;

CREATE VIEW payer_outcomes AS
SELECT payer_id, primary_outcome, matched, count(*) AS n FROM unit_result GROUP BY ALL;

CREATE VIEW payer_field_mismatches AS
SELECT payer_id, field, outcome, count(*) AS n FROM (
    SELECT payer_id, 'coverage' AS field, o_coverage AS outcome FROM unit_result
        WHERE in_pdf AND in_json AND matched IS NOT NULL UNION ALL
    SELECT payer_id, 'tier', o_tier FROM unit_result
        WHERE in_pdf AND in_json AND matched IS NOT NULL UNION ALL
    SELECT payer_id, 'pa', o_pa FROM unit_result
        WHERE in_pdf AND in_json AND matched IS NOT NULL UNION ALL
    SELECT payer_id, 'st', o_st FROM unit_result
        WHERE in_pdf AND in_json AND matched IS NOT NULL UNION ALL
    SELECT payer_id, 'ql', o_ql FROM unit_result
        WHERE in_pdf AND in_json AND matched IS NOT NULL
) WHERE NOT starts_with(outcome, 'AGREE') GROUP BY ALL;

CREATE VIEW load_exclusions AS
SELECT 'pdf' AS source, payer_id, count(*) AS rows_without_rxnorm_id
FROM src_pdf WHERE rxnorm_id IS NULL GROUP BY payer_id UNION ALL
SELECT 'json', payer_id, count(*) FROM src_json WHERE rxnorm_id IS NULL GROUP BY payer_id UNION ALL
SELECT 'policy', payer_id, count(*) FROM src_policy WHERE rxnorm_id IS NULL GROUP BY payer_id;
