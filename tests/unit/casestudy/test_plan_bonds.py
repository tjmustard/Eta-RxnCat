"""``plan_bonds_differ``: a plan's TS bonds against the case's (v0.10.4 slice 02, R8, T2)."""

from pathlib import Path

import pytest
from casestudy_helpers import DATA
from si_data import named, requires_cpa

from eta_rxncat.casestudy import CaseSpec, check_case, load_case
from eta_rxncat.casestudy.check import Finding, _plan_bonds_findings, load_plan
from eta_rxncat.core import RunPlan

FORMULAS = DATA / "formulas" / "case.yaml"
CASES = Path(__file__).resolve().parents[2] / "e2e" / "data" / "cases"
NODE = "TS1b_n"
PLAN_FORMING = [(1, 2), (3, 5)]
"""The forming bonds of the synthetic plans' TS node ``TS1b_n``."""


def _case(
    forming: list[tuple[int, int]], breaking: list[tuple[int, int]], path: str
) -> tuple[CaseSpec, dict[str, RunPlan]]:
    """The formulas case, its TS structure renamed to the plans' node, the uma plan at ``path``."""
    spec = load_case(FORMULAS)
    structures = [
        s.model_copy(update={"id": NODE, "forming_bonds": forming, "breaking_bonds": breaking})
        if s.role == "ts"
        else s
        for s in spec.structures
    ]
    # the gfn2 plan carries a shipped name, so only the uma plan under test is ever checked
    plans = [
        p.model_copy(update={"path": path if p.id == "uma" else "plans/gfn2.plan.yaml"})
        for p in spec.plans
    ]
    spec = spec.model_copy(update={"structures": structures, "plans": plans})
    return spec, {p.id: load_plan(FORMULAS.parent, p) for p in load_case(FORMULAS).plans}


def _declaring(plan: RunPlan, breaking: list[tuple[int, int]], moves: list[tuple[int, int, int]]):  # type: ignore[no-untyped-def]
    """``plan`` with the fields set on every template of its TS bindings (no re-validation)."""
    ts = [
        b.model_copy(
            update={
                "templates": [
                    t.model_copy(update={"breaking_bonds": breaking, "allowed_h_moves": moves})
                    for t in b.templates
                ]
            }
        )
        for b in plan.ts
    ]
    return plan.model_copy(update={"ts": ts})


def test_equal_bonds_give_no_finding() -> None:
    """A new plan whose bonds equal the case's passes (pairs compared sorted)."""
    spec, plans = _case([(2, 1), (3, 5)], [], "plans/uma.plan.json")
    assert _plan_bonds_findings(spec, plans) == []


def test_a_new_plan_with_other_forming_bonds_is_found() -> None:
    """The finding names the structure."""
    spec, plans = _case([(0, 2)], [], "plans/uma.plan.json")
    assert _plan_bonds_findings(spec, plans) == [Finding("plan_bonds_differ", NODE)]


def test_a_new_plan_with_other_breaking_bonds_is_found() -> None:
    """The breaking pairs are compared too."""
    spec, plans = _case(PLAN_FORMING, [(0, 1)], "plans/uma.plan.json")
    assert _plan_bonds_findings(spec, plans) == [Finding("plan_bonds_differ", NODE)]


def test_a_shipped_seeds_only_plan_is_exempt_by_name() -> None:
    """``uma.plan.yaml`` is not checked while it declares no breaking bond."""
    spec, plans = _case([(0, 2)], [(0, 1)], "plans/uma.plan.yaml")
    assert _plan_bonds_findings(spec, plans) == []


def test_a_shipped_name_that_declares_breaking_bonds_is_checked() -> None:
    """The exemption is for plans that declare none."""
    spec, plans = _case(PLAN_FORMING, [], "plans/uma.plan.yaml")
    plans["uma"] = _declaring(plans["uma"], [(0, 1)], [])
    assert _plan_bonds_findings(spec, plans) == [Finding("plan_bonds_differ", NODE)]


def test_declared_breaking_bonds_equal_to_the_case_pass() -> None:
    """The same declared pairs on both sides are no finding."""
    spec, plans = _case(PLAN_FORMING, [(0, 1)], "plans/uma.plan.json")
    plans["uma"] = _declaring(plans["uma"], [(1, 0)], [])
    assert _plan_bonds_findings(spec, plans) == []


def test_allowed_h_moves_are_never_compared() -> None:
    """case.yaml never lists them (RT-01), so a plan that declares some is no finding."""
    spec, plans = _case(PLAN_FORMING, [], "plans/uma.plan.json")
    plans["uma"] = _declaring(plans["uma"], [], [(1, 2, 3)])
    assert _plan_bonds_findings(spec, plans) == []


@pytest.mark.parametrize(
    "case",
    named(["cpa-aza-cope-falcone2021", "nhc-michael-wang2020", "ru-metathesis-martinez2022"]),
)
def test_case_check_is_clean_on_the_committed_cases(case: str) -> None:
    """The three committed cases: the shipped plans exempt, the NHC gate plan equal to case.yaml."""
    assert check_case(CASES / case / "case.yaml") == []


@requires_cpa
def test_the_cpa_mismatch_is_what_the_exemption_hides() -> None:
    """CPA's case lists breaking [[0, 1]]; its shipped plans declare none (DV-01)."""
    path = CASES / "cpa-aza-cope-falcone2021" / "case.yaml"
    spec = load_case(path)
    breaking = [s.breaking_bonds for s in spec.structures if s.role == "ts"]
    assert breaking and all(b == [(0, 1)] for b in breaking)
    for case_plan in spec.plans:
        plan = load_plan(path.parent, case_plan)
        if case_plan.role == "ensemble":  # v0.10.4 slice 05: the CREST plan declares them
            assert all(t.breaking_bonds == [(0, 1)] for ts in plan.ts for t in ts.templates)
            continue
        assert all(not t.breaking_bonds for ts in plan.ts for t in ts.templates)
        renamed = case_plan.model_copy(update={"path": "plans/renamed.plan.yaml"})
        checked = spec.model_copy(
            update={"plans": [renamed if p.id == case_plan.id else p for p in spec.plans]}
        )
        found = _plan_bonds_findings(checked, {p.id: load_plan(path.parent, p) for p in spec.plans})
        assert found, "a non-shipped name is checked, and CPA's bonds differ"
