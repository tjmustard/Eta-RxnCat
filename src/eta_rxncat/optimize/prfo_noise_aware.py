"""P-RFO whose accept test is noise-aware on DFT levels (v0.10.7, slice 14; ADR-0114).

ADR-0033's accept test judges a step by ``ratio = actual / predicted`` and accepts iff
``0 <= ratio <= 3``. Near convergence the predicted change of a step is 1e-7 to 1e-6 Eh, which is
the size of the run-to-run noise of a GPU DFT energy (1e-7 to 5e-7 Eh measured), so the ratio there
is noise: the same step is accepted in one run and rejected in the next, and the search converges
in 4 steps or fails ``too_many_rejections`` (slice 13's runs dft1 to dft3 and r1).

``NoiseAwarePRFOOptimizer`` changes the accept test and the trust update of a step in the *noise
band* and nothing else. A step is in the band when all four hold, with ``F`` =
``ENERGY_NOISE_FLOOR_HARTREE``:

1. ``|predicted| < F``;
2. ``|actual| < F``;
3. the trial point is inside the max-gradient criterion (the search's own
   ``max_gradient_hartree_per_bohr``);
4. the followed eigenvalue the step was built on is negative.

In the band the step is accepted iff the trial gradient's 2-norm does not exceed the current
point's (both unprojected Cartesian, the convergence test's own gradients), whatever the sign of
the energy noise, and an accepted step leaves the trust radius unchanged (its ratio carries no
information). A rejected step in the band is handled as today. Every other step is judged by the
base's ratio test, including its ``ratio_floor_hartree``, and updates trust as the base does, so
outside the band the history matches ``PRFOOptimizer``'s value for value.

``prfo.py`` is not edited: its source bytes are the optimizer identity that keys every ``ts_opt``
row of every level (ADR-0033, R11). This optimizer keeps that identity and names itself through
``stage_key_options`` (the rule and this module's version), so only a search that uses it is keyed
apart from the base's. The scheduler chooses it for ``pyscf_gpu_cpu`` levels only. The floor is a
module constant; it changes through a new ADR and then through this module's sha.
"""

import functools
import hashlib
import logging
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final

import numpy as np

from eta_rxncat.core import MolecularState, TSSearchResult, TSStep
from eta_rxncat.core.models import ScalarValue
from eta_rxncat.engines import Engine
from eta_rxncat.engines.units import BOHR_ANGSTROM
from eta_rxncat.optimize.errors import OptimizerInputError
from eta_rxncat.optimize.prfo import (
    PRFOOptimizer,
    Vector,
    _checked_pairs,
    _gradient,
    _projected_eigen,
    _RootNotFoundError,
    _Search,
    bofill_update,
    prfo_step,
    rigid_complement,
)

ENERGY_NOISE_FLOOR_HARTREE: Final[float] = 5e-6
"""Both energy changes of a step under this are noise-band candidates (Eh; 0.0031 kcal/mol).

One DFT evaluation's run-to-run noise is at most 5e-7 Eh, so a difference of two energies is at
most 1e-6 (the engine's own ``stability_noise_eh`` is 1e-6). The floor is five times that bound:
at ``|predicted| = F`` the noise moves the ratio by at most 0.2 of an accept window 3 wide.
"""

_log = logging.getLogger(__name__)


@functools.cache
def _module_version() -> str:
    """``src-`` and the first 16 hex digits of this module's sha256: the rule's version."""
    return "src-" + hashlib.sha256(Path(__file__).read_bytes()).hexdigest()[:16]


@dataclass(frozen=True)
class _Judgement:
    """One step's accept decision: the ratio, the verdict and whether the band decided it."""

    ratio: float
    accepted: bool
    in_band: bool


class _NoiseAwareSearch(_Search):
    """One search with the noise-band accept test; the rest of every step is the base's."""

    def _judge(
        self,
        *,
        step: int,
        predicted: float,
        actual: float,
        gradient: Vector,
        trial_gradient: Vector,
        followed_eigenvalue: float,
        eigenvalues: Vector,
    ) -> _Judgement:
        """Judge one step: the band's gradient test, or the base's ratio test (ADR-0114)."""
        ratio_floor = self._float("ratio_floor_hartree")
        ratio = 1.0 if abs(predicted) < ratio_floor else actual / predicted
        ratio_accepts = 0.0 <= ratio <= 3.0
        energies_in = (
            abs(predicted) < ENERGY_NOISE_FLOOR_HARTREE and abs(actual) < ENERGY_NOISE_FLOOR_HARTREE
        )
        if not energies_in:
            return _Judgement(ratio, ratio_accepts, False)
        trial_max = float(np.max(np.abs(trial_gradient)))
        trial_norm = float(np.linalg.norm(trial_gradient))
        norm = float(np.linalg.norm(gradient))
        in_band = (
            trial_max <= self._float("max_gradient_hartree_per_bohr") and followed_eigenvalue < 0.0
        )
        accepted = trial_norm <= norm if in_band else ratio_accepts
        _log.info(
            "p-rfo noise check: step=%d |predicted|=%.3e |actual|=%.3e |g|=%.3e |g_trial|=%.3e "
            "max|g_trial|=%.3e followed_eigenvalue=%.3e n_negative=%d in_band=%s "
            "decision=%s ratio_decision=%s",
            step,
            abs(predicted),
            abs(actual),
            norm,
            trial_norm,
            trial_max,
            followed_eigenvalue,
            int(np.count_nonzero(eigenvalues < 0.0)),
            in_band,
            "accept" if accepted else "reject",
            "accept" if ratio_accepts else "reject",
        )
        return _Judgement(ratio, accepted, in_band)

    def run(self, x: Vector) -> TSSearchResult:
        """Run the search from ``x`` (Bohr): the base's loop with the accept test of ``_judge``."""
        max_steps = self._int("max_steps")
        refresh_every = self._int("hessian_refresh_steps")
        max_rejections = self._int("max_consecutive_rejections")
        trust = self._float("trust_radius_bohr")
        trust_min = self._float("trust_min_bohr")
        trust_max = self._float("trust_max_bohr")

        energy, gradient, hessian = self._exact(self.state)
        exact = True
        previous: Vector | None = None
        n_accepted = 0
        consecutive_rejections = 0
        while True:
            if len(self.history) >= max_steps:
                raise self._fail("max_steps", f"not converged after {max_steps} steps")
            complement, _ = rigid_complement(x)
            eigenvalues, vectors = _projected_eigen(complement, hessian)
            followed, overlap = self._choose_mode(
                x, complement, eigenvalues, vectors, previous, exact
            )
            if followed < 0:
                # The mode was lost on a Bofill Hessian: refresh exactly and choose again.
                energy, gradient, hessian = self._exact(self._state_at(x))
                exact = True
                eigenvalues, vectors = _projected_eigen(complement, hessian)
                followed, overlap = self._choose_mode(
                    x, complement, eigenvalues, vectors, previous, exact
                )
            mode = vectors[:, followed]
            if previous is not None and float(mode @ previous) < 0.0:
                mode = -mode
            try:
                step_eigen = prfo_step(eigenvalues, vectors.T @ gradient, followed)
            except _RootNotFoundError as exc:
                raise self._fail("mode_lost", str(exc)) from None
            dx = vectors @ step_eigen
            length = float(np.linalg.norm(dx))
            if length > trust:
                dx *= trust / length
                length = trust
            predicted = float(gradient @ dx + 0.5 * dx @ hessian @ dx)
            trial = self._evaluate(self._state_at(x + dx), hessian=False)
            trial_gradient = _gradient(trial)
            actual = trial.energy_hartree - energy
            judged = self._judge(
                step=len(self.history),
                predicted=predicted,
                actual=actual,
                gradient=gradient,
                trial_gradient=trial_gradient,
                followed_eigenvalue=float(eigenvalues[followed]),
                eigenvalues=eigenvalues,
            )
            ratio, accepted = judged.ratio, judged.accepted
            self.history.append(
                TSStep(
                    step=len(self.history),
                    accepted_bool=accepted,
                    energy_hartree=trial.energy_hartree,
                    max_gradient_hartree_per_bohr=float(np.max(np.abs(trial_gradient))),
                    trust_radius_bohr=trust,
                    followed_eigenvalue_hartree_per_bohr2=float(eigenvalues[followed]),
                    mode_overlap=None if overlap is None else min(overlap, 1.0),
                    hessian_source="exact" if exact else "bofill",
                    ratio=ratio,
                )
            )
            previous = mode
            if not accepted:
                self.n_rejected += 1
                consecutive_rejections += 1
                trust = max(0.25 * trust, trust_min)
                if consecutive_rejections > max_rejections:
                    raise self._fail(
                        "too_many_rejections", f"{consecutive_rejections} rejections in a row"
                    )
                energy, gradient, hessian = self._exact(self._state_at(x))
                exact = True
                continue
            consecutive_rejections = 0
            n_accepted += 1
            if judged.in_band:
                pass  # the ratio carries no information in the band: trust stays
            elif 0.75 <= ratio <= 1.25 and length >= 0.9 * trust:
                trust = min(2.0 * trust, trust_max)
            elif ratio < 0.25 or ratio > 1.75:
                trust = max(0.5 * trust, trust_min)
            gradient_change = trial_gradient - gradient
            x = x + dx
            energy, gradient = trial.energy_hartree, trial_gradient
            if self._converged(gradient, dx):
                return self._result(x, energy, gradient, float(eigenvalues[followed]))
            if n_accepted % refresh_every == 0:
                energy, gradient, hessian = self._exact(self._state_at(x))
                exact = True
            else:
                hessian = bofill_update(hessian, dx, gradient_change)
                exact = False


class NoiseAwarePRFOOptimizer(PRFOOptimizer):
    """``PRFOOptimizer`` with the noise-band accept test; the base identity and options.

    ``identity`` stays the base's (``prfo`` with ``prfo.py``'s sha), so the recorded optimizer and
    every option key are the base's. The rule reaches the ``ts_opt`` stage key through
    ``stage_key_options`` (its name and this module's version), so only a search that uses it is
    keyed apart from the base's.
    """

    @property
    def stage_key_options(self) -> Mapping[str, ScalarValue]:
        """``opt.accept_test`` and its version, keyed on top of the base's options."""
        return {
            "opt.accept_test": "noise_aware",
            "opt.accept_test_version": _module_version(),
        }

    def find_saddle(
        self,
        state: MolecularState,
        engine: Engine,
        *,
        forming_bonds: Sequence[tuple[int, int]] = (),
        options: Mapping[str, ScalarValue] | None = None,
    ) -> TSSearchResult:
        """Search as the base does, but with the noise-band accept test.

        Raises:
            OptimizerInputError: As the base, before any engine call.
            TSSearchFailedError: As the base.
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
        return _NoiseAwareSearch(self.identity, resolved, pairs, state, engine).run(x0)


__all__ = ["ENERGY_NOISE_FLOOR_HARTREE", "NoiseAwarePRFOOptimizer"]
