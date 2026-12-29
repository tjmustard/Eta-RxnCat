"""The noise-aware P-RFO's choice, its key and its refusals (v0.10.7, slice 14; ADR-0114).

The scheduler gives a ``pyscf_gpu_cpu`` (DFT) level ``NoiseAwarePRFOOptimizer`` and every other
level the base ``PRFOOptimizer``. Only the DFT level's ``ts_opt`` key moves, by the two
``stage_key_options`` entries; the optimizer identity (``prfo.py``'s sha) is the base's. G-E and
ADR-0101's re-search would silently drop the rule, so each is refused with ``ValueError``.
Engine-free.
"""

from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
from test_stage_keys_v060 import STAGE, STATE, KeyEngine

from eta_rxncat.core import EngineIdentity, StageConfig
from eta_rxncat.optimize import NoiseAwarePRFOOptimizer, PRFOOptimizer, TransitionStateOptimizer
from eta_rxncat.optimize.prfo_bond_motion import BondMotionPRFOOptimizer
from eta_rxncat.optimize.prfo_noise_aware import _module_version
from eta_rxncat.optimize.prfo_single_negative import SingleNegativePRFOOptimizer
from eta_rxncat.orchestrator import ENGINE_CLASSES, TSRecipe, TSSpec
from eta_rxncat.orchestrator.scheduler import _ts_optimizer
from eta_rxncat.orchestrator.ts import _TSRun, with_bond_motion
from eta_rxncat.orchestrator.ts_ensemble import _research_recipe
from eta_rxncat.store import ArtifactStore, build_stage_key

DFT_STAGE = StageConfig(
    kind="geometry_opt", engine="pyscf_gpu_cpu", method="m062x", basis="6-31G(d)"
)
SPEC = TSSpec("t", STATE, ((0, 3),))


def level_of(stage: StageConfig) -> Any:
    """A stand-in for ``BoundLevel``: ``_ts_optimizer`` reads only ``engine_stage.engine``."""
    return SimpleNamespace(engine_stage=stage)


class DftKeyEngine(KeyEngine):
    """The key engine for a ``pyscf_gpu_cpu`` stage; it is never evaluated."""

    tag = "pyscf_gpu_cpu"  # type: ignore[assignment]

    @property
    def identity(self) -> EngineIdentity:
        """A fixed fake identity."""
        return EngineIdentity(name="pyscf_gpu_cpu", version="fake-1")


@pytest.fixture
def key_engines(monkeypatch: pytest.MonkeyPatch) -> None:
    """Both engines are the fixed-identity key engine; nothing is evaluated."""
    monkeypatch.setitem(ENGINE_CLASSES, "xtb_subprocess", KeyEngine)
    monkeypatch.setitem(ENGINE_CLASSES, "pyscf_gpu_cpu", DftKeyEngine)


def ts_options(
    stage: StageConfig, optimizer: TransitionStateOptimizer, path: Path
) -> dict[str, Any]:
    """The options of the ``ts_opt`` key stage of ``SPEC`` on ``stage`` under ``optimizer``."""
    recipe = TSRecipe(name="k", engine_stage=stage, ts_optimizer=optimizer)
    with ArtifactStore(path) as store:
        return dict(_TSRun(SPEC, recipe, store).ts_stage().options)


def ts_key(stage: StageConfig, optimizer: TransitionStateOptimizer, path: Path) -> str:
    """The ``ts_opt`` key of ``SPEC`` on ``stage`` under ``optimizer``."""
    recipe = TSRecipe(name="k", engine_stage=stage, ts_optimizer=optimizer)
    with ArtifactStore(path) as store:
        run = _TSRun(SPEC, recipe, store)
        return build_stage_key(SPEC.start, run.ts_stage(), run.engine.identity).key


def test_the_scheduler_picks_the_search_by_engine() -> None:
    """DFT gets the noise-aware search; xtb, UMA and any other engine keep the base."""
    assert type(_ts_optimizer(level_of(DFT_STAGE))) is NoiseAwarePRFOOptimizer
    for engine in ("xtb_subprocess", "uma_direct", "mace", "rdkit_ff", "esen_omol25"):
        stage = StageConfig(kind="geometry_opt", engine=engine, method="m")
        assert type(_ts_optimizer(level_of(stage))) is PRFOOptimizer


def test_only_the_dft_ts_opt_key_moves_and_by_the_two_entries(
    key_engines: None, tmp_path: Path
) -> None:
    """The xtb key is the base's; the DFT key differs by ``opt.accept_test`` and its version."""
    xtb_base = ts_key(STAGE, PRFOOptimizer(), tmp_path / "a.sqlite")
    xtb_new = ts_key(STAGE, _ts_optimizer(level_of(STAGE)), tmp_path / "b.sqlite")
    assert xtb_new == xtb_base
    dft_base = ts_key(DFT_STAGE, PRFOOptimizer(), tmp_path / "c.sqlite")
    dft_new = ts_key(DFT_STAGE, _ts_optimizer(level_of(DFT_STAGE)), tmp_path / "d.sqlite")
    assert dft_new != dft_base
    base_options = ts_options(DFT_STAGE, PRFOOptimizer(), tmp_path / "e.sqlite")
    new_options = ts_options(DFT_STAGE, _ts_optimizer(level_of(DFT_STAGE)), tmp_path / "f.sqlite")
    assert {k: v for k, v in new_options.items() if k not in base_options} == {
        "opt.accept_test": "noise_aware",
        "opt.accept_test_version": _module_version(),
    }
    assert {k: v for k, v in new_options.items() if k in base_options} == base_options
    assert new_options["opt.version"] == "src-897c4e19cb4e738a"  # the base identity, unmoved


def test_g_e_on_a_noise_aware_recipe_is_refused() -> None:
    """``with_bond_motion`` takes the base P-RFO only; a noise-aware search is not it."""
    recipe = TSRecipe(name="k", engine_stage=DFT_STAGE, ts_optimizer=NoiseAwarePRFOOptimizer())
    with pytest.raises(ValueError, match="G-E needs the base P-RFO, not NoiseAwarePRFOOptimizer"):
        with_bond_motion(recipe, ((0, 1),), 0.5)


def test_single_negative_re_search_on_a_noise_aware_recipe_is_refused() -> None:
    """ADR-0101's re-search would replace the search and drop the accept test: ``ValueError``."""
    recipe = TSRecipe(name="k", engine_stage=DFT_STAGE, ts_optimizer=NoiseAwarePRFOOptimizer())
    with pytest.raises(ValueError, match="noise-aware"):
        _research_recipe(recipe, "single_negative")


def test_the_re_search_of_the_other_searches_is_unchanged() -> None:
    """A non-noise-aware recipe still swaps to ADR-0101's search; no rule keeps the recipe."""
    base = TSRecipe(name="k", engine_stage=STAGE, ts_optimizer=PRFOOptimizer())
    swapped = _research_recipe(base, "single_negative")
    assert type(swapped.ts_optimizer) is SingleNegativePRFOOptimizer
    noise_aware = TSRecipe(name="k", engine_stage=DFT_STAGE, ts_optimizer=NoiseAwarePRFOOptimizer())
    assert _research_recipe(noise_aware, "forming_overlap") is noise_aware
    g_e = TSRecipe(name="k", engine_stage=STAGE, ts_optimizer=BondMotionPRFOOptimizer(((0, 1),)))
    assert isinstance(
        _research_recipe(g_e, "single_negative").ts_optimizer, BondMotionPRFOOptimizer
    )


def test_the_base_identity_and_prfo_source_are_unmoved() -> None:
    """``prfo.py`` is not edited: its identity is the v0.6.0 one and names no noise rule."""
    assert PRFOOptimizer().identity.version == "src-897c4e19cb4e738a"
    assert NoiseAwarePRFOOptimizer().identity == PRFOOptimizer().identity
    source = (
        Path(__file__).resolve().parents[3] / "src" / "eta_rxncat" / "optimize" / "prfo.py"
    ).read_text()
    assert "noise_aware" not in source and "ENERGY_NOISE_FLOOR" not in source
