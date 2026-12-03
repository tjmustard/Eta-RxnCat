"""Cure adoption: stall and death codes, no rows, old rows and the cap (v0.8.0, slice 06).

Mission R5, R30, R32, R33. The ensemble runs on the stub surface of ``test_ts_ensemble``; the
species runs on butane and UFF.
"""

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import pytest
from orchestrator_helpers import ImaginaryUFF, butane, uff_recipe
from stall_stubs import StallingRelax, stall_error
from test_ts_ensemble import (
    CORE,
    OPTIONS,
    REACTANTS,
    TagRelax,
    ensemble,
    gates,
    reasons,
    recipe,
    seed_spec,
    tag_engine,
)

from eta_rxncat.conformers import EnsembleEmptyError
from eta_rxncat.core import MolecularState, TSEnsembleOptions
from eta_rxncat.core.models import ScalarValue
from eta_rxncat.engines import Engine
from eta_rxncat.optimize import (
    GeometricOptimizer,
    OptimizerWorkerDiedError,
    OptimizerWorkerError,
)
from eta_rxncat.orchestrator import ENGINE_CLASSES, Recipe, run_species, run_ts_ensemble_detailed
from eta_rxncat.orchestrator.ts_ensemble import _PreRelax
from eta_rxncat.store import ArtifactStatus, ArtifactStore, build_stage_key

__all__ = ["tag_engine"]  # the autouse fixture that routes xtb_subprocess to the tag engine

STALL = "pre_relax_failed:OptimizerStallError"
OLD = "pre_relax_failed:PreRelaxTimeout"
TWO = TSEnsembleOptions(sampler="etkdg", n_perturb=20, max_research=2)


def pre_relax_rows(path: Path) -> int:
    """The number of ``constrained_preopt`` rows in the store."""
    with ArtifactStore(path) as store:
        return len(list(store.query("constrained_preopt")))


# --- Requirement 2: a pre-relax stall excludes the member, writes no row, is retried -------------


def test_a_pre_relax_stall_writes_no_row_and_a_rerun_retries_it(tmp_path: Path) -> None:
    """One stalled and one good sample give one row; the rerun runs only the stalled one."""
    path = tmp_path / "s.sqlite"
    first, relax = ensemble(path, relax=StallingRelax(["stall", "B"]), options=TWO)
    assert reasons(first.ensemble) == {1: STALL}
    assert relax.calls == 2
    assert pre_relax_rows(path) == 1
    assert first.metrics["constrained_preopt"].rows_created == 1
    (stall,) = first.stalls
    assert (stall.index, stall.budget_kind, stall.budget_s) == (1, "inactivity", 90.0)
    assert stall.last_gap_s == 90.25
    assert first.samples[1].pre_relax_key is not None  # the key a rerun will fill

    second, again = ensemble(path, relax=TagRelax(["A"]), options=TWO)
    assert again.calls == 1
    assert reasons(second.ensemble) == {} and second.stalls == ()
    assert pre_relax_rows(path) == 2


def test_a_dead_worker_raises_out_of_the_ensemble_and_writes_no_row(tmp_path: Path) -> None:
    """The caller stops the node; nothing is cached for that sample."""
    path = tmp_path / "s.sqlite"
    with pytest.raises(OptimizerWorkerDiedError) as info:
        ensemble(path, relax=StallingRelax(["B", "died"]), options=TWO)
    assert info.value.exit_code == -9
    assert pre_relax_rows(path) == 1


class OtherError(TagRelax):
    """A minimizer whose worker reports another geomeTRIC exception."""

    def minimize(self, state: MolecularState, engine: Engine, **kwargs: Any) -> Any:
        """Always raise ``OptimizerWorkerError``."""
        raise OptimizerWorkerError("geometric_other:ZeroDivisionError")


def test_another_worker_error_propagates_uncached(tmp_path: Path) -> None:
    """An arbitrary geomeTRIC exception is not classified and writes nothing."""
    path = tmp_path / "s.sqlite"
    with pytest.raises(OptimizerWorkerError):
        ensemble(path, relax=OtherError(), options=TWO)
    assert pre_relax_rows(path) == 0


# --- Requirements 5 and 6: old rows replay; the cap counts them with new stalls -----------------


class Recording(TagRelax):
    """``TagRelax`` that keeps the state of every pre-relaxation."""

    def __init__(self) -> None:
        """Start with no states."""
        super().__init__()
        self.states: list[MolecularState] = []

    def minimize(
        self,
        state: MolecularState,
        engine: Engine,
        *,
        frozen_atom_indices: Sequence[int] = (),
        dihedral_constraints: Sequence[Any] = (),
        options: Mapping[str, ScalarValue] | None = None,
    ) -> Any:
        """Record the start, then behave as ``TagRelax``."""
        self.states.append(state)
        return super().minimize(
            state,
            engine,
            frozen_atom_indices=frozen_atom_indices,
            dihedral_constraints=dihedral_constraints,
            options=options,
        )


def plant_old_timeout(path: Path, state: MolecularState) -> dict[str, Any]:
    """Write the row a v0.7.1 run cached for a timed-out pre-relaxation of ``state``."""
    payload: dict[str, Any] = {
        "failed_reason": OLD,
        "message": "the pre-relaxation exceeded its 600.0 s wall budget",
        "wall_time_s": 600.5,
        "budget_s": 600.0,
        "load1": 1.0,
        "budget_kind": "load_scaled_wall",
    }
    with ArtifactStore(path) as store:
        stage = _PreRelax(recipe(), store, TagRelax(), CORE)
        key = build_stage_key(state, stage.stage(), stage.engine.identity)
        store.put(key, ArtifactStatus.COMPLETED, payload)
    return payload


def test_an_old_timeout_row_replays_and_counts_with_a_new_stall(tmp_path: Path) -> None:
    """One old row and one new stall reach a cap of 2; the third sample is never run."""
    probe = Recording()
    ensemble(tmp_path / "probe.sqlite", relax=probe, options=OPTIONS)
    path = tmp_path / "s.sqlite"
    plant_old_timeout(path, probe.states[0])
    relax = StallingRelax(["stall"])
    with ArtifactStore(path) as store:
        run = run_ts_ensemble_detailed(
            seed_spec(),
            recipe(),
            store,
            optimizer=relax,
            core_indices=CORE,
            pathway="endo",
            reactant_key=REACTANTS,
            options=OPTIONS,
            member_gates=gates,
            max_pre_relax_timeouts=2,
        )
    assert reasons(run.ensemble) == {1: OLD, 2: STALL}
    assert run.stall_cap_reached_bool and relax.calls == 1
    assert [s.index for s in run.samples] == [0, 1, 2]
    assert run.ensemble.excluded[0].pre_relax_wall_time_s == 600.5
    assert [s.index for s in run.stalls] == [2]
    assert pre_relax_rows(path) == 1


def test_one_stall_alone_does_not_reach_the_cap(tmp_path: Path) -> None:
    """Without the old row the same run samples on."""
    with ArtifactStore(tmp_path / "s.sqlite") as store:
        run = run_ts_ensemble_detailed(
            seed_spec(),
            recipe(),
            store,
            optimizer=StallingRelax(["stall"]),
            core_indices=CORE,
            pathway="endo",
            reactant_key=REACTANTS,
            options=TWO,
            member_gates=gates,
            max_pre_relax_timeouts=2,
        )
    assert not run.stall_cap_reached_bool and len(run.samples) == 3


# --- Requirement 4: the species path -------------------------------------------------------------


class StallingOptimizer(GeometricOptimizer):
    """A real optimizer whose chosen ``minimize`` calls stall (zero based) or lose the worker."""

    def __init__(self, stall_calls: Sequence[int] = (), died_calls: Sequence[int] = ()) -> None:
        """Start the count."""
        super().__init__(process="inline")
        self.stall_calls = set(stall_calls)
        self.died_calls = set(died_calls)
        self.calls = 0

    def minimize(self, state: MolecularState, engine: Engine, **kwargs: Any) -> Any:
        """Fail as scripted, else minimise."""
        call, self.calls = self.calls, self.calls + 1
        if call in self.stall_calls:
            raise stall_error()
        if call in self.died_calls:
            raise OptimizerWorkerDiedError(-9)
        return super().minimize(state, engine, **kwargs)


def with_optimizer(optimizer: GeometricOptimizer) -> Recipe:
    """The UFF recipe on ``optimizer``."""
    base = uff_recipe()
    return Recipe(base.name, base.engine_stage, optimizer)


def opt_rows(path: Path) -> int:
    """The number of ``geometry_opt`` rows in the store."""
    with ArtifactStore(path) as store:
        return len(list(store.query("geometry_opt")))


def test_a_species_stall_drops_the_conformer_and_writes_no_row(tmp_path: Path) -> None:
    """``optimizer_stall`` drops the conformer; a rerun retries only it."""
    path = tmp_path / "s.sqlite"
    optimizer = StallingOptimizer(stall_calls=[0])
    with ArtifactStore(path) as store:
        first = run_species(butane(), with_optimizer(optimizer), store)
    assert [reason for _, reason in first.dropped].count("optimizer_stall") == 1
    assert opt_rows(path) == optimizer.calls - 1

    retry = StallingOptimizer()
    with ArtifactStore(path) as store:
        second = run_species(butane(), with_optimizer(retry), store)
    assert retry.calls == 1
    assert "optimizer_stall" not in [reason for _, reason in second.dropped]
    assert opt_rows(path) == optimizer.calls


def test_every_species_conformer_stalling_empties_the_ensemble(tmp_path: Path) -> None:
    """The error carries the reason for each conformer; the store holds no optimization."""
    path = tmp_path / "s.sqlite"
    with ArtifactStore(path) as store, pytest.raises(EnsembleEmptyError) as info:
        run_species(butane(), with_optimizer(StallingOptimizer(range(100))), store)
    assert {reason for _, reason in info.value.reasons} == {"optimizer_stall"}
    assert opt_rows(path) == 0


def test_a_species_worker_death_propagates_and_writes_no_row(tmp_path: Path) -> None:
    """The species run stops; slice 08 records it."""
    path = tmp_path / "s.sqlite"
    with ArtifactStore(path) as store, pytest.raises(OptimizerWorkerDiedError):
        run_species(butane(), with_optimizer(StallingOptimizer(died_calls=[0])), store)
    assert opt_rows(path) == 0


def test_a_stalled_imaginary_mode_push_drops_the_conformer(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A stall in either push direction is ``optimizer_stall``, not ``optimization_failed``."""
    path = tmp_path / "s.sqlite"
    clean = StallingOptimizer()
    with ArtifactStore(tmp_path / "clean.sqlite") as store:
        run_species(butane(), with_optimizer(clean), store)
    ImaginaryUFF.hessian_calls = 0
    ImaginaryUFF.imaginary_calls = frozenset({1})
    monkeypatch.setitem(ENGINE_CLASSES, "rdkit_ff", ImaginaryUFF)
    # the first call after the survivors' optimizations is the first push direction
    with ArtifactStore(path) as store:
        result = run_species(
            butane(), with_optimizer(StallingOptimizer(stall_calls=[clean.calls])), store
        )
    assert [reason for _, reason in result.dropped].count("optimizer_stall") == 1
    dropped = [d for d in result.frequency_dispositions if d.kind == "dropped"]
    assert [d.reason for d in dropped] == ["optimizer_stall"]
