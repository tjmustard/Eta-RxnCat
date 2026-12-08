"""The refinement kinds themselves on fake engines (v0.8.0, slice 09; mission R15, R35).

``ts_refine`` runs on the TS1a_n stub surface of ``test_ts_ensemble`` (a scripted P-RFO), and,
for ``hessian_methods``, the real ``PRFOOptimizer`` on a quadratic saddle. ``reoptimize`` runs
water on RDKit UFF through geomeTRIC.
"""

from collections.abc import Sequence
from pathlib import Path
from typing import Any, ClassVar

import numpy as np
import pytest
import test_ts_ensemble
from orchestrator_helpers import uff_recipe, water, water_state
from test_refine_scheduler import RefTS, payload
from test_ts_ensemble import (
    CORE,
    FORMING,
    N_ATOMS,
    ONE_IMAGINARY,
    REACTANTS,
    SEED_STATE,
    SEED_XYZ,
    STAGE,
    TagEngine,
    TagRelax,
    TagTS,
    gates,
    stub_hessian,
    tag_engine,  # noqa: F401 - autouse: xtb_subprocess is the tag engine
)

from eta_rxncat.conformers.ts_sampler import forming_bond_configuration
from eta_rxncat.core import (
    EngineIdentity,
    MolecularState,
    RefineLevel,
    StageConfig,
    TSEnsembleOptions,
)
from eta_rxncat.engines import BOHR_ANGSTROM, RawResult
from eta_rxncat.mapping import perceive_bonds
from eta_rxncat.optimize import PRFOOptimizer
from eta_rxncat.orchestrator import ENGINE_CLASSES, TSRecipe, TSSpec, run_ts_ensemble_detailed
from eta_rxncat.orchestrator.refine import (
    LevelGeometry,
    RefineJob,
    RefinementOutcome,
    SpeciesCall,
    SpeciesJob,
    TSJob,
    _member_rows,
    _merge_shapes,
    applies,
    refine_ts_ensemble,
    run_refinement,
)
from eta_rxncat.orchestrator.run_plan import BoundSpecies
from eta_rxncat.orchestrator.scheduler import _classify
from eta_rxncat.orchestrator.ts import run_transition_state
from eta_rxncat.store import ArtifactStore

HIGH = StageConfig(
    kind="geometry_opt", engine="xtb_subprocess", method="gfn2", options={"accuracy": 0.5}
)
IDENTITY = EngineIdentity(name="xtb_subprocess", version="fake-1")
TEMPLATE = TSSpec(ts_id="t", start=SEED_STATE, forming_bonds=FORMING)


@pytest.mark.parametrize(
    ("kind", "species", "ts"),
    [("single_point", True, True), ("reoptimize", True, False), ("ts_refine", False, True)],
)
def test_each_kind_applies_to_its_nodes(kind: str, species: bool, ts: bool) -> None:
    """``reoptimize`` never takes a TS and ``ts_refine`` takes only a TS."""
    assert applies(kind, "intermediate") is species
    assert applies(kind, "transition_state") is ts


def recipe(stage: StageConfig, optimizer: Any, **kwargs: Any) -> TSRecipe:
    """A TS recipe on ``stage``."""
    return TSRecipe(name="x", engine_stage=stage, ts_optimizer=optimizer, **kwargs)


def previous_level(store: ArtifactStore, script: Sequence[str]) -> LevelGeometry:
    """A real v0.6.0 ensemble at the lower level: the seed and ``script``'s samples."""
    run = run_ts_ensemble_detailed(
        TEMPLATE,
        recipe(STAGE, TagTS()),
        store,
        optimizer=TagRelax(script),
        core_indices=CORE,
        pathway="endo",
        reactant_key=REACTANTS,
        options=TSEnsembleOptions(n_perturb=3, max_research=len(script)),
        member_gates=gates,
    )
    assert run.ensemble.failed_reason is None
    return LevelGeometry(ensemble=run.ensemble, samples=run.samples)


def job(optimizer: Any = None, gate: Any = gates, **options: Any) -> TSJob:
    """A TS refinement job at the ``HIGH`` stage."""
    return TSJob(
        template=TEMPLATE,
        recipe=recipe(HIGH, optimizer or RefTS(), **options),
        gates=gate,
        identity=IDENTITY,
    )


def test_ts_refine_only_lowest_takes_the_lowest_member(tmp_path: Path) -> None:
    """The member of lowest G (here not the seed) is the one refined."""
    with ArtifactStore(tmp_path / "s.sqlite") as store:
        previous = previous_level(store, ["B", "far"])
        assert previous.ensemble is not None
        members = previous.ensemble.members
        assert len(members) > 1
        lowered = members[-1].model_copy(update={"G_hartree": members[0].G_hartree - 1e-3})
        ensemble = previous.ensemble.model_copy(update={"members": [*members[:-1], lowered]})
        outcome = refine_ts_ensemble(
            LevelGeometry(ensemble=ensemble, samples=previous.samples),
            job(),
            store,
            only_lowest_bool=True,
        )
    assert outcome.failed_reason is None and outcome.ensemble is not None
    assert [m.index for m in outcome.ensemble.members] == [lowered.index]
    assert [s.index for s in outcome.samples] == [lowered.index]
    assert outcome.ensemble.members[0].weight == 1.0


def test_ts_refine_every_member_without_only_lowest(tmp_path: Path) -> None:
    """Each member is searched again, from its own geometry, in index order."""
    with ArtifactStore(tmp_path / "s.sqlite") as store:
        previous = previous_level(store, ["B", "far"])
        assert previous.ensemble is not None
        outcome = refine_ts_ensemble(previous, job(), store, only_lowest_bool=False)
    assert outcome.ensemble is not None
    wanted = [m.index for m in previous.ensemble.members]
    assert [s.index for s in outcome.samples] == wanted
    assert sum(m.weight for m in outcome.ensemble.members) == pytest.approx(1.0, abs=1e-12)
    assert outcome.ensemble.recipe_identity == IDENTITY


def test_ts_refine_never_sums_two_members_of_one_shape(tmp_path: Path) -> None:
    """ADR-0044: members converging to one shape and face merge into the lower G."""
    with ArtifactStore(tmp_path / "s.sqlite") as store:
        previous = previous_level(store, ["B", "far"])
        outcome = refine_ts_ensemble(previous, job(), store, only_lowest_bool=False)
        assert outcome.ensemble is not None
        member = outcome.ensemble.members[0]
        copy = member.model_copy(update={"index": 9, "G_hartree": member.G_hartree + 1e-6})
        run = outcome_run(store, previous)
        merged, merges, flagged, pairing = _merge_shapes(
            previous.ensemble,
            [(member, run, "a"), (copy, run, "b")],
            perceive_bonds(SEED_STATE),
            (),
        )
    assert [m.index for m in merged] == [member.index]
    assert [(m.kept_index, m.merged_index) for m in merges] == [(member.index, 9)]
    assert flagged == [] and pairing is not None


def test_ts_refine_merges_on_the_seed_graph_automorphisms(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """ADR-0044: two H of a CH2 swapped are one shape, merged on the seed graph's automorphisms.

    v0.10.4 (identity gate): the refined graph stays the seed's, because a refine level that
    perceives another graph is withheld (``test_a_graph_changing_refine_is_withheld``).
    """
    seed_bonds = perceive_bonds(SEED_STATE)
    carbon, h1, h2 = 6, 14, 15  # a CH2 away from both forming bonds
    assert {(carbon, h1), (carbon, h2)} <= set(seed_bonds)
    stretched = test_ts_ensemble.saddle_coordinates("A")
    order = np.arange(N_ATOMS)
    order[[h1, h2]] = order[[h2, h1]]

    with ArtifactStore(tmp_path / "s.sqlite") as store:
        previous = previous_level(store, ["B"])
        assert previous.ensemble is not None
        kept, merged = (m.index for m in previous.ensemble.members)
        monkeypatch.setattr(
            test_ts_ensemble,
            "saddle_coordinates",
            lambda tag: stretched[order].copy() if tag == "B" else stretched.copy(),
        )
        outcome = refine_ts_ensemble(previous, job(), store, only_lowest_bool=False)
        assert outcome.failed_reason is None and outcome.ensemble is not None
        assert outcome.geometry is not None
        for member in previous.ensemble.members:  # both refined geometries keep the seed graph
            _, final = _member_rows(outcome.geometry, member, store)
            assert sorted(perceive_bonds(final)) == sorted(seed_bonds)
    assert [m.index for m in outcome.ensemble.members] == [kept]
    assert [(m.kept_index, m.merged_index) for m in outcome.ensemble.merges] == [(kept, merged)]
    assert outcome.ensemble.merges[0].rmsd_angstrom == pytest.approx(0.0, abs=1e-6)


def test_a_graph_changing_refine_is_withheld(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """v0.10.4, R2: a refine level whose geometry perceives another graph is withheld, named."""
    carbon, h1 = 6, 14  # a CH2 H stretched 2.5x away from its carbon: the refined graph unbonds it
    stretched = test_ts_ensemble.saddle_coordinates("A")
    stretched[h1] = stretched[carbon] + 2.5 * (stretched[h1] - stretched[carbon])
    with ArtifactStore(tmp_path / "s.sqlite") as store:
        previous = previous_level(store, ["B"])
        monkeypatch.setattr(test_ts_ensemble, "saddle_coordinates", lambda tag: stretched.copy())
        outcome = refine_ts_ensemble(previous, job(), store, only_lowest_bool=False)
    assert outcome.failed_reason == "identity_changed:h_not_single_parent"
    assert outcome.g_hartree is None and outcome.geometry is None


def outcome_run(store: ArtifactStore, previous: LevelGeometry) -> Any:
    """One refined member's runner result (a cache hit)."""
    assert previous.ensemble is not None
    _, start = _member_rows(previous, previous.ensemble.members[0], store)
    spec = TSSpec(ts_id="t:x", start=start, forming_bonds=FORMING)
    return run_transition_state(spec, recipe(HIGH, TagTS()), store)


@pytest.mark.parametrize(
    ("optimizer", "gate", "reason"),
    [
        ("fail", gates, "ts_search_failed:max_steps"),
        (
            None,
            lambda result: {"mode_count": True, "forming_overlap": False},
            "gate_failed:forming_overlap",
        ),
    ],
)
def test_a_failed_search_or_gate_fails_the_refinement(
    tmp_path: Path, optimizer: str | None, gate: Any, reason: str
) -> None:
    """No energy, a failed ensemble and the member's rows."""
    ts = RefTS()
    ts.fails = optimizer == "fail"
    with ArtifactStore(tmp_path / "s.sqlite") as store:
        previous = previous_level(store, ["B", "far"])
        outcome = refine_ts_ensemble(previous, job(ts, gate), store, only_lowest_bool=False)
    assert (outcome.g_hartree, outcome.geometry, outcome.failed_reason) == (None, None, reason)
    assert outcome.ensemble is not None and outcome.ensemble.failed_reason == reason
    assert len(outcome.samples) == 1  # the first member that fails ends the refinement


def test_the_refined_face_is_judged_on_the_seed_graph(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """ADR-0042: the refined face is judged on the seed graph, also chained."""
    seed_bonds = perceive_bonds(SEED_STATE)
    real = test_ts_ensemble.saddle_coordinates

    end, partner = FORMING[1]  # an end whose V is negative in the seed (end 3: V = -3.88)
    others = sorted({a + b - end for a, b in seed_bonds if end in (a, b)} - {partner})
    assert len(others) == 3

    def stretched(tag: str) -> Any:
        xyz = real(tag)
        for atom in (others[1], others[2]):  # radially from the end, inside the seed graph
            xyz[atom] = xyz[end] + 1.08 * (xyz[atom] - xyz[end])
        return xyz

    with ArtifactStore(tmp_path / "s.sqlite") as store:
        previous = previous_level(store, ["B", "far"])
        monkeypatch.setattr(test_ts_ensemble, "saddle_coordinates", stretched)
        outcome = refine_ts_ensemble(previous, job(), store, only_lowest_bool=True)
        assert outcome.failed_reason is None and outcome.geometry is not None
        assert outcome.geometry.bonds is not None
        assert sorted(outcome.geometry.bonds) == sorted(seed_bonds)
        _, final = _member_rows(outcome.geometry, outcome.geometry.ensemble.members[0], store)
        # v0.10.4: a refined geometry that perceives another graph is withheld by the identity
        # gate (``test_a_graph_changing_refine_is_withheld``), so the refined graph is the seed's
        # and the face is judged on it, also chained. A metal-heavy contact change is the one
        # graph change the gate lets through; ``test_identity_wiring`` pins the face for that.
        seed_graph_face = forming_bond_configuration(final, FORMING, seed_bonds)
        assert sorted(perceive_bonds(final)) == sorted(seed_bonds)
        assert seed_graph_face == tuple(outcome.geometry.ensemble.members[0].face)
        again = refine_ts_ensemble(outcome.geometry, job(), store, only_lowest_bool=True)
    assert again.failed_reason is None and again.geometry is not None
    assert again.geometry.bonds == outcome.geometry.bonds


# --- hessian_methods across a forced refresh --------------------------------------------------


class QuadraticSaddle(TagEngine):
    """A quadratic first-order saddle at TS1a_n whose Hessians alternate their method."""

    methods: ClassVar[list[str]] = []
    offset: ClassVar[float] = 0.0
    """The saddle sits this far (Angstrom, atom 6, x) from TS1a_n, so P-RFO must move."""

    def _evaluate(self, state: MolecularState, *, forces: bool, hessian: bool) -> RawResult:
        matrix = np.asarray(stub_hessian(SEED_XYZ, ONE_IMAGINARY))
        saddle = SEED_XYZ.copy()
        saddle[6, 0] += type(self).offset
        delta = (np.asarray(state.coordinates) - saddle).ravel() / BOHR_ANGSTROM
        method = None
        if hessian:
            method = "analytic" if len(type(self).methods) % 2 == 0 else "finite_difference"
            type(self).methods.append(method)
        return RawResult(
            energy_hartree=-100.0 + 0.5 * float(delta @ matrix @ delta),
            device="cpu",
            forces_hartree_per_bohr=(-(matrix @ delta)).reshape(N_ATOMS, 3).tolist(),
            hessian_hartree_per_bohr2=matrix.tolist() if hessian else None,
            hessian_method=method,
            hessian_max_asymmetry=0.0 if hessian else None,
        )


def test_hessian_methods_are_recorded_per_call_across_a_refresh(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Real P-RFO refreshing every step: one method per exact Hessian, in order, in the row."""
    monkeypatch.setattr(QuadraticSaddle, "methods", [])
    path = tmp_path / "s.sqlite"
    with ArtifactStore(path) as store:
        previous = previous_level(store, ["B"])
        monkeypatch.setitem(ENGINE_CLASSES, "xtb_subprocess", QuadraticSaddle)
        monkeypatch.setattr(QuadraticSaddle, "offset", 0.05)
        options = {"hessian_refresh_steps": 1, "min_initial_overlap": 0.1}
        first = job(PRFOOptimizer(), ts_options=options)
        outcome = refine_ts_ensemble(previous, first, store, only_lowest_bool=True)
        assert outcome.failed_reason is None, outcome.failed_reason
        key = outcome.samples[0].ts_opt_key
        assert key is not None
        row = payload(path, key)
        recorded = row["hessian_methods"]
        assert recorded == QuadraticSaddle.methods[: len(recorded)]
        assert len(recorded) == row["n_hessian_calls"] >= 2
        assert recorded[:2] == ["analytic", "finite_difference"]
        # a hit hides the field from the runner, and the key is the plain runner's
        again = refine_ts_ensemble(previous, first, store, only_lowest_bool=True)
        assert again.g_hartree == outcome.g_hartree and again.samples == outcome.samples
        assert payload(path, key) == row


# --- reoptimize --------------------------------------------------------------------------------


def test_reoptimize_runs_only_the_seeds_and_dedups_them_again(tmp_path: Path) -> None:
    """Two kept geometries that relax to one minimum become one record; no embedding is run."""
    base = water_state()
    nudged = base.model_copy(
        update={"coordinates": [[0.0, 0.0, 0.12], [0.0, 0.77, -0.47], [0.0, -0.77, -0.47]]}
    )
    spec = water()
    calls: list[SpeciesCall] = []
    path = tmp_path / "s.sqlite"
    with ArtifactStore(path) as store:
        outcome: RefinementOutcome = run_refinement(
            "W",
            RefineLevel(level_id="high", kind="reoptimize"),
            store,
            _reoptimize_job(spec, calls, (base, nudged)),
        )
    assert outcome.failed_reason is None and outcome.geometry is not None
    (call,) = calls
    result = call.result
    assert result is not None
    assert len(result.ensemble.records) == 1
    assert len(result.ensemble.records[0].source_ids) == 2  # both seeds converged to it
    pool = payload(path, result.keys["conformer_search"][0])
    seeds = {m["id"] for m in pool["members"] if m["origin"] == "seed"}
    assert set(pool["pre_dedup_survivors"]) == seeds and len(seeds) == 2
    assert outcome.geometry.species[0] == tuple(r.state for r in result.ensemble.records)
    assert outcome.g_hartree == result.ensemble.ensemble_gibbs_hartree


def _reoptimize_job(spec: Any, calls: list[SpeciesCall], seeds: Any) -> RefineJob:
    species = SpeciesJob(
        items=[BoundSpecies("W", "t1", 0, 1, spec)],
        recipe=uff_recipe(),
        single_point=None,
        empty_reason=lambda reasons: _classify(reasons)[0],
        after=calls.append,
    )
    return RefineJob(LevelGeometry(species={0: seeds}), species=species)
