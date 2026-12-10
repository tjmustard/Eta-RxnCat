"""Pairing hard cases II (OPR.0.10.5.5, ADR-0098 CANON; red team M-5).

Every verdict here was computed from ADR-0098's numbers (RMSD < 0.125 A over every atom with the
free-rotor atoms left out, D = 0.781 A, guard B 0.3063 A / B_H 0.2487 A, the free-rotor rule)
before its test was written, and is recorded in the slice proof with the RMSD, the largest
displacement and the guard's verdict. Each pair is decided through ``EnsemblePairing``, the path
every dedup site takes, with the ensemble operator ``lt``. The other structure of every case has
a proper rigid move that the fit must absorb.
"""

import numpy as np
import pytest
from pairing_hard_cases import (
    CP_SLIP,
    HardCase,
    _moved,
    binol_pair,
    cp_fe_cl,
    cp_slipped,
    cx3_chain,
    cx3_turned,
    ml6_displaced,
    ml6_permuted,
    mu_hydride,
    mu_hydride_pair,
)

from eta_rxncat.conformers import pairing as P

RMSD_MAX = 0.125


def decide(case: HardCase) -> tuple[P.EnsemblePairing, P.Comparison]:
    """Build the ensemble pairing of the case's two structures and compare them."""
    ep = P.EnsemblePairing(case.symbols, case.bonds, [case.reference, case.other])
    return ep, ep.compare(case.reference, case.other, RMSD_MAX, "lt")


# --- ML6, near-spherical ---------------------------------------------------------------------


def test_ml6_ligand_permutation_is_one_structure() -> None:
    """FeF6 with its six F positions relabelled (not a rotation): RMSD 0, merged (exactness)."""
    ep, c = decide(ml6_permuted())
    assert c.pair.rmsd == pytest.approx(0.0, abs=1e-9)
    assert c.pair.max_displacement == pytest.approx(0.0, abs=1e-9)
    assert ep.uncertain.atoms == frozenset()
    assert c.same


def test_ml6_one_ligand_moved_0_2_angstrom_merges() -> None:
    """0.2 A sideways: 0.2/sqrt(7) = 0.0756 A before the fit, 0.0589 A after; 0.121 A < D."""
    ep, c = decide(ml6_displaced(0.2))
    assert c.pair.rmsd == pytest.approx(0.0589, abs=0.0005)
    assert c.pair.max_displacement == pytest.approx(0.1214, abs=0.0005)
    assert c.pair.moved_atom == 1
    assert ep.uncertain.atoms == frozenset()
    assert c.same


def test_ml6_one_ligand_moved_0_9_angstrom_stays_apart_by_rmsd() -> None:
    """0.9 A sideways stays apart, on RMSD (0.265 A): the 7-atom fit leaves 0.548 A, under D.

    The guard flags Fe-F1 (2.193 A against the 2.34 A cutoff, inside B), so both are singletons.
    """
    ep, c = decide(ml6_displaced(0.9))
    assert c.pair.rmsd == pytest.approx(0.2652, abs=0.0005)
    assert c.pair.max_displacement == pytest.approx(0.548, abs=0.0005)
    assert c.pair.max_displacement < P.DISPLACEMENT_MAX_ANGSTROM
    assert ep.uncertain.atoms == frozenset({0, 1})
    assert not c.same


# --- BINOL atropisomers --------------------------------------------------------------------------


def test_binol_atropisomers_are_never_merged() -> None:
    """BINOL at +70 deg and its mirror image (-70 deg): proper rotations only, kept apart."""
    case = binol_pair()
    ep, c = decide(case)
    assert len(case.symbols) == 36
    assert c.pair.rmsd == pytest.approx(2.6334, abs=0.001)
    assert c.pair.max_displacement == pytest.approx(4.5963, abs=0.001)
    assert ep.uncertain.atoms == frozenset()
    assert not c.same


# --- eta5 -> eta3 ring slippage -----------------------------------------------------------------


def test_cp_slip_to_eta3_is_kept_apart_by_rmsd_and_the_guard_flags_the_far_carbons() -> None:
    """The metal slipped 0.652 A (under three adjacent carbons): Fe-C 1.741 to 2.425 A.

    RMSD 0.188 A > 0.125 A splits it; the largest displacement is 0.429 A (under D). The guard
    flags Fe and the two far carbons (2.425 A against the 2.53 A cutoff, inside B).
    """
    assert CP_SLIP == pytest.approx(0.6515, abs=0.0001)
    _, _, slipped = cp_fe_cl(CP_SLIP)
    fe_c = sorted(float(np.linalg.norm(slipped[0] - slipped[k])) for k in range(1, 6))
    assert fe_c == pytest.approx([1.7413, 2.0297, 2.0297, 2.4248, 2.4248], abs=0.0005)
    ep, c = decide(cp_slipped())
    assert c.pair.rmsd == pytest.approx(0.188, abs=0.0005)
    assert c.pair.max_displacement == pytest.approx(0.4293, abs=0.0005)
    assert ep.uncertain.atoms == frozenset({0, 3, 4})
    assert not c.same


# --- mu-H bridging vs terminal ------------------------------------------------------------------


def test_bridging_and_terminal_hydride_are_two_structures_and_the_bridge_is_no_rotor() -> None:
    """The mu-H (1.761 A from each Ir) and the terminal H: RMSD 1.011 A, displacement 1.977 A.

    The bridging H is never a free rotor: it is not on a C, N or Si centre, and the guard makes
    it a singleton (its two Ir are equidistant, gap 0 < 2 B_H). Only the methyl H leave.
    """
    _, _, bridged = mu_hydride(True)
    assert [float(np.linalg.norm(bridged[2] - bridged[k])) for k in (0, 1)] == pytest.approx(
        [1.7614, 1.7614], abs=0.0005
    )
    ep, c = decide(mu_hydride_pair())
    assert c.pair.rmsd == pytest.approx(1.0109, abs=0.001)
    assert c.pair.max_displacement == pytest.approx(1.9771, abs=0.001)
    assert c.pair.moved_atom == 2
    assert 2 in ep.uncertain.atoms
    assert 2 not in ep.rotors.hydrogens
    assert ep.rotors.hydrogens == frozenset({4, 5, 6, 8, 9, 10})
    assert ep.rotors.refused == ()
    assert not c.same


# --- the CX3 rotor on an alkyl chain (ADR-0105) --------------------------------------------------


def test_cf3_on_a_butyl_chain_is_refused_by_the_strict_test_finding_for_tj() -> None:
    """FINDING for TJ (Phase 3 page): CF3-(CH2)3-CH3 as embedded is refused, not merged.

    The rule's own verdict, pinned: an F has an H five atoms along the chain (four bonds, so
    not excluded) at 2.247 A, under the F + H vdW sum 2.70 A (RDKit radii 1.50 + 1.20), so the
    CF3 stays compared and its 60 deg rotamer is a second structure (RMSD 0.558 A). Relaxed
    all-anti chains of two or more carbons are refused the same way (F...H 2.60-2.63 A). The SPEC
    expected this rotamer to merge; the test pins what ADR-0105 gives.
    """
    symbols, bonds, xyz, centre, xs = cx3_chain("F")
    turned = cx3_turned(xyz, bonds, centre, xs, 60.0)
    ep, c = decide(HardCase("CF3 butyl 60", symbols, bonds, xyz, _moved(turned)))
    assert ep.rotors.hydrogens.isdisjoint(xs)
    refusal = next(r for r in ep.rotors.refused if r.centre == centre)
    assert refusal.reason == "vdw_contact"
    assert refusal.value == pytest.approx(2.0928, abs=0.001)  # the turned member's contact
    assert refusal.cutoff == pytest.approx(2.70, abs=1e-9)
    assert c.pair.rmsd == pytest.approx(0.5579, abs=0.001)  # the end CH3 H left out (decision 8)
    assert not c.same
    # the 120 deg turn relabels the three F, so it merges with the F still compared
    turned = cx3_turned(xyz, bonds, centre, xs, 120.0)
    ep, c = decide(HardCase("CF3 butyl 120", symbols, bonds, xyz, _moved(turned)))
    assert [r.reason for r in ep.rotors.refused if r.centre == centre] == ["vdw_contact"]
    assert c.pair.rmsd == pytest.approx(0.0395, abs=0.001)
    assert c.same
