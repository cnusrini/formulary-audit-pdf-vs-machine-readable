# SPDX-License-Identifier: Apache-2.0
"""Canonical row models; JSON Schemas are generated from these classes."""

from datetime import date
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StrictBool, field_validator

NonEmpty = Annotated[str, Field(min_length=1, pattern=r".*\S.*")]
RxCUI = Annotated[str, Field(pattern=r"^[0-9]+$")]
Year = Annotated[int, Field(ge=2000, le=2100)]


class Row(BaseModel):
    model_config = ConfigDict(extra="ignore", str_strip_whitespace=True)

    @field_validator("source_page", "plan_year", "tier_rank", mode="before", check_fields=False)
    @classmethod
    def integral_number(cls, value: object) -> object:
        if isinstance(value, bool):
            raise ValueError("integer fields cannot be booleans")
        return value


class Source(Row):
    payer_id: NonEmpty
    rxnorm_id: RxCUI | None = None
    source_doc_id: NonEmpty
    source_url: str | None = None
    source_page: Annotated[int, Field(ge=1)] | None = None
    source_version: str | None = None
    source_sha256: Annotated[str, Field(pattern=r"^[a-fA-F0-9]{64}$")] | None = None
    as_of_date: date
    pa: StrictBool | None = None
    st: StrictBool | None = None
    ql: StrictBool | None = None


class PDF(Source):
    state: Annotated[str, Field(pattern=r"^[A-Z]{2}$")] | None = None
    plan_year: Year
    formulary_id: NonEmpty
    drug_name: NonEmpty
    covered: StrictBool
    tier_raw: str | None = None


class JSON(Source):
    state: Annotated[str, Field(pattern=r"^[A-Z]{2}$")] | None = None
    plan_year: Year
    plan_id: NonEmpty
    drug_name: str | None = None
    covered: StrictBool
    tier_raw: str | None = None


class Policy(Source):
    plan_year: Year | None = None
    formulary_id: NonEmpty | None = None
    drug_name: NonEmpty
    policy_id: NonEmpty
    policy_title: str | None = None


class PlanSet(Row):
    payer_id: NonEmpty
    formulary_id: NonEmpty
    plan_id: NonEmpty
    plan_year: Year


class TierMap(Row):
    payer_id: NonEmpty
    formulary_id: NonEmpty
    source: Literal["pdf", "json"]
    tier_raw: NonEmpty
    tier_rank: Annotated[int, Field(ge=1)]


MODELS: dict[str, type[BaseModel]] = {
    "src_pdf": PDF,
    "src_json": JSON,
    "src_policy": Policy,
    "plan_set": PlanSet,
    "tier_map": TierMap,
}
