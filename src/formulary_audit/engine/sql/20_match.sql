-- SPDX-License-Identifier: Apache-2.0
-- consensus rejects conflicting values AND mixed known/unknown values.
CREATE MACRO consensus(v) AS CASE WHEN count(v) = count(*) AND count(DISTINCT v) = 1
                                 THEN min(v) END;
CREATE MACRO cmp2(f, j) AS
    CASE WHEN f IS NULL OR j IS NULL THEN 'MISSING_VALUE'
         WHEN f = j THEN 'AGREE' ELSE 'PDF_NE_JSON' END;
CREATE MACRO cmp3(f, j, p, has_pol, conflict) AS
    CASE WHEN f IS NULL OR j IS NULL OR conflict THEN 'MISSING_VALUE'
         WHEN NOT has_pol AND f <> j THEN 'PDF_NE_JSON'
         WHEN NOT has_pol AND f THEN 'AGREE_POLICY_MISSING'
         WHEN NOT has_pol THEN 'AGREE_POLICY_NA'
         WHEN p IS NULL THEN CASE WHEN f = j THEN 'AGREE_POLICY_NA' ELSE 'PDF_NE_JSON' END
         WHEN f = j AND j = p THEN 'AGREE_ALL3'
         WHEN f = j THEN 'PDF_JSON_NE_POLICY'
         WHEN f = p THEN 'JSON_NE_POLICY' ELSE 'PDF_NE_POLICY' END;

CREATE VIEW pdf_f AS
SELECT s.payer_id, s.formulary_id, s.rxnorm_id, min(s.drug_name) AS drug_name,
       consensus(s.covered) AS covered, consensus(t.tier_rank) AS tier_rank,
       consensus(s.pa) AS pa, consensus(s.st) AS st, consensus(s.ql) AS ql,
       count(*) AS n_rows,
       (count(DISTINCT s.covered) > 1 OR count(DISTINCT t.tier_rank) > 1
        OR count(DISTINCT s.pa) > 1 OR count(DISTINCT s.st) > 1
        OR count(DISTINCT s.ql) > 1) AS pdf_internal_conflict
FROM src_pdf s LEFT JOIN tier_map t
  ON t.payer_id = s.payer_id AND t.formulary_id = s.formulary_id
 AND t.source = 'pdf' AND t.tier_raw = s.tier_raw
WHERE s.rxnorm_id IS NOT NULL GROUP BY s.payer_id, s.formulary_id, s.rxnorm_id;

CREATE VIEW json_f AS
WITH collapsed AS (
    SELECT ps.payer_id, ps.formulary_id, s.rxnorm_id, min(s.drug_name) AS drug_name,
           consensus(s.covered) AS covered, consensus(t.tier_rank) AS tier_rank,
           consensus(s.pa) AS pa, consensus(s.st) AS st, consensus(s.ql) AS ql,
           count(DISTINCT s.plan_id) AS n_plans,
           (count(DISTINCT s.covered) > 1 OR count(DISTINCT t.tier_rank) > 1
            OR count(DISTINCT s.pa) > 1 OR count(DISTINCT s.st) > 1
            OR count(DISTINCT s.ql) > 1) AS json_internal_conflict
    FROM src_json s JOIN plan_set ps
      ON ps.payer_id = s.payer_id AND ps.plan_id = s.plan_id AND ps.plan_year = s.plan_year
    LEFT JOIN tier_map t
      ON t.payer_id = ps.payer_id AND t.formulary_id = ps.formulary_id
     AND t.source = 'json' AND t.tier_raw = s.tier_raw
    WHERE s.rxnorm_id IS NOT NULL GROUP BY ps.payer_id, ps.formulary_id, s.rxnorm_id
), expected AS (
    SELECT payer_id, formulary_id, count(*) AS expected_plans FROM plan_set GROUP BY ALL
)
SELECT c.*, e.expected_plans, c.n_plans <> e.expected_plans AS json_incomplete_plans
FROM collapsed c JOIN expected e USING (payer_id, formulary_id);

-- Null policy fields mean "not addressed"; only explicit values can conflict.
CREATE VIEW policy_f AS
SELECT f.payer_id, f.formulary_id, p.rxnorm_id,
       CASE WHEN count(DISTINCT p.pa) = 1 THEN bool_or(p.pa) END AS pa,
       CASE WHEN count(DISTINCT p.st) = 1 THEN bool_or(p.st) END AS st,
       count(DISTINCT p.pa) > 1 AS pa_conflict,
       count(DISTINCT p.st) > 1 AS st_conflict
FROM src_policy p JOIN (SELECT DISTINCT payer_id, formulary_id FROM plan_set) f
  ON f.payer_id = p.payer_id AND (p.formulary_id IS NULL OR p.formulary_id = f.formulary_id)
WHERE p.rxnorm_id IS NOT NULL GROUP BY f.payer_id, f.formulary_id, p.rxnorm_id;

CREATE VIEW unit_fields AS
SELECT coalesce(f.payer_id, j.payer_id) AS payer_id,
       coalesce(f.formulary_id, j.formulary_id) AS formulary_id,
       coalesce(f.rxnorm_id, j.rxnorm_id) AS rxnorm_id,
       coalesce(f.drug_name, j.drug_name) AS drug_name,
       f.rxnorm_id IS NOT NULL AS in_pdf, j.rxnorm_id IS NOT NULL AS in_json,
       f.covered AS pdf_covered, j.covered AS json_covered,
       f.tier_rank AS pdf_tier_rank, j.tier_rank AS json_tier_rank,
       f.pa AS pdf_pa, j.pa AS json_pa, p.pa AS policy_pa,
       f.st AS pdf_st, j.st AS json_st, p.st AS policy_st,
       f.ql AS pdf_ql, j.ql AS json_ql,
       p.rxnorm_id IS NOT NULL AS has_policy,
       coalesce(f.pdf_internal_conflict, false) AS pdf_internal_conflict,
       coalesce(j.json_internal_conflict, false) AS json_internal_conflict,
       coalesce(j.json_incomplete_plans, false) AS json_incomplete_plans,
       coalesce(p.pa_conflict OR p.st_conflict, false) AS policy_internal_conflict,
       CASE WHEN j.json_incomplete_plans THEN 'MISSING_VALUE'
            ELSE cmp2(f.covered, j.covered) END AS o_coverage,
       CASE WHEN j.json_incomplete_plans THEN 'MISSING_VALUE'
            ELSE cmp2(f.tier_rank, j.tier_rank) END AS o_tier,
       CASE WHEN j.json_incomplete_plans THEN 'MISSING_VALUE'
            ELSE cmp3(f.pa, j.pa, p.pa, p.rxnorm_id IS NOT NULL,
                      coalesce(p.pa_conflict, false)) END AS o_pa,
       CASE WHEN j.json_incomplete_plans THEN 'MISSING_VALUE'
            ELSE cmp3(f.st, j.st, p.st, p.rxnorm_id IS NOT NULL,
                      coalesce(p.st_conflict, false)) END AS o_st,
       CASE WHEN j.json_incomplete_plans THEN 'MISSING_VALUE'
            ELSE cmp2(f.ql, j.ql) END AS o_ql
FROM pdf_f f FULL OUTER JOIN json_f j USING (payer_id, formulary_id, rxnorm_id)
LEFT JOIN policy_f p
  ON p.payer_id = coalesce(f.payer_id, j.payer_id)
 AND p.formulary_id = coalesce(f.formulary_id, j.formulary_id)
 AND p.rxnorm_id = coalesce(f.rxnorm_id, j.rxnorm_id);

CREATE VIEW unit_outcome AS
SELECT *,
       o_pa = 'AGREE_POLICY_MISSING' OR o_st = 'AGREE_POLICY_MISSING' AS policy_missing,
       CASE
       WHEN NOT json_incomplete_plans AND
            ((pdf_covered = false AND json_covered = false)
             OR (NOT in_json AND pdf_covered = false)
             OR (NOT in_pdf AND json_covered = false)) THEN 'NOT_COVERED_BOTH'
       WHEN NOT in_pdf THEN 'MISSING_IN_PDF'
       WHEN NOT in_json THEN 'MISSING_IN_JSON'
       WHEN list_contains([o_coverage, o_tier, o_pa, o_st, o_ql], 'PDF_NE_JSON') THEN 'PDF_NE_JSON'
       WHEN list_contains([o_pa, o_st], 'JSON_NE_POLICY') THEN 'JSON_NE_POLICY'
       WHEN list_contains([o_pa, o_st], 'PDF_NE_POLICY') THEN 'PDF_NE_POLICY'
       WHEN list_contains([o_pa, o_st], 'PDF_JSON_NE_POLICY') THEN 'PDF_JSON_NE_POLICY'
       WHEN list_contains([o_coverage, o_tier, o_pa, o_st, o_ql], 'MISSING_VALUE') THEN 'MISSING_VALUE'
       WHEN list_contains([o_pa, o_st], 'AGREE_POLICY_MISSING') THEN 'MATCH_POLICY_MISSING'
       WHEN list_contains([o_pa, o_st], 'AGREE_ALL3') THEN 'MATCH_ALL3'
       ELSE 'MATCH_POLICY_NA' END AS primary_outcome
FROM unit_fields;

CREATE VIEW unit_result AS
SELECT u.*, ps.plan_year,
       CASE WHEN primary_outcome = 'NOT_COVERED_BOTH' THEN NULL
            WHEN primary_outcome = 'MATCH_POLICY_MISSING' AND opts.policy_missing_as_mismatch
                 THEN false ELSE starts_with(primary_outcome, 'MATCH') END AS matched
FROM unit_outcome u JOIN (SELECT DISTINCT payer_id, formulary_id, plan_year FROM plan_set) ps
USING (payer_id, formulary_id) CROSS JOIN run_options opts;
