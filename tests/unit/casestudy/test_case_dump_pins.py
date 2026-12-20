"""The released cases keep their bytes (v0.10.3, slice 02, R8).

The values were computed at ``8ddb82c``, before the metal contract fields existed. The rest of R8
is pinned elsewhere: every committed plan's ``plan_sha256`` and record re-dump in
``tests/unit/test_dump_stability.py``, and the committed v0.10.1 ``case_comparison.json`` in
``test_node_energy_compare.py``.

The NHC value moved once, in v0.10.4 slice 02 (pre-ruled): the case gained the plan ``uma-gate``
(``plans/uma.gate.plan.yaml``, role ``tutorial``), the shipped plan ``uma`` became ``superseded``,
and the three ``uma`` comparison rows read ``uma-gate``. The old value was
``c104a6dacf56f6144316df05629566ddd78b31317a63f199ba19d0fc3a995d66``.

All three moved again in v0.10.4 slice 05 (pre-ruled, R19/R20): each case gained the plan
``uma-ens`` (role ``ensemble``) and the mirrored ``K..e`` rows. Old values: Ru
``f89bbfd1da09d58578a7ee0c0386f00997bc244855e92454048ede95e253deb9``, CPA
``b7fc5c1108b82b9fd513f264c2877b1312bbf088283f434369c9d7f5358036b8`` and NHC
``ea35946d9f3f699f376b6604297e2ea3a5e03b442893755455ff756e1de34765``.
"""

import hashlib
from pathlib import Path

import pytest
from si_data import named

from eta_rxncat.casestudy import check_case, load_case
from eta_rxncat.orchestrator.scheduler import canonical_json

CASES = Path(__file__).resolve().parents[2] / "e2e" / "data" / "cases"

CASE_DUMP_SHA256 = {
    "cpa-aza-cope-falcone2021": "3fb6769473b6fd19e355049ef24220bd0f771c7a0eb3db71faaf74676e41320a",
    "ir-ps-hydrogenation-faiges2021": "5e6fb165da6a0105fa55da4c2c19f4ed836561c11a031e8cfe1eaab74e1afe16",  # noqa: E501
    "nhc-michael-wang2020": "e5eb8764f6cf5f741df8f6584976f17c0ac0ef7e9f1f97baee29801ec31e70ac",
    "ru-metathesis-martinez2022": "9ae46a8d56163af96cd0bb5fcc7f4abaf2edbab3bb325440f0cf07871256e7dc",  # noqa: E501
    "sn2-cl-identity-parthiban2001": "86ca3d95e023cbf25f4e785da73996d406d5169658448250b4e2ea037c1f0c76",  # noqa: E501
}
"""The sha256 of each released case's ``load_case`` dump.

v0.10.5 slice 03 adds the charged S_N2 benchmark (schema 2, ``family: benchmark``); the three
values above did not move. v0.10.6 slice 03 adds the Ir case; no earlier value moved.

CPA's value moved again in v0.10.7 slice 02 (pre-ruled): the four ``xyz/`` lines left
``licence.committed`` with the files. The old value was
``ade85691bcf12e3ad018d0a29348e91ce1e93eda1e0ba08aab70575b61a89d10``.
"""


def test_every_released_case_is_pinned() -> None:
    """A case added under ``tests/e2e/data/cases`` must be pinned here."""
    assert sorted(p.parent.name for p in CASES.glob("*/case.yaml")) == sorted(CASE_DUMP_SHA256)


@pytest.mark.parametrize("name", named(sorted(CASE_DUMP_SHA256)))
def test_a_released_case_keeps_its_dump(name: str) -> None:
    """The loaded manifest dumps as it did before this slice."""
    spec = load_case(CASES / name / "case.yaml")
    dump = canonical_json(spec.model_dump(mode="json", by_alias=True))
    assert hashlib.sha256(dump).hexdigest() == CASE_DUMP_SHA256[name]


@pytest.mark.parametrize("name", named(sorted(CASE_DUMP_SHA256)))
def test_a_released_case_still_checks_clean(name: str) -> None:
    """``case check`` finds nothing on the committed cases."""
    assert check_case(CASES / name / "case.yaml") == []
