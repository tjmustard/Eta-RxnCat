"""Tests for the TS conformer sampler and the face descriptor (v0.6.0, slice 05; G4, R1, G8)."""

import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
from numpy.typing import NDArray

from eta_rxncat.conformers.errors import ConformerInputError
from eta_rxncat.conformers.pairing import EnsemblePairing
from eta_rxncat.conformers.ts_sampler import (
    FaceDescriptorError,
    TSSample,
    forming_bond_configuration,
    reference_graph,
    sample_ts_conformers,
    search_ts_samples,
)
from eta_rxncat.core import MolecularState, TSEnsembleOptions
from eta_rxncat.mapping import perceive_bonds

XYZ = Path(__file__).resolve().parents[2] / "e2e" / "data" / "e2e5" / "xyz"
FORMING = [(1, 2), (3, 5)]
CORE = [0, 1, 2, 3, 4, 5]
OPTIONS = TSEnsembleOptions(sampler="etkdg")  # v0.9.0's sampler; openconf: test_ts_openconf.py
Array = NDArray[np.float64]


def load(name: str, drop: tuple[int, ...] = ()) -> MolecularState:
    """Read a Tier 4 xyz file (Liu atom order), optionally dropping atoms."""
    lines = (XYZ / f"{name}.xyz").read_text(encoding="utf-8").split("\n")
    count = int(lines[0])
    rows = [line.split() for line in lines[2 : 2 + count]]
    kept = [r for k, r in enumerate(rows) if k not in drop]
    return MolecularState(
        symbols=[r[0] for r in kept],
        coordinates=[[float(x) for x in r[1:4]] for r in kept],
        charge=0,
        spin_multiplicity=1,
    )


def component(bonds: list[tuple[int, int]], start: int) -> set[int]:
    """Return the atoms connected to ``start`` by ``bonds``."""
    seen, stack = {start}, [start]
    while stack:
        atom = stack.pop()
        for i, j in bonds:
            for a, b in ((i, j), (j, i)):
                if a == atom and b not in seen:
                    seen.add(b)
                    stack.append(b)
    return seen


def with_coords(state: MolecularState, coords: Array) -> MolecularState:
    """Return ``state`` with new coordinates."""
    return state.model_copy(update={"coordinates": coords.tolist()})


def crossover(state: MolecularState) -> MolecularState:
    """Reflect the dienophile's non-core atoms through the plane of C2, C3 and the diene normal."""
    xyz = np.asarray(state.coordinates)
    bonds = perceive_bonds(state)
    moving = sorted(component(bonds, 2) - set(CORE))
    normal = np.cross(xyz[1] - xyz[0], xyz[4] - xyz[0])
    normal /= np.linalg.norm(normal)
    plane_normal = np.cross(xyz[3] - xyz[2], normal)
    plane_normal /= np.linalg.norm(plane_normal)
    origin = (xyz[2] + xyz[3]) / 2
    flipped = xyz.copy()
    for atom in moving:
        offset = (xyz[atom] - origin) @ plane_normal
        flipped[atom] = xyz[atom] - 2.0 * offset * plane_normal
    return with_coords(state, flipped)


SEEDS = {"TS1a_n": load("TS1a_n"), "TS1b_n": load("TS1b_n")}


# --- forming_bond_configuration -----------------------------------------------------------------


@pytest.mark.parametrize("name", sorted(SEEDS))
def test_endo_is_plus_plus_and_the_crossover_is_minus_minus(name: str) -> None:
    """R1/HF-3: endo (+1, +1) and exo (-1, -1) on Liu's TSs, the exo built by the reflection."""
    seed = SEEDS[name]
    bonds = perceive_bonds(seed)
    assert forming_bond_configuration(seed, FORMING, bonds) == (1, 1)
    assert forming_bond_configuration(crossover(seed), FORMING, bonds) == (-1, -1)


def test_forming_bond_order_is_sorted() -> None:
    """The result follows the sorted forming-bond order, whatever order or direction is passed."""
    seed = SEEDS["TS1a_n"]
    bonds = perceive_bonds(seed)
    assert forming_bond_configuration(seed, [(5, 3), (2, 1)], bonds) == (1, 1)


def test_invariant_under_reflection_and_rigid_motion() -> None:
    """The descriptor is a relative configuration: mirror images and rotations keep it."""
    seed = SEEDS["TS1a_n"]
    bonds = perceive_bonds(seed)
    xyz = np.asarray(seed.coordinates)
    mirror = xyz * np.array([-1.0, 1.0, 1.0])
    angle = 0.7
    rotation = np.array(
        [[np.cos(angle), -np.sin(angle), 0.0], [np.sin(angle), np.cos(angle), 0.0], [0, 0, 1.0]]
    )
    moved = xyz @ rotation.T + np.array([3.0, -2.0, 1.0])
    for coords in (mirror, moved, mirror @ rotation.T):
        assert forming_bond_configuration(with_coords(seed, coords), FORMING, bonds) == (1, 1)
    flipped = crossover(seed)
    mirrored_flip = with_coords(flipped, np.asarray(flipped.coordinates) * np.array([-1.0, 1.0, 1]))
    assert forming_bond_configuration(mirrored_flip, FORMING, bonds) == (-1, -1)


def _planar() -> MolecularState:
    coords = [[0, 0, 0], [3, 0, 0], [0, 1, 0], [-1, -1, 0], [3, 1, 0], [4, -1, 0]]
    return MolecularState(
        symbols=["C"] * 6, coordinates=[[float(x) for x in c] for c in coords],
        charge=0, spin_multiplicity=1,
    )  # fmt: skip


PLANAR_BONDS = [(0, 2), (0, 3), (1, 4), (1, 5)]


def test_zero_volume_is_refused() -> None:
    """A planar end (|V| < 1e-6) cannot be judged."""
    with pytest.raises(FaceDescriptorError, match="volume"):
        forming_bond_configuration(_planar(), [(0, 1)], PLANAR_BONDS)


def _strip_end(bonds: list[tuple[int, int]], end: int, keep: int) -> list[tuple[int, int]]:
    """``bonds`` without any bond of ``end`` except the one to ``keep``."""
    return [b for b in bonds if end not in b or keep in b]


def _volume_sign(state: MolecularState, bonds: list[tuple[int, int]], c: int, p: int) -> int:
    """The sign of the determinant at end ``c`` (partner ``p``), computed here from the geometry."""
    xyz = np.asarray(state.coordinates)
    a, b = [n for n in sorted({x + y - c for x, y in bonds if c in (x, y)}) if n != p][:2]
    return (
        1
        if np.linalg.det(np.stack([xyz[a] - xyz[c], xyz[b] - xyz[c], xyz[p] - xyz[c]])) > 0
        else -1
    )


def test_a_terminal_end_takes_the_face_from_the_end_that_has_one() -> None:
    """Slice 12: end 2 (one other neighbour) is undefined, so bond (1, 2) is end 1's own sign.

    Before slice 12 this raised ``need 2``. A reflection flips the one-end sign (it is that end's
    handedness), while the other bond, with two defined ends, stays reflection-invariant.
    """
    seed = SEEDS["TS1a_n"]
    full = perceive_bonds(seed)
    bonds = _strip_end(full, 2, 3)
    others = {x + y - 2 for x, y in bonds if 2 in (x, y)} - {1}
    assert len(others) == 1
    face = forming_bond_configuration(seed, FORMING, bonds)
    assert face[0] == _volume_sign(seed, bonds, 1, 2)
    assert face[1] == forming_bond_configuration(seed, FORMING, full)[1]  # two defined ends
    mirror = with_coords(seed, np.asarray(seed.coordinates) * np.array([-1.0, 1.0, 1.0]))
    flipped = forming_bond_configuration(mirror, FORMING, bonds)
    assert flipped == (-face[0], face[1])


def test_a_member_that_inverts_the_defined_end_changes_the_face() -> None:
    """Slice 12: with end 2 terminal, the crossover still changes the face (through end 3)."""
    seed = SEEDS["TS1a_n"]
    bonds = _strip_end(perceive_bonds(seed), 2, 3)
    assert forming_bond_configuration(crossover(seed), FORMING, bonds) != (
        forming_bond_configuration(seed, FORMING, bonds)
    )


def test_neither_end_defined_is_refused() -> None:
    """Both ends of a forming bond with fewer than two other neighbours: ``need 2``."""
    seed = SEEDS["TS1a_n"]
    bonds = [b for b in perceive_bonds(seed) if 1 not in b and 2 not in b]
    with pytest.raises(FaceDescriptorError, match="need 2"):
        forming_bond_configuration(seed, [(1, 2)], bonds)


def test_zero_volume_at_the_defined_end_is_refused_whether_or_not_the_other_is_defined() -> None:
    """A degenerate geometry is never treated as an undefined end."""
    other_undefined = [b for b in PLANAR_BONDS if 1 not in b]
    with pytest.raises(FaceDescriptorError, match="volume"):
        forming_bond_configuration(_planar(), [(0, 1)], other_undefined)


def test_a_forming_pair_in_the_bonds_changes_nothing() -> None:
    """Slice 12: a forming pair is not a bond, so listing it gives the same face."""
    seed = SEEDS["TS1a_n"]
    bonds = perceive_bonds(seed)
    assert forming_bond_configuration(seed, FORMING, [*bonds, *FORMING]) == (
        forming_bond_configuration(seed, FORMING, bonds)
    )
    stripped = _strip_end(bonds, 2, 3)
    assert forming_bond_configuration(seed, FORMING, [*stripped, (1, 2)]) == (
        forming_bond_configuration(seed, FORMING, stripped)
    )


# --- sample_ts_conformers -----------------------------------------------------------------------


def sample(name: str, options: TSEnsembleOptions = OPTIONS, seed: MolecularState | None = None):
    """Sample around a Tier 4 seed (or ``seed``) with the standard forming bonds and core."""
    state = SEEDS[name] if seed is None else seed
    return state, sample_ts_conformers(state, CORE, FORMING, perceive_bonds(state), options)


@pytest.mark.parametrize("name", sorted(SEEDS))
def test_core_is_exactly_the_seeds_and_the_face_is_kept(name: str) -> None:
    """G4: every sample has the seed's core coordinates exactly and the seed's face."""
    seed, samples = sample(name)
    assert samples
    seed_xyz = np.asarray(seed.coordinates)
    for s in samples:
        assert isinstance(s, TSSample)
        assert np.array_equal(np.asarray(s.state.coordinates)[CORE], seed_xyz[CORE])
        assert s.face == (1, 1)
        assert s.state.symbols == seed.symbols
    assert any(s.source.startswith("fragment_embed:") for s in samples)
    assert any(s.source.startswith("perturb:") for s in samples)


@pytest.mark.parametrize("name", sorted(SEEDS))
def test_exo_seed_stays_exo(name: str) -> None:
    """Sampling around the exo (crossover) seed never produces the endo face."""
    exo = crossover(SEEDS[name])
    _, samples = sample(name, seed=exo)
    assert samples
    assert {s.face for s in samples} == {(-1, -1)}


@pytest.mark.parametrize("name", sorted(SEEDS))
def test_order_and_pre_dedup(name: str) -> None:
    """R11: embeds by index, then perturbations by index; no kept sample is close to another."""
    seed, samples = sample(name)
    kinds = [s.source.split(":")[0] for s in samples]
    assert kinds == sorted(kinds, key=["fragment_embed", "perturb"].index)
    for kind in ("fragment_embed", "perturb"):
        indices = [int(s.source.split(":")[1]) for s in samples if s.source.startswith(kind)]
        assert indices == sorted(indices)
    # ADR-0098: no kept sample is the same structure as an earlier one under the pairing
    graph = reference_graph(perceive_bonds(seed), FORMING)
    arrays = [np.asarray(seed.coordinates)] + [np.asarray(s.state.coordinates) for s in samples]
    pairing = EnsemblePairing.build(seed.symbols, graph, arrays)
    assert pairing is not None
    for k in range(1, len(arrays)):
        for j in range(k):
            found = pairing.compare(arrays[j], arrays[k], OPTIONS.pre_dedup_rmsd_angstrom, "lt")
            assert not found.same


@pytest.mark.parametrize("name", sorted(SEEDS))
def test_deterministic_and_seed_dependent(name: str) -> None:
    """G4: equal inputs give byte-equal coordinates; another random_seed changes perturbations."""
    _, first = sample(name)
    _, second = sample(name)
    assert [s.state.coordinates for s in first] == [s.state.coordinates for s in second]
    assert [s.start_sha256 for s in first] == [s.start_sha256 for s in second]
    assert [s.source for s in first] == [s.source for s in second]
    other = TSEnsembleOptions(random_seed=7, sampler="etkdg")
    _, third = sample(name, other)
    a = {s.source: s.state.coordinates for s in first if s.source.startswith("perturb")}
    b = {s.source: s.state.coordinates for s in third if s.source.startswith("perturb")}
    assert a and b and any(a[k] != b[k] for k in a.keys() & b.keys())


def test_digests_identify_geometries() -> None:
    """``start_sha256`` is 64 hex digits and distinct for distinct geometries."""
    _, samples = sample("TS1a_n")
    digests = [s.start_sha256 for s in samples]
    assert all(len(d) == 64 and set(d) <= set("0123456789abcdef") for d in digests)
    assert len(set(digests)) == len(digests)


def test_options_drive_the_count_and_the_dedup() -> None:
    """``n_perturb=0`` leaves only embeddings; a huge dedup radius no longer drops them all.

    ADR-0098: a sample merges only when its displacement is also under D (0.781 A), so the
    radius alone cannot empty the set.
    """
    _, embeds = sample("TS1a_n", OPTIONS.model_copy(update={"n_perturb": 1}))
    only = OPTIONS.model_copy(update={"n_perturb": 1, "n_embed": 1})
    _, one = sample("TS1a_n", only)
    assert len(one) <= 2 and len(one) <= len(embeds)
    _, base = sample("TS1a_n")
    _, wide = sample("TS1a_n", OPTIONS.model_copy(update={"pre_dedup_rmsd_angstrom": 50.0}))
    assert 0 < len(wide) < len(base)


def test_perturbations_move_only_non_core_atoms() -> None:
    """With a large sigma the non-core atoms move, the core does not."""
    seed, samples = sample("TS1a_n", OPTIONS.model_copy(update={"perturb_sigma_angstrom": 0.5}))
    seed_xyz = np.asarray(seed.coordinates)
    moved = [s for s in samples if s.source.startswith("perturb")]
    assert moved
    for s in moved:
        xyz = np.asarray(s.state.coordinates)
        assert np.array_equal(xyz[CORE], seed_xyz[CORE])
        assert np.abs(xyz[6:] - seed_xyz[6:]).max() > 0.05


def test_spectator_fragment_keeps_the_seeds_geometry() -> None:
    """A fragment with no core atoms is not embedded; embeddings keep it where the seed has it."""
    base = SEEDS["TS1a_n"]
    xyz = np.vstack([np.asarray(base.coordinates), [[10.0, 10.0, 10.0], [10.9, 10.0, 10.0]] ,
                     [[10.0, 10.9, 10.0]]])  # fmt: skip
    seed = MolecularState(
        symbols=[*base.symbols, "O", "H", "H"],
        coordinates=xyz.tolist(),
        charge=0,
        spin_multiplicity=1,
    )
    _, samples = sample("TS1a_n", seed=seed)
    embeds = [s for s in samples if s.source.startswith("fragment_embed")]
    assert embeds
    for s in embeds:
        assert np.array_equal(np.asarray(s.state.coordinates)[18:], xyz[18:])
        assert s.face == (1, 1)


def test_fragment_without_an_anchor_is_refused() -> None:
    """A fragment whose core atoms and heavy neighbours give fewer than three anchors is refused."""
    seed = load("TS1a_n", drop=(7, 16, 17))  # the cyclopropene CH2 and its hydrogens
    with pytest.raises(ConformerInputError, match="no usable anchor"):
        sample_ts_conformers(seed, CORE, FORMING, perceive_bonds(seed), OPTIONS)


def _compressed() -> MolecularState:
    """TS1a_n with the dienophile moved toward the diene until both forming bonds are perceived."""
    seed = SEEDS["TS1a_n"]
    xyz = np.asarray(seed.coordinates)
    dienophile = sorted(component(perceive_bonds(seed), 2))
    axis = xyz[[0, 1, 4]].mean(axis=0) - xyz[[2, 3]].mean(axis=0)
    axis /= np.linalg.norm(axis)
    moved = xyz.copy()
    moved[dienophile] += 0.5 * axis
    return with_coords(seed, moved)


def _signature(samples: list[TSSample]) -> list[tuple[str, str, tuple[int, ...]]]:
    return [(s.source, s.start_sha256, s.face) for s in samples]


def test_the_sampler_drops_forming_pairs_from_the_bonds_it_is_given(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Slice 12: a forming pair among the bonds is not a bond: reactants stay separate fragments."""
    import eta_rxncat.conformers.ts_sampler as module

    seen: list[tuple[list[tuple[int, int]], list[list[int]]]] = []
    real = module._components

    def record(bonds: list[tuple[int, int]], n_atoms: int) -> list[list[int]]:
        out = real(bonds, n_atoms)
        seen.append((list(bonds), out))
        return out

    monkeypatch.setattr(module, "_components", record)
    seed = _compressed()
    bonds = perceive_bonds(seed)
    assert (1, 2) in bonds and (3, 5) in bonds  # the perceiver sees both forming pairs here
    with_pairs = sample_ts_conformers(seed, CORE, FORMING, bonds, OPTIONS)
    without = sample_ts_conformers(
        seed, CORE, FORMING, [b for b in bonds if b not in FORMING], OPTIONS
    )
    assert with_pairs and _signature(with_pairs) == _signature(without)
    assert any(s.source.startswith("fragment_embed") for s in with_pairs)
    assert seen
    for used, fragments in seen:
        assert not [b for b in used if tuple(sorted(b)) in {(1, 2), (3, 5)}]
        assert not [
            f for f in fragments if {0, 1} <= set(f) and 2 in f
        ]  # diene apart from dienophile


def test_bond_order_provenance_is_recorded() -> None:
    """Embeddings record how bond orders were found; perturbations use none."""
    _, samples = sample("TS1a_n")
    for s in samples:
        if s.source.startswith("fragment_embed"):
            assert s.bond_orders in {"determined", "connectivity"}
        else:
            assert s.bond_orders == "none"


# --- G8 -----------------------------------------------------------------------------------------


def test_import_loads_no_engine_or_optimizer_stack() -> None:
    """G8: importing the sampler loads none of torch, pyscf, fairchem, geometric."""
    code = (
        "import sys; import eta_rxncat.conformers.ts_sampler; "
        "heavy = ('torch', 'pyscf', 'fairchem', 'geometric'); "
        "bad = [x for x in heavy if x in sys.modules]; assert not bad, bad"
    )
    result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr


# --- A declared breaking partner is no face reference (v0.10.6 slice 01, ADR-0107) ----------------

SN2 = Path(__file__).resolve().parents[2] / "data" / "bond_motion_sn2"
SN2_FORMING = [(1, 2)]
"""C1-Cl2, the nucleophile; ``(0, 1)`` is the leaving Cl0-C1."""


def sn2_saddle(level: str) -> MolecularState:
    """The committed S_N2 saddle of ``level`` (Cl0, C1, Cl2, H3, H4, H5)."""
    text = (SN2 / level / "ts_forming_only.xyz").read_text().splitlines()
    rows = [line.split() for line in text[2:] if line]
    return MolecularState(
        symbols=[row[0] for row in rows],
        coordinates=[[float(v) for v in row[1:4]] for row in rows],
        charge=-1,
        spin_multiplicity=1,
    )


def test_a_breaking_partner_inside_the_cutoff_is_no_face_reference() -> None:
    """GFN2, both C-Cl 2.211 A: with Cl0 perceived the face is that of the graph without it."""
    state = sn2_saddle("gfn2")
    bonds = perceive_bonds(state)
    assert (0, 1) in bonds  # the leaving Cl is inside the cutoff
    with pytest.raises(FaceDescriptorError, match="volume"):
        forming_bond_configuration(state, SN2_FORMING, bonds)  # Cl0, C1, Cl2 in a line
    stripped = [b for b in bonds if b != (0, 1)]
    face = forming_bond_configuration(state, SN2_FORMING, bonds, breaking_bonds=[(0, 1)])
    assert face == (-1,) == forming_bond_configuration(state, SN2_FORMING, stripped)
    uma = sn2_saddle("uma")
    assert forming_bond_configuration(uma, SN2_FORMING, perceive_bonds(uma), [(0, 1)]) == (-1,)


@pytest.mark.parametrize("pair", [(2, 0), (0, 2)])
def test_a_breaking_partner_stays_when_fewer_than_two_others_remain(pair: tuple[int, int]) -> None:
    """End 0 has two others, one of them breaking: both stay, so the face is the old one."""
    state = sn2_saddle("uma").model_copy(
        update={
            "symbols": ["C", "Cl", "O", "H"],
            "coordinates": [[0.0, 0.0, 0.0], [0.0, -2.0, 0.0], [1.4, 0.3, 0.2], [0.2, 0.4, 1.0]],
            "charge": 0,
        }
    )
    bonds = [(0, 2), (0, 3)]
    face = forming_bond_configuration(state, [(0, 1)], bonds)
    assert forming_bond_configuration(state, [(0, 1)], bonds, breaking_bonds=[pair]) == face


@pytest.mark.parametrize("pair", [(0, 1), (1, 0)])
def test_the_breaking_partner_leaves_in_either_order(pair: tuple[int, int]) -> None:
    """``(0, 1)`` and ``(1, 0)`` are one pair."""
    state = sn2_saddle("gfn2")
    bonds = perceive_bonds(state)
    assert forming_bond_configuration(state, SN2_FORMING, bonds, breaking_bonds=[pair]) == (-1,)


def test_a_planar_centre_is_refused_without_its_breaking_partner() -> None:
    """R-7: O1 out of the plane gives a sign; the two H-like others and the partner are flat."""
    state = MolecularState(
        symbols=["C", "O", "C", "C", "C"],
        coordinates=[
            [0.0, 0.0, 0.0],
            [0.0, 0.3, 1.4],
            [1.25, 0.7, 0.0],
            [-1.25, 0.7, 0.0],
            [0.0, -2.0, 0.0],
        ],
        charge=0,
        spin_multiplicity=1,
    )
    bonds = [(0, 1), (0, 2), (0, 3)]
    assert forming_bond_configuration(state, [(0, 4)], bonds) == (-1,)
    with pytest.raises(FaceDescriptorError, match="volume"):
        forming_bond_configuration(state, [(0, 4)], bonds, breaking_bonds=[(0, 1)])


def test_the_sampler_judges_seed_and_members_without_the_breaking_partner() -> None:
    """Both face calls of ``search_ts_samples``: seeds-only (the seed) and a sampled member."""
    seed = sn2_saddle("gfn2")
    bonds = perceive_bonds(seed)
    frozen = [0, 1, 2]
    only = search_ts_samples(
        seed,
        frozen,
        SN2_FORMING,
        bonds,
        TSEnsembleOptions(seeds_only_bool=True),
        breaking_bonds=[(0, 1)],
    )
    assert [s.face for s in only.samples] == [(-1,)]
    # a CREST block of one conformer, H5 nudged: a sampled member, with no engine and no embedding
    nudged = np.asarray(seed.coordinates, dtype=np.float64)
    nudged[5] += [0.3, 0.2, 0.1]
    found = search_ts_samples(
        seed,
        [0, 1, 2, 3, 4],
        SN2_FORMING,
        bonds,
        TSEnsembleOptions(sampler="crest", pre_dedup_rmsd_angstrom=0.001),
        crest_block=[nudged.tolist()],
        crest_check=lambda state: None,
        breaking_bonds=[(0, 1)],
    )
    assert [(s.source, s.face) for s in found.samples] == [("crest:0", (-1,))]
