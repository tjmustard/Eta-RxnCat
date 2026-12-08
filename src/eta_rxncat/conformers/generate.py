"""Conformer pools from a SMILES, with stereo-checked seeds (R21, R24, R28; v0.10.0 R5, R10b).

The default sampler is openconf (v0.10.0): seeds, then openconf's conformers, and no ETKDG. With
``sampler: etkdg`` the pool is the two-pass ETKDGv3 one described next, which is also the recorded
fallback when openconf fails on an organic species. A metal-containing species never falls back.

Pass 1 is ETKDGv3 with experimental torsion preferences; pass 2 (``torsion_free_pass``) is
identical but without them, because pass 1 never samples the s-cis-side class of a conjugated
diene (F21). Seeds are user geometries that must be the same molecule with the same stereo. RDKit
is BSD-3-Clause; openconf is MIT (see ``openconf_sampler``).
"""

import hashlib
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any, Literal

from pydantic import ValidationError
from rdkit import Chem
from rdkit.Chem import rdDetermineBonds, rdDistGeom
from rdkit.Geometry import Point3D

from eta_rxncat.conformers._rmsd import coords
from eta_rxncat.conformers.errors import (
    ConformerInputError,
    EmbeddingFailedError,
    OpenconfFailedError,
)
from eta_rxncat.conformers.openconf_sampler import (
    DIENE_V1_SHA256,
    OpenconfError,
    build_openconf_mol,
    contains_metal,
    is_fallback_code,
    search_minimum,
)
from eta_rxncat.conformers.options import ConformerOptions
from eta_rxncat.conformers.pairing import EnsemblePairing
from eta_rxncat.core import MolecularState
from eta_rxncat.core.selectivity_models import DedupRunRecord

Origin = Literal["etkdg", "etkdg_free", "openconf", "seed"]

SamplerUsed = Literal["etkdg", "openconf", "etkdg_fallback", "seeds_only"]
"""Which sampler made a pool; ``seeds_only``: none ran (v0.10.1)."""


@dataclass(frozen=True)
class PoolMember:
    """One starting geometry.

    Attributes:
        source_id: ETKDG: pass-1 embeddings ``0..n-1``, pass 2 ``n..2n-1``, seeds ``2n..``.
            openconf: its ``m`` conformers ``0..m-1``, seeds ``m..``.
        origin: ``etkdg``, ``etkdg_free``, ``openconf`` or ``seed``.
        state: The geometry, atoms in ``AddHs(smiles)`` order.
    """

    source_id: int
    origin: Origin
    state: MolecularState


@dataclass(frozen=True)
class ConformerPool:
    """Everything ``generate`` produced, for the runner to store and key.

    Attributes:
        smiles: The input SMILES.
        canonical_smiles: RDKit's canonical isomeric SMILES of the input.
        members: Every sampled conformer and seed, seeds first, then by ``source_id``.
        failure_counts: RDKit's ETKDG failure counts per pass (``pass1``, ``pass2``).
        pre_dedup_survivors: ``source_id`` of the members kept by pre-dedup, in visit order.
        seed_geometries_sha256: ``seed_geometries_sha256`` of the seeds (``""`` if none).
        options: The options used.
        sampler_used: ``openconf``, ``etkdg``, ``etkdg_fallback`` or ``seeds_only``.
        sampler_fallback_reason: openconf's code behind an ``etkdg_fallback``, else ``None``.
        torsion_supplement: The openconf torsion supplement, set when openconf made the pool.
        torsion_supplement_sha256: The sha256 of the supplement's rule; ``None`` for ``none``.
        pre_dedup: The pairing's record of the pre-dedup and each merge it made (ADR-0098);
            ``None`` below two members, where nothing is compared.
    """

    smiles: str
    canonical_smiles: str
    members: tuple[PoolMember, ...]
    failure_counts: dict[str, tuple[int, ...]]
    pre_dedup_survivors: tuple[int, ...]
    seed_geometries_sha256: str
    options: ConformerOptions
    sampler_used: SamplerUsed | None = "etkdg"
    sampler_fallback_reason: str | None = None
    torsion_supplement: str | None = None
    torsion_supplement_sha256: str | None = None
    pre_dedup: DedupRunRecord | None = None

    def member(self, source_id: int) -> PoolMember:
        """Return the member with ``source_id``."""
        for m in self.members:
            if m.source_id == source_id:
                return m
        raise KeyError(source_id)

    def survivors(self) -> tuple[PoolMember, ...]:
        """Return the pre-dedup survivors, in visit order."""
        return tuple(self.member(i) for i in self.pre_dedup_survivors)


def _seed_text(state: MolecularState) -> str:
    """Return the R28 hash text of a (reordered) seed geometry."""
    rows = [
        f"{s} {x:.6f} {y:.6f} {z:.6f}\n"
        for s, (x, y, z) in zip(state.symbols, state.coordinates, strict=True)
    ]
    return f"{len(state.symbols)}\n\n" + "".join(rows)


def seed_geometries_sha256(seeds: Sequence[MolecularState]) -> str:
    """Return the seeds' sorted hex sha256 digests joined by ``,`` (``""`` if there are none)."""
    digests = sorted(hashlib.sha256(_seed_text(s).encode("utf-8")).hexdigest() for s in seeds)
    return ",".join(digests)


def _parse(smiles: str, charge: int, spin_multiplicity: int) -> tuple[Any, Any, str]:
    """Return (mol, mol with H, canonical isomeric SMILES) after the input checks."""
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ConformerInputError(f"SMILES does not parse: {smiles!r}")
    labelled = [a.GetIdx() for a in mol.GetAtoms() if a.GetIsotope() != 0]
    if labelled:
        raise ConformerInputError(
            f"SMILES {smiles!r} has isotope labels on atoms {labelled}; masses come from the "
            "element symbols, so isotopes are refused in v0.3.0 (R16)"
        )
    formal = Chem.GetFormalCharge(mol)
    if formal != charge:
        raise ConformerInputError(f"SMILES {smiles!r} has formal charge {formal}, not {charge}")
    mol_h = Chem.AddHs(mol)
    symbols = [a.GetSymbol() for a in mol_h.GetAtoms()]
    try:
        MolecularState(
            symbols=symbols,
            coordinates=[[0.0, 0.0, float(i)] for i in range(len(symbols))],
            charge=charge,
            spin_multiplicity=spin_multiplicity,
        )
    except ValidationError as exc:
        raise ConformerInputError(f"SMILES {smiles!r}: {exc.errors()[0]['msg']}") from exc
    return mol, mol_h, Chem.MolToSmiles(mol)


def _embed(
    mol_h: Any, options: ConformerOptions, free: bool
) -> tuple[list[list[list[float]]], tuple[int, ...]]:
    """Run one ETKDGv3 pass; return the embedded coordinates and RDKit's failure counts."""
    params: Any = rdDistGeom.ETKDGv3()  # RDKit stubs type the attributes wrongly
    params.randomSeed = options.seed
    params.pruneRmsThresh = -1.0
    params.numThreads = 1
    params.enforceChirality = True
    params.trackFailures = True
    if free:
        params.useExpTorsionAnglePrefs = False
    work = Chem.Mol(mol_h)
    ids = list(rdDistGeom.EmbedMultipleConfs(work, numConfs=options.n_embed, params=params))
    geometries = [work.GetConformer(cid).GetPositions().tolist() for cid in ids]
    return geometries, tuple(int(c) for c in params.GetFailureCounts())


def _check_seed(
    index: int, seed: MolecularState, mol_h: Any, canonical: str, charge: int, multiplicity: int
) -> MolecularState:
    """Return ``seed`` reordered into SMILES atom order, or raise ``ConformerInputError``."""
    name = f"seed {index}"
    if seed.charge != charge or seed.spin_multiplicity != multiplicity:
        raise ConformerInputError(
            f"{name}: charge {seed.charge}, multiplicity {seed.spin_multiplicity} differ from "
            f"the call's {charge}, {multiplicity}"
        )
    if sorted(seed.symbols) != sorted(a.GetSymbol() for a in mol_h.GetAtoms()):
        raise ConformerInputError(f"{name}: its elements differ from the SMILES's")
    rw = Chem.RWMol()
    for symbol in seed.symbols:
        rw.AddAtom(Chem.Atom(symbol))
    conformer = Chem.Conformer(len(seed.symbols))
    for i, (x, y, z) in enumerate(seed.coordinates):
        conformer.SetAtomPosition(i, Point3D(x, y, z))
    rw.AddConformer(conformer, assignId=True)
    seed_mol = rw.GetMol()
    try:
        rdDetermineBonds.DetermineBonds(seed_mol, charge=charge)
        Chem.SanitizeMol(seed_mol)
        Chem.AssignStereochemistryFrom3D(seed_mol)
    except ValueError as exc:
        raise ConformerInputError(f"{name}: bond perception failed: {exc}") from exc
    perceived = Chem.MolToSmiles(Chem.RemoveHs(seed_mol))
    if perceived != canonical:
        raise ConformerInputError(
            f"{name}: perceived as {perceived!r}, not the input {canonical!r} (connectivity or "
            "stereo differs)"
        )
    match = mol_h.GetSubstructMatch(seed_mol, useChirality=True)
    if len(match) != mol_h.GetNumAtoms():
        raise ConformerInputError(f"{name}: no stereo-respecting atom match onto the SMILES")
    ordered = [[0.0, 0.0, 0.0]] * len(match)
    for seed_index, smiles_index in enumerate(match):
        ordered[smiles_index] = list(seed.coordinates[seed_index])
    symbols = [a.GetSymbol() for a in mol_h.GetAtoms()]
    return MolecularState(
        symbols=symbols,
        coordinates=ordered,
        charge=charge,
        spin_multiplicity=multiplicity,
        metadata=dict(seed.metadata),
    )


def _openconf(mol_h: Any, options: ConformerOptions) -> list[list[list[float]]]:
    """Return openconf's conformers of ``mol_h``, in its atom order.

    Raises:
        OpenconfError: With a closed code.
    """
    work = Chem.Mol(mol_h)
    for atom in work.GetAtoms():
        atom.SetNoImplicit(True)
    found = search_minimum(work, options.openconf_settings())
    return [c.coordinates.tolist() for c in found.conformers]


def generate(
    smiles: str,
    *,
    charge: int,
    spin_multiplicity: int,
    options: ConformerOptions,
    seed_geometries: Sequence[MolecularState] = (),
) -> ConformerPool:
    """Return the conformer pool of ``smiles`` plus any seeds, with pre-dedup applied.

    ``options.sampler`` picks openconf (no ETKDG is run) or the two-pass ETKDGv3. A fallback-code
    failure of openconf on an organic species runs the two-pass ETKDGv3 with the same options
    instead and records why.

    Pre-dedup visits seeds first, then the other members by id, and keeps a member unless it is
    within ``pre_dedup_rmsd_angstrom`` of a kept one under the pairing (ADR-0098: every atom but the
    free-rotor H, best graph automorphism, proper rotation, and a displacement below D). A seed
    is never removed. With ``options.seeds_only_bool`` neither sampler runs, the pool is
    exactly the seeds, ``failure_counts`` is empty and ``sampler_used`` is ``seeds_only``.

    Raises:
        ConformerInputError: Unparsable SMILES, an isotope label, a formal charge other than
            ``charge``, impossible electron parity, any seed failure (charge or multiplicity,
            connectivity, stereo), or seeds-only without a seed.
        EmbeddingFailedError: Neither pass produced an embedding (never when seeds-only).
        OpenconfFailedError: openconf failed on a metal-containing species.
        OpenconfError: ``openconf_version_mismatch`` or
            ``openconf_torsion_supplement_mismatch``.
    """
    _, mol_h, canonical = _parse(smiles, charge, spin_multiplicity)
    symbols = [a.GetSymbol() for a in mol_h.GetAtoms()]
    seeds = [
        _check_seed(i, s, mol_h, canonical, charge, spin_multiplicity)
        for i, s in enumerate(seed_geometries)
    ]

    def state(xyz: list[list[float]]) -> MolecularState:
        return MolecularState(
            symbols=symbols, coordinates=xyz, charge=charge, spin_multiplicity=spin_multiplicity
        )

    counts: dict[str, tuple[int, ...]] = {}
    sampled: list[PoolMember] = []
    used: SamplerUsed | None = options.sampler
    fallback_reason: str | None = None
    if options.seeds_only_bool:
        if not seeds:
            raise ConformerInputError(f"{smiles!r}: seeds_only_bool needs a seed geometry")
        used, first_seed_id = "seeds_only", 2 * options.n_embed  # v0.10.1's seed ids
    elif options.sampler == "openconf":
        try:
            found = _openconf(mol_h, options)
        except OpenconfError as exc:
            if not is_fallback_code(exc.code):
                raise
            if contains_metal(symbols):
                raise OpenconfFailedError(exc.code) from exc
            used, fallback_reason = "etkdg_fallback", exc.code
        else:
            sampled = [PoolMember(i, "openconf", state(xyz)) for i, xyz in enumerate(found)]
            first_seed_id = len(sampled)
    if used in ("etkdg", "etkdg_fallback"):
        n = options.n_embed
        pass1, fail1 = _embed(mol_h, options, free=False)
        counts["pass1"] = fail1
        pass2: list[list[list[float]]] = []
        if options.torsion_free_pass:
            pass2, fail2 = _embed(mol_h, options, free=True)
            counts["pass2"] = fail2
        if not pass1 and not pass2:
            raise EmbeddingFailedError(counts)
        sampled = [PoolMember(i, "etkdg", state(xyz)) for i, xyz in enumerate(pass1)]
        sampled += [PoolMember(n + i, "etkdg_free", state(xyz)) for i, xyz in enumerate(pass2)]
        first_seed_id = 2 * n

    members = [PoolMember(first_seed_id + i, "seed", s) for i, s in enumerate(seeds)]
    members += sampled

    bonds = [(b.GetBeginAtomIdx(), b.GetEndAtomIdx()) for b in mol_h.GetBonds()]
    survivors, pre_dedup = _pre_dedup(members, bonds, options)
    return ConformerPool(
        smiles=smiles,
        canonical_smiles=canonical,
        members=tuple(members),
        failure_counts=counts,
        pre_dedup_survivors=survivors,
        pre_dedup=pre_dedup,
        seed_geometries_sha256=seed_geometries_sha256(seeds),
        options=options,
        sampler_used=used,
        sampler_fallback_reason=fallback_reason,
        torsion_supplement=options.openconf_torsion_supplement if used == "openconf" else None,
        torsion_supplement_sha256=_supplement_sha256(used, options),
    )


def _supplement_sha256(used: SamplerUsed | None, options: ConformerOptions) -> str | None:
    if used == "openconf" and options.openconf_torsion_supplement == "diene_v1":
        return DIENE_V1_SHA256
    return None


def _pre_dedup(
    members: Sequence[PoolMember], bonds: Sequence[tuple[int, int]], options: ConformerOptions
) -> tuple[tuple[int, ...], DedupRunRecord | None]:
    """Return the ids of the members pre-dedup keeps, in visit order, and its record.

    A seed is never removed. A member is dropped when it is the same structure (``<=`` the
    pre-dedup RMSD, below D) as a kept one. The pairing is built once from ``bonds`` and every
    member; below two members nothing is built (count first, ADR-0098).
    """
    xyz = [coords(m.state) for m in members]
    pairing = EnsemblePairing.build(
        members[0].state.symbols, bonds, xyz, include_h_in_rmsd=options.include_h_in_rmsd
    )
    if pairing is None:
        return tuple(m.source_id for m in members), None
    kept: list[int] = []
    merges = []
    for k, member in enumerate(members):
        if member.origin != "seed":
            for j in kept:
                found = pairing.compare(xyz[j], xyz[k], options.pre_dedup_rmsd_angstrom, "le")
                if found.same:
                    merges.append(
                        found.merge_record(str(members[j].source_id), str(member.source_id))
                    )
                    break
            else:
                kept.append(k)
            continue
        kept.append(k)
    record = DedupRunRecord(pairing=pairing.record(), merges=merges)
    return tuple(members[k].source_id for k in kept), record


def generate_graph(
    key: str,
    bonds: Sequence[tuple[int, int]],
    *,
    options: ConformerOptions,
    seed_geometries: Sequence[MolecularState],
) -> ConformerPool:
    """Return the pool of a species identified by its bond graph (v0.10.0, R11, GW-1).

    openconf searches from the first seed with ``build_openconf_mol``'s molecule; the seeds are the
    pool's first members and are never removed. There is no SMILES, so there is no ETKDG path and
    no fallback. With ``options.seeds_only_bool`` (v0.10.1) openconf is not called: the pool is
    exactly the seeds and ``sampler_used`` is ``seeds_only``.

    Args:
        key: The species' graph key; it takes the SMILES's place in the pool.
        bonds: The declared graph, in the seeds' atom order.
        options: Options with ``sampler: openconf``.
        seed_geometries: At least one seed, every one in the same atom order.

    Raises:
        ConformerInputError: No seed, ``sampler: etkdg``, or seeds that differ in their atoms.
        OpenconfFailedError: openconf failed (``openconf_failed:<code>``).
        OpenconfError: ``openconf_version_mismatch`` or
            ``openconf_torsion_supplement_mismatch``.
    """
    seeds = list(seed_geometries)
    if not seeds:
        raise ConformerInputError(f"{key}: a perceived_graph species needs a seed")
    if options.sampler != "openconf":
        raise ConformerInputError(f"{key}: etkdg_needs_smiles")
    first = seeds[0]
    if any(
        (s.symbols, s.charge, s.spin_multiplicity)
        != (first.symbols, first.charge, first.spin_multiplicity)
        for s in seeds
    ):
        raise ConformerInputError(f"{key}: its seeds differ in atoms, charge or multiplicity")
    used: SamplerUsed = "seeds_only"
    sampled: list[PoolMember] = []
    if not options.seeds_only_bool:
        used = "openconf"
        try:
            mol = build_openconf_mol(first, bonds)
            found = search_minimum(mol, options.openconf_settings())
        except OpenconfError as exc:
            if not is_fallback_code(exc.code):
                raise
            raise OpenconfFailedError(exc.code) from exc
        sampled = [
            PoolMember(
                i,
                "openconf",
                MolecularState(
                    symbols=first.symbols,
                    coordinates=c.coordinates.tolist(),
                    charge=first.charge,
                    spin_multiplicity=first.spin_multiplicity,
                ),
            )
            for i, c in enumerate(found.conformers)
        ]
    members = [PoolMember(len(sampled) + i, "seed", s) for i, s in enumerate(seeds)] + sampled
    survivors, pre_dedup = _pre_dedup(members, bonds, options)
    return ConformerPool(
        smiles=key,
        canonical_smiles=key,
        members=tuple(members),
        failure_counts={},
        pre_dedup_survivors=survivors,
        pre_dedup=pre_dedup,
        seed_geometries_sha256=seed_geometries_sha256(seeds),
        options=options,
        sampler_used=used,
        torsion_supplement=options.openconf_torsion_supplement if used == "openconf" else None,
        torsion_supplement_sha256=_supplement_sha256(used, options),
    )
