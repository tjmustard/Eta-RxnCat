"""Oracle comparisons (default-skipped ``oracle`` marker; OPR.0.10.4.8 item 8).

Run: ``uv run --no-sync pytest -m oracle tests/oracle`` (through the host line). Each test skips
cleanly when its package or environment variable is absent. These tests are evidence for the
before/after page; the release gate does not depend on them.
"""

import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
from oracle_tools import SPYRMSD_CAP, binary_path, irmsd_value, spyrmsd_available, spyrmsd_value

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit" / "conformers"))
from pairing_cases import (  # noqa: E402
    agostic_methyl,
    cp_methyl_metal,
    embedded,
    eta2_alkene_metal,
    metal_hydride,
)

from eta_rxncat.conformers import pairing as P  # noqa: E402
from eta_rxncat.conformers._rmsd import _table  # noqa: E402

pytestmark = pytest.mark.oracle

needs_spyrmsd = pytest.mark.skipif(not spyrmsd_available(), reason="spyrmsd is not installed")


def test_marker_is_default_skipped(pytestconfig: pytest.Config) -> None:
    """Marker is default skipped."""
    assert "not oracle" in " ".join(pytestconfig.getini("addopts"))


@needs_spyrmsd
@pytest.mark.parametrize("smiles", ["CC", "CC(C)(C)O", "Cc1ccccc1", "Cc1cc(C)cc(C)c1"])
def test_spyrmsd_agrees_on_small_molecules(smiles: str) -> None:
    """Spyrmsd agrees on small molecules."""
    mol = embedded(smiles, n=6)
    _table(mol.symbols, mol.bonds, SPYRMSD_CAP, False)  # raises past the cap: the case is too big
    graph = P.PairingGraph.build(mol.symbols, mol.bonds)
    for other in mol.xyz[1:]:
        ours = P.pair_rmsd(graph, mol.xyz[0], other).rmsd
        assert ours == pytest.approx(
            spyrmsd_value(mol.symbols, mol.bonds, mol.xyz[0], other), abs=1e-6
        )


@needs_spyrmsd
def test_spyrmsd_agrees_on_the_metal_cases() -> None:
    """Spyrmsd agrees on the metal cases."""
    rng = np.random.default_rng(5)
    cases = [
        (cp_methyl_metal(rng, 0.0, 0.0), cp_methyl_metal(rng, 47.0, 31.0)),
        (eta2_alkene_metal(), eta2_alkene_metal()),
        (metal_hydride(), metal_hydride()),
        (agostic_methyl(), agostic_methyl()),
    ]
    for a, b in cases:
        graph = P.PairingGraph.build(a.symbols, a.bonds)
        ours = P.pair_rmsd(graph, a.xyz[0], b.xyz[0]).rmsd
        assert ours == pytest.approx(
            spyrmsd_value(a.symbols, a.bonds, a.xyz[0], b.xyz[0]), abs=1e-6
        )


def test_irmsd_binary_runs_help() -> None:
    """Irmsd binary runs help."""
    path = binary_path("ETA_RXNCAT_IRMSD")
    if path is None:
        pytest.skip(
            "ETA_RXNCAT_IRMSD is not set to an executable (the isolated iRMSD venv's entry point)"
        )
    done = subprocess.run(
        [str(path), "compare", "--help"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        timeout=60,
        check=False,
    )
    assert done.returncode == 0


@pytest.mark.parametrize("smiles", ["CC", "CC(C)(C)O", "Cc1ccccc1"])
def test_irmsd_compare_gives_a_value_on_small_molecules(smiles: str, tmp_path: Path) -> None:
    """The iRMSD CLI returns a finite value on small embedded pairs; agreement is evidence only."""
    path = binary_path("ETA_RXNCAT_IRMSD")
    if path is None:
        pytest.skip("ETA_RXNCAT_IRMSD is not set to an executable")
    mol = embedded(smiles, n=3)
    value, code = irmsd_value(path, tmp_path, mol.symbols, mol.xyz[0], mol.xyz[1])
    assert code == 0, f"oracle failed: exit {code}"
    assert value is not None and value >= 0.0


def test_molalign_binary_runs_help() -> None:
    """Molalign binary runs help."""
    path = binary_path("ETA_RXNCAT_MOLALIGN")
    if path is None:
        pytest.skip("ETA_RXNCAT_MOLALIGN is not set to an executable (no pre-built binary exists)")
    done = subprocess.run(
        [str(path), "--help"], capture_output=True, text=True, timeout=60, check=False
    )
    assert done.returncode in (0, 1, 2)
