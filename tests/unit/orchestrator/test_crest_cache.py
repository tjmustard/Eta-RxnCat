"""``_CrestSearch``: the raw CREST block cached under ``ts_conformer_search`` (v0.10.0, R26)."""

import hashlib
import importlib.util
import os
import sys
from pathlib import Path
from types import ModuleType

import pytest

from eta_rxncat.conformers import crest_sampler
from eta_rxncat.conformers.crest_sampler import CrestRunError, CrestRuntime
from eta_rxncat.core import MolecularState, StageConfig
from eta_rxncat.engines.errors import CrestUnavailableError
from eta_rxncat.optimize import PRFOOptimizer
from eta_rxncat.orchestrator import ENGINE_CLASSES, TSRecipe, ts_ensemble
from eta_rxncat.orchestrator.ts_ensemble import _CrestSearch
from eta_rxncat.store import ArtifactStore, build_stage_key


def _load(name: str, path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


HERE = Path(__file__).parent
KeyEngine = _load("_stage_keys_v060", HERE / "test_stage_keys_v060.py").KeyEngine
FAKE = HERE.parent / "conformers" / "fake_crest.py"

SEED = MolecularState(
    symbols=["C", "O", "H", "H"],
    coordinates=[[0.0, 0.0, 0.0], [1.2, 0.0, 0.0], [-0.5, 0.9, 0.0], [-0.5, -0.9, 0.0]],
    charge=0,
    spin_multiplicity=1,
)
STAGE = StageConfig(kind="geometry_opt", engine="xtb_subprocess", method="gfn2")
RECIPE = TSRecipe(name="k", engine_stage=STAGE, ts_optimizer=PRFOOptimizer())
FROZEN = (1, 0)


@pytest.fixture(autouse=True)
def _fakes(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setitem(ENGINE_CLASSES, "xtb_subprocess", KeyEngine)
    monkeypatch.setattr(crest_sampler, "read_mounts", lambda: "dev / ext4 rw 0 0\n")
    monkeypatch.setenv("TMPDIR", str(tmp_path))
    for name in ("ETA_RXNCAT_CREST", "FAKE_CREST_MODE", "FAKE_CREST_OUTPUT"):
        monkeypatch.delenv(name, raising=False)
    for name in list(os.environ):
        if name.startswith("ETA_RXNCAT_CREST_"):
            monkeypatch.delenv(name)


def make_fake(directory: Path, name: str = "crest", extra: str = "") -> Path:
    """An executable copy of the stand-in; ``extra`` changes its sha256."""
    path = directory / name
    path.write_text(f"#!{sys.executable}\n{FAKE.read_text()}{extra}")
    path.chmod(0o755)
    return path


def calls(binary: Path) -> int:
    """How many searches the stand-in ran."""
    log = Path(f"{binary}.calls")
    return len(log.read_text().splitlines()) if log.exists() else 0


def search(
    store: ArtifactStore, binary: Path, method: str = "gfnff", **runtime: object
) -> _CrestSearch:
    """A ``_CrestSearch`` on the stand-in."""
    return _CrestSearch(
        RECIPE,
        store,
        method=method,  # type: ignore[arg-type]
        binary=binary,
        runtime=CrestRuntime(**runtime) if runtime else None,  # type: ignore[arg-type]
    )


@pytest.fixture
def store(tmp_path: Path):  # type: ignore[no-untyped-def]
    """A fresh artifact store."""
    with ArtifactStore(tmp_path / "s.sqlite") as opened:
        yield opened


def test_a_miss_runs_once_and_a_second_call_hits(store: ArtifactStore, tmp_path: Path) -> None:
    """The raw block is stored and replayed."""
    binary = make_fake(tmp_path)
    first = search(store, binary).run(SEED, FROZEN)
    assert not first.cache_hit and calls(binary) == 1
    again = search(store, binary)
    second = again.run(SEED, FROZEN)
    assert second.cache_hit and calls(binary) == 1
    assert again.metrics.cache_hits == 1 and again.metrics.rows_created == 0
    assert second.key == first.key
    assert second.coordinates == first.coordinates
    assert second.n_crest_conformers == 2
    assert second.energies_hartree == [-10.5, -11.5]
    assert second.cinp == "$fix\n  atoms: 1,2\n$metadyn\n  atoms: 3,4\n$end\n"
    assert second.argv[0] == "crest" and second.argv[1] == "seed.xyz"
    assert str(tmp_path) not in " ".join(second.argv)
    assert (second.threads, second.timeout_s, second.memory_max_mb) == (8, 1800.0, None)
    assert second.wall_time_s == first.wall_time_s


def test_the_key_is_the_engines_stage_with_crests_identity(
    store: ArtifactStore, tmp_path: Path
) -> None:
    """R26: kind, options, frozen set ascending, the TS engine's own identity."""
    binary = make_fake(tmp_path)
    runner = search(store, binary)
    block = runner.run(SEED, FROZEN)
    stage = runner.stage(FROZEN, block.cinp)
    assert stage.kind == "ts_conformer_search"
    assert (stage.engine, stage.method) == ("xtb_subprocess", "gfn2")
    assert stage.frozen_atom_indices == [0, 1]
    assert stage.options == {
        "crest.version": "3.0.2",
        "crest.binary_sha256": hashlib.sha256(binary.read_bytes()).hexdigest(),
        "crest.method": "gfnff",
        "crest.cinp_sha256": hashlib.sha256(block.cinp.encode()).hexdigest(),
        # pre-ruled pin move (v0.10.4, R15, slice 05): 1 -> 2 with the ``-ewin`` argv template
        "crest.impl": 2,
    }
    assert block.key == build_stage_key(SEED, stage, runner.engine.identity).key


def test_the_window_is_keyed_only_when_set(store: ArtifactStore, tmp_path: Path) -> None:
    """R15: ``crest.ewin_kcal_mol`` is in the key and in the argv when set, in neither otherwise."""
    binary = make_fake(tmp_path)
    plain = search(store, binary)
    windowed = _CrestSearch(RECIPE, store, method="gfnff", binary=binary, ewin_kcal_mol=8.7)
    plain_block = plain.run(SEED, FROZEN)
    assert "crest.ewin_kcal_mol" not in plain.stage(FROZEN, plain_block.cinp).options
    assert "-ewin" not in plain_block.argv
    window_block = windowed.run(SEED, FROZEN)
    assert windowed.stage(FROZEN, window_block.cinp).options["crest.ewin_kcal_mol"] == 8.7
    assert window_block.argv[window_block.argv.index("-ewin") + 1] == "8.7"
    assert not window_block.cache_hit and window_block.key != plain_block.key
    assert calls(binary) == 2
    again = _CrestSearch(RECIPE, store, method="gfnff", binary=binary, ewin_kcal_mol=8.7)
    assert again.run(SEED, FROZEN).cache_hit and calls(binary) == 2


@pytest.mark.parametrize("change", ["frozen", "method", "binary", "impl"])
def test_a_changed_key_part_misses(
    store: ArtifactStore, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, change: str
) -> None:
    """Frozen set, method, binary sha256 and ``crest.impl`` are keyed."""
    binary = make_fake(tmp_path)
    first = search(store, binary).run(SEED, FROZEN)
    method, frozen, other = "gfnff", FROZEN, binary
    if change == "frozen":
        frozen = (0, 2)
    elif change == "method":
        method = "gfn2"
    elif change == "binary":
        other = make_fake(tmp_path, "crest2", "# another build\n")
    else:
        monkeypatch.setattr(ts_ensemble, "CREST_IMPL", crest_sampler.CREST_IMPL + 1)
    second = search(store, other, method).run(SEED, frozen)
    assert not second.cache_hit and second.key != first.key
    assert calls(binary) + (calls(other) if other != binary else 0) == 2


def test_changed_runtime_arguments_hit(store: ArtifactStore, tmp_path: Path) -> None:
    """T24: threads, timeout and cap are never keyed."""
    binary = make_fake(tmp_path)
    first = search(store, binary).run(SEED, FROZEN)
    second = search(store, binary, threads=2, timeout_s=5.0, memory_max_mb=999).run(SEED, FROZEN)
    assert second.cache_hit and second.key == first.key and calls(binary) == 1
    assert second.threads == first.threads == 8


@pytest.mark.parametrize(
    "mode, code, timeout_s",
    [
        ("exit", "exit_3", 30.0),
        ("sleep", "timeout", 1.0),
        ("silent", "no_output", 30.0),
        ("order", "atom_order_changed", 30.0),
        ("garbage", "parse", 30.0),
    ],
)
def test_a_failed_run_stores_nothing(
    store: ArtifactStore,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    mode: str,
    code: str,
    timeout_s: float,
) -> None:
    """The next call searches again."""
    binary = make_fake(tmp_path)
    runner = search(store, binary, threads=1, timeout_s=timeout_s)
    monkeypatch.setenv("FAKE_CREST_MODE", mode)
    with pytest.raises(CrestRunError) as caught:
        runner.run(SEED, FROZEN)
    assert caught.value.code == code and runner.metrics.rows_created == 0
    monkeypatch.delenv("FAKE_CREST_MODE")
    assert not search(store, binary).run(SEED, FROZEN).cache_hit
    assert calls(binary) == 2


def test_a_hit_still_needs_the_binary(store: ArtifactStore, tmp_path: Path) -> None:
    """Its sha256 is in the key."""
    search(store, make_fake(tmp_path)).run(SEED, FROZEN)
    with pytest.raises(CrestUnavailableError):
        search(store, tmp_path / "gone")
