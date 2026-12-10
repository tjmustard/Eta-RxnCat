"""G-E's first-step pick and its precedence with ADR-0101 (v0.10.5, slice 02; ADR-0103).

The surfaces are exact quadratics about a four-atom reference. Their projected Hessians are built
from chosen eigenvalues on a chosen orthonormal basis of the vibrational space, so the overlap of
each mode with the forming stretch and with the signed reaction vector is known by construction,
and the pick is decided by the real ``_projected_eigen`` and eigenvalue count, never mocked (T8).
"""

import hashlib
from collections.abc import Sequence
from pathlib import Path
from typing import ClassVar

import numpy as np
import numpy.typing as npt
import pytest

from eta_rxncat.core import EngineIdentity, InitialModePick, MolecularState, StageConfig
from eta_rxncat.engines import Engine, OptionSpec
from eta_rxncat.engines.base import RawResult
from eta_rxncat.engines.units import BOHR_ANGSTROM
from eta_rxncat.optimize import PRFOOptimizer, TSSearchFailedError, prfo_single_negative
from eta_rxncat.optimize import prfo_bond_motion as module
from eta_rxncat.optimize.errors import OptimizerInputError
from eta_rxncat.optimize.prfo import _Search, forming_stretch, rigid_complement
from eta_rxncat.optimize.prfo_bond_motion import (
    BondMotionPRFOOptimizer,
    _BondMotionSearch,
    signed_reaction_vector,
)
from eta_rxncat.optimize.prfo_single_negative import (
    SingleNegativePRFOOptimizer,
    _SingleNegativeSearch,
)

Array = npt.NDArray[np.float64]
REFERENCE = np.array([[0.0, 0.0, 0.0], [2.0, 0.0, 0.0], [0.3, 1.9, 0.2], [0.5, 0.4, 2.1]]).ravel()
FORMING = [(0, 3)]
BREAKING = [(0, 1)]
STAGE = StageConfig(kind="ts_opt", engine="xtb_subprocess", method="model-surface")
REST = (0.3, 0.4, 0.5, 0.6, 0.7)
"""The other projected eigenvalues (Eh/Bohr^2), as many as the chosen columns leave."""


def state_at(x_bohr: Array) -> MolecularState:
    """A four-atom doublet (H, C, O, C) at flat Bohr coordinates."""
    return MolecularState(
        symbols=["H", "C", "O", "C"],
        coordinates=(x_bohr.reshape(-1, 3) * BOHR_ANGSTROM).tolist(),
        charge=0,
        spin_multiplicity=2,
    )


def unit_projected(direction: Array) -> Array:
    """``direction`` in the rigid complement's coordinates, normalised."""
    complement, _ = rigid_complement(REFERENCE)
    projected: Array = complement.T @ direction
    return projected / np.linalg.norm(projected)


F = unit_projected(forming_stretch(REFERENCE, FORMING))
S = unit_projected(signed_reaction_vector(REFERENCE, FORMING, BREAKING))
COS = float(abs(F @ S))
E_S = S
"""The mode along the signed vector: signed overlap 1, forming overlap ``COS``."""
E_F = (F - (F @ S) * S) / np.linalg.norm(F - (F @ S) * S)
"""The forming stretch's part off the signed vector: signed overlap 0, forming ``sqrt(1-COS^2)``."""


def test_the_toy_separates_the_two_picks() -> None:
    """The forming-only pick prefers E_F (>= 0.60) and the signed pick E_S: they differ."""
    assert np.sqrt(1.0 - COS**2) > max(COS, 0.60)


def hessian_on(columns: Sequence[Array], eigenvalues: Sequence[float]) -> Array:
    """A Cartesian Hessian with ``eigenvalues`` on ``columns`` and ``REST`` on their complement."""
    complement, _ = rigid_complement(REFERENCE)
    seed = np.column_stack([*columns, np.eye(6)[:, : 6 - len(columns)]])
    basis, _ = np.linalg.qr(seed)
    for k, column in enumerate(columns):  # QR keeps the leading columns up to their sign
        assert abs(abs(float(basis[:, k] @ column)) - 1.0) < 1e-12
    values = np.array([*eigenvalues, *REST[: 6 - len(columns)]])
    hessian: Array = complement @ basis @ np.diag(values) @ basis.T @ complement.T
    return hessian


class QuadraticEngine(Engine):
    """An exact quadratic about ``REFERENCE`` with a constant Hessian (tests only)."""

    tag = "xtb_subprocess"
    ENGINE_IMPL: ClassVar[int] = 1
    OPTIONS: ClassVar[dict[str, OptionSpec]] = {}

    def __init__(self, hessian: Array) -> None:
        """Keep the constant Hessian."""
        super().__init__(STAGE)
        self.hessian = 0.5 * (hessian + hessian.T)

    @property
    def identity(self) -> EngineIdentity:
        """A fixed fake identity."""
        return EngineIdentity(name="xtb_subprocess", version="model-surface")

    def _evaluate(self, state: MolecularState, *, forces: bool, hessian: bool) -> RawResult:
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


def eigen(hessian: Array) -> tuple[Array, Array, Array]:
    """The rigid complement, the ascending projected eigenvalues and their Cartesian vectors."""
    complement, _ = rigid_complement(REFERENCE)
    projected = complement.T @ hessian @ complement
    values, small = np.linalg.eigh(0.5 * (projected + projected.T))
    return complement, values, complement @ small


def pick(search: _Search, hessian: Array) -> int:
    """The first step's followed index on the real eigen-decomposition at the reference."""
    complement, values, vectors = eigen(hessian)
    index, _ = search._choose_mode(REFERENCE, complement, values, vectors, None, True)
    return index


def bond_motion_search(hessian: Array, *, single_negative_first: bool) -> _BondMotionSearch:
    """G-E's search at the reference, with the base identity and options."""
    return _BondMotionSearch(
        PRFOOptimizer().identity,
        PRFOOptimizer().resolved_options(None),
        FORMING,
        state_at(REFERENCE),
        QuadraticEngine(hessian),
        breaking=BREAKING,
        single_negative_first=single_negative_first,
    )


def base_search(cls: type[_Search], hessian: Array) -> _Search:
    """The base (or ADR-0101's) search at the reference."""
    return cls(
        PRFOOptimizer().identity,
        PRFOOptimizer().resolved_options(None),
        FORMING,
        state_at(REFERENCE),
        QuadraticEngine(hessian),
    )


ONE_NEGATIVE = hessian_on([E_F, E_S], [-0.1, 0.2])
"""Mode 0 (negative) is E_F, the forming-only favourite; mode 1 (positive) is E_S."""
TWO_NEGATIVES = hessian_on([E_F, E_S], [-0.1, -0.05])
"""Both below the bar: mode 0 is E_F, mode 1 is E_S."""


def test_t8_the_seed_search_uses_the_signed_pick_not_the_forming_one() -> None:
    """T8: without ADR-0101 (seed and refine), G-E follows E_S where the base follows E_F."""
    assert pick(base_search(_Search, ONE_NEGATIVE), ONE_NEGATIVE) == 0
    search = bond_motion_search(ONE_NEGATIVE, single_negative_first=False)
    assert pick(search, ONE_NEGATIVE) == 1
    chosen = search.initial_mode
    assert chosen is not None
    assert (chosen.rule, chosen.n_negative, chosen.followed_index) == ("signed_bond_motion", 1, 1)
    assert chosen.signed_overlap_followed == pytest.approx(1.0, abs=1e-9)
    assert chosen.signed_overlap_best_index == 1
    assert chosen.forming_overlap_best_index == 0
    assert chosen.forming_overlap_best == pytest.approx(np.sqrt(1.0 - COS**2), abs=1e-9)
    assert chosen.forming_overlap_followed == pytest.approx(COS, abs=1e-9)


def test_t8_one_negative_under_single_negative_follows_it() -> None:
    """T8: an ensemble re-search under ADR-0101 with one negative follows it, with no floor."""
    search = bond_motion_search(ONE_NEGATIVE, single_negative_first=True)
    assert pick(search, ONE_NEGATIVE) == 0
    chosen = search.initial_mode
    assert chosen is not None
    assert (chosen.rule, chosen.n_negative, chosen.followed_index) == ("single_negative", 1, 0)
    assert chosen.signed_overlap_followed == pytest.approx(0.0, abs=1e-9)
    assert chosen.signed_overlap_best_index == 1  # recorded beside the rule that picked


def test_t8_two_negatives_fall_back_to_the_signed_pick_not_the_forming_one() -> None:
    """T8: two negatives under ADR-0101: G-E falls back to E_S; ADR-0101 alone takes E_F."""
    alone = base_search(_SingleNegativeSearch, TWO_NEGATIVES)
    assert pick(alone, TWO_NEGATIVES) == 0
    assert isinstance(alone, _SingleNegativeSearch)
    assert alone.initial_mode is not None
    assert alone.initial_mode.rule == "forming_overlap"
    search = bond_motion_search(TWO_NEGATIVES, single_negative_first=True)
    assert pick(search, TWO_NEGATIVES) == 1
    chosen = search.initial_mode
    assert chosen is not None
    assert (chosen.rule, chosen.n_negative, chosen.followed_index) == ("signed_bond_motion", 2, 1)


def spread_hessian(eigenvalues: Sequence[float]) -> Array:
    """E_S shared equally by three modes (signed overlap 1/sqrt(3) = 0.577, below 0.60)."""
    others = [c for c in np.linalg.qr(np.column_stack([E_S, np.eye(6)]))[0].T[1:3]]
    third = 1.0 / np.sqrt(3.0)
    a = third * E_S + np.sqrt(2.0 / 3.0) * others[0]
    b = third * E_S - np.sqrt(1.0 / 6.0) * others[0] + np.sqrt(0.5) * others[1]
    c = third * E_S - np.sqrt(1.0 / 6.0) * others[0] - np.sqrt(0.5) * others[1]
    return hessian_on([a, b, c], eigenvalues)


@pytest.mark.parametrize("single_negative_first", [False, True])
def test_a_signed_overlap_below_the_floor_is_refused(single_negative_first: bool) -> None:
    """The largest signed overlap below the base's 0.60 refuses, naming the signed overlap."""
    hessian = spread_hessian([-0.1, -0.05, 0.2])  # two negatives: ADR-0101 does not fire
    search = bond_motion_search(hessian, single_negative_first=single_negative_first)
    with pytest.raises(TSSearchFailedError) as info:
        pick(search, hessian)
    assert info.value.reason == "no_reaction_mode"
    message = str(info.value)
    assert "largest signed overlap 0.577 is below 0.6" in message
    assert ("single_negative not applied: 2 projected" in message) is single_negative_first


def test_the_full_search_converges_and_keeps_the_base_identity() -> None:
    """On a quadratic whose saddle mode is E_S the G-E search converges with its pick recorded."""
    hessian = hessian_on([E_S], [-0.1])
    complement, _, _ = eigen(hessian)
    start = REFERENCE + 0.05 * (complement @ E_S)
    optimizer = BondMotionPRFOOptimizer(BREAKING)
    result = optimizer.find_saddle(state_at(start), QuadraticEngine(hessian), forming_bonds=FORMING)
    assert result.converged
    assert result.optimizer == PRFOOptimizer().identity
    assert optimizer.identity == PRFOOptimizer().identity
    assert dict(optimizer.OPTIONS) == dict(PRFOOptimizer.OPTIONS)
    assert isinstance(result.initial_mode, InitialModePick)
    assert result.initial_mode.rule == "signed_bond_motion"


def test_stage_key_options_name_the_switch_and_never_a_value() -> None:
    """The key carries the rule and the module's version (ADR-0101's too when it goes first)."""
    sha = hashlib.sha256(Path(module.__file__).read_bytes()).hexdigest()[:16]
    single = hashlib.sha256(Path(prfo_single_negative.__file__).read_bytes()).hexdigest()[:16]
    assert PRFOOptimizer().stage_key_options == {}
    assert BondMotionPRFOOptimizer(BREAKING).stage_key_options == {
        "opt.initial_mode": "signed_bond_motion",
        "opt.initial_mode_version": f"src-{sha}",
    }
    composed = BondMotionPRFOOptimizer(BREAKING).with_single_negative_first()
    assert composed.stage_key_options == {
        "opt.initial_mode": "single_negative+signed_bond_motion",
        "opt.initial_mode_version": f"src-{single}+src-{sha}",
    }
    assert composed.breaking_bonds == ((0, 1),)
    assert SingleNegativePRFOOptimizer().stage_key_options["opt.initial_mode"] == "single_negative"


def test_the_signed_vector_contracts_forming_and_extends_breaking_pairs() -> None:
    """Forming pairs enter with the contracting sign, breaking pairs with the extending one."""
    vector = signed_reaction_vector(REFERENCE, FORMING, BREAKING)
    expected = forming_stretch(REFERENCE, BREAKING) - forming_stretch(REFERENCE, FORMING)
    assert np.array_equal(vector, expected)
    xyz = REFERENCE.reshape(-1, 3)
    moved = (xyz + 1e-4 * vector.reshape(-1, 3)).ravel().reshape(-1, 3)
    assert np.linalg.norm(moved[3] - moved[0]) < np.linalg.norm(xyz[3] - xyz[0])  # forming
    assert np.linalg.norm(moved[1] - moved[0]) > np.linalg.norm(xyz[1] - xyz[0])  # breaking


def test_input_errors_come_before_any_engine_call() -> None:
    """No breaking pair, or a pair that both forms and breaks, is an input error."""
    with pytest.raises(OptimizerInputError, match="at least one breaking bond"):
        BondMotionPRFOOptimizer([])
    hessian = hessian_on([E_S], [-0.1])
    with pytest.raises(OptimizerInputError, match="both form and break"):
        BondMotionPRFOOptimizer([(3, 0)]).find_saddle(
            state_at(REFERENCE), QuadraticEngine(hessian), forming_bonds=FORMING
        )
