# SPDX-License-Identifier: Apache-2.0
"""Relational validation performed before any comparison."""

from collections import defaultdict
from typing import Any
from urllib.parse import urlsplit

from formulary_audit.io.loaders import InputError, Tables


def validate_tables(tables: Tables, *, require_provenance: bool = False) -> None:
    if require_provenance:
        for table in ("src_pdf", "src_json", "src_policy"):
            for index, row in enumerate(tables[table], 1):
                required = ["source_url", "source_sha256", "source_version"]
                if table != "src_json":
                    required.append("source_page")
                missing = [key for key in required if not row.get(key)]
                url = urlsplit(row.get("source_url") or "")
                if missing or url.scheme not in {"http", "https"} or not url.netloc:
                    raise InputError(
                        f"{table}: row {index}: required provenance missing/invalid: "
                        f"{missing or ['source_url']}"
                    )

    years: dict[str, set[int]] = defaultdict(set)
    for table in ("src_pdf", "src_json", "src_policy", "plan_set"):
        for row in tables[table]:
            if row["plan_year"] is not None:
                years[row["payer_id"]].add(row["plan_year"])
    for payer, values in years.items():
        if len(values) > 1:
            raise InputError(f"{payer}: mixed plan years: {sorted(values)}")

    def unique(table: str, keys: tuple[str, ...]) -> None:
        seen: set[tuple[Any, ...]] = set()
        for row in tables[table]:
            key = tuple(row[k] for k in keys)
            if key in seen:
                raise InputError(f"{table}: duplicate key {key}")
            seen.add(key)

    unique("plan_set", ("payer_id", "formulary_id", "plan_id"))
    unique("tier_map", ("payer_id", "formulary_id", "source", "tier_raw"))
    plans: dict[tuple[str, str, int], set[str]] = defaultdict(set)
    formularies: set[tuple[str, str]] = set()
    for row in tables["plan_set"]:
        plans[(row["payer_id"], row["plan_id"], row["plan_year"])].add(row["formulary_id"])
        formularies.add((row["payer_id"], row["formulary_id"]))
    tiers = {
        (r["payer_id"], r["formulary_id"], r["source"], r["tier_raw"]) for r in tables["tier_map"]
    }
    for source in ("pdf", "json"):
        for row in tables[f"src_{source}"]:
            payer = row["payer_id"]
            if source == "json":
                mapped = plans.get((payer, row["plan_id"], row["plan_year"]))
                if not mapped:
                    raise InputError(f"src_json: plan_set does not cover {payer}/{row['plan_id']}")
            else:
                mapped = {row["formulary_id"]}
            for formulary in mapped:
                if (payer, formulary) not in formularies:
                    raise InputError(
                        f"src_pdf: formulary absent from plan_set: {payer}/{formulary}"
                    )
                if (
                    row["tier_raw"] is not None
                    and (payer, formulary, source, row["tier_raw"]) not in tiers
                ):
                    raise InputError(
                        f"tier_map: unmapped {source} tier {payer}/{formulary}/{row['tier_raw']}"
                    )
    for row in tables["src_policy"]:
        if row["formulary_id"] and (row["payer_id"], row["formulary_id"]) not in formularies:
            raise InputError(f"src_policy: unknown formulary {row['formulary_id']}")
