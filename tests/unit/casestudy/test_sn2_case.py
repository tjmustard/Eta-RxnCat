"""The charged S_N2 benchmark case, offline (v0.10.5 slice 03).

The gas-phase identity S_N2 Cl- + CH3Cl at charge -1 (TJ Q-X1 A), gated on UMA's central barrier
against the printed 13.61 kcal/mol of Parthiban, de Oliveira and Martin, J. Phys. Chem. A 2001,
105, 895, DOI 10.1021/jp0031000 (TJ Q-K3 A, 12-10). No ΔG is compared; every free energy eta
reports is quasi-RRHO (Grimme, Chem. Eur. J. 2012, 18, 9955, DOI 10.1002/chem.201200497).

The O1 test (lead ruling 12-10, from the slice 02 audit) pins TJ's 0.85 signed-overlap threshold
under G-E on the real UMA saddle (T1, PM-C1): it passes at the case plan's 0.85 and fails at 0.95
with exactly ``forming_overlap_below_threshold``.
"""

import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from eta_rxncat.casestudy import check_case, load_case
from eta_rxncat.casestudy.check import load_plan
from eta_rxncat.core import BOND_MOTION_NOISE_BAND, MolecularState, TSValidationOptions
from eta_rxncat.engines.units import HARTREE_KCAL_MOL
from eta_rxncat.thermo import validate_transition_state

TESTS = Path(__file__).resolve().parents[2]
CASE = TESTS / "e2e" / "data" / "cases" / "sn2-cl-identity-parthiban2001"
SADDLES = TESTS / "data" / "bond_motion_sn2"
FORMING = [(1, 2)]
"""C1-Cl2, the nucleophile's bond, forms (0-based)."""
BREAKING = [(0, 1)]
"""Cl0-C1, the leaving group's bond, breaks."""


def _xyz(path: Path) -> tuple[list[str], np.ndarray]:
    rows = [line.split() for line in path.read_text(encoding="utf-8").splitlines()[2:] if line]
    return [r[0] for r in rows], np.array([[float(v) for v in r[1:4]] for r in rows])


def _angle(a: np.ndarray, centre: np.ndarray, b: np.ndarray) -> float:
    u, v = a - centre, b - centre
    return math.degrees(math.acos(float(u @ v / np.linalg.norm(u) / np.linalg.norm(v))))


def test_the_seed_script_reproduces_the_committed_files() -> None:
    """``seeds.py --check`` exits 0: the seeds and the graph are its output, byte for byte."""
    result = subprocess.run(
        [sys.executable, str(CASE / "seeds.py"), "--check"], capture_output=True, text=True
    )
    assert result.returncode == 0, result.stderr


def test_the_cpx_seed_is_the_recorded_construction() -> None:
    """C3v: C-Cl0 1.8, C...Cl2 3.2 collinear, C-H 1.09, H-C-Cl0 108.5 degrees (SOURCES.md)."""
    symbols, x = _xyz(CASE / "xyz" / "cpx.xyz")
    assert symbols == ["Cl", "C", "Cl", "H", "H", "H"]
    assert np.linalg.norm(x[0] - x[1]) == pytest.approx(1.8, abs=1e-9)
    assert np.linalg.norm(x[2] - x[1]) == pytest.approx(3.2, abs=1e-9)
    assert _angle(x[0], x[1], x[2]) == pytest.approx(180.0, abs=1e-9)
    for h in (3, 4, 5):
        assert np.linalg.norm(x[h] - x[1]) == pytest.approx(1.09, abs=1e-9)
        assert _angle(x[h], x[1], x[0]) == pytest.approx(108.5, abs=1e-7)


def test_the_ts_seed_is_the_recorded_construction() -> None:
    """D3h: both C-Cl 2.3, planar CH3 with C-H 1.08 at 120 degrees."""
    symbols, x = _xyz(CASE / "xyz" / "ts.xyz")
    assert symbols == ["Cl", "C", "Cl", "H", "H", "H"]
    for cl in (0, 2):
        assert np.linalg.norm(x[cl] - x[1]) == pytest.approx(2.3, abs=1e-9)
    for h in (3, 4, 5):
        assert np.linalg.norm(x[h] - x[1]) == pytest.approx(1.08, abs=1e-9)
        assert _angle(x[h], x[1], x[0]) == pytest.approx(90.0, abs=1e-7)
    assert _angle(x[3], x[1], x[4]) == pytest.approx(120.0, abs=1e-7)


def test_the_case_is_a_schema_2_benchmark_and_checks_clean() -> None:
    """``case check`` finds nothing; the manifest is schema 2, ``family: benchmark``."""
    spec = load_case(CASE / "case.yaml")
    assert (spec.schema_version, spec.family) == (2, "benchmark")
    assert check_case(CASE / "case.yaml") == []


def test_the_gate_is_tjs_q_k3_window_on_the_uma_electronic_barrier() -> None:
    """Sign and [13.61 - 3.0, 13.61 + 3.0] on UMA's ΔE‡ cpx to ts; GFN2 reported only."""
    spec = load_case(CASE / "case.yaml")
    (row,) = spec.literature
    assert (row.quantity, row.value, row.unit) == ("dE_dagger", "13.61", "kcal_mol")
    rows = {c.id: c for c in spec.comparisons}
    assert sorted(rows) == ["K1", "K1g", "K2"]
    for comparison in rows.values():
        selector = comparison.selector
        assert (selector.from_node_ids, selector.to_node_ids) == (["cpx"], ["ts"])  # type: ignore[union-attr]
        assert selector.energy == "e"  # type: ignore[union-attr]
    assert (rows["K1"].plan, rows["K1"].gate.kind) == ("uma", "sign")  # type: ignore[union-attr]
    window = rows["K2"].gate
    assert window is not None and window.kind == "window"
    assert window.window_kcal_mol == pytest.approx((13.61 - 3.0, 13.61 + 3.0), abs=1e-12)
    assert (rows["K1g"].plan, rows["K1g"].gate) == ("gfn2", None)


def test_the_basis_is_derived_from_its_recorded_energies() -> None:
    """PMC1.json's values are its own UMA and GFN2 energies' differences, in kcal/mol."""
    basis = json.loads((CASE / "measurements" / "PMC1.json").read_bytes())
    energies = basis["electronic_energies_hartree"]
    uma = (energies["uma"]["ts"] - energies["uma"]["cpx"]) * HARTREE_KCAL_MOL
    gfn2 = (energies["gfn2"]["ts"] - energies["gfn2"]["cpx"]) * HARTREE_KCAL_MOL
    assert basis["values_kcal_mol"] == {"K1": [round(uma, 3)], "K2": [round(uma, 3)]}
    assert basis["report_only_kcal_mol"] == {"K1g": round(gfn2, 4)}
    assert abs(uma - 13.61) <= 3.0


@pytest.mark.parametrize("plan_id", ["uma", "gfn2"])
def test_both_plans_bind_charged_seeds_only_with_g_e_at_tjs_marks(plan_id: str) -> None:
    """Charge -1, seeds only, no refine level, the ts opted into G-E at 0.85 / 0.70 (page 1A)."""
    spec = load_case(CASE / "case.yaml")
    plan = load_plan(CASE, spec.plan(plan_id))
    (species,) = plan.species
    assert species.node_id == "cpx" and species.conformer_options["seeds_only_bool"] is True
    assert {seed.charge for seed in species.seed_geometries} == {-1}
    assert plan.refine_levels == [] and plan.ensemble_options.seeds_only_bool
    (binding,) = plan.ts
    (template,) = binding.templates
    assert (binding.node_id, binding.reactant_node_ids) == ("ts", ["cpx"])
    assert (template.forming_bonds, template.breaking_bonds) == (FORMING, BREAKING)
    assert template.constrained_core == [0, 1, 2]
    assert (template.min_forming_stretch_overlap, template.min_bond_motion_score) == (0.85, 0.70)
    assert BOND_MOTION_NOISE_BAND == 0.02


def _t1_validation(threshold: float):  # type: ignore[no-untyped-def]
    rows = [
        line.split()
        for line in (SADDLES / "uma" / "ts_forming_only.xyz").read_text("utf-8").splitlines()[2:]
        if line
    ]
    state = MolecularState(
        symbols=[r[0] for r in rows],
        coordinates=[[float(v) for v in r[1:4]] for r in rows],
        charge=-1,
        spin_multiplicity=1,
        active_atom_indices=[0, 1, 2],
    )
    hessian = np.load(SADDLES / "uma" / "ts_forming_only.hessian.npy")
    spec = load_case(CASE / "case.yaml")
    (template,) = load_plan(CASE, spec.plan("uma")).ts[0].templates
    return validate_transition_state(
        state,
        hessian,
        forming_bonds=template.forming_bonds,
        options=TSValidationOptions(min_forming_stretch_overlap=threshold),
        breaking_bonds=template.breaking_bonds,
        min_bond_motion_score=template.min_bond_motion_score,
    )


def test_o1_tjs_085_passes_the_uma_saddle_and_095_fails_it() -> None:
    """O1: at the plan's 0.85 T1 passes; at 0.95 it fails with exactly the overlap reason.

    The signed overlap of T1 is 0.929 (PM-C1), between the two thresholds. Both bonds' scores
    (0.805) stay above 0.70, so the only failure at 0.95 is the overlap.
    """
    spec = load_case(CASE / "case.yaml")
    (template,) = load_plan(CASE, spec.plan("uma")).ts[0].templates
    assert template.min_forming_stretch_overlap == 0.85

    marked = _t1_validation(template.min_forming_stretch_overlap)
    assert marked.passed_bool, marked.reasons
    assert marked.bond_motion is not None and marked.bond_motion.passed_bool
    assert marked.bond_motion.signed_overlap == pytest.approx(0.929, abs=1e-3)

    strict = _t1_validation(0.95)
    assert not strict.passed_bool
    assert strict.reasons == ["forming_overlap_below_threshold"]
    assert strict.bond_motion is not None
    assert all(bond.direction == "ok" for bond in strict.bond_motion.bonds)
