"""A fake engine for the 95-atom Cu transition state: one imaginary mode along its forming bonds.

Shared by the Cu plan test (PM8) and the Cu minimum recipe test (v0.10.0, R14, R14b).
"""

from pathlib import Path

import numpy as np

from eta_rxncat.core import MolecularState
from eta_rxncat.thermo import atomic_masses_amu

CU_DIR = Path(__file__).resolve().parents[2] / "e2e" / "data" / "openconf_cu"
FORMING = [(79, 81), (78, 80)]
"""TJ's named pairs (Q-P4 A): H79-C81 and Cu78-C80, 0-based."""

# CODATA 2018, as in test_ts_runner.
_HARTREE_J = 4.3597447222071e-18
_BOHR_M = 0.529177210903e-10
_AMU_KG = 1.66053906660e-27
_C_CM = 299792458.0 * 100.0
NEGATIVE_CM1 = -400.0
POSITIVE_CM1 = 500.0


def cu_state() -> MolecularState:
    """The committed Cu TS, neutral closed shell."""
    lines = (CU_DIR / "hydrocupration_ts.xyz").read_text().splitlines()
    atoms = [line.split() for line in lines[2 : 2 + int(lines[0])]]
    return MolecularState(
        symbols=[a[0] for a in atoms],
        coordinates=[[float(v) for v in a[1:4]] for a in atoms],
        charge=0,
        spin_multiplicity=1,
    )


def _eigenvalue(wavenumber_cm1: float) -> float:
    omega = 2.0 * np.pi * _C_CM * abs(wavenumber_cm1)
    value = omega**2 * _BOHR_M**2 * _AMU_KG / _HARTREE_J
    return float(np.copysign(value, wavenumber_cm1))


def mode_hessian(state: MolecularState, pairs: list[tuple[int, int]]) -> list[list[float]]:
    """A Hessian with one imaginary mode, the stretch of ``pairs``; every other vibration real."""
    coords = np.asarray(state.coordinates, dtype=np.float64)
    masses = atomic_masses_amu(state.symbols)
    sqrt_m = np.repeat(np.sqrt(masses), 3)
    r = coords - (masses[:, None] * coords).sum(axis=0) / masses.sum()
    rigid = []
    for axis in range(3):
        shift = np.zeros_like(coords)
        shift[:, axis] = 1.0
        rigid.append(shift.ravel() * sqrt_m)
        unit = np.zeros(3)
        unit[axis] = 1.0
        rigid.append(np.cross(unit, r).ravel() * sqrt_m)
    basis = np.linalg.svd(np.column_stack(rigid), full_matrices=False)[0]
    projector = np.eye(3 * len(coords)) - basis @ basis.T
    stretch = np.zeros_like(coords)
    for i, j in pairs:
        bond = (coords[j] - coords[i]) / np.linalg.norm(coords[j] - coords[i])
        stretch[i] -= bond
        stretch[j] += bond
    mode = projector @ (sqrt_m * stretch.ravel())
    mode /= np.linalg.norm(mode)
    high, low = _eigenvalue(POSITIVE_CM1), _eigenvalue(NEGATIVE_CM1)
    weighted = high * projector - (high - low) * np.outer(mode, mode)
    hessian = weighted * np.outer(sqrt_m, sqrt_m)
    return np.asarray(0.5 * (hessian + hessian.T)).tolist()
