"""Capped sigma is provisional and travels with every free energy built on it (v0.10.0, R12).

Slice 04, requirement 2. Dotriacontane (98 atoms) has far more graph automorphisms than the
default cap through its methylene hydrogens.
"""

import numpy as np
import pytest
from rdkit import Chem
from rdkit.Chem import AllChem

from eta_rxncat.core import MolecularState, ThermoAnalysisOptions, ThermoResult
from eta_rxncat.mapping.report import perceive_bonds
from eta_rxncat.thermo._geometry import AutomorphismCapError
from eta_rxncat.thermo.rrho import thermochemistry
from eta_rxncat.thermo.symmetry import (
    rotational_symmetry_number,
    rotational_symmetry_number_from_bonds,
)

ALKANE = "C" * 32


def embedded(smiles: str) -> MolecularState:
    """An ETKDG geometry in ``AddHs`` atom order."""
    mol = Chem.AddHs(Chem.MolFromSmiles(smiles))
    assert AllChem.EmbedMolecule(mol, randomSeed=7) == 0
    return MolecularState(
        symbols=[a.GetSymbol() for a in mol.GetAtoms()],
        coordinates=mol.GetConformer().GetPositions().tolist(),
        charge=0,
        spin_multiplicity=1,
    )


def springs(state: MolecularState, k: float = 0.05) -> np.ndarray:
    """The Hessian of an all-pairs spring network at ``state``: no imaginary mode."""
    xyz = np.asarray(state.coordinates)
    n = len(xyz)
    hessian = np.zeros((3 * n, 3 * n))
    for i in range(n):
        for j in range(i + 1, n):
            r = xyz[i] - xyz[j]
            block = k * np.outer(r, r) / float(r @ r)
            for a, b, sign in ((i, i, 1), (j, j, 1), (i, j, -1), (j, i, -1)):
                hessian[3 * a : 3 * a + 3, 3 * b : 3 * b + 3] += sign * block
    return hessian


def result(state: MolecularState, **kwargs: object) -> ThermoResult:
    """The thermochemistry of ``state`` on the spring Hessian."""
    return thermochemistry(
        state,
        springs(state),
        -1.0,
        energy_source="optimization",
        **kwargs,  # type: ignore[arg-type]
    )


def test_the_sigma_functions_still_raise_at_the_cap() -> None:
    """The cap itself is unchanged; only the thermochemistry goes on."""
    state = embedded(ALKANE)
    assert len(state.symbols) == 98
    analysis = ThermoAnalysisOptions()
    with pytest.raises(AutomorphismCapError):
        rotational_symmetry_number(state, ALKANE, analysis=analysis)
    with pytest.raises(AutomorphismCapError):
        rotational_symmetry_number_from_bonds(state, perceive_bonds(state), analysis=analysis)


@pytest.mark.parametrize("by_graph", [False, True], ids=["smiles", "bond-graph"])
def test_a_capped_sigma_is_one_and_provisional(by_graph: bool) -> None:
    """Sigma = 1 with its reason, and the free energy is computed."""
    state = embedded(ALKANE)
    found = result(state, smiles=ALKANE, bonds=perceive_bonds(state) if by_graph else None)
    assert found.rotational_symmetry_number == 1
    assert found.sigma_provisional_reason == "automorphism_cap"
    assert np.isfinite(found.gibbs_free_energy_hartree)
    assert found.model_dump()["sigma_provisional_reason"] == "automorphism_cap"
    assert ThermoResult.model_validate(found.model_dump()) == found


def test_a_firm_sigma_leaves_the_dump_unchanged() -> None:
    """Older records keep their bytes."""
    found = result(embedded("CCC"), smiles="CCC")
    assert found.sigma_provisional_reason is None
    assert "sigma_provisional_reason" not in found.model_dump()
