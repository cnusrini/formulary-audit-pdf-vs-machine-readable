# SPDX-License-Identifier: Apache-2.0
"""Versioned result vocabulary. Rule changes require a version bump."""

from enum import StrEnum

__version__ = "0.1.0"
SCHEMA_VERSION = "1.0.0"
RULES_VERSION = "1.0.0"
FIELDS = ("coverage", "tier", "pa", "st", "ql")


class Outcome(StrEnum):
    NOT_COVERED_BOTH = "NOT_COVERED_BOTH"
    MISSING_IN_PDF = "MISSING_IN_PDF"
    MISSING_IN_JSON = "MISSING_IN_JSON"
    PDF_NE_JSON = "PDF_NE_JSON"
    JSON_NE_POLICY = "JSON_NE_POLICY"
    PDF_NE_POLICY = "PDF_NE_POLICY"
    PDF_JSON_NE_POLICY = "PDF_JSON_NE_POLICY"
    MISSING_VALUE = "MISSING_VALUE"
    MATCH_ALL3 = "MATCH_ALL3"
    MATCH_POLICY_MISSING = "MATCH_POLICY_MISSING"
    MATCH_POLICY_NA = "MATCH_POLICY_NA"
