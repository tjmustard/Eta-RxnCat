"""An invented bond graph that stands in for CPA's TS-1-major where only its size matters.

F-(CH2)16-(C)73-Cl: 123 atoms and 2**16 = 65,536 automorphisms (the two hydrogens of each CH2),
CPA's two numbers. It isn't a molecule's geometry: the points come from a seeded generator, and no
element, distance or angle of it is taken from a structure file.
"""

import numpy as np

from eta_rxncat.core import MolecularState


def invented_graph() -> tuple[list[str], list[tuple[int, int]]]:
    """Return ``(symbols, bonds)``."""
    symbols, bonds, last = ["F"], [], 0
    for _ in range(16):
        carbon = len(symbols)
        symbols += ["C", "H", "H"]
        bonds += [(last, carbon), (carbon, carbon + 1), (carbon, carbon + 2)]
        last = carbon
    for element in ["C"] * 73 + ["Cl"]:
        symbols.append(element)
        bonds.append((last, len(symbols) - 1))
        last = len(symbols) - 1
    return symbols, bonds


def invented_state() -> MolecularState:
    """The graph's atoms at seeded random points."""
    symbols, _ = invented_graph()
    points = np.random.default_rng(20261214).normal(scale=4.0, size=(len(symbols), 3))
    return MolecularState(
        symbols=symbols, coordinates=points.tolist(), charge=0, spin_multiplicity=1
    )
