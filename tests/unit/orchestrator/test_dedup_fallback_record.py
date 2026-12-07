"""The ensemble records a heavy-only dedup fallback (v0.10.4, slice 04, R12).

The stub surface is ``test_ts_ensemble``'s (TS1a_n). Its graph has more automorphisms on heavy atoms
than with hydrogens, so no cap lies between the two: the fallback is forced by wrapping the
ensemble's table builder, and the table-level behaviour is tested in
``tests/unit/conformers/test_dedup_fallback.py``.
"""

import importlib
from pathlib import Path
from typing import Any

import pytest
import test_ts_ensemble as surface
from test_ts_ensemble import idle_host, tag_engine  # noqa: F401  (autouse fixtures)

ensemble_module = importlib.import_module("eta_rxncat.orchestrator.ts_ensemble")
__all__ = ["idle_host", "surface", "tag_engine"]


def test_a_fallback_table_is_recorded_on_the_ensemble(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    real = ensemble_module.permutations_atoms_basis

    def fell_back(*args: Any) -> Any:
        perms, atoms, _ = real(*args)
        return perms, atoms, "heavy_only_fallback"

    monkeypatch.setattr(ensemble_module, "permutations_atoms_basis", fell_back)
    run, _ = surface.ensemble(tmp_path / "f.sqlite")
    assert run.ensemble.dedup_atoms == "heavy_only_fallback"
    assert run.ensemble.model_dump()["dedup_atoms"] == "heavy_only_fallback"


def test_an_ordinary_ensemble_records_nothing(tmp_path: Path) -> None:
    run, _ = surface.ensemble(tmp_path / "d.sqlite")
    assert run.ensemble.dedup_atoms is None
    assert "dedup_atoms" not in run.ensemble.model_dump()
