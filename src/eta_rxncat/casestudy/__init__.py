"""Catalyst-family case studies: the manifest, its checks and the comparison (v0.10.1).

This package never imports ``eta_rxncat.review``: the review bundle takes a comparison as a
plain mapping.
"""

from eta_rxncat.casestudy.check import CODES, Finding, check_case
from eta_rxncat.casestudy.compare import (
    CASE_COMPARISON_SCHEMA,
    CaseComparisonReport,
    CompareError,
    compare_case,
    write_comparison,
)
from eta_rxncat.casestudy.models import CaseError, CaseSpec, load_case

__all__ = [
    "CASE_COMPARISON_SCHEMA",
    "CODES",
    "CaseComparisonReport",
    "CaseError",
    "CaseSpec",
    "CompareError",
    "Finding",
    "check_case",
    "compare_case",
    "load_case",
    "write_comparison",
]
