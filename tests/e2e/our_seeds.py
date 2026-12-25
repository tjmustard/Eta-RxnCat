"""Read a seed or a start from one of eta's own structures (v0.10.7, slice 08).

The e2e fixtures and the plan builders name a structure by path: a molecule or a TS under
``tests/fixtures/v0.10.7/structures/`` (``tests/our_structures.py``). A molecule of ours is
stored in the atom order of its recipe SMILES; a species block names its own SMILES, and a plan
binds a seed only when the seed is in ``AddHs(smiles)`` order, so ``read_state`` puts a molecule
of ours in that order, keeping the stereochemistry. Any other path, and a TS, is read as stored.
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for _path in (str(HERE.parent), str(HERE)):
    if _path not in sys.path:
        sys.path.insert(0, _path)

import own_structures as OS  # noqa: E402
from our_structures import OURS, resolve_path  # noqa: E402

from eta_rxncat.core import MolecularState  # noqa: E402

Coords = list[tuple[float, float, float]]


def order_for_smiles(smiles: str, name: str, coords: Coords) -> tuple[list[str], Coords]:
    """Return our molecule ``name`` in the ``AddHs(smiles)`` order a plan binding names.

    Raises:
        ValueError: ``smiles`` does not match the molecule with its stereochemistry kept.
    """
    from rdkit import Chem

    ours = OS.seeds.parse(OS.RECIPE["starts"][name]["smiles"])
    ref = Chem.AddHs(Chem.MolFromSmiles(smiles))
    match = ours.GetSubstructMatch(ref, useChirality=True)
    if len(match) != ref.GetNumAtoms():
        raise ValueError(f"{name}: no match onto AddHs({smiles}) with the stereo kept")
    symbols = [ref.GetAtomWithIdx(i).GetSymbol() for i in range(ref.GetNumAtoms())]
    return symbols, [coords[match[i]] for i in range(len(match))]


def read_state(
    path: Path | str, charge: int, multiplicity: int, *, smiles: str | None = None
) -> MolecularState:
    """Read an XYZ file as a state; a molecule of ours is put in ``AddHs(smiles)`` order.

    Args:
        path: The file. A path of an old folder is redirected to ours while the redirect is on
            (``our_structures.resolve_path``).
        charge: The state's charge.
        multiplicity: The state's spin multiplicity.
        smiles: The species SMILES of a seed or a downstream minimum; ``None`` for a TS or a
            fragment, which are read in their stored order.
    """
    given = resolve_path(path)
    lines = given.read_text(encoding="utf-8").splitlines()
    count = int(lines[0].split()[0])
    rows = [line.split() for line in lines[2 : 2 + count]]
    symbols = [row[0] for row in rows]
    coords: Coords = [(float(row[1]), float(row[2]), float(row[3])) for row in rows]
    here = given.resolve()
    if smiles is not None and here.parent == OURS.resolve() and here.name.endswith(".relaxed.xyz"):
        symbols, coords = order_for_smiles(smiles, here.name.removesuffix(".relaxed.xyz"), coords)
    return MolecularState(
        symbols=list(symbols),
        coordinates=[list(row) for row in coords],
        charge=charge,
        spin_multiplicity=multiplicity,
    )
