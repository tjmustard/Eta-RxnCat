"""The per-TS identity overlap threshold (v0.10.3, slice 02, G-C, ADR-0094).

The stub surface here has a reaction mode whose forming-stretch overlap is about 0.43: it passes
every other check, so a TS passes exactly when its threshold is at or below that. ``TSn`` binds
0.35; ``TSx``, on the same surface, keeps the default 0.50.
"""

import inspect
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np
import pytest
import test_scheduler as sch
import test_ts_ensemble as surface
from pydantic import ValidationError
from test_refine_scheduler import RefTS
from test_scheduler import stubs  # noqa: F401  (an autouse fixture)
from test_scheduler_wiring import candidate_plan, fake_species
from test_ts_ensemble import tag_engine  # noqa: F401  (a fixture)
from test_ts_fallback import ReasonTS, candidate, pathway, stub_recipe

import eta_rxncat.orchestrator.scheduler as scheduler_module
from eta_rxncat.core import (
    FallbackRecord,
    RunPlan,
    SchedulerRun,
    TSEnsembleOptions,
    TSTemplateBinding,
    TSValidationOptions,
)
from eta_rxncat.core.run_plan_models import TSUnitRecord
from eta_rxncat.orchestrator import run_ts_with_fallback
from eta_rxncat.orchestrator.scheduler import canonical_json
from eta_rxncat.orchestrator.ts import with_forming_window, with_min_overlap
from eta_rxncat.review import export_scheduler_run
from eta_rxncat.review.bundle import _identity_text
from eta_rxncat.store import ArtifactStore
from eta_rxncat.thermo import validate_transition_state

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "e2e"))

from five_tier import ts_review

THRESHOLD = 0.35
FIELDS = {"min_forming_stretch_overlap", "forming_stretch_overlap", "max_non_reaction_overlap"}


def _mixed_hessian() -> Any:
    """``stub_hessian`` with its lowest mode half the forming stretch, half atom 0 along x."""
    source = inspect.getsource(surface.stub_hessian)
    old = "q0 = comp @ (comp.T @ (sqrt_m * stretch.ravel()))"
    assert old in source
    new = (
        "stretch /= np.linalg.norm(stretch)\n"
        "    other = np.zeros_like(coords)\n"
        "    other[0, 0] = 1.0\n"
        "    q0 = comp @ (comp.T @ (sqrt_m * (0.5 * stretch + other).ravel()))"
    )
    namespace = dict(vars(surface))
    exec(source.replace(old, new), namespace)
    return namespace["stub_hessian"]


@pytest.fixture(autouse=True)
def mixed_mode(monkeypatch: pytest.MonkeyPatch) -> None:
    """Every TS Hessian of the surface has the mixed reaction mode."""
    monkeypatch.setattr(surface, "stub_hessian", _mixed_hessian())


def planned(threshold: float | None, **overrides: Any) -> RunPlan:
    """The toy plan with both TSs on the seed saddle and ``threshold`` on ``TSn`` alone."""
    base = sch.toy_plan(exo=("seed",), **overrides)
    first, second = base.ts
    templates = [
        t.model_copy(update={"min_forming_stretch_overlap": threshold}) for t in first.templates
    ]
    ts = [first.model_copy(update={"templates": templates}), second]
    return base.model_copy(update={"ts": ts})


def gate_as_uma(monkeypatch: pytest.MonkeyPatch) -> None:
    """Gate the toy level as ``uma_direct`` is gated: the stub engine itself is GFN2-tagged."""
    real = scheduler_module.member_gates_for
    level = SimpleNamespace(engine_stage=SimpleNamespace(engine="uma_direct"))
    monkeypatch.setattr(scheduler_module, "member_gates_for", lambda _, **kw: real(level, **kw))


def unit(record: SchedulerRun, node_id: str, level_id: str = "low") -> TSUnitRecord:
    """The node's unit at the level."""
    return next(u for u in record.ts_units if (u.node_id, u.level_id) == (node_id, level_id))


def check_recorded(member: Any) -> None:
    """The threshold used, the reaction overlap and the highest non-reaction overlap."""
    assert member.min_forming_stretch_overlap == THRESHOLD
    assert member.forming_stretch_overlap == pytest.approx(0.4375, abs=1e-2)
    assert member.max_non_reaction_overlap == pytest.approx(0.531, abs=1e-2)


@pytest.mark.parametrize(
    "uma, gate",
    [(False, "forming_overlap"), (True, "identity")],
    ids=["gfn2-core-only-gate", "uma-identity-check"],
)
def test_a_per_ts_threshold_gates_its_own_node_only(
    uma: bool, gate: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``TSn`` passes below 0.50; ``TSx``, without the field, fails on the same surface."""
    if uma:
        gate_as_uma(monkeypatch)
    default = sch.run(planned(None), tmp_path / "d.sqlite")
    assert [default.nodes[n].status for n in ("TSn", "TSx")] == ["failed", "failed"]
    record = sch.run(planned(THRESHOLD), tmp_path / "s.sqlite")
    assert [record.nodes[n].status for n in ("TSn", "TSx")] == ["computed", "failed"]
    assert record.nodes["TSx"].reason_code is not None
    failed = unit(record, "TSx").ensemble
    assert failed is not None and failed.failed_reason == f"seed:gate_failed:{gate}"

    chosen = unit(record, "TSn")
    assert chosen.min_forming_stretch_overlap == THRESHOLD and chosen.ensemble is not None
    (member,) = chosen.ensemble.members
    check_recorded(member)
    assert member.validation_passed_bool == (member.forming_stretch_overlap >= THRESHOLD)

    other = unit(record, "TSx")
    assert other.min_forming_stretch_overlap is None
    assert "min_forming_stretch_overlap" not in other.model_dump(mode="json")
    for dumped in unit(default, "TSn").model_dump(mode="json"), other.model_dump(mode="json"):
        assert not FIELDS & set(dumped)


def test_two_nodes_sharing_a_template_id_keep_their_own_thresholds(tmp_path: Path) -> None:
    """The threshold is looked up by node and template id, never by template id alone.

    ``TSn`` binds 0.35 (passes at an overlap of about 0.43) and ``TSx`` 0.45 (fails), both on a
    template called ``t1``.
    """
    data = sch.toy_plan(exo=("seed",)).model_dump(mode="json")
    for node in data["graph"]["nodes"]:
        if node["id"] in ("TSn", "TSx"):
            node["templates"][0]["id"] = "t1"
    for binding, threshold in zip(data["ts"], (THRESHOLD, 0.45), strict=True):
        binding["templates"][0]["template_id"] = "t1"
        binding["templates"][0]["min_forming_stretch_overlap"] = threshold
    record = sch.run(RunPlan.model_validate(data), tmp_path / "s.sqlite")
    assert [record.nodes[n].status for n in ("TSn", "TSx")] == ["computed", "failed"]
    used = {n: unit(record, n).min_forming_stretch_overlap for n in ("TSn", "TSx")}
    assert used == {"TSn": THRESHOLD, "TSx": 0.45}


def test_a_refined_member_carries_its_numbers(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``ts_refine`` gates at the per-TS value and records it on the refined member."""
    monkeypatch.setattr(scheduler_module, "_ts_optimizer", lambda level: RefTS())
    record = sch.run(
        planned(THRESHOLD, refine_levels=[{"level_id": "high", "kind": "ts_refine"}]),
        tmp_path / "s.sqlite",
    )
    refined = unit(record, "TSn", "high")
    assert refined.min_forming_stretch_overlap == THRESHOLD and refined.ensemble is not None
    assert refined.ensemble.failed_reason is None
    (member,) = refined.ensemble.members
    check_recorded(member)


def test_the_field_is_refused_outside_zero_to_one_and_omitted_at_none() -> None:
    """0 < x <= 1; ``None`` leaves no key."""
    binding = {"template_id": "t", "forming_bonds": [[0, 1]], "constrained_core": [0, 1]}
    for bad in (0.0, 1.01, -0.1, float("nan")):
        with pytest.raises(ValidationError):
            TSTemplateBinding.model_validate({**binding, "min_forming_stretch_overlap": bad})
    assert (
        "min_forming_stretch_overlap" not in TSTemplateBinding.model_validate(binding).model_dump()
    )
    set_ = TSTemplateBinding.model_validate({**binding, "min_forming_stretch_overlap": 1.0})
    assert set_.model_dump()["min_forming_stretch_overlap"] == 1.0


def test_a_plan_without_the_field_keeps_its_bytes() -> None:
    """The key is in a plan's dump, and so in its digest, only when set."""
    dump = canonical_json(planned(None).model_dump(mode="json"))
    assert b"min_forming_stretch_overlap" not in dump
    assert b"min_forming_stretch_overlap" in canonical_json(
        planned(THRESHOLD).model_dump(mode="json")
    )


@pytest.mark.parametrize("threshold, named", [(0.50, False), (THRESHOLD, True)])
def test_a_validation_names_the_second_number_only_off_the_default(
    threshold: float, named: bool
) -> None:
    """At 0.50 a stored validation has no new key, so older rows and records keep their bytes."""
    state = surface.SEED_STATE
    hessian = surface.stub_hessian(surface.SEED_XYZ, surface.ONE_IMAGINARY)
    verdict = validate_transition_state(
        state,
        hessian,
        forming_bonds=surface.FORMING,
        options=TSValidationOptions(min_forming_stretch_overlap=threshold),
    )
    assert ("max_non_reaction_overlap" in verdict.model_dump(mode="json")) is named


def test_the_recipe_hand_off_composes_with_the_window() -> None:
    """``None`` is the recipe itself; the window does not undo the overlap."""
    recipe = surface.TSRecipe("r", sch.toy_plan().levels[0].engine_stage, surface.TagTS())
    assert with_min_overlap(recipe, None) is recipe
    both = with_forming_window(with_min_overlap(recipe, THRESHOLD), (1.55, 2.55))
    assert both.validation_options == TSValidationOptions(
        min_forming_stretch_overlap=THRESHOLD,
        forming_distance_min_angstrom=1.55,
        forming_distance_max_angstrom=2.55,
    )
    assert np.isclose(
        with_min_overlap(both, 0.4).validation_options.min_forming_stretch_overlap, 0.4
    )


@pytest.mark.usefixtures("tag_engine")
@pytest.mark.parametrize("threshold, chosen", [(None, None), (THRESHOLD, "t1__c")])
def test_the_candidate_path_gates_at_the_template_value(
    threshold: float | None, chosen: str | None, tmp_path: Path
) -> None:
    """``run_ts_with_fallback`` gates at the per-template value, not 0.50."""
    overlaps = None if threshold is None else {"t1__c": threshold}
    with ArtifactStore(tmp_path / "s.sqlite") as store:
        record, _ = run_ts_with_fallback(
            candidate(1),
            "ts",
            pathway(),
            stub_recipe(ReasonTS),
            store,
            optimizer=surface.TagRelax(["A"] * 8),
            options=TSEnsembleOptions(n_perturb=1, max_research=1),
            member_gates=identity,
            min_overlaps=overlaps,
        )
    assert record.chosen_template_id == chosen
    if chosen is None:
        assert [a.reason for a in record.attempts] == ["seed:gate_failed:identity"]


def test_a_candidate_node_passes_its_template_values(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The scheduler hands each candidate template's threshold to the fallback."""
    _, plan = candidate_plan()
    first, second = plan.ts
    set_ = first.templates[0].model_copy(update={"min_forming_stretch_overlap": THRESHOLD})
    first = first.model_copy(update={"templates": [set_, *first.templates[1:]]})
    plan = plan.model_copy(update={"ts": [first, second]})
    seen: list[dict[str, float]] = []

    def fallback(cand: Any, node_id: str, *args: Any, **kwargs: Any) -> Any:
        seen.append(kwargs["min_overlaps"])
        return FallbackRecord(node_id=node_id, attempts=[], stop_reason="stopped:stub"), None

    monkeypatch.setattr(scheduler_module, "run_ts_with_fallback", fallback)
    monkeypatch.setattr(scheduler_module, "run_species", lambda s, r, st: fake_species(-1.0))
    record = sch.run(plan, tmp_path / "s.sqlite")
    assert seen == [{set_.template_id: THRESHOLD}, {}]
    units = {u.node_id: u.min_forming_stretch_overlap for u in record.ts_units}
    assert units.get("TS1a_x") is None


def identity(result: Any) -> dict[str, bool]:
    """The identity gate alone."""
    return {"identity": result.validation.identity_passed_bool}


def exported(record: SchedulerRun, plan: RunPlan, path: Path) -> dict[str, list[Any]]:
    """``node id -> TS identities`` of the review export."""
    with ArtifactStore(path) as store:
        data = export_scheduler_run(record, plan, store)
    found: dict[str, list[Any]] = {}
    for unit_ in data.candidates:
        for sample in unit_.sample_dispositions:
            if sample.identity is not None:
                found.setdefault(unit_.node_id, []).append(sample.identity)
    return found


def test_a_ts_passing_at_its_threshold_exports_as_passing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The export judges with the plan's value; the page and ``ts_review`` show the numbers."""
    gate_as_uma(monkeypatch)
    path = tmp_path / "s.sqlite"
    plan = planned(THRESHOLD)
    record = sch.run(plan, path)
    found = exported(record, plan, path)

    assert found["TSn"]
    for passing in found["TSn"]:
        assert passing.passed_bool and passing.reason_codes == []
        assert passing.min_forming_stretch_overlap == THRESHOLD
        assert passing.forming_overlap == pytest.approx(0.4375, abs=1e-2)
        assert passing.max_non_reaction_overlap == pytest.approx(0.531, abs=1e-2)
    passing = found["TSn"][0]
    text = _identity_text(passing, surface.SEED_STATE.symbols)
    assert "per-TS overlap threshold 0.350, highest non-reaction overlap 0.531" in text

    entries = ts_review(tmp_path / "review", plan, record, path)
    (entry,) = [e for e in entries if e["node_id"] == "TSn"]
    assert entry["min_forming_stretch_overlap"] == THRESHOLD
    assert entry["forming_stretch_overlap"] == passing.forming_overlap
    assert entry["max_non_reaction_overlap"] == passing.max_non_reaction_overlap


def test_a_default_threshold_export_is_unchanged(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``TSx`` binds nothing: judged at 0.50, with neither new key anywhere in its entries."""
    gate_as_uma(monkeypatch)
    path = tmp_path / "s.sqlite"
    plan = planned(THRESHOLD)
    record = sch.run(plan, path)
    default = exported(record, plan, path)["TSx"][0]
    assert default.reason_codes == ["forming_overlap_below_threshold"]
    assert default.min_forming_stretch_overlap is None
    assert default.max_non_reaction_overlap is None
    assert not FIELDS & set(default.model_dump(mode="json"))
    assert "per-TS" not in _identity_text(default, surface.SEED_STATE.symbols)
