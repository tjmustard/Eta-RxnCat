"""Tests for the noise-aware P-RFO accept test (v0.10.7, slice 14; ADR-0114).

The surfaces are exact quadratics about a four-atom reference. A scripted engine adds a chosen
energy offset and a chosen gradient offset to the *first trial evaluation only* (the evaluations
with no Hessian), which stands in for the last-bit noise of a GPU DFT energy, so every decision is
made by the real ``_judge`` and the real loop. The followed mode is the lowest one (overlap 0.8
with the forming stretch), with eigenvalue -0.1 unless a test says otherwise.

With the first mode at ``-0.1`` and a start displaced ``d`` Bohr along it, the P-RFO step goes to
the saddle and ``predicted = 0.05 d^2``: ``d = 0.005`` gives 1.25e-6 Eh, inside the band's floor
(5e-6); ``d = 4e-4`` gives 8e-9, under the base's own 1e-8 floor.
"""

import hashlib
import logging
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any, ClassVar

import numpy as np
import numpy.typing as npt
import pytest

from eta_rxncat.core import EngineIdentity, MolecularState, StageConfig, TSSearchResult
from eta_rxncat.engines import Engine, OptionSpec
from eta_rxncat.engines.base import RawResult
from eta_rxncat.engines.units import BOHR_ANGSTROM
from eta_rxncat.optimize import NoiseAwarePRFOOptimizer, PRFOOptimizer, TSSearchFailedError
from eta_rxncat.optimize import prfo_noise_aware as module
from eta_rxncat.optimize.prfo import forming_stretch, rigid_complement
from eta_rxncat.optimize.prfo_noise_aware import ENERGY_NOISE_FLOOR_HARTREE, _Judgement

Array = npt.NDArray[np.float64]
REFERENCE = np.array([[0.0, 0.0, 0.0], [2.0, 0.0, 0.0], [0.3, 1.9, 0.2], [0.5, 0.4, 2.1]]).ravel()
BONDS = [(0, 3)]
STAGE = StageConfig(kind="ts_opt", engine="pyscf_gpu_cpu", method="model-surface", basis="def2-SVP")
CONCENTRATED = (0.8, 0.6, 0.0, 0.0, 0.0, 0.0)
NEGATIVE = [-0.1, 0.2, 0.3, 0.4, 0.5, 0.6]
POSITIVE = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6]
D_BAND = 0.005
"""Predicted 1.25e-6 Eh on the negative surface: inside the floor, above the base's 1e-8."""
TEXT = Path(module.__file__).read_text()


def state_at(x_bohr: Array) -> MolecularState:
    """A neutral four-atom state (H, C, O, C) at flat Bohr coordinates."""
    return MolecularState(
        symbols=["H", "C", "O", "C"],
        coordinates=(x_bohr.reshape(-1, 3) * BOHR_ANGSTROM).tolist(),
        charge=0,
        spin_multiplicity=2,  # H + C + O + C: 21 electrons
    )


def hessian_with(eigenvalues: Sequence[float]) -> tuple[Array, Array]:
    """A Cartesian Hessian with the given projected eigenvalues; the lowest mode has overlap 0.8."""
    complement, _ = rigid_complement(REFERENCE)
    stretch = complement.T @ forming_stretch(REFERENCE, BONDS)
    stretch = stretch / np.linalg.norm(stretch)
    target = np.asarray(CONCENTRATED, dtype=np.float64)
    u = stretch - target
    reflection = np.eye(6) - 2.0 * np.outer(u, u) / float(u @ u)
    projected = reflection @ np.diag(eigenvalues) @ reflection.T
    return complement @ projected @ complement.T, complement @ reflection[:, 0]


class ScriptedEngine(Engine):
    """An exact quadratic whose first trial evaluation carries an energy and gradient offset."""

    tag = "pyscf_gpu_cpu"
    ENGINE_IMPL: ClassVar[int] = 1
    OPTIONS: ClassVar[dict[str, OptionSpec]] = {}

    def __init__(
        self, hessian: Array, *, energy_offset: float = 0.0, gradient_offset: Array | None = None
    ) -> None:
        """Keep the constant Hessian and the offsets of the first trial evaluation."""
        super().__init__(STAGE)
        self.hessian = 0.5 * (hessian + hessian.T)
        self.energy_offset = energy_offset
        self.gradient_offset = gradient_offset
        self.n_trials = 0

    @property
    def identity(self) -> EngineIdentity:
        """A fixed fake identity."""
        return EngineIdentity(name="pyscf_gpu_cpu", version="model-surface")

    def _evaluate(self, state: MolecularState, *, forces: bool, hessian: bool) -> RawResult:
        d = np.asarray(state.coordinates, dtype=np.float64).ravel() / BOHR_ANGSTROM - REFERENCE
        gradient = self.hessian @ d
        energy = 0.5 * float(d @ self.hessian @ d)
        if not hessian:
            self.n_trials += 1
            if self.n_trials == 1:
                energy += self.energy_offset
                if self.gradient_offset is not None:
                    gradient = gradient + self.gradient_offset
        return RawResult(
            energy_hartree=energy,
            device="cpu",
            forces_hartree_per_bohr=(-gradient).reshape(-1, 3).tolist() if forces else None,
            hessian_hartree_per_bohr2=self.hessian.tolist() if hessian else None,
            hessian_method="analytic" if hessian else None,
            hessian_max_asymmetry=0.0 if hessian else None,
        )


def run(
    optimizer: PRFOOptimizer,
    *,
    eigenvalues: Sequence[float] = NEGATIVE,
    displacement: float = D_BAND,
    energy_offset: float = 0.0,
    gradient_offset: Array | None = None,
    options: dict[str, Any] | None = None,
) -> TSSearchResult | None:
    """Search from ``displacement`` Bohr along the followed mode; ``None`` if it failed."""
    hessian, mode = hessian_with(eigenvalues)
    engine = ScriptedEngine(hessian, energy_offset=energy_offset, gradient_offset=gradient_offset)
    start = REFERENCE + displacement * mode
    try:
        return optimizer.find_saddle(
            state_at(start), engine, forming_bonds=BONDS, options=options or {}
        )
    except TSSearchFailedError:
        return None


@pytest.fixture
def judged(monkeypatch: pytest.MonkeyPatch) -> list[_Judgement]:
    """Every ``_Judgement`` the noise-aware search returns, in order."""
    seen: list[_Judgement] = []
    original: Callable[..., _Judgement] = module._NoiseAwareSearch._judge

    def record(self: Any, **kwargs: Any) -> _Judgement:
        result = original(self, **kwargs)
        seen.append(result)
        return result

    monkeypatch.setattr(module._NoiseAwareSearch, "_judge", record)
    return seen


def rising(size: float = 4e-4) -> Array:
    """A gradient offset over all 12 components: its norm is above its max, which is in-band."""
    return np.full(12, size)


# --- the band accepts a falling gradient, whatever the noise sign -----------------------------


@pytest.mark.parametrize("noise", [1.875e-6, -3e-6])
def test_in_band_step_with_falling_gradient_is_accepted_in_both_noise_signs(
    judged: list[_Judgement], noise: float
) -> None:
    """An actual change of +/-noise (both inside F): accepted, with trust unchanged afterwards."""
    result = run(NoiseAwarePRFOOptimizer(), energy_offset=noise)
    assert result is not None
    first = result.history[0]
    assert judged[0].in_band
    assert first.accepted_bool
    assert abs(first.energy_hartree - 0.0) < ENERGY_NOISE_FLOOR_HARTREE
    # the recorded ratio is the base's, computed as today: 3 * ... or negative by the sign
    assert (first.ratio or 0.0) * noise > 0 or abs(noise) < 2e-6
    assert result.history[1].trust_radius_bohr == first.trust_radius_bohr == 0.1


def test_the_base_search_judges_the_same_noise_by_its_ratio() -> None:
    """The base rejects the negative-noise step (ratio < 0) and halves trust on the positive one."""
    negative = run(PRFOOptimizer(), energy_offset=-3e-6)
    assert negative is not None
    assert not negative.history[0].accepted_bool
    assert (negative.history[0].ratio or 0.0) < 0.0
    positive = run(PRFOOptimizer(), energy_offset=1.875e-6)
    assert positive is not None
    assert positive.history[0].accepted_bool
    assert positive.history[1].trust_radius_bohr == 0.05  # ratio 2.5 > 1.75: trust halves


@pytest.mark.parametrize("noise", [1.875e-6, -3e-6])
def test_in_band_step_with_rising_gradient_is_rejected_in_both_noise_signs(
    judged: list[_Judgement], noise: float
) -> None:
    """The same step with a trial gradient above the current one: rejected, trust x 0.25."""
    result = run(NoiseAwarePRFOOptimizer(), energy_offset=noise, gradient_offset=rising())
    assert result is not None
    assert judged[0].in_band
    assert not result.history[0].accepted_bool
    assert result.history[1].trust_radius_bohr == pytest.approx(0.025)
    assert result.n_rejected_steps == 1
    assert result.history[1].hessian_source == "exact"  # the rejection refreshed exactly


# --- the four conditions ----------------------------------------------------------------------


def test_predicted_inside_but_actual_outside_is_judged_by_the_ratio(
    judged: list[_Judgement],
) -> None:
    """|predicted| < F, |actual| >= F: outside the band; the ratio (5.8 > 3) rejects."""
    result = run(NoiseAwarePRFOOptimizer(), energy_offset=6e-6)
    assert result is not None
    assert not judged[0].in_band
    assert not result.history[0].accepted_bool
    assert (result.history[0].ratio or 0.0) > 3.0


def test_actual_outside_with_an_acceptable_ratio_ignores_a_rising_gradient(
    judged: list[_Judgement],
) -> None:
    """An actual change >= F, ratio 1.5: the ratio accepts although the gradient rises (F2)."""
    result = run(
        NoiseAwarePRFOOptimizer(),
        displacement=0.0085,  # predicted 3.6e-6
        energy_offset=1.9e-6,  # actual 5.5e-6 >= F
        gradient_offset=rising(),
    )
    assert result is not None
    assert not judged[0].in_band
    assert result.history[0].accepted_bool
    assert 0.0 <= (result.history[0].ratio or -1.0) <= 3.0


def test_below_the_base_floor_with_actual_outside_is_accepted_by_the_floor(
    judged: list[_Judgement],
) -> None:
    """|predicted| < 1e-8 and |actual| >= F: today's floor sets ratio 1.0 and accepts (F5)."""
    result = run(NoiseAwarePRFOOptimizer(), displacement=4e-4, energy_offset=1e-5)
    assert result is not None
    assert not judged[0].in_band
    assert result.history[0].accepted_bool
    assert result.history[0].ratio == 1.0


def test_below_the_base_floor_inside_the_band_is_judged_by_the_gradient(
    judged: list[_Judgement],
) -> None:
    """|predicted| < 1e-8 inside the band: stricter than today's always-accept (F5)."""
    result = run(
        NoiseAwarePRFOOptimizer(),
        displacement=4e-4,
        energy_offset=1e-7,
        gradient_offset=rising(1e-3 / 3),  # trial norm well above the current 4e-5
        options={"max_consecutive_rejections": 5},
    )
    assert result is not None
    assert judged[0].in_band
    assert result.history[0].ratio == 1.0  # the base's floor, still recorded
    assert not result.history[0].accepted_bool  # the band's gradient test rejects it


def test_a_long_step_whose_energy_changes_cancel_is_judged_by_the_ratio(
    judged: list[_Judgement],
) -> None:
    """Both energy changes under F but max |g_trial| above the criterion: the ratio decides (F2)."""
    offset = np.zeros(12)
    offset[0] = 4.8e-4  # max |g_trial| 4.8e-4 > 4.5e-4, norm 4.8e-4 < the current 5e-4
    result = run(NoiseAwarePRFOOptimizer(), energy_offset=-3e-6, gradient_offset=offset)
    assert result is not None
    assert not judged[0].in_band  # condition 3 fails
    assert not result.history[0].accepted_bool  # ratio < 0
    assert (result.history[0].ratio or 0.0) < 0.0


def test_a_positive_followed_eigenvalue_is_judged_by_the_ratio(
    judged: list[_Judgement],
) -> None:
    """Both energy changes under F with b_f > 0: the uphill step is judged by its ratio (F2)."""
    result = run(
        NoiseAwarePRFOOptimizer(),
        eigenvalues=POSITIVE,
        options={"trust_radius_bohr": 0.001, "max_steps": 3},
    )
    assert result is None or result.history  # converged or not, the first judgement is enough
    assert not judged[0].in_band  # condition 4 fails
    assert judged[0].accepted  # the ratio is about 1; a gradient test would have rejected
    assert judged[0].ratio == pytest.approx(1.0, abs=0.05)


# --- the log line -----------------------------------------------------------------------------


def test_the_info_line_is_written_for_each_step_with_both_energy_changes_under_f(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """One INFO line, with every field of the spec, for the in-band step and a not-in-band one."""
    with caplog.at_level(logging.INFO, logger=module.__name__):
        run(NoiseAwarePRFOOptimizer(), energy_offset=-3e-6)
        in_band = [r.getMessage() for r in caplog.records if r.name == module.__name__]
        caplog.clear()
        offset = np.zeros(12)
        offset[0] = 4.8e-4
        run(NoiseAwarePRFOOptimizer(), energy_offset=-3e-6, gradient_offset=offset)
        outside = [r.getMessage() for r in caplog.records if r.name == module.__name__]
    assert in_band, "no INFO line for the in-band step"
    first = in_band[0]
    for field in (
        "step=0",
        "|predicted|=",
        "|actual|=",
        "|g|=",
        "|g_trial|=",
        "max|g_trial|=",
        "followed_eigenvalue=",
        "n_negative=",
        "in_band=True",
        "decision=accept",
        "ratio_decision=reject",
    ):
        assert field in first, (field, first)
    assert "in_band=False" in outside[0]  # logged although condition 3 fails
    assert "decision=reject ratio_decision=reject" in outside[0]


def test_no_line_is_written_when_an_energy_change_is_over_the_floor(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """|actual| >= F: the step is not a noise candidate, so it writes nothing."""
    with caplog.at_level(logging.INFO, logger=module.__name__):
        run(NoiseAwarePRFOOptimizer(), energy_offset=6e-6)
    first = [r for r in caplog.records if r.name == module.__name__ and "step=0 " in r.getMessage()]
    assert not first  # a later step at the saddle (both changes ~0) may still write its own line


# --- outside the band the search is the base's --------------------------------------------------


def test_a_search_with_every_step_outside_the_band_equals_the_base(
    judged: list[_Judgement],
) -> None:
    """A far start, one big step: history and result are the base's, field for field."""
    new = run(NoiseAwarePRFOOptimizer(), displacement=0.1)
    base = run(PRFOOptimizer(), displacement=0.1)
    assert new is not None
    assert base is not None
    assert not any(j.in_band for j in judged[:1])
    assert new.history[0] == base.history[0]
    assert new.model_dump() == base.model_dump()


# --- identity, keys, source -------------------------------------------------------------------


def test_the_identity_and_options_are_the_bases_and_only_the_key_options_differ() -> None:
    """``prfo`` and ``src-897c4e19cb4e738a`` stay; the two key entries name the rule."""
    new, base = NoiseAwarePRFOOptimizer(), PRFOOptimizer()
    assert new.identity == base.identity
    assert new.identity.version == "src-897c4e19cb4e738a"
    assert new.OPTIONS == base.OPTIONS
    assert base.stage_key_options == {}
    version = "src-" + hashlib.sha256(Path(module.__file__).read_bytes()).hexdigest()[:16]
    assert new.stage_key_options == {
        "opt.accept_test": "noise_aware",
        "opt.accept_test_version": version,
    }


def test_the_floor_is_a_constant_of_this_module_only() -> None:
    """The one new value: 5e-6 Eh, defined in this module and absent from ``prfo.py``."""
    assert ENERGY_NOISE_FLOOR_HARTREE == 5e-6
    assert TEXT.count("ENERGY_NOISE_FLOOR_HARTREE: Final[float] = 5e-6") == 1
    prfo = Path(module.__file__).with_name("prfo.py").read_text()
    assert "ENERGY_NOISE_FLOOR" not in prfo
