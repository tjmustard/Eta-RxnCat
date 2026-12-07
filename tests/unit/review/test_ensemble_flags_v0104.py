"""The page's ensemble records and flags (v0.10.4 slice 05, R17, R18, RT-10).

Flags are derived from the coverage record by the export; a record without coverage has none.
"""

from types import SimpleNamespace
from typing import Any

import pytest

from eta_rxncat.core.selectivity_models import TSCoverage
from eta_rxncat.review.export import _case_row, _coverage, _ensemble_flags, _window


def cover(**given: Any) -> TSCoverage:
    """A coverage record: a healthy one unless ``given`` changes it."""
    data: dict[str, Any] = {
        "crest_conformers": 30,
        "distinct_starts": 8,
        "starts_searched": 8,
        "max_research_reached_bool": False,
        "members_kept": 4,
        "members_in_window": 4,
        "lowest_is_seed_bool": False,
        **given,
    }
    return TSCoverage.model_validate(data)


def flags(coverage: TSCoverage | None) -> list[str]:
    """The flags of a stand-in ensemble holding ``coverage``."""
    return list(_ensemble_flags(SimpleNamespace(coverage=coverage)))  # type: ignore[arg-type]


def test_a_healthy_ensemble_raises_no_flag() -> None:
    """No condition met, no flag."""
    assert flags(cover()) == []


@pytest.mark.parametrize(
    "given, flag",
    [
        ({"members_kept": 1, "members_in_window": 1}, "kept_members_le_1"),
        ({"members_kept": 0, "members_in_window": 0}, "kept_members_le_1"),
        (
            {"excluded_by_reason": {"identity_changed:h_count_differs": 5}},
            "identity_loss_over_half",
        ),
        ({"max_research_reached_bool": True}, "max_research_reached"),
    ],
)
def test_each_flag_is_raised_by_its_condition(given: dict[str, Any], flag: str) -> None:
    """Mutation: each condition removed makes its row fail."""
    assert flags(cover(**given)) == [flag]


def test_exactly_half_lost_to_identity_is_not_flagged() -> None:
    """More than half, not half: 4 of 8."""
    assert flags(cover(excluded_by_reason={"identity_changed:h_count_differs": 4})) == []


def test_a_record_without_coverage_has_no_flag_and_no_page_block() -> None:
    """Default-off: nothing derived from nothing."""
    ensemble = SimpleNamespace(coverage=None, window=None)
    assert flags(None) == []
    assert _coverage(ensemble) is None and _window(ensemble) is None  # type: ignore[arg-type]


def test_the_case_row_flag_needs_the_value_the_shipped_value_and_the_margin() -> None:
    """``value_moved_over_margin`` only when all three are given and the move exceeds the margin."""
    base = {"id": "K1e", "eta_value_kcal_mol": 20.0}
    moved = _case_row({**base, "shipped_eta_value_kcal_mol": 17.0, "margin_kcal_mol": 1.5})
    assert moved["flags"] == ["value_moved_over_margin"]
    within = _case_row({**base, "shipped_eta_value_kcal_mol": 19.0, "margin_kcal_mol": 1.5})
    assert "flags" not in within
    assert "flags" not in _case_row({**base, "shipped_eta_value_kcal_mol": 17.0})
    assert "flags" not in _case_row(base)
