"""The E2E availability probe holds no model in the pytest process (v0.10.4, slice 13, T15).

``tests/e2e/test_case_studies.py`` used to build each plan engine in pytest to see whether it was
available; ``UMADirectEngine`` loads UMA in its constructor, so the model stayed resident beside the
run's own and counted twice in the line's tree peak. The probe is now ``Engine.keying``, which runs
the same availability checks and never loads a model.
"""

import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

TESTS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(TESTS / "e2e"))

import tutorial_runner  # noqa: E402

from eta_rxncat.core import StageConfig  # noqa: E402
from eta_rxncat.engines import EngineUnavailableError  # noqa: E402
from eta_rxncat.engines._fairchem_bridge import FairchemEngine  # noqa: E402


def _level(
    engine: str, method: str, runtime: dict[str, object], **stage: object
) -> SimpleNamespace:
    options = {"inference_settings": "high-precision"} if engine == "uma_direct" else {}
    config = StageConfig.model_validate(
        {
            "kind": "geometry_opt",
            "engine": engine,
            "method": method,
            "basis": None,
            "solvation": {"model": "none", "solvent": None, "dielectric": None},
            "frozen_atom_indices": [],
            "options": options,
            **stage,
        }
    )
    return SimpleNamespace(engine_stage=config, engine_runtime=runtime)


def _forbid_construction(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Make any in-process fairchem construction or model load fail; return what was reached."""
    reached: list[str] = []

    def refuse(name: str):  # type: ignore[no-untyped-def]
        def inner(*_args: object, **_kwargs: object) -> None:
            reached.append(name)
            raise AssertionError(f"the probe built a fairchem engine in pytest ({name})")

        return inner

    monkeypatch.setattr(FairchemEngine, "__init__", refuse("__init__"))
    monkeypatch.setattr(FairchemEngine, "_load_unit", refuse("_load_unit"))
    monkeypatch.setattr(FairchemEngine, "_load", refuse("_load"))
    return reached


def test_the_probe_never_constructs_a_fairchem_engine(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Whether UMA is available or not, the probe answers without building or loading it."""
    reached = _forbid_construction(monkeypatch)
    level = _level("uma_direct", "uma-s-1p2p1", {"checkpoint_path": str(tmp_path / "none.pt")})
    with pytest.raises(EngineUnavailableError):
        tutorial_runner.probe_engines([level])
    assert reached == []


def test_the_probe_passes_an_available_checkpoint_without_loading_it(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """A weights file that is there is hashed and accepted; no model is built."""
    checkpoint = tmp_path / "weights.pt"
    checkpoint.write_bytes(b"not a model")
    reached = _forbid_construction(monkeypatch)
    level = _level("uma_direct", "uma-s-1p2p1", {"checkpoint_path": str(checkpoint)})
    try:
        tutorial_runner.probe_engines([level])
    except EngineUnavailableError as exc:  # the mlip-uma extra or its registry is not installed
        assert "mlip-uma" in str(exc) or "weights" in str(exc)
    assert reached == []


def test_an_unavailable_xtb_still_raises_the_engine_unavailable_error(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """The reason a case skips on a host without xtb is unchanged."""
    monkeypatch.setenv("PATH", str(tmp_path))
    monkeypatch.delenv("ETA_RXNCAT_XTB", raising=False)
    level = _level("xtb_subprocess", "gfn2", {})
    with pytest.raises(EngineUnavailableError, match="xtb"):
        tutorial_runner.probe_engines([level])
