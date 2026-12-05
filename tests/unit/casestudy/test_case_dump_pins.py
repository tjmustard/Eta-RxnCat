"""The released cases keep their bytes (v0.10.3, slice 02, R8).

The values were computed at ``8ddb82c``, before the metal contract fields existed. The rest of R8
is pinned elsewhere: every committed plan's ``plan_sha256`` and record re-dump in
``tests/unit/test_dump_stability.py``, and the committed v0.10.1 ``case_comparison.json`` in
``test_node_energy_compare.py``.
"""

import hashlib
from pathlib import Path

import pytest

from eta_rxncat.casestudy import check_case, load_case
from eta_rxncat.orchestrator.scheduler import canonical_json

CASES = Path(__file__).resolve().parents[2] / "e2e" / "data" / "cases"

CASE_DUMP_SHA256 = {
    "cpa-aza-cope-falcone2021": "b7fc5c1108b82b9fd513f264c2877b1312bbf088283f434369c9d7f5358036b8",
    "nhc-michael-wang2020": "c104a6dacf56f6144316df05629566ddd78b31317a63f199ba19d0fc3a995d66",
    "ru-metathesis-martinez2022": "9702ed63aaef8be7c9f0b581ba7cb67d2b9fb73c6ff7d118adad039123724991",  # noqa: E501
}
"""The sha256 of each released case's ``load_case`` dump."""


def test_every_released_case_is_pinned() -> None:
    """A case added under ``tests/e2e/data/cases`` must be pinned here."""
    assert sorted(p.parent.name for p in CASES.glob("*/case.yaml")) == sorted(CASE_DUMP_SHA256)


@pytest.mark.parametrize("name", sorted(CASE_DUMP_SHA256))
def test_a_released_case_keeps_its_dump(name: str) -> None:
    """The loaded manifest dumps as it did before this slice."""
    spec = load_case(CASES / name / "case.yaml")
    dump = canonical_json(spec.model_dump(mode="json", by_alias=True))
    assert hashlib.sha256(dump).hexdigest() == CASE_DUMP_SHA256[name]


@pytest.mark.parametrize("name", sorted(CASE_DUMP_SHA256))
def test_a_released_case_still_checks_clean(name: str) -> None:
    """``case check`` finds nothing on the committed cases."""
    assert check_case(CASES / name / "case.yaml") == []
