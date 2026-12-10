"""P-RFO whose first step follows the signed reaction vector: G-E's pick (v0.10.5; ADR-0103).

ADR-0094 item 4 (CANON) specifies G-E for a TS that declares breaking bonds: its first-step mode
pick and its identity overlap use the **signed** reaction vector, forming pairs contracting and
breaking pairs extending, each pair a unit stretch of equal weight. ``PRFOOptimizer`` picks on the
forming pairs alone, which at a synchronous form/break TS can name the wrong mode or none.

``BondMotionPRFOOptimizer`` changes the first step's pick and nothing else: the projected Hessian
eigenvector with the largest |overlap| with the projected signed vector, refused below
``min_initial_overlap`` (the base's 0.60) as the base refuses. Every later step is the base's.
Built with ``single_negative_first``, it puts ADR-0101's rule first (exactly one projected
eigenvalue below ``SINGLE_NEGATIVE_BAR_HARTREE_PER_BOHR2``: follow it, with no floor) and falls
back to the signed pick, not the forming-only one. Each search records which rule picked
(``InitialModePick``), with both the forming-stretch and the signed overlaps.

``prfo.py`` is not edited: its source bytes are the optimizer identity that keys every ``ts_opt``
row. This optimizer keeps that identity and names itself through ``stage_key_options``, which only
a template that opts in to G-E uses (``breaking_bonds`` with both per-TS values), so no shipped key
moves. The per-TS values judge the result (``thermo.ts``) and are never keyed.

The pick works in P-RFO's basis (unweighted Cartesian, rigid motions projected out of the Hessian).
The A2 identity check measures A2's normal mode instead (``thermo/ts.py``); ``prfo_basis_mode``
gives A2's record the P-RFO-basis values beside its own, never gating.
"""

import functools
import hashlib
from collections.abc import Mapping, Sequence
from pathlib import Path

import numpy as np
import numpy.typing as npt

from eta_rxncat.core import InitialModePick, MolecularState, OptimizerIdentity, TSSearchResult
from eta_rxncat.core.models import ScalarValue
from eta_rxncat.engines import Engine
from eta_rxncat.engines.units import BOHR_ANGSTROM
from eta_rxncat.optimize.errors import OptimizerInputError
from eta_rxncat.optimize.prfo import (
    Matrix,
    PRFOOptimizer,
    Vector,
    _checked_pairs,
    _projected_eigen,
    _Search,
    forming_stretch,
    rigid_complement,
)
from eta_rxncat.optimize.prfo_single_negative import (
    SINGLE_NEGATIVE_BAR_HARTREE_PER_BOHR2,
    count_below_bar,
)
from eta_rxncat.optimize.prfo_single_negative import _module_version as _single_negative_version


@functools.cache
def _module_version() -> str:
    """``src-`` and the first 16 hex digits of this module's sha256: the rule's version."""
    return "src-" + hashlib.sha256(Path(__file__).read_bytes()).hexdigest()[:16]


def signed_reaction_vector(
    x: Vector, forming: Sequence[tuple[int, int]], breaking: Sequence[tuple[int, int]]
) -> Vector:
    """Return the signed reaction vector, flat and unnormalised (ADR-0094 item 4).

    For each pair (i, j) with u the unit i->j vector: a forming pair contributes +u on i and -u on
    j (it contracts), a breaking pair -u on i and +u on j (it extends). Every pair has the same
    weight. Unit-free: ``x`` may be in Bohr or Angstrom.
    """
    return forming_stretch(x, breaking) - forming_stretch(x, forming)


def prfo_basis_mode(
    coordinates_angstrom: npt.ArrayLike, hessian_hartree_per_bohr2: npt.ArrayLike
) -> tuple[float, Vector]:
    """Return P-RFO's lowest projected eigenvalue (Eh/Bohr^2) and its unit Cartesian vector.

    The basis is P-RFO's own: the Cartesian Hessian, symmetrised, with the rigid motions about the
    geometric centroid projected out. The vector's sign is arbitrary.
    """
    x = np.asarray(coordinates_angstrom, dtype=np.float64).ravel() / BOHR_ANGSTROM
    hessian = np.asarray(hessian_hartree_per_bohr2, dtype=np.float64)
    complement, _ = rigid_complement(x)
    eigenvalues, vectors = _projected_eigen(complement, 0.5 * (hessian + hessian.T))
    vector = vectors[:, 0]
    return float(eigenvalues[0]), vector / np.linalg.norm(vector)


class _BondMotionSearch(_Search):
    """One search with G-E's first pick (ADR-0101's first, if asked); later steps the base's."""

    def __init__(
        self,
        identity: OptimizerIdentity,
        options: dict[str, ScalarValue],
        pairs: list[tuple[int, int]],
        state: MolecularState,
        engine: Engine,
        *,
        breaking: list[tuple[int, int]],
        single_negative_first: bool,
    ) -> None:
        super().__init__(identity, options, pairs, state, engine)
        self.breaking = breaking
        self.single_negative_first = single_negative_first
        self.initial_mode: InitialModePick | None = None

    def _choose_mode(
        self,
        x: Vector,
        complement: Matrix,
        eigenvalues: Vector,
        vectors: Matrix,
        previous: Vector | None,
        exact: bool,
    ) -> tuple[int, float | None]:
        if previous is not None or not self.pairs:
            return super()._choose_mode(x, complement, eigenvalues, vectors, previous, exact)
        forming = _projected_overlaps(complement, vectors, forming_stretch(x, self.pairs))
        signed = _projected_overlaps(
            complement, vectors, signed_reaction_vector(x, self.pairs, self.breaking)
        )
        best_forming = int(np.argmax(forming))
        best_signed = int(np.argmax(signed))
        n_negative = count_below_bar(eigenvalues)
        if self.single_negative_first and n_negative == 1:
            rule, followed = "single_negative", 0  # the eigenvalues ascend
        else:
            floor = self._float("min_initial_overlap")
            if signed[best_signed] < floor:
                tail = ""
                if self.single_negative_first:
                    tail = (
                        f"; single_negative not applied: {n_negative} projected eigenvalues "
                        f"below {SINGLE_NEGATIVE_BAR_HARTREE_PER_BOHR2} Eh/Bohr^2"
                    )
                raise self._fail(
                    "no_reaction_mode",
                    f"largest signed overlap {signed[best_signed]:.3f} is below {floor}{tail}",
                )
            rule, followed = "signed_bond_motion", best_signed
        self.initial_mode = InitialModePick.model_validate(
            {
                "rule": rule,
                "n_negative": n_negative,
                "followed_index": followed,
                "followed_eigenvalue_hartree_per_bohr2": float(eigenvalues[followed]),
                "forming_overlap_followed": float(forming[followed]),
                "forming_overlap_best": float(forming[best_forming]),
                "forming_overlap_best_index": best_forming,
                "signed_overlap_followed": float(signed[followed]),
                "signed_overlap_best": float(signed[best_signed]),
                "signed_overlap_best_index": best_signed,
            }
        )
        return followed, None

    def _result(
        self, x: Vector, energy: float, gradient: Vector, followed_eigenvalue: float
    ) -> TSSearchResult:
        result = super()._result(x, energy, gradient, followed_eigenvalue)
        return result.model_copy(update={"initial_mode": self.initial_mode})


def _projected_overlaps(complement: Matrix, vectors: Matrix, direction: Vector) -> Vector:
    """|overlap| of every projected eigenvector with ``direction`` projected and normalised."""
    projected = complement @ (complement.T @ direction)
    projected /= np.linalg.norm(projected)
    overlaps: Vector = np.abs(vectors.T @ projected)
    return overlaps


class BondMotionPRFOOptimizer(PRFOOptimizer):
    """``PRFOOptimizer`` with G-E's first-step pick; the base identity and options.

    ``identity`` stays the base's (``prfo`` with ``prfo.py``'s sha), so the recorded optimizer and
    every option key are the base's. The rule reaches the ``ts_opt`` stage key through
    ``stage_key_options`` (its name and this module's version, and ADR-0101's too when that rule
    goes first), so only a search that uses it is keyed apart from the base's.
    """

    def __init__(
        self, breaking_bonds: Sequence[tuple[int, int]], *, single_negative_first: bool = False
    ) -> None:
        """Hold the declared breaking pairs (sorted) and whether ADR-0101's rule goes first.

        Raises:
            OptimizerInputError: No breaking pair: G-E needs one.
        """
        if not breaking_bonds:
            raise OptimizerInputError("BondMotionPRFOOptimizer needs at least one breaking bond")
        self.breaking_bonds = tuple(sorted((min(i, j), max(i, j)) for i, j in breaking_bonds))
        self.single_negative_first = single_negative_first

    def with_single_negative_first(self) -> "BondMotionPRFOOptimizer":
        """The same G-E search with ADR-0101's rule first (an ensemble re-search that opts in)."""
        return BondMotionPRFOOptimizer(self.breaking_bonds, single_negative_first=True)

    @property
    def stage_key_options(self) -> Mapping[str, ScalarValue]:
        """``opt.initial_mode`` and its version, keyed on top of the base's options."""
        if self.single_negative_first:
            return {
                "opt.initial_mode": "single_negative+signed_bond_motion",
                "opt.initial_mode_version": f"{_single_negative_version()}+{_module_version()}",
            }
        return {
            "opt.initial_mode": "signed_bond_motion",
            "opt.initial_mode_version": _module_version(),
        }

    def find_saddle(
        self,
        state: MolecularState,
        engine: Engine,
        *,
        forming_bonds: Sequence[tuple[int, int]] = (),
        options: Mapping[str, ScalarValue] | None = None,
    ) -> TSSearchResult:
        """Search as the base does, but with G-E's first pick.

        Raises:
            OptimizerInputError: As the base, before any engine call; also a breaking pair out of
                range or one that is also a forming pair.
            TSSearchFailedError: As the base; ``no_reaction_mode`` names the signed overlap.
            eta_rxncat.engines.EngineError: Raised by the engine; propagated unchanged.
        """
        resolved = self.resolved_options(options)
        pairs = _checked_pairs(state, forming_bonds)
        breaking = _checked_pairs(state, self.breaking_bonds)
        if set(pairs) & set(breaking):
            raise OptimizerInputError(
                f"pairs {sorted(set(pairs) & set(breaking))} both form and break"
            )
        x0 = np.asarray(state.coordinates, dtype=np.float64).ravel() / BOHR_ANGSTROM
        if len(state.symbols) < 3:
            raise OptimizerInputError(
                f"a TS search needs at least 3 atoms, not {len(state.symbols)}"
            )
        _, rank = rigid_complement(x0)
        if rank < 6:
            raise OptimizerInputError(f"the state is linear (rigid-basis rank {rank} < 6)")
        search = _BondMotionSearch(
            self.identity,
            resolved,
            pairs,
            state,
            engine,
            breaking=breaking,
            single_negative_first=self.single_negative_first,
        )
        return search.run(x0)


__all__ = [
    "BondMotionPRFOOptimizer",
    "prfo_basis_mode",
    "signed_reaction_vector",
]
