"""``Engine.keying`` equals the constructed engine, loads nothing, and feeds ``LazyEngine`` (R59).

Keying is what every cached result in eta is looked up by, so each engine class is compared with a
really constructed one, field by field and as stage-key bytes. Fairchem and MACE keep their loaders
stubbed; the files hashed are the real local MACE weights and, in the UMA environment, fairchem's
cached checkpoints.
"""

import gc
import importlib.util
import subprocess
import sys
import weakref
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from eta_rxncat.conformers import ConformerOptions
from eta_rxncat.core import EngineIdentity, MolecularState, RunPlan, Solvation, StageConfig
from eta_rxncat.engines import (
    EngineInputError,
    EngineUnavailableError,
    ESENOMol25Engine,
    MACEEngine,
    PySCFEngine,
    RawResult,
    RDKitFFEngine,
    UMADirectEngine,
    XTBSubprocessEngine,
)
from eta_rxncat.engines import _fairchem_bridge as bridge
from eta_rxncat.engines import mace as mace_module
from eta_rxncat.engines._fairchem_bridge import FairchemEngine
from eta_rxncat.engines.base import Engine, EngineKeying
from eta_rxncat.engines.pyscf_gpu_cpu import engine as pyscf_module
from eta_rxncat.optimize import GeometricOptimizer
from eta_rxncat.orchestrator.scheduler import result_projection, run_plan
from eta_rxncat.orchestrator.species import (
    ENGINE_CLASSES,
    LazyEngine,
    LazyEngineGroup,
    Recipe,
    SinglePoint,
    SpeciesSpec,
    build_engine,
    run_species,
)
from eta_rxncat.store import ArtifactStore, build_stage_key

MACE_WEIGHTS = Path("~/.cache/eta-rxncat/mace/2023-12-03-mace-128-L1_epoch-199.model").expanduser()
STAGE_KINDS = ("geometry_opt", "frequency", "single_point", "ts_opt", "constrained_preopt")
FAIRCHEM = (UMADirectEngine, ESENOMol25Engine)
WATER = MolecularState(
    symbols=["O", "H", "H"],
    coordinates=[[0.0, 0.0, 0.117], [0.0, 0.757, -0.467], [0.0, -0.757, -0.467]],
    charge=0,
    spin_multiplicity=1,
)


@dataclass(frozen=True)
class Case:
    """One engine request: its class, stage and runtime."""

    engine_class: type[Engine]
    stage: StageConfig
    runtime: dict[str, Any] = field(default_factory=dict)


def stage(tag: str, method: str, **kwargs: Any) -> StageConfig:
    """A geometry-optimization stage for ``tag``."""
    return StageConfig(kind="geometry_opt", engine=tag, method=method, **kwargs)


def fake_xtb(directory: Path) -> Path:
    """An executable that answers ``--version`` like xtb 6.8.0."""
    script = directory / "xtb"
    script.write_text("#!/bin/sh\necho '   * xtb version 6.8.0 (fake)'\n", encoding="utf-8")
    script.chmod(0o755)
    return script


@pytest.fixture
def fake_libraries(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> dict[str, Path]:
    """Route-B fairchem files, stubbed loaders and library versions for the optional engines."""
    files = {
        name: tmp_path / name for name in ("model.pt", "atom_refs.yaml", "form_elem_refs.yaml")
    }
    for name, path in files.items():
        path.write_bytes(f"fake {name}".encode())
    monkeypatch.setattr(
        bridge,
        "_registry",
        lambda name: {
            "subfolder": "checkpoints",
            "filename": "model.pt",
            "atom_refs": None,
            "form_elem_refs": None,
        },
    )
    monkeypatch.setattr(bridge, "library_version", lambda dist: "2.26.0")
    monkeypatch.setattr(mace_module, "library_version", lambda dist: "0.3.16")
    monkeypatch.setattr(FairchemEngine, "_load", lambda self, *args: (None, "cpu"))
    monkeypatch.setattr(MACEEngine, "_load_model", lambda self, path, device: (None, "cpu"))
    return files


def fairchem_case(engine_class: type[FairchemEngine], files: Mapping[str, Path]) -> Case:
    """A route-B request over the fake files."""
    return Case(
        engine_class,
        StageConfig(kind="single_point", engine=engine_class.tag, method=engine_class.METHOD),
        {
            "checkpoint_path": str(files["model.pt"]),
            "atom_refs_path": str(files["atom_refs.yaml"]),
            "form_elem_refs_path": str(files["form_elem_refs.yaml"]),
        },
    )


def assert_keying_matches(case: Case) -> None:
    """Keying and construction agree field by field and byte for byte in every stage key."""
    keyed = case.engine_class.keying(case.stage, **case.runtime)
    built = case.engine_class.from_stage(case.stage, **case.runtime)
    assert isinstance(keyed, EngineKeying)
    assert keyed.stage.model_dump() == built.stage.model_dump()
    assert keyed.stage.model_dump_json() == built.stage.model_dump_json()
    assert keyed.identity.model_dump() == built.identity.model_dump()
    for kind in STAGE_KINDS:
        ours = {**keyed.stage.model_dump(), "kind": kind}
        theirs = {**built.stage.model_dump(), "kind": kind}
        if kind == "constrained_preopt":
            ours["frozen_atom_indices"] = theirs["frozen_atom_indices"] = [0]
        a = build_stage_key(WATER, StageConfig.model_validate(ours), keyed.identity)
        b = build_stage_key(WATER, StageConfig.model_validate(theirs), built.identity)
        assert (a.key, a.stage_hash, a.geometry_hash) == (b.key, b.stage_hash, b.geometry_hash)


# ---------------------------------------------------------------- every class implements it


def test_every_registered_engine_overrides_keying() -> None:
    """An engine without its own ``keying`` fails here, never silently constructs."""
    base = Engine.keying.__func__
    for tag, engine_class in ENGINE_CLASSES.items():
        assert engine_class.tag == tag
        assert engine_class.keying.__func__ is not base, f"{engine_class.__name__} has no keying"
    assert set(ENGINE_CLASSES) == {
        "rdkit_ff",
        "mace",
        "uma_direct",
        "pyscf_gpu_cpu",
        "xtb_subprocess",
        "esen_omol25",
    }


def test_base_keying_refuses_and_never_constructs() -> None:
    """A class that falls back to the base hook raises instead of building."""

    class Bare(RDKitFFEngine):
        keying = classmethod(Engine.keying.__func__)

    with pytest.raises(NotImplementedError, match="Bare has no keying"):
        Bare.keying(stage("rdkit_ff", "uff"))


# ---------------------------------------------------------------- equality, per engine


@pytest.mark.parametrize(
    ("method", "kwargs"),
    [
        ("uff", {}),
        ("MMFF94", {}),
        ("uff", {"options": {"fd_step_bohr": 0.01}}),
        ("uff", {"solvation": Solvation(model="none")}),
    ],
)
def test_rdkit_keying_matches(method: str, kwargs: dict[str, Any]) -> None:
    """rdkit_ff: the resolved stage and the RDKit version."""
    assert_keying_matches(Case(RDKitFFEngine, stage("rdkit_ff", method, **kwargs)))


@pytest.mark.parametrize(
    "kwargs",
    [
        {},
        {"solvation": Solvation(model="alpb", solvent="THF")},
        {"options": {"accuracy": 0.2, "etemp_k": 500, "alpb_state": "bar1M"}},
    ],
)
def test_xtb_keying_matches_fake_binary(tmp_path: Path, kwargs: dict[str, Any]) -> None:
    """xtb: the resolved stage and the version the binary prints."""
    runtime = {"binary": str(fake_xtb(tmp_path)), "threads": 4, "timeout_s": 60}
    assert_keying_matches(
        Case(XTBSubprocessEngine, stage("xtb_subprocess", "gfn2", **kwargs), runtime)
    )


def test_xtb_keying_matches_the_provisioned_binary() -> None:
    """The real ``ETA_RXNCAT_XTB`` (or ``PATH``) binary: only ``--version`` runs."""
    try:
        XTBSubprocessEngine.from_stage(stage("xtb_subprocess", "gfn2"))
    except EngineUnavailableError as exc:
        pytest.skip(str(exc))
    assert_keying_matches(Case(XTBSubprocessEngine, stage("xtb_subprocess", "gfn2")))


PYSCF_STAGES = [
    ("hf", "sto-3g", {}),
    ("B3LYP", "def2-SVP", {}),
    ("m062x", "6-31g(d)", {"options": {"cartesian_basis": True}}),
    ("m062x", "6-31g(d)", {"options": {"cartesian_basis": False}}),
    ("pbe", "def2-tzvp", {"options": {"ladder_small_basis": "sto-3g", "ecp": "def2-tzvp"}}),
    ("b3lyp", "def2-svp", {"solvation": Solvation(model="pcm", solvent="Water")}),
    ("hf", "sto-3g", {"solvation": Solvation(model="ddcosmo", dielectric=4.0)}),
]


@pytest.mark.parametrize(("method", "basis", "kwargs"), PYSCF_STAGES)
def test_pyscf_keying_matches_cpu(method: str, basis: str, kwargs: dict[str, Any]) -> None:
    """The PySCF engine on the CPU: every stage rule, the basis-derived ones included."""
    case = Case(
        PySCFEngine,
        stage("pyscf_gpu_cpu", method, basis=basis, **kwargs),
        {"device": "cpu", "max_memory_mb": 2000, "ladder_max_cycle": 50},
    )
    assert_keying_matches(case)


@pytest.mark.parametrize("device", ["auto", "cuda"])
def test_pyscf_keying_matches_a_gpu_constructed_engine(
    monkeypatch: pytest.MonkeyPatch, device: str
) -> None:
    """A (faked) GPU construction keys the same as ``keying``, which never queries the GPU."""
    runtime = SimpleNamespace(memGetInfo=lambda: (7_000_000_000, 8_073_248_768))
    gpu = SimpleNamespace(cupy=SimpleNamespace(cuda=SimpleNamespace(runtime=runtime)))
    monkeypatch.setattr(pyscf_module, "gpu_modules", lambda: gpu)
    request = stage("pyscf_gpu_cpu", "b3lyp", basis="def2-svp")
    assert_keying_matches(Case(PySCFEngine, request, {"device": device}))


@pytest.mark.parametrize("engine_class", FAIRCHEM)
def test_fairchem_keying_matches(
    fake_libraries: dict[str, Path], engine_class: type[FairchemEngine]
) -> None:
    """UMA and eSEN: the checkpoint and reference hashes equal the constructed engine's."""
    assert_keying_matches(fairchem_case(engine_class, fake_libraries))


@pytest.mark.parametrize("engine_class", FAIRCHEM)
def test_fairchem_keying_without_references_matches(
    fake_libraries: dict[str, Path], engine_class: type[FairchemEngine]
) -> None:
    """No reference files: both key ``none``."""
    case = fairchem_case(engine_class, fake_libraries)
    del case.runtime["atom_refs_path"], case.runtime["form_elem_refs_path"]
    assert_keying_matches(case)
    keyed = engine_class.keying(case.stage, **case.runtime)
    assert keyed.stage.options["atom_refs_sha256"] == bridge.NO_REFS


@pytest.mark.parametrize("engine_class", FAIRCHEM)
def test_fairchem_keying_hashes_the_cached_files(
    monkeypatch: pytest.MonkeyPatch, engine_class: type[FairchemEngine]
) -> None:
    """With real weights in fairchem's cache (the UMA environment), both hash the same files."""
    try:
        entry = bridge._registry(engine_class.REGISTRY_NAME)
        bridge._cached(entry, entry["subfolder"], entry["filename"])
    except (ImportError, FileNotFoundError) as exc:
        pytest.skip(f"{engine_class.tag} weights not provisioned: {exc}")
    monkeypatch.setattr(FairchemEngine, "_load", lambda self, *args: (None, "cpu"))
    request = StageConfig(kind="single_point", engine=engine_class.tag, method=engine_class.METHOD)
    assert_keying_matches(Case(engine_class, request))


def test_registry_matches_fairchem_s_own() -> None:
    """``_registry`` reads what ``pretrained_mlip`` builds, for every approved model."""
    if importlib.util.find_spec("fairchem") is None:
        pytest.skip("fairchem is not installed")
    pretrained = importlib.import_module("fairchem.core.calculate.pretrained_mlip")
    for engine_class in FAIRCHEM:
        own = pretrained._MODEL_CKPTS.checkpoints[engine_class.REGISTRY_NAME]
        assert bridge._registry(engine_class.REGISTRY_NAME) == {
            "repo_id": own.repo_id,
            "subfolder": own.subfolder,
            "filename": own.filename,
            "revision": own.revision,
            "atom_refs": own.atom_refs,
            "form_elem_refs": own.form_elem_refs,
            "cache_dir": pretrained.CACHE_DIR,
        }


def test_mace_keying_matches_the_real_weights(monkeypatch: pytest.MonkeyPatch) -> None:
    """The pinned local weights are hashed by both; ``torch.load`` stays stubbed."""
    if not MACE_WEIGHTS.is_file():
        pytest.skip(f"no MACE weights at {MACE_WEIGHTS}")
    monkeypatch.setattr(mace_module, "library_version", lambda dist: "0.3.16")
    monkeypatch.setattr(MACEEngine, "_load_model", lambda self, path, device: (None, "cpu"))
    case = Case(
        MACEEngine,
        stage("mace", "mace-mp-0-medium"),
        {"model_path": str(MACE_WEIGHTS), "device": "cpu"},
    )
    assert_keying_matches(case)


def test_mace_keying_matches_stubbed_weights(
    fake_libraries: dict[str, Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Without the weights (a faked pinned hash) the two paths still agree."""
    pin = mace_module.EXPECTED_SHA256["mace-mp-0-medium"]
    monkeypatch.setattr(mace_module, "sha256_file", lambda path: pin)
    request = stage("mace", "mace-mp-0-medium")
    assert_keying_matches(
        Case(MACEEngine, request, {"model_path": str(fake_libraries["model.pt"])})
    )


# ---------------------------------------------------------------- keying refuses as __init__ does


BAD_REQUESTS: list[tuple[type[Engine], StageConfig, dict[str, Any]]] = [
    (RDKitFFEngine, stage("rdkit_ff", "gaff"), {}),
    (RDKitFFEngine, stage("rdkit_ff", "uff", options={"fd_step_bohr": 0.0}), {}),
    (RDKitFFEngine, stage("rdkit_ff", "uff"), {"device": "cpu"}),
    (RDKitFFEngine, stage("mace", "uff"), {}),
    (XTBSubprocessEngine, stage("xtb_subprocess", "gfn1"), {}),
    (XTBSubprocessEngine, stage("xtb_subprocess", "gfn2"), {"threads": 0}),
    (XTBSubprocessEngine, stage("xtb_subprocess", "gfn2"), {"binary": "/nonexistent/xtb"}),
    (PySCFEngine, stage("pyscf_gpu_cpu", "nonsense", basis="sto-3g"), {"device": "cpu"}),
    (PySCFEngine, stage("pyscf_gpu_cpu", "hf", basis="sto-3g"), {"device": "tpu"}),
    (PySCFEngine, stage("pyscf_gpu_cpu", "hf", basis="sto-3g"), {"max_memory_mb": 0}),
    (
        PySCFEngine,
        stage(
            "pyscf_gpu_cpu",
            "hf",
            basis="sto-3g",
            options={"cartesian_basis": True, "init_guess": "atom"},
        ),
        {"device": "cpu"},
    ),
    (
        PySCFEngine,
        stage("pyscf_gpu_cpu", "b3lyp", basis="sto-3g", options={"hessian_mode": "analytic"}),
        {"device": "cpu"},
    ),
    (MACEEngine, stage("mace", "mace-mp-0-small"), {}),
    (MACEEngine, stage("mace", "mace-mp-0-medium"), {}),
    (UMADirectEngine, stage("uma_direct", "uma-m-1p1"), {}),
    (
        UMADirectEngine,
        stage("uma_direct", "uma-s-1p2p1", options={"atom_refs_sha256": "0" * 64}),
        {},
    ),
    (ESENOMol25Engine, stage("esen_omol25", "esen-sm-direct-all-omol"), {}),
]


@pytest.mark.parametrize(("engine_class", "request_stage", "runtime"), BAD_REQUESTS)
def test_keying_refuses_what_the_constructor_refuses(
    engine_class: type[Engine], request_stage: StageConfig, runtime: dict[str, Any]
) -> None:
    """Same error type and message from ``keying`` as from construction."""
    with pytest.raises((EngineInputError, EngineUnavailableError)) as constructed:
        engine_class.from_stage(request_stage, **runtime)
    with pytest.raises(type(constructed.value)) as keyed:
        engine_class.keying(request_stage, **runtime)
    assert str(keyed.value) == str(constructed.value)


# ---------------------------------------------------------------- keying loads nothing


def refuse(*args: Any, **kwargs: Any) -> Any:
    """Stand for a loader or GPU query that ``keying`` must not reach."""
    raise AssertionError("keying must not load or query the GPU")


def test_keying_never_loads_or_touches_torch_or_the_gpu(
    monkeypatch: pytest.MonkeyPatch, fake_libraries: dict[str, Path], tmp_path: Path
) -> None:
    """Every engine class keys with the loaders and ``gpu_modules`` raising and no torch."""
    monkeypatch.setattr(FairchemEngine, "_load", refuse)
    monkeypatch.setattr(FairchemEngine, "_load_unit", refuse)
    monkeypatch.setattr(MACEEngine, "_load_model", refuse)
    monkeypatch.setattr(pyscf_module, "gpu_modules", refuse)
    monkeypatch.setattr(
        mace_module,
        "sha256_file",
        lambda path: mace_module.EXPECTED_SHA256["mace-mp-0-medium"],
    )
    for name in ("torch", "cupy", "mace", "gpu4pyscf"):
        monkeypatch.setitem(sys.modules, name, None)  # importing it now raises ImportError
    cases = [
        Case(RDKitFFEngine, stage("rdkit_ff", "uff")),
        Case(
            XTBSubprocessEngine,
            stage("xtb_subprocess", "gfn2"),
            {"binary": str(fake_xtb(tmp_path))},
        ),
        Case(
            PySCFEngine,
            stage("pyscf_gpu_cpu", "b3lyp", basis="def2-svp"),
            {"device": "cuda"},
        ),
        Case(
            MACEEngine,
            stage("mace", "mace-mp-0-medium"),
            {"model_path": str(fake_libraries["model.pt"]), "device": "cuda"},
        ),
        *(fairchem_case(c, fake_libraries) for c in FAIRCHEM),
    ]
    assert {c.engine_class for c in cases} == set(ENGINE_CLASSES.values())
    for case in cases:
        keyed = case.engine_class.keying(case.stage, **case.runtime)
        assert keyed.identity.name == case.stage.engine


def test_fairchem_registry_and_keying_import_no_torch(tmp_path: Path) -> None:
    """In the UMA environment: a fresh interpreter keys from the cache without torch."""
    if importlib.util.find_spec("fairchem") is None:
        pytest.skip("fairchem is not installed")
    program = (
        "import sys\n"
        "from eta_rxncat.core import StageConfig\n"
        "from eta_rxncat.engines import ESENOMol25Engine, EngineUnavailableError, UMADirectEngine\n"
        "from eta_rxncat.engines import _fairchem_bridge as bridge\n"
        "for cls in (UMADirectEngine, ESENOMol25Engine):\n"
        "    bridge._registry(cls.REGISTRY_NAME)\n"
        "    stage = StageConfig(kind='single_point', engine=cls.tag, method=cls.METHOD)\n"
        "    try:\n"
        "        print(cls.keying(stage).identity.model)\n"
        "    except EngineUnavailableError as exc:\n"
        "        print('unavailable', exc)\n"
        "print('torch', 'torch' in sys.modules, 'cupy', 'cupy' in sys.modules)\n"
    )
    script = tmp_path / "probe.py"
    script.write_text(program, encoding="utf-8")
    done = subprocess.run(
        [sys.executable, str(script)], capture_output=True, text=True, check=True, timeout=300
    )
    assert "torch False cupy False" in done.stdout, done.stdout


# ---------------------------------------------------------------- build_engine and the group


def test_build_engine_constructs_outside_a_scope() -> None:
    """With no scheduler scope ``build_engine`` returns the constructed engine."""
    assert type(build_engine(stage("rdkit_ff", "uff"), {})) is RDKitFFEngine


def test_build_engine_is_unchanged_after_a_scope() -> None:
    """Inside a scope it is lazy; after it, constructed again."""
    with LazyEngineGroup().scope():
        assert isinstance(build_engine(stage("rdkit_ff", "uff"), {}), LazyEngine)
    assert type(build_engine(stage("rdkit_ff", "uff"), {})) is RDKitFFEngine


def test_scope_is_reset_when_the_body_raises() -> None:
    """An exception leaves no provider behind."""
    with pytest.raises(RuntimeError, match="boom"), LazyEngineGroup().scope():
        raise RuntimeError("boom")
    assert type(build_engine(stage("rdkit_ff", "uff"), {})) is RDKitFFEngine


def test_group_shares_one_engine_per_exact_request(tmp_path: Path) -> None:
    """The same stage and runtime share one engine; any difference makes another."""
    binary = str(fake_xtb(tmp_path))
    group = LazyEngineGroup()
    with group.scope():
        gfn2 = stage("xtb_subprocess", "gfn2")
        first = build_engine(gfn2, {"binary": binary})
        assert build_engine(gfn2.model_copy(), {"binary": binary}) is first
        assert build_engine(gfn2, {"binary": binary, "threads": 4}) is not first
        assert build_engine(stage("rdkit_ff", "uff"), {}) is not first
    assert group.engines == {}


class Counting(RDKitFFEngine):
    """rdkit_ff that counts constructions and ``close`` calls."""

    built = 0
    closed = 0

    def __init__(self, request: StageConfig, **runtime: Any) -> None:
        """Count the construction."""
        type(self).built += 1
        super().__init__(request, **runtime)

    def close(self) -> None:
        """Count the close."""
        type(self).closed += 1


@pytest.fixture
def counting() -> type[Counting]:
    """``Counting`` with its counters at zero."""
    Counting.built = Counting.closed = 0
    return Counting


def test_lazy_engine_keys_without_building_and_builds_once(counting: type[Counting]) -> None:
    """Stage and identity cost nothing; two evaluations build once."""
    engine = LazyEngine(counting, stage("rdkit_ff", "uff"), {})
    assert engine.stage == RDKitFFEngine.keying(stage("rdkit_ff", "uff")).stage
    assert engine.identity.name == "rdkit_ff"
    assert (counting.built, engine.built) == (0, None)
    engine.evaluate(WATER)
    engine.evaluate(WATER)
    assert counting.built == 1


def test_any_other_attribute_builds(counting: type[Counting]) -> None:
    """Reading anything beyond stage and identity constructs."""
    engine = LazyEngine(counting, stage("rdkit_ff", "uff"), {})
    assert engine.tag == "rdkit_ff"
    assert counting.built == 1


def test_release_closes_and_frees_the_real_engine(counting: type[Counting]) -> None:
    """Leaving the scope closes the engine; the wrapper and the engine are both collected."""
    group = LazyEngineGroup(lambda request: counting)
    with group.scope():
        engine = build_engine(stage("rdkit_ff", "uff"), {})
        engine.evaluate(WATER)
        assert isinstance(engine, LazyEngine)
        real = weakref.ref(engine.built)
        wrapper = weakref.ref(engine)
        del engine
    gc.collect()
    assert (counting.closed, real(), wrapper()) == (1, None, None)


def test_release_empties_the_gpu_pools(monkeypatch: pytest.MonkeyPatch) -> None:
    """With torch and cupy loaded, release empties torch's cache and both cupy pools."""
    calls: list[str] = []
    cuda = SimpleNamespace(empty_cache=lambda: calls.append("torch"))
    pool = SimpleNamespace(free_all_blocks=lambda: calls.append("pool"))
    pinned = SimpleNamespace(free_all_blocks=lambda: calls.append("pinned"))
    cupy = SimpleNamespace(
        get_default_memory_pool=lambda: pool, get_default_pinned_memory_pool=lambda: pinned
    )
    monkeypatch.setitem(sys.modules, "torch", SimpleNamespace(cuda=cuda))
    monkeypatch.setitem(sys.modules, "cupy", cupy)
    LazyEngineGroup().release()
    assert calls == ["torch", "pool", "pinned"]


def water_plan(request: StageConfig, runtime: Mapping[str, Any]) -> RunPlan:
    """One water reactant at one level of ``request``."""
    return RunPlan.model_validate(
        {
            "schema_version": 1,
            "graph": {
                "schema_version": 1,
                "name": "water",
                "nodes": [
                    {
                        "id": "R",
                        "label": "R",
                        "kind": "reactant",
                        "priority": 1,
                        "templates": [
                            {"id": "t1", "rank": 1, "components": [{"state": WATER, "count": 1}]}
                        ],
                    }
                ],
            },
            "levels": [
                {"id": "l", "engine_stage": request, "engine_runtime": dict(runtime)},
            ],
            "opt_level_ids": ["l"],
            "species": [
                {
                    "node_id": "R",
                    "template_id": "t1",
                    "component_index": 0,
                    "smiles": "O",
                    "conformer_options": {"n_embed": 1},
                }
            ],
            "ts": [],
            "ensemble_options": {},
        }
    )


def primer(engine_class: type[Engine]) -> type[Engine]:
    """``engine_class``'s own keying over RDKit UFF numbers, to fill a store without its model."""

    class Primer(engine_class):  # type: ignore[valid-type, misc]
        def __init__(self, request: StageConfig, **runtime: Any) -> None:
            keyed = engine_class.keying(request, **runtime)
            self._stage = keyed.stage
            self._keyed_identity = keyed.identity

        @property
        def identity(self) -> EngineIdentity:
            return self._keyed_identity

        def _evaluate(self, state: MolecularState, *, forces: bool, hessian: bool) -> RawResult:
            uff = RDKitFFEngine(stage("rdkit_ff", "uff"))
            return uff._evaluate(state, forces=forces, hessian=hessian)

    return Primer


@pytest.mark.parametrize(
    "engine_class", [RDKitFFEngine, UMADirectEngine, ESENOMol25Engine, MACEEngine]
)
def test_all_hit_run_plan_constructs_no_real_engine(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    fake_libraries: dict[str, Path],
    engine_class: type[Engine],
) -> None:
    """R59 through ``run_plan``: over a filled store the real class is keyed, never constructed.

    The first run of the model engines fills the store through a stand-in with the real keying;
    rdkit_ff fills it with the real class.
    """
    if engine_class is MACEEngine:
        pin = mace_module.EXPECTED_SHA256["mace-mp-0-medium"]
        monkeypatch.setattr(mace_module, "sha256_file", lambda path: pin)
        request = stage("mace", "mace-mp-0-medium")
        runtime: dict[str, Any] = {"model_path": str(fake_libraries["model.pt"])}
    elif engine_class is RDKitFFEngine:
        request, runtime = stage("rdkit_ff", "uff"), {}
    else:
        case = fairchem_case(engine_class, fake_libraries)  # type: ignore[arg-type]
        request, runtime = case.stage, case.runtime
    plan = water_plan(request, runtime)
    path = tmp_path / "s.sqlite"
    fill = None if engine_class is RDKitFFEngine else (lambda s: primer(engine_class))
    first = run_plan(plan, path, _engine_factory=fill)
    assert sum(t.engine_calls for t in first.tasks) > 0

    built: list[str] = []
    real = engine_class.__init__

    def counted(self: Any, *args: Any, **kwargs: Any) -> None:
        built.append(type(self).__name__)
        real(self, *args, **kwargs)

    monkeypatch.setattr(engine_class, "__init__", counted)
    second = run_plan(plan, path)
    assert built == []
    assert {t.status for t in second.tasks} == {"cached"}
    assert result_projection(second) == result_projection(first)


def test_all_hit_rerun_constructs_nothing(tmp_path: Path, counting: type[Counting]) -> None:
    """A species run with a single point builds; the cached rerun builds nothing."""
    spec = SpeciesSpec("water", "O", 0, 1, ConformerOptions(n_embed=2))
    recipe = Recipe("uff", stage("rdkit_ff", "uff"), GeometricOptimizer())
    points = [SinglePoint(StageConfig(kind="single_point", engine="rdkit_ff", method="uff"))]

    def run(store: ArtifactStore) -> tuple[Any, int]:
        before = counting.built
        with LazyEngineGroup(lambda request: counting).scope():
            result = run_species(spec, recipe, store, single_points=points)
        return result, counting.built - before

    with ArtifactStore(tmp_path / "s.sqlite") as store:
        first, built = run(store)
        second, rebuilt = run(store)
    assert built >= 1
    assert rebuilt == 0
    assert second.metrics.engine_calls == 0
    assert second.keys == first.keys
