"""Per-conformer mirror degeneracy (R3) and mirror-partner removal, on the pairing (ADR-0104).

g = 2 when the molecule is graph-achiral and the conformer itself is chiral (its mirror image is a
distinct conformer of the same energy); otherwise g = 1. It is decided from the conformer, never
from finding a partner, so removing one enantiomer before dedup cannot change it.

Both mirror decisions run on the graph-consistent pairing of ADR-0098 (TJ Q-D3, 12-04: "B: move it
too"), never on the SMILES automorphism table, so the table's cap no longer applies here:

* the reference graph is the SMILES's own (``_rmsd.smiles_graph``); proper rotations only; every
  atom; the free-rotor rule; RMSD ``<=`` ``rmsd_dedup_angstrom`` and displacement below D.
* **g** pairs a conformer with its own x-inverted image through a pairing built over the two
  **without guard singletons** (TJ page 4A, 12-10): a structure and its mirror image have identical
  interatomic distances, so perception cannot differ, and a singleton could only block a true
  automorphism.
* **Partners** pair every record with every record's image through one pairing per species, built
  **with** the ensemble guard (ADR-0098 decision 5).
* A refused pairing (``PairingError``, caught in ``EnsemblePairing``) gives g = 1 and keeps the
  partners; the species then records ``mirror_pairing_refused``.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Literal

import numpy as np
from rdkit import Chem

from eta_rxncat.conformers._rmsd import check_symbols_order, coords, smiles_graph
from eta_rxncat.conformers.errors import ConformerInputError
from eta_rxncat.conformers.options import ConformerOptions
from eta_rxncat.conformers.pairing import EnsemblePairing
from eta_rxncat.core import ConformerRecord, MolecularState

_MIRROR = np.array([-1.0, 1.0, 1.0])

MIRROR_METHOD: Literal["pairing"] = "pairing"
"""The method of the mirror check, as a species record names it (ADR-0104)."""

MIRROR_PAIRING_REFUSED: Literal["mirror_pairing_refused"] = "mirror_pairing_refused"
"""The species outcome when a mirror pairing was refused (ADR-0104): g = 1, partners kept."""


def graph_achiral(smiles: str) -> bool:
    """Return whether the molecule equals its mirror image as a graph.

    True when the canonical isomeric SMILES is unchanged by inverting every tetrahedral tag.
    Double-bond (E/Z) stereo is mirror-invariant and left as is; atropisomer and other
    non-tetrahedral stereo is not considered (known limit, R37).

    Raises:
        ConformerInputError: If the SMILES does not parse.
    """
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ConformerInputError(f"SMILES does not parse: {smiles!r}")
    mirror = Chem.Mol(mol)
    for atom in mirror.GetAtoms():
        if atom.GetChiralTag() in (
            Chem.ChiralType.CHI_TETRAHEDRAL_CW,
            Chem.ChiralType.CHI_TETRAHEDRAL_CCW,
        ):
            atom.InvertChirality()
    return bool(Chem.MolToSmiles(mol) == Chem.MolToSmiles(mirror))


@dataclass(frozen=True)
class MirrorCheck:
    """One conformer against its own mirror image.

    ``chiral`` is false when the pairing was ``refused`` (the fail-safe g = 1).
    """

    chiral: bool
    refused: bool = False


def mirror_check(state: MolecularState, smiles: str, options: ConformerOptions) -> MirrorCheck:
    """Pair the conformer with its x-inverted image, without guard singletons (TJ page 4A).

    It is chiral when the two are not the same structure (RMSD ``<=`` ``rmsd_dedup_angstrom`` and
    displacement below D, over every automorphism with a proper rotation).

    Raises:
        ConformerInputError: If the state's atoms are not in ``AddHs(smiles)`` order.
    """
    check_symbols_order(state, smiles)
    xyz = coords(state)
    image = xyz * _MIRROR
    pairing = EnsemblePairing(
        state.symbols,
        list(smiles_graph(smiles)[1]),
        [xyz, image],
        include_h_in_rmsd=options.include_h_in_rmsd,
        guard=False,
    )
    found = pairing.compare(xyz, image, options.rmsd_dedup_angstrom, "le")
    if found.refused:
        return MirrorCheck(chiral=False, refused=True)
    return MirrorCheck(chiral=not found.same)


def conformer_chiral(state: MolecularState, smiles: str, options: ConformerOptions) -> bool:
    """Return whether the conformer is chiral (``mirror_check``; a refused pairing is not)."""
    return mirror_check(state, smiles, options).chiral


def degeneracy_check(
    state: MolecularState, smiles: str, options: ConformerOptions
) -> tuple[Literal[1, 2], bool]:
    """Return ``(g, refused)``: g = 2 if graph-achiral and the conformer chiral, else 1.

    A graph-chiral molecule builds nothing (``refused`` is then false).
    """
    if not graph_achiral(smiles):
        return 1, False
    check = mirror_check(state, smiles, options)
    return (2 if check.chiral else 1), check.refused


def assign_degeneracy(
    state: MolecularState, smiles: str, options: ConformerOptions
) -> Literal[1, 2]:
    """Return 2 if the molecule is graph-achiral and the conformer chiral, else 1."""
    return degeneracy_check(state, smiles, options)[0]


@dataclass(frozen=True)
class MirrorPartners:
    """The records after mirror-partner removal.

    ``kept`` is in input order, ``dropped`` holds ``(index, "mirror_partner")``, and ``refused``
    says whether the pairing refused any pair (those pairs were kept).
    """

    kept: list[ConformerRecord]
    dropped: list[tuple[int, str]]
    refused: bool = False


def mirror_partners(
    records: Sequence[ConformerRecord], smiles: str, options: ConformerOptions
) -> MirrorPartners:
    """Remove each record whose mirror image matches a kept lower-G record.

    One pairing per species over every record and every record's image, with the ensemble guard
    (ADR-0098 decision 5). Records are visited by G (ties go to the lower index); record i is
    dropped if a kept k pairs with i's image. Count first: below two records nothing is built.

    Raises:
        ConformerInputError: If a state's atoms are not in ``AddHs(smiles)`` order.
    """
    for record in records:
        check_symbols_order(record.state, smiles)
    if len(records) < 2:
        return MirrorPartners(list(records), [])
    xyz = [coords(r.state) for r in records]
    images = [x * _MIRROR for x in xyz]
    pairing = EnsemblePairing(
        records[0].state.symbols,
        list(smiles_graph(smiles)[1]),
        xyz + images,
        include_h_in_rmsd=options.include_h_in_rmsd,
    )
    order = sorted(
        range(len(records)), key=lambda i: (records[i].thermo.gibbs_free_energy_hartree, i)
    )
    kept: list[int] = []
    dropped: list[tuple[int, str]] = []
    for i in order:
        partner = any(
            pairing.compare(xyz[k], images[i], options.rmsd_dedup_angstrom, "le").same for k in kept
        )
        if partner:
            dropped.append((i, "mirror_partner"))
        else:
            kept.append(i)
    return MirrorPartners(
        [records[i] for i in sorted(kept)], sorted(dropped), refused=pairing.pairs_refused > 0
    )


def drop_mirror_partners(
    records: Sequence[ConformerRecord], smiles: str, options: ConformerOptions
) -> tuple[list[ConformerRecord], list[tuple[int, str]]]:
    """Return ``mirror_partners``' kept records (input order) and dropped ``(index, reason)``."""
    found = mirror_partners(records, smiles, options)
    return found.kept, found.dropped
