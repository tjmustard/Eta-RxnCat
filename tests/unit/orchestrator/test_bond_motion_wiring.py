"""G-E's opt-in, its key and its wiring (v0.10.5, slice 02; ADR-0103).

T6 (the key side): a template that does not opt in keeps its recipe object, so its ``ts_opt`` key
is the base's; opting in moves the key by the switch alone, never by the per-TS value. T7: the
GFN2 identity core reads the signed overlap and G-E's reasons. T8 (the ensemble side): a re-search
under ADR-0101 keeps G-E with ADR-0101's rule first. T9: the bind rules of a partial opt-in.
Engine-free.
"""

from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np
import pytest
from test_run_plan import plan_of
from test_stage_keys_v060 import STAGE, STATE, KeyEngine

from eta_rxncat.core import (
    EngineIdentity,
    FallbackRecord,
    MolecularState,
    TSValidation,
    TSValidationOptions,
)
from eta_rxncat.core.run_plan_models import TSTemplateBinding, TSUnitRecord
from eta_rxncat.optimize import PRFOOptimizer
from eta_rxncat.optimize.prfo_bond_motion import BondMotionPRFOOptimizer
from eta_rxncat.optimize.prfo_single_negative import SingleNegativePRFOOptimizer
from eta_rxncat.orchestrator import ENGINE_CLASSES, TSRecipe, TSSpec
from eta_rxncat.orchestrator.refine import _MethodOptimizer
from eta_rxncat.orchestrator.run_plan import PlanBindingError, bind_plan
from eta_rxncat.orchestrator.scheduler import member_gates_for
from eta_rxncat.orchestrator.ts import _TSRun, overlap_record, with_bond_motion, with_min_overlap
from eta_rxncat.orchestrator.ts_ensemble import _research_recipe
from eta_rxncat.store import ArtifactStore, build_stage_key
from eta_rxncat.thermo import validate_transition_state

BREAKING = ((0, 1),)
SPEC = TSSpec("t", STATE, ((0, 3),), breaking_bonds=BREAKING)
BASE = TSRecipe(name="k", engine_stage=STAGE, ts_optimizer=PRFOOptimizer())
DATA = Path(__file__).resolve().parents[2] / "data" / "bond_motion_sn2"


@pytest.fixture
def key_engine(monkeypatch: pytest.MonkeyPatch) -> None:
    """``xtb_subprocess`` is the fixed-identity key engine; nothing is evaluated."""
    monkeypatch.setitem(ENGINE_CLASSES, "xtb_subprocess", KeyEngine)


def ts_key(recipe: TSRecipe, path: Path) -> str:
    """The ``ts_opt`` key of ``SPEC`` under ``recipe``."""
    with ArtifactStore(path) as store:
        run = _TSRun(SPEC, recipe, store)
        return build_stage_key(SPEC.start, run.ts_stage(), run.engine.identity).key


# --- T6, the key side -----------------------------------------------------------------------------


def test_t6_a_template_that_does_not_opt_in_keeps_its_recipe_object() -> None:
    """No score: ``with_bond_motion`` returns the very recipe, so nothing keyed can move."""
    assert with_bond_motion(BASE, BREAKING, None) is BASE
    assert with_bond_motion(BASE, (), None) is BASE


@pytest.mark.usefixtures("key_engine")
def test_t6_the_switch_is_keyed_and_the_value_is_not(tmp_path: Path) -> None:
    """Opting in moves ``ts_opt``; two scores (or two overlap thresholds) give one key."""
    base = ts_key(BASE, tmp_path / "a.sqlite")
    at_070 = ts_key(with_bond_motion(BASE, BREAKING, 0.70), tmp_path / "b.sqlite")
    at_050 = ts_key(with_bond_motion(BASE, BREAKING, 0.50), tmp_path / "c.sqlite")
    other_overlap = ts_key(
        with_bond_motion(with_min_overlap(BASE, 0.85), BREAKING, 0.70), tmp_path / "d.sqlite"
    )
    assert at_070 != base
    assert at_070 == at_050 == other_overlap
    assert ts_key(with_bond_motion(BASE, BREAKING, None), tmp_path / "e.sqlite") == base


def test_g_e_swaps_the_base_prfo_and_carries_the_score() -> None:
    """The opted-in recipe runs G-E's optimizer on the declared pairs; the score rides beside."""
    recipe = with_bond_motion(BASE, BREAKING, 0.70)
    assert isinstance(recipe.ts_optimizer, BondMotionPRFOOptimizer)
    assert recipe.ts_optimizer.breaking_bonds == BREAKING
    assert not recipe.ts_optimizer.single_negative_first
    assert recipe.min_bond_motion_score == 0.70
    assert BASE.min_bond_motion_score is None


def test_g_e_needs_breaking_bonds_and_the_base_prfo() -> None:
    """A score without breaking pairs, or on another TS search, is refused."""
    with pytest.raises(ValueError, match="needs breaking bonds"):
        with_bond_motion(BASE, (), 0.70)
    other = TSRecipe(name="k", engine_stage=STAGE, ts_optimizer=SingleNegativePRFOOptimizer())
    with pytest.raises(ValueError, match="needs the base P-RFO"):
        with_bond_motion(other, BREAKING, 0.70)


def test_refine_passes_the_wrapped_search_key_entries_through() -> None:
    """Refine's method-collecting wrapper keys as the search it wraps (empty for the base)."""
    assert _MethodOptimizer(PRFOOptimizer(), []).stage_key_options == {}
    inner = BondMotionPRFOOptimizer(BREAKING)
    assert _MethodOptimizer(inner, []).stage_key_options == inner.stage_key_options


# --- T8, the ensemble side ------------------------------------------------------------------------


def test_t8_an_ensemble_re_search_puts_single_negative_first_and_keeps_g_e() -> None:
    """``single_negative``: the base P-RFO becomes ADR-0101's; G-E keeps G-E with it first."""
    assert _research_recipe(BASE, "forming_overlap") is BASE
    assert isinstance(
        _research_recipe(BASE, "single_negative").ts_optimizer, SingleNegativePRFOOptimizer
    )
    g_e = with_bond_motion(BASE, BREAKING, 0.70)
    assert _research_recipe(g_e, "forming_overlap") is g_e
    research = _research_recipe(g_e, "single_negative").ts_optimizer
    assert isinstance(research, BondMotionPRFOOptimizer)
    assert research.single_negative_first
    assert research.breaking_bonds == BREAKING
    assert _research_recipe(g_e, "single_negative").min_bond_motion_score == 0.70


# --- T7, the GFN2 identity core, and the member record --------------------------------------------


def sn2_validation(level: str, score: float | None) -> TSValidation:
    """The real S_N2 saddle (PM-C1) validated at TJ's 0.85, G-E at ``score`` (or off)."""
    rows = [
        line.split()
        for line in (DATA / level / "ts_forming_only.xyz").read_text().splitlines()[2:]
        if line
    ]
    state = MolecularState(
        symbols=[row[0] for row in rows],
        coordinates=[[float(v) for v in row[1:4]] for row in rows],
        charge=-1,
        spin_multiplicity=1,
        active_atom_indices=[0, 1, 2],
    )
    return validate_transition_state(
        state,
        np.load(DATA / level / "ts_forming_only.hessian.npy"),
        forming_bonds=[(1, 2)],
        options=TSValidationOptions(min_forming_stretch_overlap=0.85),
        breaking_bonds=[(0, 1)] if score is not None else (),
        min_bond_motion_score=score,
    )


GFN2_LEVEL: Any = SimpleNamespace(engine_stage=SimpleNamespace(engine="xtb_subprocess"))


def test_t7_the_gfn2_core_reads_the_signed_overlap_and_g_e_reasons() -> None:
    """T7: opted in, the core gates the signed 0.905 (the forming-only 0.784 fails 0.85)."""
    gates = member_gates_for(GFN2_LEVEL)
    on = gates(SimpleNamespace(validation=sn2_validation("gfn2", 0.70)))  # type: ignore[arg-type]
    assert on == {
        "mode_count": True,
        "active_core": True,
        "forming_overlap": True,
        "forming_in_phase": True,
        "bond_motion": True,
    }
    off = gates(SimpleNamespace(validation=sn2_validation("gfn2", None)))  # type: ignore[arg-type]
    assert off == {
        "mode_count": True,
        "active_core": True,
        "forming_overlap": False,
        "forming_in_phase": True,
    }
    strict = gates(SimpleNamespace(validation=sn2_validation("gfn2", 0.79)))  # type: ignore[arg-type]
    assert strict["forming_overlap"] is True
    assert strict["bond_motion"] is False  # 0.784 < 0.79: bond_score_below_threshold


def test_the_member_record_carries_g_e_only_when_opted_in() -> None:
    """``overlap_record`` adds ``bond_motion`` for G-E, even at the default overlap threshold."""
    on = sn2_validation("uma", 0.70)
    assert overlap_record(on)["bond_motion"] == on.bond_motion
    assert "bond_motion" not in overlap_record(sn2_validation("uma", None))
    at_default = on.model_copy(update={"options": TSValidationOptions()})
    assert overlap_record(at_default)["bond_motion"] == on.bond_motion
    plain = sn2_validation("uma", None).model_copy(update={"options": TSValidationOptions()})
    assert overlap_record(plain) == {}


def test_the_unit_record_omits_the_score_at_none() -> None:
    """``TSUnitRecord.min_bond_motion_score`` is in the dump only when set."""
    fields: dict[str, Any] = {
        "node_id": "T",
        "level_id": "low",
        "template_id": "a",
        "engine": EngineIdentity(name="xtb_subprocess", version="fake-1"),
        "fallback": FallbackRecord(node_id="T", attempts=[], stop_reason="stopped:stub"),
    }
    plain = TSUnitRecord.model_validate(fields)
    assert "min_bond_motion_score" not in plain.model_dump()
    with_score = TSUnitRecord.model_validate({**fields, "min_bond_motion_score": 0.7})
    assert with_score.model_dump()["min_bond_motion_score"] == 0.7


# --- T9, the bind rules ---------------------------------------------------------------------------


def template(**fields: Any) -> Any:
    """The toy plan with ``fields`` on TS template ``a`` of node ``T``."""

    def change(data: dict[str, Any]) -> None:
        data["ts"][0]["templates"][0].update(fields)

    return plan_of(change)


@pytest.mark.parametrize(
    ("fields", "code"),
    [
        ({"min_bond_motion_score": 0.7}, "bond_motion_without_breaking_bonds:T:a"),
        (
            {"min_bond_motion_score": 0.7, "min_forming_stretch_overlap": 0.85},
            "bond_motion_without_breaking_bonds:T:a",
        ),
        (
            {"breaking_bonds": [[3, 0]], "min_bond_motion_score": 0.7},
            "bond_motion_partial_opt_in:T:a",
        ),
        (
            {"breaking_bonds": [[3, 0]], "min_forming_stretch_overlap": 0.85},
            "bond_motion_partial_opt_in:T:a",
        ),
    ],
)
def test_t9_a_partial_opt_in_is_refused_at_bind(fields: dict[str, Any], code: str) -> None:
    """T9: a score without breaking pairs, or breaking pairs with one value of two, is refused."""
    with pytest.raises(PlanBindingError) as refusal:
        bind_plan(template(**fields))
    assert refusal.value.code == code


def test_t9_the_full_opt_in_and_no_opt_in_bind() -> None:
    """All three items bind; breaking pairs alone (CPA's shape) and nothing at all bind too."""
    full = template(
        breaking_bonds=[[3, 0]], min_forming_stretch_overlap=0.85, min_bond_motion_score=0.7
    )
    bind_plan(full)
    assert '"min_bond_motion_score":0.7' in full.model_dump_json()
    for plan in (template(breaking_bonds=[[3, 0]]), template()):
        bind_plan(plan)
        assert "min_bond_motion_score" not in plan.model_dump_json()


@pytest.mark.parametrize("value", [0.0, -0.1, 1.01, float("nan"), float("inf")])
def test_t9_the_score_lies_in_zero_to_one(value: float) -> None:
    """``min_bond_motion_score`` is in (0, 1] and finite."""
    with pytest.raises(ValueError, match="min_bond_motion_score"):
        TSTemplateBinding(
            template_id="a",
            forming_bonds=[(1, 2)],
            constrained_core=[1, 2],
            min_bond_motion_score=value,
        )
