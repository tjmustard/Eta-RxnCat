"""The TS conformer sampler, frozen atoms and the face descriptor (v0.6.0; v0.10.0).

Mission R1, R11, R16 and §5 "Face check"; v0.10.0 R2, R7-R10. A sample never moves a frozen atom
and never crosses to the other diastereomeric face:

* ``forming_bond_configuration`` is the relative configuration across each forming bond, a sign
  per bond, invariant under rigid motion and reflection and flipped between diastereomers.
* ``frozen_atoms`` gives the active atoms, the face closure and the declared selectivity atoms.
* ``search_ts_samples`` searches the whole seed with openconf from its pose, the frozen atoms
  fixed (the default). Its ETKDG path (``sampler: etkdg``, and the organic fallback) embeds every
  connected fragment of the seed's perceived graph on its own (ETKDGv3 with a coordinate map on
  its anchor atoms; a map across disconnected fragments is ignored by RDKit, HF-4), places it on
  the seed by the anchor, and adds seeded perturbations of the unfrozen atoms. In every sample the
  frozen coordinates are then the seed's, exactly.
* Under ``sampler: crest`` it takes CREST's raw block as an argument, places every conformer with
  ``place_and_reset``, drops the starts the caller's check refuses, and runs the same tail.

Pure: no engine, no geomeTRIC, no torch, no PySCF (G8).
"""

import hashlib
import json
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any, Literal, assert_never

import numpy as np
from numpy.typing import NDArray
from openconf import preset_config
from rdkit import Chem, rdBase
from rdkit.Chem import rdDetermineBonds, rdDistGeom
from rdkit.Geometry import Point3D

from eta_rxncat.conformers.errors import (
    ConformerInputError,
    EmbeddingFailedError,
    OpenconfFailedError,
)
from eta_rxncat.conformers.openconf_sampler import (
    DIENE_V1_SHA256,
    OpenconfError,
    OpenconfSettings,
    build_openconf_mol,
    contains_metal,
    is_fallback_code,
    search_from_pose,
)
from eta_rxncat.conformers.pairing import EnsemblePairing
from eta_rxncat.core import (
    FrozenAtoms,
    FrozenReason,
    MolecularState,
    SamplerUsedName,
    TSEnsembleOptions,
)
from eta_rxncat.core.selectivity_models import CrestMethod, DedupAtomsName, DedupRunRecord
from eta_rxncat.engines.units import HARTREE_KCAL_MOL
from eta_rxncat.store.keys import geometry_payload

FloatArray = NDArray[np.float64]

_MIN_VOLUME_ANGSTROM3 = 1e-6
"""A face volume below this is degenerate (mission §5 "Face check")."""

_COLLINEAR_TOL = 1e-3
"""Largest sine of the angle for three anchor atoms to count as collinear."""


class FaceDescriptorError(ValueError):
    """The relative configuration cannot be judged (too few neighbours, or a zero volume)."""


@dataclass(frozen=True)
class TSSample:
    """One sampled start geometry for a TS re-search.

    Attributes:
        source: ``openconf:<k>``, ``fragment_embed:<k>``, ``perturb:<k>`` or ``crest:<k>``
            (``k`` from 0; a ``crest`` sample's ``k`` is CREST's order index); ``seed`` for the
            one sample of a seeds-only search.
        state: The geometry; its frozen atoms equal the seed's exactly.
        face: ``forming_bond_configuration`` of ``state`` on the seed's perceived graph.
        start_sha256: Hex digest of the keyed geometry (``store.keys.geometry_payload``).
        bond_orders: ``determined`` for an ``openconf`` sample (``build_openconf_mol``). For a
            ``fragment_embed`` sample, ``determined`` if every fragment's bond orders came from
            ``rdDetermineBonds.DetermineBonds`` (``charge=0``), else ``connectivity`` (single
            bonds from the seed's perceived graph, recorded here); ``none`` for a ``perturb``
            and a ``crest`` sample, which use no bond orders.
        ff_energy_kcal_mol: openconf's force-field energy, provenance only (v0.10.0, R8); ``None``
            for a ``crest`` sample (T30).
        sampling_energy_rel_kcal_mol: A ``crest`` sample's energy at CREST's level, relative to
            the lowest of its block, in kcal/mol (v0.10.4, R16); provenance only (ADR-0087), and
            ``None`` for every other sampler.
    """

    source: str
    state: MolecularState
    face: tuple[int, ...]
    start_sha256: str
    bond_orders: str = "none"
    ff_energy_kcal_mol: float | None = None
    sampling_energy_rel_kcal_mol: float | None = None


@dataclass(frozen=True)
class TSSampling:
    """The samples of one seed and the sampler's record (v0.10.0, R7, R8, R10).

    Attributes:
        samples: The kept samples, in the sampler's order.
        sampler_used: ``openconf``, ``etkdg``, ``etkdg_fallback``, ``crest`` or ``seeds_only``
            (nothing is sampled).
        sampler_fallback_reason: openconf's code behind an ``etkdg_fallback``.
        torsion_supplement: The openconf torsion supplement, when openconf made the samples.
        torsion_supplement_sha256: The sha256 of the supplement's rule; ``None`` for ``none``.
        generated_before_truncation: Conformers openconf's pool held before the ``max_out`` cut.
        truncated_by_ff_energy: Whether that cut dropped any.
        rmsd_heavy_atom_only: ``True`` for a metal-containing seed on a record of v0.10.3 or
            earlier; the pairing compares every atom, so a sampler never sets it now.
        dedup_atoms: ``heavy_only_fallback`` on a record of the automorphism-table fallback
            (v0.10.4, R12, superseded by ADR-0098); a sampler never sets it now.
        dedup: The pairing's record of the pre-dedup and each merge it made (ADR-0098); ``None``
            when fewer than two structures were compared (seeds-only, or no start).
        crest_excluded_bond_changed: ``crest`` only: placed starts whose chemistry changed.
        crest_excluded_clash: ``crest`` only: placed starts with a clash.
        crest_excluded_identity_changed: ``crest`` only: placed starts that are not the SI's
            chemistry (v0.10.4); ``None`` while none was.
        crest_frozen_drift_max_angstrom: ``crest`` only: the largest drift of ``place_and_reset``.
        crest_translation_only_fit: ``True`` when ``place_and_reset`` could only translate.
        crest_excluded_frozen_drift: ``crest`` only: placed starts whose frozen-set drift passed
            ``options.frozen_drift_max_angstrom`` (v0.10.4, R14); ``None`` while the option is off.
        crest_start_drifts_angstrom: ``crest`` only, with that option on: every placed start's
            drift, in CREST's order.
        crest_start_energies_rel_kcal_mol: ``crest`` only, with energies given: each start's
            energy relative to the block's lowest, in kcal/mol, in CREST's order.
        pre_dedup_input: How many starts reached the pre-dedup (placed and not refused); the
            samples kept are what it left (v0.10.4, R17).
    """

    samples: tuple[TSSample, ...]
    sampler_used: SamplerUsedName
    sampler_fallback_reason: str | None = None
    torsion_supplement: str | None = None
    torsion_supplement_sha256: str | None = None
    generated_before_truncation: int | None = None
    truncated_by_ff_energy: bool | None = None
    rmsd_heavy_atom_only: bool | None = None
    dedup_atoms: DedupAtomsName | None = None
    crest_excluded_bond_changed: int | None = None
    crest_excluded_clash: int | None = None
    crest_excluded_identity_changed: int | None = None
    crest_frozen_drift_max_angstrom: float | None = None
    crest_translation_only_fit: bool | None = None
    crest_excluded_frozen_drift: int | None = None
    crest_start_drifts_angstrom: tuple[float, ...] | None = None
    crest_start_energies_rel_kcal_mol: tuple[float, ...] | None = None
    pre_dedup_input: int | None = None
    dedup: DedupRunRecord | None = None


CrestStartRefusal = Literal["bond_changed", "identity_changed", "clash", "frozen_drift"]
"""Why a placed CREST start is not searched.

``identity_changed`` (v0.10.4) is the identity rule against the SI graph; ``bond_changed`` stays
valid for a check written against the seed's graph. ``frozen_drift`` (v0.10.4, R14) is the
sampler's own, never the caller's: the drift ceiling is checked before ``crest_check`` runs, so
the bond reason of a start CREST displaced is honest.
"""

CrestStartCheck = Callable[[MolecularState], CrestStartRefusal | None]
"""The caller's pure post-reset check of one placed start (v0.10.0, T32)."""


def _sorted_forming_bonds(forming_bonds: Sequence[tuple[int, int]]) -> list[tuple[int, int]]:
    return sorted((min(i, j), max(i, j)) for i, j in forming_bonds)


def _neighbours(bonds: Sequence[tuple[int, int]], n_atoms: int) -> list[list[int]]:
    result: list[list[int]] = [[] for _ in range(n_atoms)]
    for i, j in bonds:
        result[i].append(j)
        result[j].append(i)
    return [sorted(set(row)) for row in result]


def _others(
    neighbours: list[list[int]],
    forming: set[tuple[int, int]],
    breaking: set[tuple[int, int]],
    c: int,
    p: int,
) -> list[int]:
    """The *others* of end ``c``: its neighbours but ``p`` and any forming-bond partner.

    A declared breaking partner of ``c`` is left out too, when at least two others remain without
    it (ADR-0107). The choice reads the graph and the declared pairs, never the geometry, so a seed
    and its members, judged on one graph, always use the same reference atoms.
    """
    others = [n for n in neighbours[c] if n != p and (min(c, n), max(c, n)) not in forming]
    kept = [n for n in others if (min(c, n), max(c, n)) not in breaking]
    return kept if len(kept) >= 2 else others


def forming_bond_configuration(
    state: MolecularState,
    forming_bonds: Sequence[tuple[int, int]],
    bonds: Sequence[tuple[int, int]],
    breaking_bonds: Sequence[tuple[int, int]] = (),
) -> tuple[int, ...]:
    """Return the relative configuration across each forming bond: ``+1`` or ``-1`` per bond.

    For a forming bond ``(i, j)`` and each end ``c`` with partner ``p``, the *others* of ``c`` are
    its neighbours in ``bonds`` except ``p`` and except any atom ``c`` is joined to by a forming
    bond (a forming pair is never a bond, whether or not ``bonds`` lists it). An atom ``c`` is
    joined to by a pair of ``breaking_bonds`` is left out as well, but only when at least two
    others remain without it (ADR-0107); at a planar centre the two that remain may lie in a plane
    with ``c`` and ``p``, and the face is then refused. An end with at least
    two others is *defined*: ``V_c`` is the determinant of ``[x_a - x_c, x_b - x_c, x_p - x_c]``
    where ``a`` and ``b`` are its two lowest-index others. An end with fewer than two others (a
    terminal atom such as the O of a nitroso group) is *undefined*: it has no handedness.

    - Both ends defined: the sign of the bond is ``sign V_i * sign V_j``, as in v0.6.0. It does not
      change under a reflection of the whole TS.
    - One end defined: the sign is that end's own ``sign V_c``. It is that end's handedness in the
      atom order of the template, so a reflection flips it. That is enough inside an ensemble: the
      core never moves, so a member that crosses to the other face of the defined end still differs
      from the seed. A plan's ``expected_face`` entry for such a bond means the defined end's sign.
    - Neither end defined: the face cannot be judged.

    ``bonds`` is the seed's perceived graph, for the seed and for every member.

    Args:
        state: The geometry.
        forming_bonds: Pairs of atoms whose bond forms; reported in sorted order.
        bonds: The perceived covalent bonds (forming pairs are ignored if present).
        breaking_bonds: The template's declared breaking pairs, in either order. A pair outside
            the molecule matches nothing here (the binder refuses it).

    Returns:
        One sign per forming bond, in sorted forming-bond order.

    Raises:
        FaceDescriptorError: Neither end of a forming bond has two other neighbours, or the volume
            at a defined end is below ``1e-6`` cubic Angstrom (a degenerate geometry is never
            treated as an undefined end).
    """
    xyz = np.asarray(state.coordinates, dtype=np.float64)
    neighbours = _neighbours(bonds, len(state.symbols))
    pairs = _sorted_forming_bonds(forming_bonds)
    forming = set(pairs)
    breaking = set(_sorted_forming_bonds(breaking_bonds))

    def others_of(c: int, p: int) -> list[int]:
        return _others(neighbours, forming, breaking, c, p)

    def volume(c: int, p: int, others: list[int]) -> float:
        a, b = others[0], others[1]
        det = float(np.linalg.det(np.stack([xyz[a] - xyz[c], xyz[b] - xyz[c], xyz[p] - xyz[c]])))
        if abs(det) < _MIN_VOLUME_ANGSTROM3:
            raise FaceDescriptorError(f"forming bond end {c} (partner {p}) has volume {det:.3g}")
        return det

    signs = []
    for i, j in pairs:
        oi, oj = others_of(i, j), others_of(j, i)
        defined = [(c, p, o) for c, p, o in ((i, j, oi), (j, i, oj)) if len(o) >= 2]
        if not defined:
            raise FaceDescriptorError(
                f"forming bond ({i}, {j}): end {i} has {len(oi)} other neighbours and end {j} has "
                f"{len(oj)}; need 2 at one end"
            )
        positive = [volume(c, p, o) > 0 for c, p, o in defined]
        if len(positive) == 2:
            signs.append(1 if positive[0] == positive[1] else -1)
        else:
            signs.append(1 if positive[0] else -1)
    return tuple(signs)


def frozen_atoms(
    n_atoms: int,
    forming_bonds: Sequence[tuple[int, int]],
    constrained_core: Sequence[int],
    selectivity_atoms: Sequence[int],
    bonds: Sequence[tuple[int, int]],
    breaking_bonds: Sequence[tuple[int, int]] = (),
) -> FrozenAtoms:
    """Return the atoms that never move around a TS, with their reasons (v0.10.0, R2).

    ``active``: every forming-bond atom and the constrained core. ``face_closure``: for every
    forming-bond end that ``forming_bond_configuration`` treats as defined (two or more other
    neighbours), the end c, its partner p and its two lowest-index others a and b, chosen as the
    face chooses them (a declared breaking partner left out when two others remain, ADR-0107).
    ``selectivity``: the declared atoms. Topology only: no geometry is judged.

    Args:
        n_atoms: Atoms of the template.
        forming_bonds: Pairs of atoms whose bond forms.
        constrained_core: The template's constrained core.
        selectivity_atoms: Atoms the plan declares as controlling selectivity or the outcome.
        bonds: The perceived covalent bonds; any forming pair among them is ignored.
        breaking_bonds: The template's declared breaking pairs, in either order.

    Raises:
        ConformerInputError: An index outside the molecule, or no atom at all.
    """
    pairs = _sorted_forming_bonds(forming_bonds)
    declared = [*(a for pair in pairs for a in pair), *constrained_core, *selectivity_atoms]
    outside = sorted({a for a in declared if not 0 <= a < n_atoms})
    if outside:
        raise ConformerInputError(f"frozen atom indices outside the molecule: {outside}")
    active = {a for pair in pairs for a in pair} | set(constrained_core)
    neighbours = _neighbours(bonds, n_atoms)
    forming = set(pairs)
    breaking = set(_sorted_forming_bonds(breaking_bonds))
    closure: set[int] = set()
    for i, j in pairs:
        for c, p in ((i, j), (j, i)):
            others = _others(neighbours, forming, breaking, c, p)
            if len(others) >= 2:
                closure.update((c, p, *others[:2]))
    indices = sorted(active | closure | set(selectivity_atoms))
    if not indices:
        raise ConformerInputError("no frozen atom: no forming bond, core or selectivity atom")
    reasons: dict[int, list[FrozenReason]] = {}
    for atom in indices:
        why: list[tuple[FrozenReason, set[int]]] = [
            ("active", active),
            ("face_closure", closure),
            ("selectivity", set(selectivity_atoms)),
        ]
        reasons[atom] = [name for name, members in why if atom in members]
    return FrozenAtoms(indices=indices, reasons=reasons)


def _components(bonds: Sequence[tuple[int, int]], n_atoms: int) -> list[list[int]]:
    """Return the connected components of the graph, each sorted, ordered by lowest atom."""
    neighbours = _neighbours(bonds, n_atoms)
    seen = [False] * n_atoms
    components: list[list[int]] = []
    for start in range(n_atoms):
        if seen[start]:
            continue
        stack, component = [start], []
        seen[start] = True
        while stack:
            atom = stack.pop()
            component.append(atom)
            for other in neighbours[atom]:
                if not seen[other]:
                    seen[other] = True
                    stack.append(other)
        components.append(sorted(component))
    return components


def _collinear(points: FloatArray) -> bool:
    """Return whether every point lies on the line through the first two distinct ones."""
    if len(points) < 3:
        return True
    direction = points[1] - points[0]
    norm = float(np.linalg.norm(direction))
    if norm == 0.0:
        return True
    direction = direction / norm
    off = points[2:] - points[0]
    cross = np.linalg.norm(np.cross(off, direction), axis=1)
    scale = np.maximum(np.linalg.norm(off, axis=1), 1e-12)
    return bool(np.all(cross / scale < _COLLINEAR_TOL))


class NoAnchorError(ConformerInputError):
    """A fragment of the seed has no usable anchor (v0.10.5, ADR-0050 amendment, L-2).

    Like ``EmbeddingFailedError``, a fragment of this template's seed cannot be placed, so the TS
    ensemble records the template outcome ``seed:no_anchor`` and the next template is tried.
    """


def _anchor(
    fragment: list[int],
    core: set[int],
    xyz: FloatArray,
    symbols: Sequence[str],
    neighbours: list[list[int]],
) -> list[int]:
    """Return the fragment's anchor: its core atoms, plus their heavy neighbours if too few."""
    anchor = [a for a in fragment if a in core]
    if len(anchor) >= 3 and not _collinear(xyz[anchor]):
        return anchor
    members = set(fragment)
    extra = {
        n
        for a in anchor
        for n in neighbours[a]
        if n in members and n not in core and symbols[n] != "H"
    }
    anchor = sorted(set(anchor) | extra)
    if len(anchor) < 3 or _collinear(xyz[anchor]):
        raise NoAnchorError(
            f"fragment {fragment} has no usable anchor: core atoms {sorted(core & members)} "
            f"plus heavy neighbours give {anchor}, fewer than three or collinear"
        )
    return anchor


def _fragment_mol(
    fragment: list[int],
    symbols: Sequence[str],
    xyz: FloatArray,
    bonds: Sequence[tuple[int, int]],
) -> tuple["Chem.Mol", bool]:
    """Build the fragment as its own RDKit molecule; return it and whether bond orders were found.

    Bond orders come from ``rdDetermineBonds.DetermineBonds`` with ``charge=0``. If that fails, or
    perceives a different connectivity from the seed's, the molecule has the seed's connectivity
    with single bonds and the second value is ``False``.
    """
    local = {atom: k for k, atom in enumerate(fragment)}

    def build() -> Chem.RWMol:
        mol = Chem.RWMol()
        for atom in fragment:
            rd_atom = Chem.Atom(symbols[atom])
            rd_atom.SetNoImplicit(True)
            mol.AddAtom(rd_atom)
        conformer = Chem.Conformer(len(fragment))
        for atom in fragment:
            x, y, z = xyz[atom]
            conformer.SetAtomPosition(local[atom], Point3D(float(x), float(y), float(z)))
        mol.AddConformer(conformer, assignId=True)
        return mol

    wanted = sorted((local[i], local[j]) for i, j in bonds if i in local and j in local)
    mol = build()
    try:
        rdDetermineBonds.DetermineBonds(mol, charge=0)
        found = sorted(
            (b.GetBeginAtomIdx(), b.GetEndAtomIdx())
            if b.GetBeginAtomIdx() < b.GetEndAtomIdx()
            else (b.GetEndAtomIdx(), b.GetBeginAtomIdx())
            for b in mol.GetBonds()
        )
        if found == wanted:
            Chem.AssignStereochemistryFrom3D(mol)
            return mol.GetMol(), True
    except ValueError:
        pass
    mol = build()
    for i, j in wanted:
        mol.AddBond(i, j, Chem.BondType.SINGLE)
    mol.UpdatePropertyCache(strict=False)
    return mol.GetMol(), False


def _kabsch(mobile: FloatArray, target: FloatArray) -> tuple[FloatArray, FloatArray]:
    """Return ``(rotation, translation)`` of the best proper fit: ``x -> x @ rotation + t``."""
    mobile_c, target_c = mobile.mean(axis=0), target.mean(axis=0)
    u, _, vt = np.linalg.svd((mobile - mobile_c).T @ (target - target_c))
    d = np.sign(np.linalg.det(u @ vt))
    rotation = u @ np.diag([1.0, 1.0, d if d != 0 else 1.0]) @ vt
    return rotation, target_c - mobile_c @ rotation


def crest_fit_is_translation_only(seed: MolecularState, frozen: Sequence[int]) -> bool:
    """Whether the frozen atoms (fewer than three, or collinear) fix no rotation."""
    indices = sorted({int(i) for i in frozen})
    xyz = np.asarray(seed.coordinates, dtype=np.float64)
    return len(indices) < 3 or _collinear(xyz[indices])


def place_and_reset(
    block: Sequence[Sequence[Sequence[float]]],
    seed: MolecularState,
    frozen: Sequence[int],
) -> tuple[FloatArray, FloatArray]:
    """Place CREST's conformers onto the seed and reset the frozen atoms (v0.10.0, R28, T26).

    Per conformer, in order: the best proper rotation and translation of its frozen atoms onto
    the seed's is applied to every atom (translation only when
    ``crest_fit_is_translation_only``); the drift is the frozen atoms' RMSD to the seed after the
    fit; the frozen atoms are then set to the seed's coordinates exactly. Unconditional.

    Args:
        block: CREST's raw conformers, K x N x 3, in the seed's atom order.
        seed: The located TS CREST searched around.
        frozen: The atoms CREST held (``$fix``).

    Returns:
        ``(coordinates, drift)``: K x N x 3 placed coordinates and the K drifts (Angstrom).

    Raises:
        ConformerInputError: No frozen atom, an index outside the molecule, or a block that is
            not K x N x 3 for the seed's N atoms.
    """
    target = np.asarray(seed.coordinates, dtype=np.float64)
    indices = sorted({int(i) for i in frozen})
    if not indices or indices[0] < 0 or indices[-1] >= len(target):
        raise ConformerInputError(f"crest: frozen indices {indices} for {len(target)} atoms")
    placed = np.array(block, dtype=np.float64)
    if placed.ndim != 3 or placed.shape[1:] != target.shape:
        raise ConformerInputError(f"crest: block of shape {placed.shape} for {len(target)} atoms")
    translation_only = crest_fit_is_translation_only(seed, indices)
    core = target[indices]
    drift = np.zeros(len(placed), dtype=np.float64)
    for k, conformer in enumerate(placed):
        if translation_only:
            placed[k] = conformer + (core.mean(axis=0) - conformer[indices].mean(axis=0))
        else:
            rotation, translation = _kabsch(conformer[indices], core)
            placed[k] = conformer @ rotation + translation
        drift[k] = float(np.sqrt(np.mean(np.sum((placed[k][indices] - core) ** 2, axis=1))))
        placed[k][indices] = core
    return placed, drift


def _embed_fragment(
    fragment: list[int],
    anchor: list[int],
    symbols: Sequence[str],
    xyz: FloatArray,
    bonds: Sequence[tuple[int, int]],
    options: TSEnsembleOptions,
) -> tuple[list[FloatArray], bool]:
    """Return ``n_embed`` placed coordinate sets of the fragment (fragment-local order)."""
    mol, determined = _fragment_mol(fragment, symbols, xyz, bonds)
    local = {atom: k for k, atom in enumerate(fragment)}
    params: Any = rdDistGeom.ETKDGv3()
    params.randomSeed = options.random_seed
    params.numThreads = 1
    params.SetCoordMap(
        {local[a]: Point3D(float(xyz[a][0]), float(xyz[a][1]), float(xyz[a][2])) for a in anchor}
    )
    with rdBase.BlockLogs():
        ids = list(rdDistGeom.EmbedMultipleConfs(mol, options.n_embed, params))
    placed: list[FloatArray] = []
    anchor_local = [local[a] for a in anchor]
    for conformer_id in ids:
        coords = np.asarray(mol.GetConformer(conformer_id).GetPositions(), dtype=np.float64)
        rotation, translation = _kabsch(coords[anchor_local], xyz[anchor])
        placed.append(coords @ rotation + translation)
    return placed, determined


def _digest(state: MolecularState) -> str:
    text = json.dumps(geometry_payload(state), sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def ts_openconf_settings(options: TSEnsembleOptions, metal_bool: bool) -> OpenconfSettings:
    """Return the adapter's settings of the TS options.

    For a metal-containing seed an unset ``openconf_max_out`` is the pool size, so openconf's
    force-field energy cuts nothing a plan did not ask it to cut (v0.10.0, R8).

    Raises:
        OpenconfError: ``openconf_seed_not_positive`` or ``openconf_max_out_exceeds_pool``.
    """
    max_out = options.openconf_max_out
    if max_out is None and metal_bool:
        max_out = options.openconf_pool_max or preset_config(options.openconf_preset).pool_max
    return OpenconfSettings(
        preset=options.openconf_preset,
        random_seed=options.random_seed,
        max_out=max_out,
        pool_max=options.openconf_pool_max,
        n_steps=options.openconf_n_steps,
        energy_window_kcal_mol=options.openconf_energy_window_kcal_mol,
        torsion_supplement=options.openconf_torsion_supplement,
    )


def ts_crest_settings(options: TSEnsembleOptions, metal_bool: bool) -> CrestMethod:
    """Return the CREST method of the TS options (v0.10.0, R24).

    A metal-containing seed (``metal_bool``) changes nothing: the signature mirrors
    ``ts_openconf_settings``.
    """
    return options.crest_method


_Candidate = tuple[str, FloatArray, str, float | None]
"""A start before the pre-dedup: source, coordinates, bond orders, openconf's FF energy."""


def _etkdg_candidates(
    seed: MolecularState,
    frozen: set[int],
    bonds: Sequence[tuple[int, int]],
    options: TSEnsembleOptions,
) -> list[_Candidate]:
    """v0.9.0's starts: per-fragment embeddings, then perturbations of the unfrozen atoms."""
    symbols = list(seed.symbols)
    n_atoms = len(symbols)
    xyz = np.asarray(seed.coordinates, dtype=np.float64)
    neighbours = _neighbours(bonds, n_atoms)
    unfrozen = [a for a in range(n_atoms) if a not in frozen]

    candidates: list[_Candidate] = []
    embeddings: list[tuple[list[int], list[FloatArray]]] = []
    all_determined = True
    for fragment in _components(bonds, n_atoms):
        if not frozen & set(fragment):
            continue  # a spectator fragment keeps the seed's geometry in every embedding
        anchor = _anchor(fragment, frozen, xyz, symbols, neighbours)
        placed, fragment_determined = _embed_fragment(
            fragment, anchor, symbols, xyz, bonds, options
        )
        if not placed:
            raise EmbeddingFailedError({"fragment": (fragment[0],)})
        all_determined = all_determined and fragment_determined
        embeddings.append((fragment, placed))
    if embeddings:
        for k in range(min(len(placed) for _, placed in embeddings)):
            coords = xyz.copy()
            for fragment, placed in embeddings:
                coords[fragment] = placed[k]
            found = "determined" if all_determined else "connectivity"
            candidates.append((f"fragment_embed:{k}", coords, found, None))
    rng = np.random.default_rng(options.random_seed)
    for k in range(options.n_perturb):
        noise = rng.normal(0.0, options.perturb_sigma_angstrom, size=(len(unfrozen), 3))
        coords = xyz.copy()
        coords[unfrozen] += noise
        candidates.append((f"perturb:{k}", coords, "none", None))
    return candidates


def reference_graph(
    bonds: Sequence[tuple[int, int]], forming_bonds: Sequence[tuple[int, int]]
) -> list[tuple[int, int]]:
    """Return the reference graph of a TS's dedup: perceived bonds united with the forming pairs.

    ADR-0098, decision 1. Each pair is ``(low, high)`` and the list is sorted, so the sampler and
    the ensemble that build it from the same inputs hold the same graph.
    """
    pairs = {(min(i, j), max(i, j)) for i, j in (*bonds, *forming_bonds) if i != j}
    return sorted(pairs)


def search_ts_samples(
    seed: MolecularState,
    frozen_indices: Sequence[int],
    forming_bonds: Sequence[tuple[int, int]],
    bonds: Sequence[tuple[int, int]],
    options: TSEnsembleOptions,
    *,
    crest_block: Sequence[Sequence[Sequence[float]]] | None = None,
    crest_check: CrestStartCheck | None = None,
    crest_energies_hartree: Sequence[float] | None = None,
    reference_bonds: Sequence[tuple[int, int]] | None = None,
    breaking_bonds: Sequence[tuple[int, int]] = (),
) -> TSSampling:
    """Sample start geometries around a verified TS, frozen atoms fixed, and say how.

    ``sampler: openconf`` (default): one molecule of the whole seed (``build_openconf_mol`` on the
    perceived graph, forming bonds removed) is searched from the seed's pose with the frozen atoms
    fixed; the samples are ``openconf:<k>``, with no perturbation and no ETKDG embedding. A
    fallback-code failure of openconf on an organic seed runs the ETKDG path below with the same
    options instead and records why; a metal-containing seed never falls back.

    ``sampler: etkdg``: per connected fragment of ``bonds``, ``n_embed`` ETKDGv3 conformers placed
    on the seed by the fragment's anchor (``fragment_embed:<k>``), then ``n_perturb`` samples with
    ``N(0, sigma)`` noise on every unfrozen atom (``perturb:<k>``).

    ``sampler: crest``: no openconf and no ETKDG call, and no fallback to either. Every conformer
    of ``crest_block`` is placed with ``place_and_reset``; a placed start ``crest_check`` refuses
    is dropped and counted; the rest are ``crest:<k>``, ``k`` CREST's order index. With
    ``options.frozen_drift_max_angstrom`` (v0.10.4, R14) a start whose frozen-set drift passes it
    is refused as ``frozen_drift`` first, so ``crest_check`` never sees it and its bond reason is
    honest. With ``crest_energies_hartree`` each kept sample carries its energy relative to the
    block's lowest, in kcal/mol (R16), as provenance only.

    In every sample the frozen coordinates are then the seed's, exactly. A sample that is the
    same structure (``<`` ``pre_dedup_rmsd_angstrom`` and a displacement below D, under the
    pairing of ADR-0098 on the reference graph) as the seed or a kept sample is dropped, and each
    such merge is recorded. The pairing is built once, over the seed and every candidate; below
    two structures nothing is built. The seed is not returned. Forming bonds are not bonds for
    sampling, but they are in the reference graph.

    With ``options.seeds_only_bool`` (v0.10.1) no sampler runs, whatever ``sampler`` says: the one
    sample is the seed itself, source ``seed``, and ``sampler_used`` is ``seeds_only``.

    Args:
        seed: The verified TS.
        frozen_indices: Atoms that never move.
        forming_bonds: Pairs of atoms whose bond forms.
        bonds: The seed's perceived covalent bonds. Any forming pair among them is dropped on
            entry (a forming bond is not a bond), so a caller may pass the perceived graph as is.
        options: The keyed sampler options.
        crest_block: CREST's raw conformers around ``seed`` with the same frozen atoms; required
            under ``sampler: crest`` and unused otherwise.
        crest_check: The post-reset check; required under ``sampler: crest``.
        crest_energies_hartree: CREST's energy per conformer of ``crest_block`` (same length), used
            only as provenance.
        reference_bonds: The one reference graph of the TS's dedup (ADR-0098, decision 1): the
            perceived bonds united with the forming pairs. The ensemble builds it once and
            passes the same graph to its own dedup. By default it is ``bonds`` united with
            ``forming_bonds``.
        breaking_bonds: The template's declared breaking pairs, read by the face of the seed and of
            every sample only (ADR-0107); sampling and dedup do not read them.

    Raises:
        NoAnchorError: A fragment has no usable anchor (ETKDG path); a ``ConformerInputError``.
        ConformerInputError: ``sampler: crest`` without its block or check.
        OpenconfFailedError: openconf failed on a metal-containing seed.
        OpenconfError: ``openconf_version_mismatch``, ``openconf_torsion_supplement_mismatch``,
            ``openconf_seed_not_positive`` or ``openconf_max_out_exceeds_pool``.
        EmbeddingFailedError: A fragment embedded no conformer (ETKDG path or fallback).
        FaceDescriptorError: The seed's face cannot be judged.
    """
    symbols = list(seed.symbols)
    xyz = np.asarray(seed.coordinates, dtype=np.float64)
    frozen = {int(i) for i in frozen_indices}
    # a forming pair is not a bond, even when the perceiver's cutoff sees it at the TS (C-N and
    # C-O forming bonds sit at 1.7-1.8 A): drop it so the reactants stay separate fragments
    forming = set(_sorted_forming_bonds(forming_bonds))
    reference = (
        reference_graph(bonds, forming_bonds)
        if reference_bonds is None
        else [(min(i, j), max(i, j)) for i, j in reference_bonds]
    )
    bonds = [b for b in bonds if (min(b), max(b)) not in forming]
    # the seed must be judgeable
    face = forming_bond_configuration(seed, forming_bonds, bonds, breaking_bonds)
    if options.seeds_only_bool:
        only = TSSample(source="seed", state=seed, face=face, start_sha256=_digest(seed))
        return TSSampling(samples=(only,), sampler_used="seeds_only")
    metal = contains_metal(symbols)
    frozen_sorted = sorted(frozen)

    used: SamplerUsedName = options.sampler
    fallback_reason: str | None = None
    generated: int | None = None
    truncated: bool | None = None
    excluded_bond_changed: int | None = None
    excluded_clash: int | None = None
    excluded_identity_changed = 0
    excluded_frozen_drift: int | None = None
    start_drifts: tuple[float, ...] | None = None
    start_energies: tuple[float, ...] | None = None
    drift_max: float | None = None
    translation_only: bool | None = None
    candidates: list[_Candidate] = []
    match options.sampler:
        case "openconf":
            settings = ts_openconf_settings(options, metal)
            try:
                found = search_from_pose(build_openconf_mol(seed, bonds), frozen_sorted, settings)
            except OpenconfError as exc:
                if not is_fallback_code(exc.code):
                    raise
                if metal:
                    raise OpenconfFailedError(exc.code) from exc
                used, fallback_reason = "etkdg_fallback", exc.code
                candidates = _etkdg_candidates(seed, frozen, bonds, options)
            else:
                generated = found.generated_before_truncation
                truncated = generated > settings.config().max_out
                candidates = [
                    (f"openconf:{k}", c.coordinates.copy(), "determined", c.ff_energy_kcal_mol)
                    for k, c in enumerate(found.conformers)
                ]
        case "etkdg":
            candidates = _etkdg_candidates(seed, frozen, bonds, options)
        case "crest":
            if crest_block is None or crest_check is None:
                raise ConformerInputError("sampler 'crest' needs CREST's block and the start check")
            placed, drift = place_and_reset(crest_block, seed, frozen_sorted)
            drift_max = float(drift.max()) if len(drift) else 0.0
            translation_only = crest_fit_is_translation_only(seed, frozen_sorted) or None
            excluded_bond_changed = excluded_clash = 0
            ceiling = options.frozen_drift_max_angstrom
            if ceiling is not None:
                excluded_frozen_drift = 0
                start_drifts = tuple(float(d) for d in drift)
            if crest_energies_hartree is not None:
                if len(crest_energies_hartree) != len(placed):
                    raise ConformerInputError(
                        f"{len(crest_energies_hartree)} CREST energies for {len(placed)} conformers"
                    )
                lowest = min(crest_energies_hartree)
                start_energies = tuple(
                    (float(e) - lowest) * HARTREE_KCAL_MOL for e in crest_energies_hartree
                )
            for k, coords in enumerate(placed):
                if ceiling is not None and float(drift[k]) > ceiling:
                    # before the bond check: CREST moved the frozen core and the reset snapped it
                    # back, so a bond reason would blame the wrong thing (R14)
                    assert excluded_frozen_drift is not None
                    excluded_frozen_drift += 1
                    continue
                refusal = crest_check(seed.model_copy(update={"coordinates": coords.tolist()}))
                if refusal == "frozen_drift":
                    raise ConformerInputError("crest_check may not refuse frozen_drift")
                if refusal == "bond_changed":
                    excluded_bond_changed += 1
                elif refusal == "identity_changed":
                    excluded_identity_changed += 1
                elif refusal == "clash":
                    excluded_clash += 1
                else:
                    candidates.append((f"crest:{k}", coords.copy(), "none", None))
        case _:
            assert_never(options.sampler)

    for _, coords, _, _ in candidates:
        coords[frozen_sorted] = xyz[frozen_sorted]
    # count first: with no candidate there is nothing to compare, and nothing is built
    pairing = EnsemblePairing.build(symbols, reference, [xyz, *(c[1] for c in candidates)])
    kept: list[FloatArray] = [xyz]
    kept_sources = ["seed"]
    merges = []
    samples: list[TSSample] = []
    pre_dedup_input = len(candidates) if used == "crest" else None
    for source, coords, bond_orders, energy in candidates:
        if pairing is not None:
            hit = None
            for name, other in zip(kept_sources, kept, strict=True):
                verdict = pairing.compare(other, coords, options.pre_dedup_rmsd_angstrom, "lt")
                if verdict.same:
                    hit = verdict.merge_record(name, source)
                    break
            if hit is not None:
                merges.append(hit)
                continue
        kept.append(coords)
        kept_sources.append(source)
        state = seed.model_copy(update={"coordinates": coords.tolist()})
        samples.append(
            TSSample(
                source=source,
                state=state,
                face=forming_bond_configuration(state, forming_bonds, bonds, breaking_bonds),
                start_sha256=_digest(state),
                bond_orders=bond_orders,
                ff_energy_kcal_mol=energy,
                sampling_energy_rel_kcal_mol=(
                    start_energies[int(source.split(":")[1])]
                    if start_energies is not None and used == "crest"
                    else None
                ),
            )
        )
    supplemented = used == "openconf" and options.openconf_torsion_supplement == "diene_v1"
    return TSSampling(
        samples=tuple(samples),
        sampler_used=used,
        sampler_fallback_reason=fallback_reason,
        torsion_supplement=options.openconf_torsion_supplement if used == "openconf" else None,
        torsion_supplement_sha256=DIENE_V1_SHA256 if supplemented else None,
        generated_before_truncation=generated,
        truncated_by_ff_energy=truncated,
        crest_excluded_bond_changed=excluded_bond_changed,
        crest_excluded_clash=excluded_clash,
        crest_excluded_identity_changed=excluded_identity_changed or None,
        crest_frozen_drift_max_angstrom=drift_max,
        crest_translation_only_fit=translation_only,
        crest_excluded_frozen_drift=excluded_frozen_drift,
        crest_start_drifts_angstrom=start_drifts,
        crest_start_energies_rel_kcal_mol=start_energies,
        pre_dedup_input=pre_dedup_input,
        dedup=None if pairing is None else DedupRunRecord(pairing=pairing.record(), merges=merges),
    )


def sample_ts_conformers(
    seed: MolecularState,
    frozen_indices: Sequence[int],
    forming_bonds: Sequence[tuple[int, int]],
    bonds: Sequence[tuple[int, int]],
    options: TSEnsembleOptions,
) -> list[TSSample]:
    """Return the samples of ``search_ts_samples`` alone (its arguments and errors)."""
    return list(search_ts_samples(seed, frozen_indices, forming_bonds, bonds, options).samples)
