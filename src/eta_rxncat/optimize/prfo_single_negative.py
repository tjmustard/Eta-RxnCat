"""P-RFO whose first step follows the start's single negative mode (v0.10.4, slice 15; ADR-0101).

``PRFOOptimizer`` picks its first mode as the projected Hessian eigenvector with the largest
overlap with the forming-bond stretch, and refuses below ``min_initial_overlap`` (0.60). At a
nearly synchronous TS the stretch of the forming bonds alone overlaps the reaction mode weakly
(CPA's major UMA TS scores 0.568), so every re-search from that TS's frozen core fails
``no_reaction_mode`` before step 0.

``SingleNegativePRFOOptimizer`` changes the first step's pick and nothing else. On the start's own
projected Hessian (the first exact Hessian P-RFO evaluates, so no extra engine call), if exactly
one eigenvalue lies below ``SINGLE_NEGATIVE_BAR_HARTREE_PER_BOHR2`` it follows that mode. Zero or
several below the bar fall back to the base pick and its failure, whose message then names the
count. There is no overlap floor on the followed mode: the A2 identity gate and the orientation
check judge every result, and the pick is recorded (``InitialModePick``) for review.

``prfo.py`` is not edited: its source bytes are the optimizer identity that keys every ``ts_opt``
row. This optimizer keeps that identity and names itself through ``stage_key_options``, which only
the ensemble re-search of a plan that opts in (``research_initial_mode: single_negative``) uses.
The bar is a module constant; it changes through a new ADR, and then through this module's sha.
This is interim: v0.11.0's all-bonds TS rule replaces it.
"""

import functools
import hashlib
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Final

import numpy as np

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
    _Search,
    forming_stretch,
    rigid_complement,
)

SINGLE_NEGATIVE_BAR_HARTREE_PER_BOHR2: Final[float] = -1.0e-3
"""A projected eigenvalue strictly below this counts as negative (Eh/Bohr^2).

The measured reaction eigenvalues are -0.0169 to -0.0185; the largest soft eigenvalue of the same
Hessians is +3.4e-5. The bar sits about 17 times above the first and about 30 times below the
second's magnitude, so a soft mode of a core-frozen start is not counted.
"""


def count_below_bar(eigenvalues: Vector) -> int:
    """How many projected eigenvalues lie strictly below the bar (Eh/Bohr^2)."""
    return int(np.count_nonzero(eigenvalues < SINGLE_NEGATIVE_BAR_HARTREE_PER_BOHR2))


@functools.cache
def _module_version() -> str:
    """``src-`` and the first 16 hex digits of this module's sha256: the rule's version."""
    return "src-" + hashlib.sha256(Path(__file__).read_bytes()).hexdigest()[:16]


class _SingleNegativeSearch(_Search):
    """One search with the single-negative first pick; every later step is the base's."""

    initial_mode: InitialModePick | None = None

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
        stretch = complement @ (complement.T @ forming_stretch(x, self.pairs))
        stretch /= np.linalg.norm(stretch)
        overlaps = np.abs(vectors.T @ stretch)
        best = int(np.argmax(overlaps))
        n_negative = count_below_bar(eigenvalues)
        if n_negative == 1:
            followed = 0  # the eigenvalues ascend, so the one below the bar is the first
            self.initial_mode = self._pick(
                "single_negative", n_negative, followed, eigenvalues, overlaps, best
            )
            return followed, None
        floor = self._float("min_initial_overlap")
        if overlaps[best] < floor:
            raise self._fail(
                "no_reaction_mode",
                f"largest forming-stretch overlap {overlaps[best]:.3f} is below {floor}"
                f"; single_negative not applied: {n_negative} projected eigenvalues below "
                f"{SINGLE_NEGATIVE_BAR_HARTREE_PER_BOHR2} Eh/Bohr^2",
            )
        self.initial_mode = self._pick(
            "forming_overlap", n_negative, best, eigenvalues, overlaps, best
        )
        return best, None

    @staticmethod
    def _pick(
        rule: str,
        n_negative: int,
        followed: int,
        eigenvalues: Vector,
        overlaps: Vector,
        best: int,
    ) -> InitialModePick:
        return InitialModePick.model_validate(
            {
                "rule": rule,
                "n_negative": n_negative,
                "followed_index": followed,
                "followed_eigenvalue_hartree_per_bohr2": float(eigenvalues[followed]),
                "forming_overlap_followed": float(overlaps[followed]),
                "forming_overlap_best": float(overlaps[best]),
                "forming_overlap_best_index": best,
            }
        )

    def _result(
        self, x: Vector, energy: float, gradient: Vector, followed_eigenvalue: float
    ) -> TSSearchResult:
        result = super()._result(x, energy, gradient, followed_eigenvalue)
        return result.model_copy(update={"initial_mode": self.initial_mode})


class SingleNegativePRFOOptimizer(PRFOOptimizer):
    """``PRFOOptimizer`` with the first-step pick of this module; the base identity and options.

    ``identity`` stays the base's (``prfo`` with ``prfo.py``'s sha), so the recorded optimizer and
    every option key are the base's. The rule reaches the ``ts_opt`` stage key through
    ``stage_key_options`` (its name and this module's version), so only a search that uses it is
    keyed apart from the base's.
    """

    @property
    def stage_key_options(self) -> Mapping[str, ScalarValue]:
        """``opt.initial_mode`` and its version, keyed on top of the base's options."""
        return {
            "opt.initial_mode": "single_negative",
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
        """Search as the base does, but with the single-negative first pick.

        Raises:
            OptimizerInputError: As the base, before any engine call.
            TSSearchFailedError: As the base; ``no_reaction_mode`` names the count of eigenvalues
                below the bar.
            eta_rxncat.engines.EngineError: Raised by the engine; propagated unchanged.
        """
        resolved = self.resolved_options(options)
        pairs = _checked_pairs(state, forming_bonds)
        x0 = np.asarray(state.coordinates, dtype=np.float64).ravel() / BOHR_ANGSTROM
        if len(state.symbols) < 3:
            raise OptimizerInputError(
                f"a TS search needs at least 3 atoms, not {len(state.symbols)}"
            )
        _, rank = rigid_complement(x0)
        if rank < 6:
            raise OptimizerInputError(f"the state is linear (rigid-basis rank {rank} < 6)")
        identity: OptimizerIdentity = self.identity
        return _SingleNegativeSearch(identity, resolved, pairs, state, engine).run(x0)


__all__ = [
    "SINGLE_NEGATIVE_BAR_HARTREE_PER_BOHR2",
    "SingleNegativePRFOOptimizer",
    "count_below_bar",
]
