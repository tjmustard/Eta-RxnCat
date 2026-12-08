"""Post-optimization dedup and the energy window (DV-11; R3; ADR-0098).

Two optimized conformers are one when they are the same structure under the exact graph-consistent
pairing of ``conformers.pairing``: the RMSD over every atom (the free-rotor hydrogens left out)
after the best graph automorphism and proper rotation is within ``rmsd_dedup_angstrom``, and the
largest single-atom displacement is below ``DISPLACEMENT_MAX_ANGSTROM``. Mirror images are never
merged here (no reflection); ``degeneracy.drop_mirror_partners`` handles them.
"""

from collections.abc import Sequence
from dataclasses import dataclass

from eta_rxncat.conformers._rmsd import check_symbols_order, coords, smiles_graph
from eta_rxncat.conformers.errors import ConformerInputError
from eta_rxncat.conformers.options import ConformerOptions
from eta_rxncat.conformers.pairing import EnsemblePairing
from eta_rxncat.core import MolecularState
from eta_rxncat.core.selectivity_models import DedupRunRecord
from eta_rxncat.engines import kcal_mol_to_hartree


@dataclass(frozen=True)
class Kept:
    """One distinct conformer after dedup.

    Attributes:
        index: Index (into the input) of the representative, the lowest-energy member.
        source_ids: Indices of every input merged into it, ascending (the representative included).
    """

    index: int
    source_ids: tuple[int, ...]


def dedup(
    states: Sequence[MolecularState],
    energies: Sequence[float],
    options: ConformerOptions,
    *,
    smiles: str,
    bonds: Sequence[tuple[int, int]] | None = None,
) -> list[Kept]:
    """Merge optimized conformers within ``rmsd_dedup_angstrom`` into the lower-energy one.

    See ``dedup_with_record``; this returns the result alone.
    """
    return dedup_with_record(states, energies, options, smiles=smiles, bonds=bonds)[0]


def dedup_with_record(
    states: Sequence[MolecularState],
    energies: Sequence[float],
    options: ConformerOptions,
    *,
    smiles: str,
    bonds: Sequence[tuple[int, int]] | None = None,
) -> tuple[list[Kept], DedupRunRecord | None]:
    """Merge optimized conformers into the lower-energy one, and say how (ADR-0098).

    States are visited by energy (ties go to the lower index); each joins the first kept
    representative it matches (``same_structure`` at ``rmsd_dedup_angstrom`` with ``<=``, and
    below D), else becomes one. The result is ordered by energy. The reference graph is ``bonds``,
    or the SMILES's own graph; it is built once, with the guard and the free-rotor set over every
    state. Count first: below two states nothing is built and the record is ``None``.

    Args:
        states: Optimized geometries, atoms in ``AddHs(smiles)`` order.
        energies: Their electronic energies (Eh).
        options: ``rmsd_dedup_angstrom``, and ``include_h_in_rmsd`` (inert here, recorded when
            false).
        smiles: The molecule (for its graph).
        bonds: The bond graph of a species identified by its graph; ``smiles`` is then not read.

    Returns:
        ``(kept, record)``: the record holds the pairing's run record and each merge, with the
        input indices as ``kept`` and ``merged``.

    Raises:
        ConformerInputError: On a length mismatch or a state not in SMILES (or seed) atom order.
    """
    if len(states) != len(energies):
        raise ConformerInputError(f"{len(states)} states but {len(energies)} energies")
    if not states:
        return [], None
    for state in states:
        if bonds is None:
            check_symbols_order(state, smiles)
        elif state.symbols != states[0].symbols:
            raise ConformerInputError("states of one graph species differ in atom order")
    xyz = [coords(s) for s in states]
    graph_bonds = list(smiles_graph(smiles)[1]) if bonds is None else list(bonds)
    pairing = EnsemblePairing.build(
        states[0].symbols, graph_bonds, xyz, include_h_in_rmsd=options.include_h_in_rmsd
    )
    order = sorted(range(len(states)), key=lambda i: (energies[i], i))
    reps: list[int] = []
    groups: dict[int, list[int]] = {}
    merges = []
    for i in order:
        if pairing is not None:
            for r in reps:
                found = pairing.compare(xyz[r], xyz[i], options.rmsd_dedup_angstrom, "le")
                if found.same:
                    groups[r].append(i)
                    merges.append(found.merge_record(str(r), str(i)))
                    break
            else:
                reps.append(i)
                groups[i] = [i]
            continue
        reps.append(i)
        groups[i] = [i]
    kept = [Kept(index=r, source_ids=tuple(sorted(groups[r]))) for r in reps]
    record = None if pairing is None else DedupRunRecord(pairing=pairing.record(), merges=merges)
    return kept, record


def energy_window(
    kept: Sequence[Kept], energies: Sequence[float], options: ConformerOptions
) -> tuple[list[Kept], list[Kept]]:
    """Split ``kept`` into (inside, outside) the window E - E_min <= ``energy_window_kcal_mol``."""
    if not kept:
        return [], []
    e_min = min(energies[k.index] for k in kept)
    limit = kcal_mol_to_hartree(options.energy_window_kcal_mol)
    inside = [k for k in kept if energies[k.index] - e_min <= limit]
    outside = [k for k in kept if energies[k.index] - e_min > limit]
    return inside, outside
