-- SPDX-License-Identifier: Apache-2.0
CREATE TABLE plan_set (payer_id VARCHAR, formulary_id VARCHAR, plan_id VARCHAR, plan_year INTEGER);
CREATE TABLE tier_map (payer_id VARCHAR, formulary_id VARCHAR, source VARCHAR,
                       tier_raw VARCHAR, tier_rank INTEGER);
CREATE TABLE src_pdf (
    payer_id VARCHAR, rxnorm_id VARCHAR, source_doc_id VARCHAR, source_url VARCHAR,
    source_page INTEGER, source_version VARCHAR, source_sha256 VARCHAR, as_of_date DATE,
    pa BOOLEAN, st BOOLEAN, ql BOOLEAN, state VARCHAR, plan_year INTEGER,
    formulary_id VARCHAR, drug_name VARCHAR, covered BOOLEAN, tier_raw VARCHAR
);
CREATE TABLE src_json (
    payer_id VARCHAR, rxnorm_id VARCHAR, source_doc_id VARCHAR, source_url VARCHAR,
    source_page INTEGER, source_version VARCHAR, source_sha256 VARCHAR, as_of_date DATE,
    pa BOOLEAN, st BOOLEAN, ql BOOLEAN, state VARCHAR, plan_year INTEGER,
    plan_id VARCHAR, drug_name VARCHAR, covered BOOLEAN, tier_raw VARCHAR
);
CREATE TABLE src_policy (
    payer_id VARCHAR, rxnorm_id VARCHAR, source_doc_id VARCHAR, source_url VARCHAR,
    source_page INTEGER, source_version VARCHAR, source_sha256 VARCHAR, as_of_date DATE,
    pa BOOLEAN, st BOOLEAN, ql BOOLEAN, plan_year INTEGER, formulary_id VARCHAR,
    drug_name VARCHAR, policy_id VARCHAR, policy_title VARCHAR
);
CREATE TABLE run_options (policy_missing_as_mismatch BOOLEAN);
