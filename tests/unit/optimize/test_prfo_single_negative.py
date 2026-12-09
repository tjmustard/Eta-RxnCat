"""Tests for the single-negative-mode first pick (v0.10.4, slice 15; TJ C; ADR-0101).

The surfaces are exact quadratics about a four-atom reference whose projected Hessian is built
from chosen eigenvalues and chosen overlaps of the eigenvectors with the forming stretch, so the
first-step pick is decided by the real ``_projected_eigen`` and eigenvalue count, never mocked.
"""

import hashlib
from collections.abc import Sequence
from pathlib import Path
from typing import Any, ClassVar

import numpy as np
import numpy.typing as npt
import pytest

from eta_rxncat.core import (
    EngineIdentity,
    InitialModePick,
    MolecularState,
    StageConfig,
    TSSearchResult,
)
from eta_rxncat.engines import Engine, OptionSpec
from eta_rxncat.engines.base import RawResult
from eta_rxncat.engines.units import BOHR_ANGSTROM
from eta_rxncat.optimize import PRFOOptimizer, TSSearchFailedError
from eta_rxncat.optimize import prfo_single_negative as module
from eta_rxncat.optimize.prfo import _Search, forming_stretch, rigid_complement
from eta_rxncat.optimize.prfo_single_negative import (
    SINGLE_NEGATIVE_BAR_HARTREE_PER_BOHR2,
    SingleNegativePRFOOptimizer,
    _SingleNegativeSearch,
    count_below_bar,
)

Array = npt.NDArray[np.float64]
REFERENCE = np.array([[0.0, 0.0, 0.0], [2.0, 0.0, 0.0], [0.3, 1.9, 0.2], [0.5, 0.4, 2.1]]).ravel()
BONDS = [(0, 3)]
STAGE = StageConfig(kind="ts_opt", engine="xtb_subprocess", method="model-surface")
SPREAD = (0.5, 0.5, 0.5, 0.5, 0.0, 0.0)
"""Four modes share the stretch equally: the largest overlap, 0.5, is below the 0.60 floor."""
CONCENTRATED = (0.8, 0.6, 0.0, 0.0, 0.0, 0.0)
"""Mode 0 has overlap 0.8: the base pick accepts it."""
SUFFIX = "; single_negative not applied: {k} projected eigenvalues below -0.001 Eh/Bohr^2"


def state_at(x_bohr: Array) -> MolecularState:
    """A neutral four-atom state (H, C, O, C) at flat Bohr coordinates."""
    return MolecularState(
        symbols=["H", "C", "O", "C"],
        coordinates=(x_bohr.reshape(-1, 3) * BOHR_ANGSTROM).tolist(),
        charge=0,
        spin_multiplicity=2,  # H + C + O + C: 21 electrons
    )


def hessian_with(eigenvalues: Sequence[float], overlaps: Sequence[float]) -> tuple[Array, Array]:
    """A Cartesian Hessian whose ascending projected eigenvalues and stretch overlaps are given.

    Returns the Hessian and the unit eigenvector of the first (lowest) mode, Cartesian. The
    eigenvector columns are those of the Householder reflection mapping the stretch's coordinates
    onto ``overlaps``, so mode k has |overlap| ``overlaps[k]`` with the projected stretch.
    """
    complement, _ = rigid_complement(REFERENCE)
    stretch = complement.T @ forming_stretch(REFERENCE, BONDS)
    stretch = stretch / np.linalg.norm(stretch)
    target = np.asarray(overlaps, dtype=np.float64)
    assert abs(float(np.linalg.norm(target)) - 1.0) < 1e-12
    u = stretch - target
    reflection = np.eye(6) - 2.0 * np.outer(u, u) / float(u @ u)
    projected = reflection @ np.diag(eigenvalues) @ reflection.T
    return complement @ projected @ complement.T, complement @ reflection[:, 0]


class QuadraticEngine(Engine):
    """An exact quadratic about ``REFERENCE`` with a constant Hessian (tests only)."""

    tag = "xtb_subprocess"
    ENGINE_IMPL: ClassVar[int] = 1
    OPTIONS: ClassVar[dict[str, OptionSpec]] = {}

    def __init__(self, hessian: Array) -> None:
        """Keep the constant Hessian."""
        super().__init__(STAGE)
        self.hessian = 0.5 * (hessian + hessian.T)  # exactly symmetric, as PotentialResult needs
        self.log: list[bool] = []

    @property
    def identity(self) -> EngineIdentity:
        """A fixed fake identity."""
        return EngineIdentity(name="xtb_subprocess", version="model-surface")

    def _evaluate(self, state: MolecularState, *, forces: bool, hessian: bool) -> RawResult:
        self.log.append(hessian)
        d = np.asarray(state.coordinates, dtype=np.float64).ravel() / BOHR_ANGSTROM - REFERENCE
        gradient = self.hessian @ d
        return RawResult(
            energy_hartree=0.5 * float(d @ self.hessian @ d),
            device="cpu",
            forces_hartree_per_bohr=(-gradient).reshape(-1, 3).tolist() if forces else None,
            hessian_hartree_per_bohr2=self.hessian.tolist() if hessian else None,
            hessian_method="analytic" if hessian else None,
            hessian_max_asymmetry=0.0 if hessian else None,
        )


def build(eigenvalues: Sequence[float], overlaps: Sequence[float]) -> tuple[Array, Array, Array]:
    """The Hessian, the lowest mode and a start displaced from the reference along that mode."""
    hessian, mode = hessian_with(eigenvalues, overlaps)
    return hessian, mode, REFERENCE + 0.05 * mode


def outcome(
    optimizer: PRFOOptimizer, eigenvalues: Sequence[float], overlaps: Sequence[float]
) -> tuple[TSSearchResult | None, TSSearchFailedError | None, QuadraticEngine]:
    """Run ``optimizer`` on the quadratic; return the result or the failure, and the engine."""
    hessian, _, start = build(eigenvalues, overlaps)
    engine = QuadraticEngine(hessian)
    try:
        result = optimizer.find_saddle(state_at(start), engine, forming_bonds=BONDS)
    except TSSearchFailedError as exc:
        return None, exc, engine
    return result, None, engine


def test_the_synchronous_toy_is_refused_by_the_base_and_accepted_by_the_new_pick() -> None:
    """One negative mode with overlap 0.5 (below 0.60): the base fails, the new pick converges."""
    values = [-0.1, 0.2, 0.3, 0.4, 0.5, 0.6]
    base_result, base_error, _ = outcome(PRFOOptimizer(), values, SPREAD)
    assert base_result is None
    assert base_error is not None
    assert base_error.reason == "no_reaction_mode"
    assert base_error.steps == ()
    result, error, engine = outcome(SingleNegativePRFOOptimizer(), values, SPREAD)
    assert error is None
    assert result is not None
    assert result.converged
    pick = result.initial_mode
    assert isinstance(pick, InitialModePick)
    assert pick.rule == "single_negative"
    assert pick.n_negative == 1
    assert pick.followed_index == 0
    assert pick.followed_eigenvalue_hartree_per_bohr2 == pytest.approx(-0.1, abs=1e-9)
    assert pick.forming_overlap_followed == pytest.approx(0.5, abs=0.03)  # the stretch at the start
    assert pick.forming_overlap_best == pytest.approx(0.5, abs=0.03)
    assert pick.forming_overlap_best < 0.60
    final = np.asarray(result.final_state.coordinates, dtype=np.float64).ravel() / BOHR_ANGSTROM
    assert (
        float(np.max(np.abs(final - REFERENCE))) < 2e-2
    )  # the quadratic saddle, within the gradient criterion
    assert engine.log[0] is True  # the pick used the start's own Hessian: no extra engine call


def test_the_new_optimizer_keeps_the_base_identity_and_options() -> None:
    """The recorded optimizer identity and the options are the base's, so no option key moves."""
    base, new = PRFOOptimizer(), SingleNegativePRFOOptimizer()
    assert new.identity == base.identity
    assert dict(new.OPTIONS) == dict(base.OPTIONS)
    result, _, _ = outcome(new, [-0.1, 0.2, 0.3, 0.4, 0.5, 0.6], SPREAD)
    assert result is not None
    assert result.optimizer == base.identity


@pytest.mark.parametrize(
    "values", [[0.1, 0.2, 0.3, 0.4, 0.5, 0.6], [-0.1, -0.05, 0.3, 0.4, 0.5, 0.6]]
)
def test_zero_or_two_negatives_fall_back_to_the_base_failure_and_name_the_count(
    values: list[float],
) -> None:
    """With none or two eigenvalues below the bar the failure is the base's plus the count."""
    k = sum(v < SINGLE_NEGATIVE_BAR_HARTREE_PER_BOHR2 for v in values)
    assert k in (0, 2)
    _, base_error, _ = outcome(PRFOOptimizer(), values, SPREAD)
    _, new_error, _ = outcome(SingleNegativePRFOOptimizer(), values, SPREAD)
    assert base_error is not None
    assert new_error is not None
    assert new_error.reason == base_error.reason == "no_reaction_mode"
    assert new_error.steps == base_error.steps == ()
    suffix = SUFFIX.format(k=k)
    assert suffix in str(new_error)
    assert str(new_error).replace(suffix, "") == str(base_error)


def test_two_negatives_where_the_base_pick_succeeds_follow_the_base_pick() -> None:
    """Two below the bar and an overlap of 0.8: the first pick and the outcome are the base's."""
    values = [-0.1, -0.05, 0.3, 0.4, 0.5, 0.6]
    pick, error = first_pick(values, CONCENTRATED)
    assert error is None
    assert pick is not None
    assert (pick.rule, pick.n_negative) == ("forming_overlap", 2)
    assert pick.forming_overlap_best == pytest.approx(0.8, abs=1e-9)
    assert pick.followed_index == pick.forming_overlap_best_index == 0
    base, base_error, _ = outcome(PRFOOptimizer(), values, CONCENTRATED)
    new, new_error, _ = outcome(SingleNegativePRFOOptimizer(), values, CONCENTRATED)
    assert (base is None) == (new is None)
    if base is not None and new is not None:
        assert [s.energy_hartree for s in new.history] == [s.energy_hartree for s in base.history]
        assert new.final_state == base.final_state
        assert base.initial_mode is None
    else:
        assert base_error is not None
        assert new_error is not None
        assert (new_error.reason, new_error.steps) == (base_error.reason, base_error.steps)


def test_zero_negatives_where_the_base_pick_succeeds_follow_the_base_trajectory() -> None:
    """None below the bar and an overlap of 0.8: the outcome is the base's, success or failure."""
    values = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6]
    base, base_error, _ = outcome(PRFOOptimizer(), values, CONCENTRATED)
    new, new_error, _ = outcome(SingleNegativePRFOOptimizer(), values, CONCENTRATED)
    assert (base is None) == (new is None)
    if base is not None and new is not None:
        assert [s.energy_hartree for s in new.history] == [s.energy_hartree for s in base.history]
        assert new.initial_mode is not None
        assert (new.initial_mode.rule, new.initial_mode.n_negative) == ("forming_overlap", 0)
    else:
        assert base_error is not None
        assert new_error is not None
        assert new_error.reason == base_error.reason
        assert new_error.steps == base_error.steps


def first_pick(
    eigenvalues: Sequence[float], overlaps: Sequence[float]
) -> tuple[InitialModePick | None, TSSearchFailedError | None]:
    """The first-step pick (or its failure) at the reference, on the real eigen-decomposition."""
    hessian, _ = hessian_with(eigenvalues, overlaps)
    complement, _ = rigid_complement(REFERENCE)
    projected = complement.T @ hessian @ complement
    values, small = np.linalg.eigh(0.5 * (projected + projected.T))
    search = _SingleNegativeSearch(
        PRFOOptimizer().identity,
        PRFOOptimizer().resolved_options(None),
        BONDS,
        state_at(REFERENCE),
        QuadraticEngine(hessian),
    )
    try:
        search._choose_mode(REFERENCE, complement, values, complement @ small, None, True)
    except TSSearchFailedError as exc:
        return None, exc
    return search.initial_mode, None


def test_a_soft_eigenvalue_between_the_bar_and_zero_is_not_counted() -> None:
    """One eigenvalue below the bar and one in (-1e-3, 0) count as one negative."""
    pick, error = first_pick([-0.1, -5.0e-4, 0.3, 0.4, 0.5, 0.6], SPREAD)
    assert error is None
    assert pick is not None
    assert (pick.rule, pick.n_negative, pick.followed_index) == ("single_negative", 1, 0)


def test_the_bar_is_strict_and_not_zero() -> None:
    """An eigenvalue on the bar or above it is not negative; one just below it is."""
    bar = SINGLE_NEGATIVE_BAR_HARTREE_PER_BOHR2
    assert bar == -1.0e-3
    # the count itself: exactly on the bar is not below it (eigh cannot produce an exact value)
    assert count_below_bar(np.array([bar, 0.2, 0.3])) == 0
    assert count_below_bar(np.array([np.nextafter(bar, -1.0), 0.2, 0.3])) == 1
    assert count_below_bar(np.array([bar + 1e-4, 0.2, 0.3])) == 0  # the bar is not zero
    assert count_below_bar(np.array([-0.1, -0.05, 0.3])) == 2
    rest = [0.2, 0.3, 0.4, 0.5, 0.6]
    pick, error = first_pick([bar - 1e-6, *rest], SPREAD)
    assert error is None
    assert pick is not None
    assert pick.n_negative == 1
    for value in (bar + 1e-6, bar + 1e-4):  # a soft negative above the bar: none counted
        none, error = first_pick([value, *rest], SPREAD)
        assert none is None
        assert error is not None
        assert SUFFIX.format(k=0) in str(error)


def test_later_steps_keep_the_base_pick() -> None:
    """With a previous vector the new class chooses by overlap with it, as the base does."""
    values = [-0.1, 0.2, 0.3, 0.4, 0.5, 0.6]
    hessian, mode, start = build(values, SPREAD)
    complement, _ = rigid_complement(REFERENCE)
    projected = complement.T @ hessian @ complement
    eigenvalues, small = np.linalg.eigh(0.5 * (projected + projected.T))
    vectors = complement @ small
    state = state_at(start)
    args: dict[str, Any] = {
        "identity": PRFOOptimizer().identity,
        "options": PRFOOptimizer().resolved_options(None),
        "pairs": BONDS,
        "state": state,
        "engine": QuadraticEngine(hessian),
    }
    previous = vectors[:, 3]  # a mode other than the single negative one
    base = _Search(**args)
    new = _SingleNegativeSearch(**args)
    expected = base._choose_mode(REFERENCE, complement, eigenvalues, vectors, previous, True)
    got = new._choose_mode(REFERENCE, complement, eigenvalues, vectors, previous, True)
    assert got == expected
    assert got[0] == 3  # not the negative mode
    assert new.initial_mode is None  # nothing recorded after the first step
    # and the first step, from the same objects, does follow the negative one
    first = new._choose_mode(REFERENCE, complement, eigenvalues, vectors, None, True)
    assert first == (0, None)
    assert new.initial_mode is not None
    assert np.allclose(np.abs(vectors[:, 0]), np.abs(mode))


def test_stage_key_options_are_empty_for_the_base_and_name_the_rule_for_the_new_one() -> None:
    """The base keys nothing extra; the new one keys its name and this module's version."""
    assert PRFOOptimizer().stage_key_options == {}
    options = SingleNegativePRFOOptimizer().stage_key_options
    sha = hashlib.sha256(Path(module.__file__).read_bytes()).hexdigest()
    assert options == {
        "opt.initial_mode": "single_negative",
        "opt.initial_mode_version": f"src-{sha[:16]}",
    }


def test_the_pick_is_omitted_from_a_dump_while_unset_and_round_trips_when_set() -> None:
    """``initial_mode`` is in the dump only when set, and a cached payload reads it back."""
    result, _, _ = outcome(SingleNegativePRFOOptimizer(), [-0.1, 0.2, 0.3, 0.4, 0.5, 0.6], SPREAD)
    assert result is not None
    dumped = result.model_dump(mode="json")
    assert dumped["initial_mode"]["rule"] == "single_negative"
    assert TSSearchResult.model_validate(dumped) == result
    bare = result.model_copy(update={"initial_mode": None})
    assert "initial_mode" not in bare.model_dump(mode="json")
