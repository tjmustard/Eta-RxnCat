"""``place_and_reset`` and the ``crest`` branch of ``search_ts_samples`` (v0.10.0, R27, R28).

Mechanism only (R6-M6): the fixtures of ``tests/data/crest`` are replayed through the fake binary;
no CREST count is pinned. The drift maximum and the count of Cu starts that keep the seed graph are
printed for the slice's proof. Engine-free.
"""

import sys
from pathlib import Path

import numpy as np
import pytest
from numpy.typing import NDArray

import eta_rxncat.conformers.ts_sampler as sampler
from eta_rxncat.conformers import (
    ConformerInputError,
    crest_sampler,
    forming_bond_configuration,
    place_and_reset,
    search_ts_samples,
)
from eta_rxncat.conformers.crest_sampler import (
    CrestRuntime,
    check_crest,
    parse_conformers,
    run_crest,
    write_cinp,
)
from eta_rxncat.core import MolecularState, TSEnsembleOptions
from eta_rxncat.mapping import perceive_bonds
from eta_rxncat.orchestrator.ts_ensemble import _crest_start_check

DATA = Path(__file__).resolve().parents[2] / "data" / "crest"
FAKE = Path(__file__).with_name("fake_crest.py")
OPTIONS = TSEnsembleOptions(sampler="crest")

FIXTURES = {
    "proline_N": (
        "TS_proline_N.N_Anti_12.uma.m1.xyz",
        "proline_N.gfnff.crest_conformers.xyz",
        (3, 4, 6, 7, 8, 9, 10, 11, 12),
        ((8, 10),),
    ),
    "cu_ts": (
        "cu_ts.cu_ts.gfn2.m0.xyz",
        "cu_ts.gfnff.crest_conformers.xyz",
        (0, 1, 78, 79, 80, 81, 85),
        ((79, 81), (78, 80)),
    ),
}


def read_seed(name: str) -> MolecularState:
    """A neutral singlet seed of ``tests/data/crest``."""
    lines = (DATA / name).read_text(encoding="utf-8").splitlines()
    rows = [line.split() for line in lines[2 : 2 + int(lines[0])]]
    return MolecularState(
        symbols=[r[0] for r in rows],
        coordinates=[[float(v) for v in r[1:4]] for r in rows],
        charge=0,
        spin_multiplicity=1,
    )


def rotation(angle: float) -> NDArray[np.float64]:
    """A proper rotation about a tilted axis."""
    axis = np.array([1.0, 2.0, 3.0]) / np.sqrt(14.0)
    k = np.array([[0.0, -axis[2], axis[1]], [axis[2], 0.0, -axis[0]], [-axis[1], axis[0], 0.0]])
    return np.asarray(np.eye(3) + np.sin(angle) * k + (1.0 - np.cos(angle)) * k @ k)


def moved(coords: NDArray[np.float64]) -> NDArray[np.float64]:
    """``coords`` rotated and translated."""
    return np.asarray(coords @ rotation(1.1) + np.array([3.0, -2.0, 5.0]))


@pytest.fixture
def fake_crest(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """The stand-in binary, with an on-disk temporary root."""
    monkeypatch.setattr(crest_sampler, "read_mounts", lambda: "dev / ext4 rw 0 0\n")
    monkeypatch.setenv("TMPDIR", str(tmp_path))
    monkeypatch.delenv("FAKE_CREST_MODE", raising=False)
    path = tmp_path / "crest"
    path.write_text(f"#!{sys.executable}\n{FAKE.read_text()}")
    path.chmod(0o755)
    return path


def replay(
    name: str, binary: Path, monkeypatch: pytest.MonkeyPatch
) -> tuple[MolecularState, NDArray[np.float64], tuple[int, ...], tuple[tuple[int, int], ...]]:
    """The fixture block as the fake binary returns it to ``run_crest``."""
    seed_file, block_file, frozen, forming = FIXTURES[name]
    seed = read_seed(seed_file)
    monkeypatch.setenv("FAKE_CREST_OUTPUT", str(DATA / block_file))
    found = run_crest(
        check_crest(binary), seed, write_cinp(frozen, len(seed.symbols)), "gfnff", CrestRuntime()
    )
    expected, _ = parse_conformers((DATA / block_file).read_text(), seed.symbols)
    assert found.coordinates == expected
    return seed, np.asarray(found.coordinates), frozen, forming


def graph(seed: MolecularState, forming: tuple[tuple[int, int], ...]) -> list[tuple[int, int]]:
    """The seed's perceived bonds without the forming pairs."""
    pairs = {tuple(sorted(p)) for p in forming}
    return [b for b in perceive_bonds(seed) if tuple(sorted(b)) not in pairs]


def test_a_rotated_and_translated_structure_is_recovered() -> None:
    """The fit uses the frozen atoms and moves every atom: 1e-9 Angstrom, drift 0."""
    seed = read_seed(FIXTURES["proline_N"][0])
    frozen = FIXTURES["proline_N"][2]
    xyz = np.asarray(seed.coordinates)
    placed, drift = place_and_reset([moved(xyz).tolist()], seed, frozen)
    assert placed.shape == (1, len(xyz), 3)
    assert float(np.abs(placed[0] - xyz).max()) < 1e-9
    assert float(drift[0]) < 1e-9


def test_the_frozen_atoms_are_reset_and_the_drift_is_taken_before() -> None:
    """A frozen atom that moved is set back exactly; the drift is the RMSD after the fit."""
    seed = read_seed(FIXTURES["proline_N"][0])
    frozen = sorted(FIXTURES["proline_N"][2])
    xyz = np.asarray(seed.coordinates)
    bent = xyz.copy()
    bent[frozen[0]] += np.array([0.3, 0.0, 0.0])
    placed, drift = place_and_reset([moved(bent).tolist()], seed, frozen)
    assert np.array_equal(placed[0][frozen], xyz[frozen])
    assert 0.0 < float(drift[0]) < 0.3
    mobile = [i for i in range(len(xyz)) if i not in frozen]
    assert float(np.abs(placed[0][mobile] - xyz[mobile]).max()) > 1e-3  # the fit absorbed some


@pytest.mark.parametrize("frozen", [(0, 1), (0, 1, 2)], ids=["two_atoms", "collinear"])
def test_a_degenerate_frozen_set_is_only_translated(frozen: tuple[int, ...]) -> None:
    """No rotation is fixed by two atoms or a line; the fit translates and says so."""
    seed = MolecularState(
        symbols=["C", "C", "C", "H", "H"],
        coordinates=[
            [0.0, 0.0, 0.0],
            [1.5, 0.0, 0.0],
            [3.0, 0.0, 0.0],
            [3.5, 1.0, 0.0],
            [3.5, -1.0, 0.0],
        ],
        charge=0,
        spin_multiplicity=1,
    )
    xyz = np.asarray(seed.coordinates)
    shifted = xyz + np.array([1.0, 2.0, 3.0])
    shifted[3] += np.array([0.0, 0.0, 0.5])
    assert sampler.crest_fit_is_translation_only(seed, frozen)
    placed, drift = place_and_reset([shifted.tolist()], seed, frozen)
    assert np.allclose(placed[0][3], xyz[3] + [0.0, 0.0, 0.5])
    assert float(drift[0]) == pytest.approx(0.0, abs=1e-12)


@pytest.mark.parametrize(
    "block, frozen",
    [([[[0.0, 0.0, 0.0]]], (0,)), (None, ()), (None, (99,))],
    ids=["shape", "no_frozen", "outside"],
)
def test_place_and_reset_refuses_bad_input(block: object, frozen: tuple[int, ...]) -> None:
    """A wrong block shape, no frozen atom or an index outside the molecule."""
    seed = read_seed(FIXTURES["proline_N"][0])
    with pytest.raises(ConformerInputError):
        place_and_reset(block or [seed.coordinates], seed, frozen)  # type: ignore[arg-type]


@pytest.mark.parametrize("name", list(FIXTURES))
def test_a_fixture_replay_keeps_the_frozen_atoms_and_runs_no_other_sampler(
    name: str, fake_crest: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """R27, R28: only ``crest:<k>``; frozen atoms byte-equal; faces the seed's; drift recomputed."""

    def never(*args: object, **kwargs: object) -> object:
        raise AssertionError("another sampler was called under sampler 'crest'")

    for other in ("_etkdg_candidates", "search_from_pose", "build_openconf_mol"):
        monkeypatch.setattr(sampler, other, never)
    seed, block, frozen, forming = replay(name, fake_crest, monkeypatch)
    bonds = graph(seed, forming)
    check = _crest_start_check(seed, bonds, sorted(forming), {a for p in forming for a in p})
    checked: list[NDArray[np.float64]] = []

    def recording(state: MolecularState) -> sampler.CrestStartRefusal | None:
        checked.append(np.asarray(state.coordinates))
        return check(state)

    found = search_ts_samples(
        seed, frozen, forming, bonds, OPTIONS, crest_block=block.tolist(), crest_check=recording
    )
    xyz = np.asarray(seed.coordinates)
    held = sorted(frozen)
    assert found.sampler_used == "crest" and found.sampler_fallback_reason is None
    assert len(checked) == len(block)  # every conformer, before any pre-dedup
    assert all(np.array_equal(c[held], xyz[held]) for c in checked)
    assert found.samples, "the replay keeps at least one start"
    face = forming_bond_configuration(seed, forming, bonds)
    for sample in found.samples:
        origin, k = sample.source.split(":")
        assert origin == "crest" and 0 <= int(k) < len(block)
        assert np.array_equal(np.asarray(sample.state.coordinates)[held], xyz[held])
        assert sample.face == face and sample.ff_energy_kcal_mol is None
    drifts = []
    for conformer in block:
        turn, shift = sampler._kabsch(conformer[held], xyz[held])
        fitted = conformer @ turn + shift
        drifts.append(float(np.sqrt(np.mean(np.sum((fitted[held] - xyz[held]) ** 2, axis=1)))))
    assert found.crest_frozen_drift_max_angstrom == pytest.approx(max(drifts), abs=1e-12)
    assert found.crest_translation_only_fit is None
    excluded = (found.crest_excluded_bond_changed or 0) + (found.crest_excluded_clash or 0)
    print(
        f"{name}: raw={len(block)} drift_max={max(drifts):.4f} "
        f"kept_graph={len(block) - (found.crest_excluded_bond_changed or 0)} "
        f"excluded_bond_changed={found.crest_excluded_bond_changed} "
        f"excluded_clash={found.crest_excluded_clash} distinct={len(found.samples)} "
        f"excluded={excluded}"
    )


def test_a_broken_and_a_clashing_start_are_excluded_and_counted() -> None:
    """T32: each refusal is counted and never becomes a sample; the others do."""
    seed = read_seed(FIXTURES["proline_N"][0])
    frozen, forming = FIXTURES["proline_N"][2], FIXTURES["proline_N"][3]
    xyz = np.asarray(seed.coordinates)
    refusals = iter(["bond_changed", None, "clash", "bond_changed"])
    block = [moved(xyz + 1.0 * k * (np.arange(len(xyz))[:, None] == 0)).tolist() for k in range(4)]
    found = search_ts_samples(
        seed,
        frozen,
        forming,
        graph(seed, forming),
        OPTIONS,
        crest_block=block,
        crest_check=lambda state: next(refusals),  # type: ignore[arg-type,return-value]
    )
    assert (found.crest_excluded_bond_changed, found.crest_excluded_clash) == (2, 1)
    assert [s.source for s in found.samples] == ["crest:1"]


def methanes() -> MolecularState:
    """Two methanes, one H of the first 1.2 Angstrom from the second's carbon.

    The H keeps its own 1.09 Angstrom bond, so no bond is made: a clash only.
    """
    a = 1.09
    tetrahedron = np.array([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]]) * a / np.sqrt(3.0)
    # the first methane's first H points along +x from its carbon
    first = tetrahedron @ _align(tetrahedron[0], np.array([1.0, 0.0, 0.0]))
    carbon = np.array([a + 1.2, 0.0, 0.0])
    # the second methane has one H pointing away, along +x
    second = tetrahedron @ _align(tetrahedron[0], np.array([1.0, 0.0, 0.0])) + carbon
    coords = np.vstack([np.zeros(3), first, carbon, second])
    return MolecularState(
        symbols=["C", "H", "H", "H", "H"] * 2,
        coordinates=coords.tolist(),
        charge=0,
        spin_multiplicity=1,
    )


def _align(source: NDArray[np.float64], target: NDArray[np.float64]) -> NDArray[np.float64]:
    """The rotation ``R`` with ``source @ R`` along ``target``."""
    u = source / np.linalg.norm(source)
    v = target / np.linalg.norm(target)
    axis = np.cross(u, v)
    skew = np.array([[0.0, -axis[2], axis[1]], [axis[2], 0.0, -axis[0]], [-axis[1], axis[0], 0.0]])
    turn = np.eye(3) + skew + skew @ skew / (1.0 + float(u @ v))
    return np.asarray(turn.T)


def test_the_start_check_names_a_broken_bond_and_a_clash() -> None:
    """The runner's check: the seed's chemistry, then no close non-bonded contact."""
    clashing = methanes()
    bonds = [(0, k) for k in range(1, 5)] + [(5, k) for k in range(6, 10)]
    assert sorted(perceive_bonds(clashing)) == bonds
    check = _crest_start_check(clashing, bonds, [], set())
    assert check(clashing) == "clash"
    xyz = np.asarray(clashing.coordinates)

    def judged(shift: float) -> str | None:
        coords = xyz.copy()
        coords[5:] += np.array([shift, 0.0, 0.0])
        return check(clashing.model_copy(update={"coordinates": coords.tolist()}))

    assert judged(2.0) is None
    broken = xyz.copy()
    broken[2] += np.array([-20.0, 0.0, 0.0])
    assert check(clashing.model_copy(update={"coordinates": broken.tolist()})) == "identity_changed"


@pytest.mark.parametrize("missing", ["crest_block", "crest_check"])
def test_the_crest_branch_cannot_run_without_its_block_and_check(missing: str) -> None:
    """The post-reset check is not optional."""
    seed = read_seed(FIXTURES["proline_N"][0])
    frozen, forming = FIXTURES["proline_N"][2], FIXTURES["proline_N"][3]
    inputs = {"crest_block": [seed.coordinates], "crest_check": lambda state: None}
    del inputs[missing]
    with pytest.raises(ConformerInputError):
        search_ts_samples(seed, frozen, forming, graph(seed, forming), OPTIONS, **inputs)  # type: ignore[arg-type]
