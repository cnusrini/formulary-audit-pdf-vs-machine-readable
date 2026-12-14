# SPDX-License-Identifier: Apache-2.0
"""Generate invented demo records with manually specified expected outcomes.

This script never imports the audit engine. Expected labels are a separate oracle.
It does not generate the future, hand-verified research fixture.
"""

import csv
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "examples" / "synthetic"
SOURCE = [
    "payer_id",
    "rxnorm_id",
    "source_doc_id",
    "source_url",
    "source_page",
    "source_version",
    "source_sha256",
    "as_of_date",
    "pa",
    "st",
    "ql",
]
COLUMNS = {
    "src_pdf": SOURCE + ["state", "plan_year", "formulary_id", "drug_name", "covered", "tier_raw"],
    "src_json": SOURCE + ["state", "plan_year", "plan_id", "drug_name", "covered", "tier_raw"],
    "src_policy": SOURCE + ["plan_year", "formulary_id", "drug_name", "policy_id", "policy_title"],
    "plan_set": ["payer_id", "formulary_id", "plan_id", "plan_year"],
    "tier_map": ["payer_id", "formulary_id", "source", "tier_raw", "tier_rank"],
    "expected_outcomes": [
        "payer_id",
        "formulary_id",
        "rxnorm_id",
        "primary_outcome",
        "matched",
        "o_coverage",
        "o_tier",
        "o_pa",
        "o_st",
        "o_ql",
    ],
}


def generate() -> None:
    tables: dict[str, list[dict[str, object]]] = {key: [] for key in COLUMNS}
    for payer, year in [("bsw_tx", 2026), ("harbor_tx", 2027), ("avmed_std_fl", 2027)]:
        formulary, plan = f"{payer}-SYNTHETIC", f"{payer}-FAKE-PLAN"
        tables["plan_set"].append(
            dict(payer_id=payer, formulary_id=formulary, plan_id=plan, plan_year=year)
        )
        for source in ["pdf", "json"]:
            for rank in [1, 2]:
                tables["tier_map"].append(
                    dict(
                        payer_id=payer,
                        formulary_id=formulary,
                        source=source,
                        tier_raw=str(rank),
                        tier_rank=rank,
                    )
                )
        for number in range(1, 14):
            rxnorm = str(1000 + number)
            common: dict[str, object] = dict(
                payer_id=payer,
                rxnorm_id=rxnorm,
                drug_name=f"INVENTED DRUG {number}",
                source_doc_id="SYNTHETIC-ONLY",
                source_url="https://example.invalid/synthetic",
                source_page=1,
                source_version="invented-v1",
                source_sha256=None,
                as_of_date="2026-12-13",
                plan_year=year,
                pa=False,
                st=False,
                ql=False,
            )
            pdf = {
                **common,
                "state": "FL" if payer == "avmed_std_fl" else "TX",
                "formulary_id": formulary,
                "covered": True,
                "tier_raw": "1",
            }
            js = {
                **common,
                "state": "FL" if payer == "avmed_std_fl" else "TX",
                "plan_id": plan,
                "covered": True,
                "tier_raw": "1",
            }
            pol = {
                **common,
                "formulary_id": None,
                "policy_id": f"FAKE-{number}",
                "policy_title": "Invented policy",
                "pa": None,
                "st": None,
                "ql": None,
            }
            primary, matched = "MATCH_POLICY_NA", True
            outcomes = ["AGREE", "AGREE", "AGREE_POLICY_NA", "AGREE_POLICY_NA", "AGREE"]
            has_policy = False
            if number == 1:
                pdf["pa"] = js["pa"] = pol["pa"] = True
                pol["st"] = False
                has_policy = True
                primary = "MATCH_ALL3"
                outcomes[2:4] = ["AGREE_ALL3", "AGREE_ALL3"]
            elif number == 3:
                pdf["pa"] = js["pa"] = True
                primary, outcomes[2] = "MATCH_POLICY_MISSING", "AGREE_POLICY_MISSING"
            elif number in [4, 5, 6]:
                has_policy, matched = True, False
                pol["pa"] = True
                pdf["pa"] = number == 4
                js["pa"] = number == 5
                primary = {4: "JSON_NE_POLICY", 5: "PDF_NE_POLICY", 6: "PDF_JSON_NE_POLICY"}[number]
                outcomes[2] = primary
            elif number == 7:
                js["tier_raw"] = "2"
                primary, matched, outcomes[1] = "PDF_NE_JSON", False, "PDF_NE_JSON"
            elif number in [8, 9, 10]:
                primary = {8: "MISSING_IN_PDF", 9: "MISSING_IN_JSON", 10: "NOT_COVERED_BOTH"}[
                    number
                ]
                matched = None if number == 10 else False
                outcomes = ["MISSING_VALUE"] * 5
                if number == 10:
                    pdf["covered"] = False
            elif number == 11:
                pdf["pa"] = None
                primary, matched, outcomes[2] = "MISSING_VALUE", False, "MISSING_VALUE"
            elif number == 12:
                for row in [pdf, js]:
                    row.update(covered=False, tier_raw=None, pa=None, st=None, ql=None)
                primary, matched = "NOT_COVERED_BOTH", None
                outcomes = [
                    "AGREE",
                    "MISSING_VALUE",
                    "MISSING_VALUE",
                    "MISSING_VALUE",
                    "MISSING_VALUE",
                ]
            elif number == 13:
                pdf["pa"] = js["pa"] = pol["pa"] = True
                has_policy = True
                tables["src_policy"].append({**pol, "policy_id": "FAKE-CONFLICT", "pa": False})
                primary, matched, outcomes[2] = "MISSING_VALUE", False, "MISSING_VALUE"
            if number != 8:
                tables["src_pdf"].append(pdf)
            if number not in [9, 10]:
                tables["src_json"].append(js)
            if has_policy:
                tables["src_policy"].append(pol)
            tables["expected_outcomes"].append(
                dict(
                    zip(
                        COLUMNS["expected_outcomes"],
                        [payer, formulary, rxnorm, primary, matched, *outcomes],
                        strict=True,
                    )
                )
            )
        tables["src_pdf"].append({**pdf, "rxnorm_id": None, "drug_name": "UNMAPPED INVENTED DRUG"})
        tables["src_policy"].append({**pol, "rxnorm_id": "9999", "policy_id": "FAKE-POLICY-ONLY"})
    DEST.mkdir(parents=True, exist_ok=True)
    for name, rows in tables.items():
        with (DEST / f"{name}.csv").open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=COLUMNS[name], lineterminator="\n")
            writer.writeheader()
            writer.writerows(
                {k: str(v).lower() if isinstance(v, bool) else v for k, v in row.items()}
                for row in rows
            )
    packaged = ROOT / "src/formulary_audit/demo"
    packaged.mkdir(parents=True, exist_ok=True)
    for source in DEST.iterdir():
        if source.is_file():
            shutil.copyfile(source, packaged / source.name)
    shutil.copyfile(ROOT / "data/LICENSE.txt", packaged / "LICENSE.txt")


if __name__ == "__main__":
    generate()
