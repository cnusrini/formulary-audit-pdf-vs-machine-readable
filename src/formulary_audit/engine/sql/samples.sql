-- SPDX-License-Identifier: Apache-2.0
-- Selected two-source producer samples. Independent of the three-source engine.

CREATE TABLE sample_files (
    filename VARCHAR PRIMARY KEY, sha256 VARCHAR, payer VARCHAR, state VARCHAR,
    plan_year INTEGER, plan_id VARCHAR, original_json JSON
);
CREATE TABLE producer_summaries (filename VARCHAR, summary JSON);
CREATE TABLE source_documents (filename VARCHAR, source VARCHAR, document JSON);
CREATE TABLE producer_notes (filename VARCHAR, note_index INTEGER, note VARCHAR);
CREATE TABLE sample_drugs (
    filename VARCHAR, supplied_group VARCHAR, sample_index INTEGER,
    rxnorm_id VARCHAR, drug_name VARCHAR, pdf_page INTEGER,
    json_tier INTEGER, json_tier_label VARCHAR,
    pdf_tier INTEGER, pdf_tier_as_printed INTEGER, stored_tier INTEGER,
    json_pa BOOLEAN, pdf_pa BOOLEAN, stored_pa BOOLEAN,
    json_st BOOLEAN, pdf_st BOOLEAN, stored_st BOOLEAN,
    json_ql BOOLEAN, pdf_ql BOOLEAN, stored_ql BOOLEAN,
    pdf_flags_origin VARCHAR, supplied_mismatched_fields JSON, original_row JSON
);
CREATE TABLE import_metadata (metadata JSON);

CREATE VIEW sample_comparisons AS
WITH recorded AS (
    SELECT *,
        try_cast(original_row->>'$.pdf.pa' AS BOOLEAN) AS reported_pdf_pa,
        try_cast(original_row->>'$.pdf.st' AS BOOLEAN) AS reported_pdf_st,
        try_cast(original_row->>'$.pdf.ql' AS BOOLEAN) AS reported_pdf_ql
    FROM sample_drugs
)
SELECT f.payer, f.state, f.plan_year, f.plan_id, d.*,
       pdf_tier <> json_tier AS tier_mismatch,
       pdf_pa <> json_pa AS pa_mismatch, pdf_st <> json_st AS st_mismatch,
       pdf_ql <> json_ql AS ql_mismatch,
       pdf_tier = json_tier AND pdf_pa = json_pa AND pdf_st = json_st
           AND pdf_ql = json_ql AS computed_match,
       list_filter([CASE WHEN pdf_tier <> json_tier THEN 'tier' END,
           CASE WHEN pdf_pa <> json_pa THEN 'pa' END,
           CASE WHEN pdf_st <> json_st THEN 'st' END,
           CASE WHEN pdf_ql <> json_ql THEN 'ql' END], x -> x IS NOT NULL)
           AS computed_mismatched_fields,
       list_filter([CASE WHEN pdf_tier <> json_tier THEN 'tier' END,
           CASE WHEN reported_pdf_pa <> json_pa THEN 'pa' END,
           CASE WHEN reported_pdf_st <> json_st THEN 'st' END,
           CASE WHEN reported_pdf_ql <> json_ql THEN 'ql' END], x -> x IS NOT NULL)
           AS stored_mismatched_fields,
       len(stored_mismatched_fields) = 0 AS stored_values_match,
       list_sort(stored_mismatched_fields) <>
           list_sort(CAST(supplied_mismatched_fields AS VARCHAR[]))
           AS field_label_disagreement
FROM recorded d JOIN sample_files f USING (filename);
CREATE VIEW sample_payer_stats AS
SELECT payer, state, plan_year, filename, count(*) AS sample_units,
       count(*) FILTER (WHERE supplied_group = 'matching_drugs') AS supplied_matching_n,
       count(*) FILTER (WHERE supplied_group = 'not_matching_drugs')
           AS supplied_nonmatching_n,
       count(*) FILTER (WHERE computed_match) AS computed_matching_n,
       count(*) FILTER (WHERE NOT computed_match) AS computed_nonmatching_n,
       count(*) FILTER (WHERE stored_values_match <> (supplied_group = 'matching_drugs'))
           AS group_label_disagreements,
       count(*) FILTER (WHERE computed_match IS NULL) AS comparison_unknown_n,
       count(*) FILTER (WHERE stored_values_match) AS stored_matching_n,
       count(*) FILTER (WHERE field_label_disagreement) AS field_label_disagreements,
       count(*) FILTER (WHERE pdf_pa IS NULL) AS pa_unknown_n,
       count(*) FILTER (WHERE pdf_st IS NULL) AS st_unknown_n,
       count(*) FILTER (WHERE pdf_ql IS NULL) AS ql_unknown_n,
       count(*) FILTER (WHERE tier_mismatch) AS tier_mismatch_n,
       count(*) FILTER (WHERE pa_mismatch) AS pa_mismatch_n,
       count(*) FILTER (WHERE st_mismatch) AS st_mismatch_n,
       count(*) FILTER (WHERE ql_mismatch) AS ql_mismatch_n
FROM sample_comparisons GROUP BY ALL;
CREATE VIEW supplied_population_stats AS
SELECT f.payer, f.state, f.plan_year, f.filename,
    s.summary->>'$.percentage_basis' AS percentage_basis,
    try_cast(s.summary->>'$.total_drugs_in_both_pdf_and_json' AS BIGINT)
        AS overlap_units,
    try_cast(s.summary->>'$.matching_count' AS BIGINT) AS supplied_matching_n,
    try_cast(s.summary->>'$.not_matching_count' AS BIGINT) AS supplied_nonmatching_n,
    try_cast(s.summary->>'$.pct_matching' AS DOUBLE) AS supplied_matching_pct,
    try_cast(s.summary->>'$.pct_not_matching' AS DOUBLE) AS supplied_nonmatching_pct,
    s.summary AS original_summary
FROM producer_summaries s JOIN sample_files f USING (filename);
