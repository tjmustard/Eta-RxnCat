"""Chained refinements start from the latest changed geometry (v0.8.0, slice 21; mission R64).

The toy plan of ``test_scheduler`` with three fake refinement levels that differ in an engine
option. At the first, ``high``, the TS search and the minimizer end on a slightly moved geometry
and the Hessian is stiffer, so a geometry or a free energy correction taken from the opt level
cannot be mistaken for ``high``'s.
"""

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from test_refine_scheduler import (  # noqa: F401 - ``reference_stubs`` is the autouse fixture
    NODES,
    RefTS,
    payload,
    reference_stubs,
)
from test_scheduler import (  # noqa: F401 - ``stubs`` is the autouse fixture
    HybridMinimizer,
    SurfaceEngine,
    store_rows,
    stubs,
    toy_plan,
)

import eta_rxncat.orchestrator.scheduler as module
from eta_rxncat.conformers.ts_sampler import _digest
from eta_rxncat.core import (
    MolecularState,
    OptimizationResult,
    RunPlan,
    SchedulerRun,
    SpeciesUnitRecord,
    StageConfig,
    TSSearchResult,
    TSUnitRecord,
)
from eta_rxncat.core.models import ScalarValue
from eta_rxncat.engines import Engine, RawResult
from eta_rxncat.orchestrator.scheduler import canonical_json, result_projection, run_plan
from eta_rxncat.store import geometry_payload

ACCURACY = {"high": 0.5, "l2": 0.7, "l3": 0.8}
SHIFT = {0.5: 0.25, 0.7: 0.4, 0.8: 0.6}
"""The energy (Eh) each refinement level adds, by its ``accuracy`` option."""

SPECIES = ("R", "Dn", "Dx")
TS_NODES = ("TSn", "TSx")


class ChainEngine(SurfaceEngine):
    """``SurfaceEngine`` with a shifted energy per level and a stiffer Hessian at ``high``."""

    def _evaluate(self, state: MolecularState, *, forces: bool, hessian: bool) -> RawResult:
        raw = super()._evaluate(state, forces=forces, hessian=hessian)
        accuracy = float(self.stage.options.get("accuracy", 1.0))
        matrix = raw.hessian_hartree_per_bohr2
        if matrix is not None and accuracy == ACCURACY["high"]:
            matrix = (1.44 * np.asarray(matrix)).tolist()
        return RawResult(
            energy_hartree=raw.energy_hartree + SHIFT.get(accuracy, 0.0),
            device=raw.device,
            forces_hartree_per_bohr=raw.forces_hartree_per_bohr,
            hessian_hartree_per_bohr2=matrix,
            hessian_method=raw.hessian_method,
            hessian_max_asymmetry=raw.hessian_max_asymmetry,
        )


class MovingTS(RefTS):
    """``RefTS`` whose saddle is the tag's with the atoms from index 6 moved by 0.002 Angstrom."""

    def find_saddle(
        self,
        state: MolecularState,
        engine: Engine,
        *,
        forming_bonds: Sequence[tuple[int, int]] = (),
        options: Mapping[str, ScalarValue] | None = None,
    ) -> TSSearchResult:
        """The parent's result on the moved geometry."""
        result = super().find_saddle(state, engine, forming_bonds=forming_bonds, options=options)
        xyz = np.asarray(result.final_state.coordinates, dtype=np.float64)
        xyz[6:] += np.array([0.0, 2.0e-3, 0.0])
        moved = result.final_state.model_copy(update={"coordinates": xyz.tolist()})
        return result.model_copy(update={"final_state": moved})


class MovingMinimizer(HybridMinimizer):
    """``HybridMinimizer`` whose small-species minimum is scaled by 1.002 about its centre."""

    def minimize(self, state: MolecularState, engine: Any, **kwargs: Any) -> OptimizationResult:
        """The parent's result, scaled if the species is not the TS surface."""
        result = super().minimize(state, engine, **kwargs)
        if len(state.symbols) > 3:
            return result
        xyz = np.asarray(result.final_state.coordinates, dtype=np.float64)
        centre = xyz.mean(axis=0)
        moved = result.final_state.model_copy(
            update={"coordinates": (centre + 1.002 * (xyz - centre)).tolist()}
        )
        return result.model_copy(update={"final_state": moved})


@pytest.fixture(autouse=True)
def chain_stubs(reference_stubs: None, monkeypatch: pytest.MonkeyPatch) -> None:  # noqa: F811
    """The moving search and minimizer at ``high`` only, and fresh engine counters."""
    monkeypatch.setattr(
        module, "_ts_optimizer", lambda level: MovingTS() if level.level_id == "high" else RefTS()
    )
    monkeypatch.setattr(
        module,
        "_minimizer",
        lambda level: MovingMinimizer() if level.level_id == "high" else HybridMinimizer(),
    )
    monkeypatch.setattr(ChainEngine, "built", 0)
    monkeypatch.setattr(ChainEngine, "evaluations", 0)


def chain_plan(*entries: tuple[str, str]) -> RunPlan:
    """The toy plan refined by ``(level id, kind)`` entries, with no pruning."""
    base = toy_plan(exo=("seed",))
    high = next(level for level in base.levels if level.id == "high")
    levels = [base.levels[0]] + [
        high.model_copy(
            update={
                "id": level_id,
                "engine_stage": high.engine_stage.model_copy(
                    update={"options": {"accuracy": accuracy}}
                ),
            }
        )
        for level_id, accuracy in ACCURACY.items()
    ]
    refine_levels = [
        {"level_id": level_id, "kind": kind, "only_lowest_bool": kind == "ts_refine"}
        for level_id, kind in entries
    ]
    graph = base.graph.model_copy(update={"pathway_pruning_rules": []})
    return toy_plan(exo=("seed",), levels=levels, refine_levels=refine_levels, graph=graph)


def factory(stage: StageConfig) -> type[ChainEngine]:
    """Every stage runs on ``ChainEngine``."""
    return ChainEngine


def run(plan: RunPlan, path: Path) -> SchedulerRun:
    """Run ``plan`` on the fake engine."""
    return run_plan(plan, path, _engine_factory=factory)


TS_CHAIN = (("high", "ts_refine"), ("l2", "single_point"), ("l3", "ts_refine"))
SPECIES_CHAIN = (("high", "reoptimize"), ("l2", "single_point"), ("l3", "reoptimize"))


def ts_unit(record: SchedulerRun, node_id: str, level_id: str) -> TSUnitRecord:
    """The one TS unit of a node at a level."""
    (unit,) = (u for u in record.ts_units if (u.node_id, u.level_id) == (node_id, level_id))
    return unit


def species_unit(record: SchedulerRun, node_id: str, level_id: str) -> SpeciesUnitRecord:
    """The one species unit of a node at a level."""
    (unit,) = (u for u in record.species_units if (u.node_id, u.level_id) == (node_id, level_id))
    return unit


def member_geometry(path: Path, unit: TSUnitRecord) -> MolecularState:
    """The converged geometry of the unit's only member, from its ``ts_opt`` row."""
    assert unit.ensemble is not None
    (member,) = unit.ensemble.members
    sample = next(s for s in unit.samples if s.index == member.index)
    assert sample.ts_opt_key is not None
    row = payload(path, sample.ts_opt_key)
    row.pop("hessian_methods", None)
    return TSSearchResult.model_validate(row).final_state


def correction(path: Path, unit: TSUnitRecord) -> float:
    """``G - E_freq`` of the unit's only member."""
    assert unit.ensemble is not None
    (member,) = unit.ensemble.members
    sample = next(s for s in unit.samples if s.index == member.index)
    assert sample.frequency_key is not None
    return member.G_hartree - float(payload(path, sample.frequency_key)["energy_hartree"])


# --- Transition states ----------------------------------------------------------------------


def test_a_ts_refine_after_a_single_point_starts_from_the_earlier_refined_ts(
    tmp_path: Path,
) -> None:
    """The audit's 3a repro inverted: L3 starts from L1's refined TS, not the opt level's."""
    path = tmp_path / "s.sqlite"
    record = run(chain_plan(*TS_CHAIN), path)
    for node_id in TS_NODES:
        assert record.nodes[node_id].status == "computed"
        opt = member_geometry(path, ts_unit(record, node_id, "low"))
        first = member_geometry(path, ts_unit(record, node_id, "high"))
        assert _digest(first) != _digest(opt)
        third = ts_unit(record, node_id, "l3")
        assert third.ensemble is not None
        (member,) = third.ensemble.members
        assert member.start_sha256 == _digest(first)
        assert third.samples[0].ts_opt_key != ts_unit(record, node_id, "high").samples[0].ts_opt_key


def test_a_single_point_after_a_ts_refine_uses_its_geometry_and_correction(
    tmp_path: Path,
) -> None:
    """``G = E(L2) + (G - E_freq)(L1)`` on L1's TS; the opt correction gives another G."""
    path = tmp_path / "s.sqlite"
    record = run(chain_plan(("high", "ts_refine"), ("l2", "single_point")), path)
    for node_id in TS_NODES:
        low, first, second = (ts_unit(record, node_id, k) for k in ("low", "high", "l2"))
        assert second.ensemble is not None
        (member,) = second.ensemble.members
        sample = next(s for s in second.samples if s.index == member.index)
        # the single point's rows are L1's, and its own row holds L1's member geometry
        assert sample.ts_opt_key == first.samples[0].ts_opt_key
        (task,) = (t for t in record.tasks if (t.node_id, t.level_id) == (node_id, "l2"))
        (sp_key,) = task.stage_keys
        row = payload(path, sp_key)
        assert row["geometry"] == geometry_payload(member_geometry(path, first))
        assert row["geometry"] != geometry_payload(member_geometry(path, low))
        assert member.G_hartree == pytest.approx(
            row["energy_hartree"] + correction(path, first), abs=1e-12
        )
        swapped = row["energy_hartree"] + correction(path, low)
        assert abs(member.G_hartree - swapped) > 1e-4
        assert record.nodes[node_id].g_hartree_by_level["l2"] == second.ensemble.G_pathway_hartree


# --- Species --------------------------------------------------------------------------------


def test_a_species_single_point_replays_the_reoptimize_and_the_next_one_is_seeded_by_it(
    tmp_path: Path,
) -> None:
    """L2 adds only single-point rows on L1's geometries; L3 is seeded with them."""
    path = tmp_path / "s.sqlite"
    record = run(chain_plan(*SPECIES_CHAIN), path)
    l2_tasks = [t for t in record.tasks if t.level_id == "l2" and t.node_id in SPECIES]
    assert {t.stage_kind for t in l2_tasks} == {
        "conformer_search",
        "geometry_opt",
        "frequency",
        "single_point",
    }
    replayed = [t for t in l2_tasks if t.stage_kind != "single_point"]
    assert sum(t.rows_created + t.engine_calls for t in replayed) == 0
    assert sum(t.rows_created for t in l2_tasks) == 1  # R's; Dn and Dx are the same water
    for node_id in SPECIES:
        opt, first, second, third = (
            species_unit(record, node_id, k) for k in ("low", "high", "l2", "l3")
        )
        for kind in ("conformer_search", "geometry_opt", "frequency"):
            assert second.stage_keys[kind] == first.stage_keys[kind]
        (opt_key,) = first.stage_keys["geometry_opt"]
        (low_key,) = opt.stage_keys["geometry_opt"]
        optimized = payload(path, opt_key)
        assert optimized["final_xyz"] != payload(path, low_key)["final_xyz"]
        (sp_key,) = second.stage_keys["single_point"]
        single = payload(path, sp_key)
        (freq_key,) = first.stage_keys["frequency"]
        assert single["geometry"] == payload(path, freq_key)["geometry"]
        g = record.nodes[node_id].g_hartree_by_level
        expected = single["energy_hartree"] + g["high"] - optimized["final_energy_hartree"]
        assert g["l2"] == pytest.approx(expected, abs=1e-12)
        low_correction = g["low"] - payload(path, low_key)["final_energy_hartree"]
        assert abs(g["l2"] - (single["energy_hartree"] + low_correction)) > 1e-4
        (search_key,) = third.stage_keys["conformer_search"]
        seeds = [m for m in payload(path, search_key)["members"] if m["origin"] == "seed"]
        assert [m["xyz"] for m in seeds] == [optimized["final_xyz"]]


# --- Reruns ---------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "entries",
    [
        TS_CHAIN,
        SPECIES_CHAIN,
        (("high", "reoptimize"), ("high", "ts_refine"), ("l2", "single_point")),
    ],
    ids=["ts", "species", "both"],
)
def test_an_all_hit_rerun_of_a_chain_builds_nothing(
    tmp_path: Path, entries: tuple[tuple[str, str], ...]
) -> None:
    """R47: no new row, no engine call, no engine, and the same projection and units."""
    path = tmp_path / "s.sqlite"
    plan = chain_plan(*entries)
    first = run(plan, path)
    assert all(first.nodes[n].status == "computed" for n in NODES)
    built, calls, rows = ChainEngine.built, ChainEngine.evaluations, store_rows(path)
    assert built > 0 and calls > 0
    again = run(plan, path)
    assert {t.status for t in again.tasks} == {"cached"}
    assert all(t.engine_calls == t.rows_created == 0 for t in again.tasks)
    assert (ChainEngine.built, ChainEngine.evaluations) == (built, calls)
    assert store_rows(path) == rows
    assert canonical_json(result_projection(again)) == canonical_json(result_projection(first))
    assert again.ts_units == first.ts_units
    assert again.species_units == first.species_units
