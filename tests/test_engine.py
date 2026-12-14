# SPDX-License-Identifier: Apache-2.0
import itertools
import json
from importlib.resources import files

import duckdb
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from formulary_audit import Audit
from formulary_audit.fixture import compare_fixture
from formulary_audit.io.loaders import InputError
from tests.conftest import ROOT, read_rows, write_rows


@pytest.fixture(scope="module")
def macros():
    con = duckdb.connect()
    sql = files("formulary_audit.engine").joinpath("sql/20_match.sql").read_text()
    con.execute(sql.split("CREATE VIEW pdf_f")[0])
    yield con
    con.close()


@pytest.mark.parametrize("f,j", list(itertools.product([True, False, None], repeat=2)))
def test_cmp2_truth_table(macros, f, j):
    expected = "MISSING_VALUE" if f is None or j is None else "AGREE" if f == j else "PDF_NE_JSON"
    assert macros.execute("SELECT cmp2(?, ?)", [f, j]).fetchone()[0] == expected


@pytest.mark.parametrize(
    "f,j,p,has_policy,conflict",
    list(
        itertools.product(
            [True, False, None],
            [True, False, None],
            [True, False, None],
            [True, False],
            [True, False],
        )
    ),
)
def test_cmp3_truth_table(macros, f, j, p, has_policy, conflict):
    if f is None or j is None or conflict:
        expected = "MISSING_VALUE"
    elif not has_policy:
        expected = "PDF_NE_JSON" if f != j else "AGREE_POLICY_MISSING" if f else "AGREE_POLICY_NA"
    elif p is None:
        expected = "AGREE_POLICY_NA" if f == j else "PDF_NE_JSON"
    elif f == j == p:
        expected = "AGREE_ALL3"
    elif f == j:
        expected = "PDF_JSON_NE_POLICY"
    elif f == p:
        expected = "JSON_NE_POLICY"
    else:
        expected = "PDF_NE_POLICY"
    actual = macros.execute("SELECT cmp3(?,?,?,?,?)", [f, j, p, has_policy, conflict]).fetchone()[0]
    assert actual == expected


def test_demo_and_statistics(export):
    with Audit.from_dir(export) as audit:
        result = compare_fixture(audit, export / "expected_outcomes.csv")
        assert result["passed"], result["differences"]
        assert result["expected_units"] == 39
        assert set(audit.units().primary_outcome) == {
            "MATCH_ALL3",
            "MATCH_POLICY_NA",
            "MATCH_POLICY_MISSING",
            "PDF_NE_JSON",
            "JSON_NE_POLICY",
            "PDF_NE_POLICY",
            "PDF_JSON_NE_POLICY",
            "MISSING_IN_PDF",
            "MISSING_IN_JSON",
            "NOT_COVERED_BOTH",
            "MISSING_VALUE",
        }
        for row in audit.records("payer_stats"):
            assert row["total_units"] == 11
            assert row["matched_n"] == 3
            assert row["not_matched_n"] == 8
            assert row["matched_pct"] == 27.3
            assert row["not_covered_both_n"] == 2
            assert row["policy_missing_n"] == 1
        assert len(audit.records("load_exclusions")) == 3
        assert len(audit.explain("avmed_std_fl", "1004")) == 1
        assert audit.explain("avmed_std_fl", "9999") == []
        assert len(audit.payer_stats()) == 3
        with pytest.raises(ValueError, match="Unknown result"):
            audit.records("src_pdf; drop table src_pdf")


def test_strict_policy_and_payer_selection(export):
    with Audit.from_dir(export, policy_missing_as_mismatch=True, payers=["avmed_std_fl"]) as audit:
        assert len(audit.units()) == 13
        assert audit.records("payer_stats")[0]["matched_n"] == 2
        result = compare_fixture(audit, export / "expected_outcomes.csv")
        assert not result["passed"]
    for payers in ([], ["unknown"]):
        with pytest.raises(InputError, match="selection"):
            Audit.from_dir(export, payers=payers)


def test_file_database(export, tmp_path):
    path = tmp_path / "audit.duckdb"
    with Audit.from_dir(export, db=path) as audit:
        meta = audit.metadata
    with duckdb.connect(str(path), read_only=True) as con:
        assert con.sql("SELECT count(*) FROM unit_result").fetchone()[0] == 39
        assert json.loads(con.sql("SELECT metadata_json FROM run_metadata").fetchone()[0]) == meta
    with pytest.raises(InputError, match="already exists"):
        Audit.from_dir(export, db=path)


def test_json_conflict_unknown_and_plan_absence(export):
    plans = read_rows(export, "plan_set")
    plans.append({**plans[0], "plan_id": "bsw_tx-SECOND"})
    write_rows(export, "plan_set", plans)
    rows = read_rows(export, "src_json")
    second = [{**r, "plan_id": "bsw_tx-SECOND"} for r in rows if r["payer_id"] == "bsw_tx"]
    for r in second:
        if r["rxnorm_id"] == "1001":
            r["covered"] = "false"
        if r["rxnorm_id"] == "1002":
            r["st"] = ""
    second = [r for r in second if r["rxnorm_id"] != "1003"]
    write_rows(export, "src_json", rows + second)
    with Audit.from_dir(export) as audit:
        units = {
            r["rxnorm_id"]: r for r in audit.records("unit_result") if r["payer_id"] == "bsw_tx"
        }
        assert units["1001"]["json_internal_conflict"]
        assert units["1001"]["o_coverage"] == "MISSING_VALUE"
        assert units["1002"]["o_st"] == "MISSING_VALUE"
        assert units["1003"]["json_incomplete_plans"]
        assert units["1003"]["primary_outcome"] == "MISSING_VALUE"


def test_pdf_duplicates_and_scoped_policy(export):
    rows = read_rows(export, "src_pdf")
    target = next(r for r in rows if r["payer_id"] == "bsw_tx" and r["rxnorm_id"] == "1002")
    write_rows(export, "src_pdf", rows + [{**target, "pa": "true"}])
    policies = read_rows(export, "src_policy")
    policies.append(
        {**policies[0], "rxnorm_id": "1002", "pa": "true", "formulary_id": "bsw_tx-SYNTHETIC"}
    )
    write_rows(export, "src_policy", policies)
    with Audit.from_dir(export) as audit:
        row = audit.explain("bsw_tx", "1002")[0]
        assert row["unit"]["pdf_internal_conflict"]
        assert row["unit"]["primary_outcome"] == "MISSING_VALUE"
        assert len(row["evidence"]["src_pdf"]) == 2


def test_zero_denominator(export):
    for table in ["src_pdf", "src_json"]:
        write_rows(export, table, [r for r in read_rows(export, table) if r["rxnorm_id"] == "1012"])
    with Audit.from_dir(export) as audit:
        for row in audit.records("payer_stats"):
            assert row["total_units"] == 0
            assert row["matched_pct"] is None
        assert audit.records("payer_field_mismatches") == []


@settings(max_examples=5, deadline=None)
@given(st.permutations([0, 1, 2, 3]))
def test_row_order_invariance(order):
    # Reorder normalized records through DuckDB without changing any source values.
    with Audit.from_dir(ROOT / "examples/synthetic") as audit:
        before = audit.records("unit_result")
        for name in ["src_pdf", "src_json", "src_policy"]:
            audit.con.execute(
                f"CREATE TEMP TABLE reordered AS SELECT * FROM {name} "
                f"ORDER BY hash(rxnorm_id, {order[0]}, {order[1]})"
            )
            audit.con.execute(f"DELETE FROM {name}")
            audit.con.execute(f"INSERT INTO {name} SELECT * FROM reordered")
            audit.con.execute("DROP TABLE reordered")
        assert audit.records("unit_result") == before
