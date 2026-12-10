"""``case.yaml`` schema 2: the ``benchmark`` label (v0.10.5 slice 03, lead ruling 12-10 11:26Z).

Schema 1 stays the closed six catalyst families (``docs/case-studies/POLICY.md``); schema 2 adds
``benchmark``, the label of a benchmark E2E case such as the charged S_N2 (Parthiban, de Oliveira
and Martin, J. Phys. Chem. A 2001, 105, 895, DOI 10.1021/jp0031000).
"""

from pathlib import Path

import pytest
from casestudy_helpers import Manifest, mutated
from si_data import CASES, named

from eta_rxncat.casestudy import CaseError, load_case
from eta_rxncat.casestudy.models import SCHEMA_1_FAMILIES

SHIPPED_SCHEMA_1 = (
    "cpa-aza-cope-falcone2021",
    "nhc-michael-wang2020",
    "ru-metathesis-martinez2022",
)


def _schema_2_benchmark(m: Manifest) -> None:
    m["schema_version"] = 2
    m["family"] = "benchmark"


def _schema_1_benchmark(m: Manifest) -> None:
    m["family"] = "benchmark"


def _schema_3(m: Manifest) -> None:
    m["schema_version"] = 3


def test_schema_1_is_still_the_closed_six() -> None:
    """The six families of POLICY.md, nothing more."""
    assert sorted(SCHEMA_1_FAMILIES) == ["nhc", "ni", "organocatalysis", "pd", "rh_ir", "ru"]


def test_schema_2_loads_a_benchmark_case(tmp_path: Path) -> None:
    """Schema 2 with ``family: benchmark`` loads and dumps both fields."""
    spec = load_case(mutated(tmp_path, _schema_2_benchmark))
    assert (spec.schema_version, spec.family) == (2, "benchmark")
    dump = spec.model_dump(mode="json", by_alias=True)
    assert (dump["schema_version"], dump["family"]) == (2, "benchmark")


@pytest.mark.parametrize("family", sorted(SCHEMA_1_FAMILIES))
def test_schema_2_keeps_the_six_families(tmp_path: Path, family: str) -> None:
    """A schema 2 manifest may still name a catalyst family."""

    def _schema_2(m: Manifest) -> None:
        m["schema_version"] = 2
        m["family"] = family

    assert load_case(mutated(tmp_path, _schema_2)).family == family


def test_schema_1_refuses_benchmark(tmp_path: Path) -> None:
    """``benchmark`` under schema 1 is ``manifest_invalid``, naming the schema it needs."""
    with pytest.raises(CaseError, match="family 'benchmark' needs schema_version 2") as caught:
        load_case(mutated(tmp_path, _schema_1_benchmark))
    assert caught.value.code == "manifest_invalid"


def test_schema_3_is_refused(tmp_path: Path) -> None:
    """No schema past 2 exists."""
    with pytest.raises(CaseError, match="schema_version"):
        load_case(mutated(tmp_path, _schema_3))


@pytest.mark.parametrize("name", named(SHIPPED_SCHEMA_1))
def test_the_shipped_cases_stay_schema_1(name: str) -> None:
    """The three released manifests load unchanged, schema 1, a catalyst family each."""
    spec = load_case(CASES / name / "case.yaml")
    assert spec.schema_version == 1
    assert spec.family in SCHEMA_1_FAMILIES
