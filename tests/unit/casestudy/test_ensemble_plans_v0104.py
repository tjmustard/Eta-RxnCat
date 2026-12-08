"""The three CREST ensemble plans of v0.10.4 (slice 05, R19): what they bind and what they set.

Plan-binding only: no engine runs. The frozen sets are eta's own (``frozen_indices``, F-1);
``breaking_bonds`` equal the case's (``plan_bonds_differ`` stays clean); every ensemble option is
the one the SPEC names.
"""

from pathlib import Path

import pytest
from si_data import named

from eta_rxncat.casestudy import check_case, load_case
from eta_rxncat.casestudy.check import load_plan
from eta_rxncat.orchestrator.run_plan import bind_plan

CASES = Path(__file__).resolve().parents[2] / "e2e" / "data" / "cases"
FROZEN = {
    "ru-metathesis-martinez2022": [0, 1, 2, 94, 95],
    "nhc-michael-wang2020": [2, 3, 5, 69, 70, 71, 73, 85, 86],
    "cpa-aza-cope-falcone2021": [0, 1, 2, 5, 7, 10, 11, 13, 14, 31],
}
"""The frozen set of each case's TS templates (F-1)."""


def ensemble_plan(case: str):  # type: ignore[no-untyped-def]
    """The case's manifest and its one ensemble plan."""
    spec = load_case(CASES / case / "case.yaml")
    (entry,) = [p for p in spec.plans if p.role == "ensemble"]
    return spec, entry, load_plan(CASES / case, entry)


@pytest.mark.parametrize("case", named(sorted(FROZEN)))
def test_the_plan_freezes_the_f1_set_and_breaks_the_cases_bonds(case: str) -> None:
    """Every TS template binds the case's frozen set; its breaking bonds are case.yaml's."""
    spec, entry, plan = ensemble_plan(case)
    assert (entry.id, entry.engine) == ("uma-ens", "uma")
    bound = bind_plan(plan)
    templates = [t for ts in bound.ts.values() for t in ts.templates]
    assert templates and all(list(t.frozen_indices) == FROZEN[case] for t in templates)
    expected = {
        tuple(sorted(map(tuple, s.breaking_bonds))) for s in spec.structures if s.role == "ts"
    }
    declared = {tuple(sorted(map(tuple, t.breaking_bonds))) for ts in plan.ts for t in ts.templates}
    assert declared == expected
    assert check_case(CASES / case / "case.yaml") == []


@pytest.mark.parametrize("case", named(sorted(FROZEN)))
def test_the_plan_sets_the_ensemble_options_of_the_spec(case: str) -> None:
    """CREST, the 0.50 A drift ceiling, TJ's 8.7 kcal/mol window with its 6.72 + 2.0 basis."""
    options = ensemble_plan(case)[2].ensemble_options
    assert options.sampler == "crest" and options.max_research == 10
    assert options.frozen_drift_max_angstrom == 0.5
    assert options.crest_energy_window_kcal_mol == 8.7
    assert options.crest_window_basis_kcal_mol == 6.72
    assert options.crest_window_margin_kcal_mol == 2.0
    # TJ's 8.7 is the measured 6.72 plus 2, rounded: the record keeps both parts
    assert options.crest_energy_window_kcal_mol == pytest.approx(
        options.crest_window_basis_kcal_mol + options.crest_window_margin_kcal_mol, abs=0.05
    )


@pytest.mark.parametrize("case", named(sorted(FROZEN)))
def test_the_cpa_minima_are_seeds_only_and_the_others_are_not(case: str) -> None:
    """R19: CPA's conformer search stays seeds-only; Ru and NHC sample their minima."""
    plan = ensemble_plan(case)[2]
    flags = {bool(s.conformer_options.get("seeds_only_bool", False)) for s in plan.species}
    assert flags == ({True} if case.startswith("cpa") else {False}), case


@pytest.mark.parametrize("case", named(sorted(FROZEN)))
def test_every_ensemble_row_mirrors_a_shipped_row(case: str) -> None:
    """Each ``K..e`` row sits on ``uma-ens`` and copies its ``K..`` row's id, selector and gate."""
    spec = load_case(CASES / case / "case.yaml")
    rows = {c.id: c for c in spec.comparisons}
    mirrors = [c for c in spec.comparisons if c.plan == "uma-ens"]
    assert mirrors
    for c in mirrors:
        shipped = rows[c.id.removesuffix("e")]
        assert (c.literature_id, c.selector, c.gate) == (
            shipped.literature_id,
            shipped.selector,
            shipped.gate,
        )
