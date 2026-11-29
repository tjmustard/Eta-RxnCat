"""``run_species`` keeps a stall's budget fields (v0.8.0, slice 19; R61). Nothing is cached."""

from pathlib import Path
from typing import Any

import pytest
from orchestrator_helpers import UFF, ImaginaryUFF, butane, rows, water
from stall_stubs import stall_error

from eta_rxncat.conformers import EnsembleEmptyError
from eta_rxncat.core import MolecularState
from eta_rxncat.optimize import GeometricOptimizer
from eta_rxncat.orchestrator import Recipe, run_species
from eta_rxncat.orchestrator import species as module
from eta_rxncat.orchestrator.species import SpeciesEnsembleEmptyError, SpeciesStall
from eta_rxncat.store import ArtifactStore

BUDGET = ("inactivity", 90.0, 90.25)


class StallingMinimizer(GeometricOptimizer):
    """geomeTRIC whose listed calls (zero-based) stall."""

    def __init__(self, *stall_calls: int) -> None:
        """Stall on ``stall_calls``."""
        super().__init__()
        self.stall_calls = set(stall_calls)
        self.calls = 0

    def minimize(self, state: MolecularState, engine: Any, **kwargs: Any) -> Any:
        """Raise the stall on a listed call, else minimize."""
        call, self.calls = self.calls, self.calls + 1
        if call in self.stall_calls:
            raise stall_error()
        return super().minimize(state, engine, **kwargs)


def fields(stall: SpeciesStall) -> tuple[str, float, float]:
    """The budget fields."""
    return stall.budget_kind, stall.budget_s, stall.last_gap_s


def test_a_stalled_conformer_is_kept_on_the_result(tmp_path: Path) -> None:
    """One conformer stalls, the rest build the ensemble; no row for the stall."""
    spec = butane()
    recipe = Recipe("uff", UFF, StallingMinimizer(0))
    with ArtifactStore(tmp_path / "s.sqlite") as store:
        result = run_species(spec, recipe, store)
    (stall,) = result.stalls
    assert fields(stall) == BUDGET
    assert (stall.conformer_id, "optimizer_stall") in result.dropped
    stored = rows(tmp_path / "s.sqlite")
    assert result.keys["geometry_opt"][0] not in stored


def test_the_empty_ensemble_carries_the_stalls(tmp_path: Path) -> None:
    """Every conformer stalls: the error has them, and the base class still catches it."""
    spec = water()
    recipe = Recipe("uff", UFF, StallingMinimizer(0, 1))
    with ArtifactStore(tmp_path / "s.sqlite") as store, pytest.raises(EnsembleEmptyError) as info:
        run_species(spec, recipe, store)
    error = info.value
    assert isinstance(error, SpeciesEnsembleEmptyError)
    assert [s.conformer_id for s in error.species_stalls] == [i for i, _ in error.reasons]
    assert error.species_stalls
    assert {fields(s) for s in error.species_stalls} == {BUDGET}


def test_a_stalled_push_is_recorded(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A stall in the imaginary-mode push names the pushed conformer."""
    monkeypatch.setitem(module.ENGINE_CLASSES, "rdkit_ff", ImaginaryUFF)
    monkeypatch.setattr(ImaginaryUFF, "imaginary_calls", frozenset({1}))
    monkeypatch.setattr(ImaginaryUFF, "hessian_calls", 0)
    spec = water()
    # n_embed=2 gives one conformer after dedup: calls 0-1 optimize, call 2 is the first push
    probe = StallingMinimizer()
    with ArtifactStore(tmp_path / "probe.sqlite") as store:
        run_species(spec, Recipe("uff", UFF, probe), store)
    survivors = probe.calls - 2  # the two push directions come last
    monkeypatch.setattr(ImaginaryUFF, "hessian_calls", 0)
    recipe = Recipe("uff", UFF, StallingMinimizer(survivors))
    with ArtifactStore(tmp_path / "s.sqlite") as store, pytest.raises(EnsembleEmptyError) as info:
        run_species(spec, recipe, store)
    error = info.value
    assert isinstance(error, SpeciesEnsembleEmptyError)
    (stall,) = error.species_stalls
    assert fields(stall) == BUDGET
    assert (stall.conformer_id, "optimizer_stall") in error.reasons


def test_a_failed_pool_carries_no_stall(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The conformer search's own empty error still has ``species_stalls`` ``()``."""

    def empty(*args: Any, **kwargs: Any) -> Any:
        raise EnsembleEmptyError([(0, "embed_failed")])

    monkeypatch.setattr(module, "generate", empty)
    with ArtifactStore(tmp_path / "s.sqlite") as store, pytest.raises(EnsembleEmptyError) as info:
        run_species(water(), Recipe("uff", UFF, GeometricOptimizer()), store)
    assert isinstance(info.value, SpeciesEnsembleEmptyError)
    assert info.value.species_stalls == ()
    assert info.value.reasons == ((0, "embed_failed"),)
