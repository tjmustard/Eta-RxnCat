"""The CX3 free-rotor rule (OPR.0.10.5.5, ADR-0105; TJ Q-K5, 12-10 ~04:20-04:40Z, "B: yes").

A CF3 or CCl3 (three X of one element bonded only to a carbon, one other non-H substituent) is a
rotor whose X leave the comparison, unless the strict contact test refuses it: some X has an atom
more than three bonds away closer than the sum of their van der Waals radii (RDKit ``GetRvdw``,
Bondi-type; A. Bondi, J. Phys. Chem. 1964, 68, 441-451, DOI 10.1021/j100785a001) in any
structure. Expectations were computed from those numbers before the tests (slice proof).

Each mutation of the rule is caught here: dropping the contact test or using the covalent cutoff
(the donor test), dropping the three-bond exclusion (the 1,4 test).
"""

from dataclasses import dataclass

import numpy as np
import pytest
from pairing_hard_cases import (
    cx3_in_frame,
    cx3_small,
    cx3_top,
    cx3_turned,
    with_donor,
)

from eta_rxncat.conformers import pairing as P
from eta_rxncat.core.selectivity_models import DedupPairingRecord

RMSD_MAX = 0.125


@dataclass(frozen=True)
class FramePair:
    """A CX3 model and its turned copy in the 100-atom frame, with its rotor set and pairing.

    As in the decision-8 frame tests, the frame atoms are singleton classes (each pairs only with
    itself); the rotor set is ``free_rotor_hydrogens`` over both structures with the guard's
    uncertain atoms, as ``EnsemblePairing`` builds it.
    """

    symbols: list[str]
    bonds: list[tuple[int, int]]
    reference: np.ndarray
    other: np.ndarray
    frame: frozenset[int]
    centre: int
    xs: list[int]
    rotors: P.FreeRotors
    pair: P.PairResult

    @property
    def same(self) -> bool:
        """The verdict at RMSD < 0.125 A and D (ensemble operator ``lt``)."""
        return P.same_structure(self.pair, RMSD_MAX, P.DISPLACEMENT_MAX_ANGSTROM, "lt")

    def kept(self) -> P.PairResult:
        """The same pair with no rotor set: the X compared."""
        return P.RotorFreeGraph(self.symbols, self.bonds, (), self.frame).pair(
            self.reference, self.other
        )


def frame_pair(smiles: str, degrees: float, donor: float | None = None) -> FramePair:
    """Turn the model's CX3 ``degrees`` (optionally with a water donor), frame it, pair it."""
    symbols, bonds, xyz, centre, xs = cx3_small(smiles)
    if donor is not None:
        symbols, bonds, xyz = with_donor(symbols, bonds, xyz, xs[0], centre, donor)
    turned = cx3_turned(xyz, bonds, centre, xs, degrees)
    fs, fb, ref, other, frame = cx3_in_frame(symbols, bonds, xyz, turned)
    guard = P.ensemble_guard(
        fs, [ref, other], fb, P.GUARD_HEAVY_SPREAD_ANGSTROM, P.GUARD_H_SPREAD_ANGSTROM
    )
    rotors = P.free_rotor_hydrogens(fs, fb, [ref, other], guard.atoms)
    pair = P.RotorFreeGraph(fs, fb, rotors, frame | guard.atoms).pair(ref, other)
    return FramePair(fs, fb, ref, other, frame, centre, xs, rotors, pair)


@pytest.mark.parametrize(
    ("smiles", "kept_rmsd", "kept_disp"),
    [("FC(F)(F)C#N", 0.2240, 1.3035), ("ClC(Cl)(Cl)C#N", 0.2883, 1.6770)],
)
def test_free_cx3_turned_60_degrees_merges_only_with_the_rule(
    smiles: str, kept_rmsd: float, kept_disp: float
) -> None:
    """CF3-CN and CCl3-CN turned 60 deg in 100 atoms: different with X compared, same without."""
    fp = frame_pair(smiles, 60.0)
    assert len(fp.symbols) == 100
    assert fp.rotors.centres == (fp.centre,) and fp.rotors.hydrogens == frozenset(fp.xs)
    assert fp.rotors.refused == ()
    assert fp.pair.rmsd == pytest.approx(0.0, abs=1e-6)
    assert fp.pair.max_displacement == pytest.approx(0.0, abs=1e-6)
    assert fp.same
    # the same pair with the X compared (no rotor set): a second structure
    kept = fp.kept()
    assert kept.rmsd == pytest.approx(kept_rmsd, abs=0.001)
    assert kept.max_displacement == pytest.approx(kept_disp, abs=0.001)
    assert not P.same_structure(kept, RMSD_MAX, P.DISPLACEMENT_MAX_ANGSTROM, "lt")


@pytest.mark.parametrize("smiles", ["FC(F)(F)C#N", "ClC(Cl)(Cl)C#N"])
def test_free_cx3_turned_120_degrees_is_one_structure(smiles: str) -> None:
    """A 120 deg turn only relabels the X: one structure, with or without the rule."""
    fp = frame_pair(smiles, 120.0)
    assert fp.rotors.centres == (fp.centre,)
    assert fp.same
    assert P.same_structure(fp.kept(), RMSD_MAX, P.DISPLACEMENT_MAX_ANGSTROM, "lt")


@pytest.mark.parametrize(
    ("smiles", "vdw_sum", "covalent_cutoff"),
    [("FC(F)(F)C#N", 2.70, 1.33), ("ClC(Cl)(Cl)C#N", 3.00, 1.78)],
)
def test_an_x_in_contact_with_a_donor_refuses_the_rotor_with_vdw_contact(
    smiles: str, vdw_sum: float, covalent_cutoff: float
) -> None:
    """A water H 2.0 A from one X: under the vdW sum, over the CH3 test's covalent cutoff.

    The CX3 stays compared (``vdw_contact``), so its 60 deg rotamer is a second structure.
    """
    fp = frame_pair(smiles, 60.0, donor=2.0)
    xs, centre = fp.xs, fp.centre
    donor_h = len(cx3_small(smiles)[0]) + 1
    assert fp.rotors.hydrogens.isdisjoint(xs) and centre not in fp.rotors.centres
    (refusal,) = fp.rotors.refused
    assert (refusal.centre, refusal.reason) == (centre, "vdw_contact")
    assert refusal.atoms == (xs[0], donor_h)
    assert refusal.value == pytest.approx(2.0, abs=1e-9)
    assert refusal.cutoff == pytest.approx(vdw_sum, abs=1e-9)
    assert covalent_cutoff < refusal.value < refusal.cutoff  # the covalent test would miss it
    assert not fp.same


def test_the_vdw_contact_refusal_is_recorded_through_the_ensemble_pairing() -> None:
    """The dedup sites' path: ``EnsemblePairing`` records the refusal; the F stay compared."""
    symbols, bonds, xyz, centre, xs = cx3_small("FC(F)(F)C#N")
    s2, b2, x2 = with_donor(symbols, bonds, xyz, xs[0], centre, 2.0)
    turned = cx3_turned(x2, b2, centre, xs, 60.0)
    ep = P.EnsemblePairing(s2, b2, [x2, turned])
    assert not ep.compare(x2, turned, RMSD_MAX, "lt").same
    record = ep.record()
    assert isinstance(record, DedupPairingRecord)
    assert record.free_rotor_hydrogens == []
    assert [(r.centre, r.reason, r.atoms) for r in record.refused_rotors] == [
        (centre, "vdw_contact", [xs[0], len(symbols) + 1])
    ]
    assert record.refused_rotors[0].distance_angstrom == pytest.approx(2.0)
    assert record.refused_rotors[0].cutoff_angstrom == pytest.approx(2.70)
    free = P.EnsemblePairing(symbols, bonds, [xyz, cx3_turned(xyz, bonds, centre, xs, 60.0)])
    assert free.compare(xyz, cx3_turned(xyz, bonds, centre, xs, 60.0), RMSD_MAX, "lt").same
    assert free.record().free_rotor_hydrogens == sorted(xs) and free.record().refused_rotors == []


def test_a_contact_in_one_member_alone_refuses_and_a_far_donor_does_not() -> None:
    """The test reads every structure: the donor 2.0 A away in the member only still refuses."""
    symbols, bonds, xyz, centre, xs = cx3_small("FC(F)(F)C#N")
    s2, b2, near = with_donor(symbols, bonds, xyz, xs[0], centre, 2.0)
    _, _, far = with_donor(symbols, bonds, xyz, xs[0], centre, 6.0)
    member_only = P.free_rotor_hydrogens(s2, b2, [far, near])
    assert [r.reason for r in member_only.refused] == ["vdw_contact"]
    assert member_only.centres == ()
    neither = P.free_rotor_hydrogens(s2, b2, [far, far.copy()])
    assert neither.centres == (centre,) and neither.refused == ()


def test_an_atom_within_three_bonds_under_the_vdw_sum_does_not_refuse() -> None:
    """CF3-CH3: each F has a 1,4 H (three bonds) under 2.70 A; it never counts.

    Both the CF3 and the CH3 are rotors; nothing lies beyond three bonds of an F.
    """
    symbols, bonds, xyz, centre, xs = cx3_small("FC(F)(F)C")
    vdw = 1.50 + 1.20
    close_14 = [
        (x, h)
        for x in xs
        for h, s in enumerate(symbols)
        if s == "H" and float(np.linalg.norm(xyz[x] - xyz[h])) < vdw
    ]
    assert len(close_14) >= 2  # 2.479 A and 2.525 A, among others (slice proof)
    rotors = P.free_rotor_hydrogens(symbols, bonds, [xyz, xyz.copy()])
    assert rotors.refused == ()
    methyl = next(i for i, s in enumerate(symbols) if s == "C" and i != centre)
    assert rotors.centres == tuple(sorted((centre, methyl)))
    assert set(xs) <= rotors.hydrogens


@pytest.mark.parametrize(
    ("terminals", "anchor"),
    [
        (["F", "F", "Cl"], "C"),  # CF2Cl: mixed X
        (["F", "F", "H"], "C"),  # CF2H
        (["F", "F", "F"], "F"),  # CF4: four X of one element
        (["F", "F", "F"], "H"),  # HCF3: the other neighbour is H
        (["Br", "Br", "Br"], "C"),  # CBr3: X outside {F, Cl}
    ],
)
def test_mixed_and_other_tops_are_not_cx3_candidates(terminals: list[str], anchor: str) -> None:
    """CF2Cl, CF2H, CF4, HCF3 and CBr3 are no candidates: nothing leaves, nothing is refused."""
    symbols, bonds, xyz = cx3_top(terminals, anchor) if "Br" not in terminals else _cbr3()
    assert P.free_rotor_hydrogens(symbols, bonds, [xyz, xyz.copy()]) == P.FreeRotors()


def _cbr3() -> tuple[list[str], list[tuple[int, int]], np.ndarray]:
    symbols, bonds, xyz = cx3_top(["Cl", "Cl", "Cl"])
    return ["C", "C", "Br", "Br", "Br"], bonds, xyz


def test_an_x_bonded_to_a_second_atom_is_not_a_candidate() -> None:
    """An F that also bonds elsewhere (a bridging F) is not one of three X bonded only to C."""
    symbols, bonds, xyz = cx3_top(["F", "F", "F"])
    symbols = [*symbols, "Li"]
    xyz = np.vstack([xyz, xyz[2] + [0.0, 0.0, 1.9]])
    with_bridge = [*bonds, (2, 5)]
    assert P.free_rotor_hydrogens(symbols, with_bridge, [xyz, xyz.copy()]) == P.FreeRotors()


def test_a_cx3_whose_centre_or_x_is_uncertain_is_refused_whatever_the_geometry() -> None:
    """The fail-safe (decision 5): an uncertain centre or X keeps the CX3 compared."""
    symbols, bonds, xyz = cx3_top(["F", "F", "F"])
    pair = [xyz, xyz.copy()]
    assert P.free_rotor_hydrogens(symbols, bonds, pair).centres == (1,)
    for atom in (1, 3):  # the centre, then one F
        rotors = P.free_rotor_hydrogens(symbols, bonds, pair, uncertain={atom})
        assert rotors.hydrogens == frozenset() and rotors.centres == ()
        (refusal,) = rotors.refused
        assert (refusal.centre, refusal.reason, refusal.atoms) == (1, "uncertain", (atom,))
    assert P.free_rotor_hydrogens(symbols, bonds, pair, uncertain={0}).centres == (1,)


def test_the_cx3_rule_reads_rdkit_vdw_radii() -> None:
    """The radii are RDKit's GetRvdw values: F 1.50, Cl 1.80, H 1.20 A."""
    assert P._vdw_radius("F") == pytest.approx(1.50)
    assert P._vdw_radius("Cl") == pytest.approx(1.80)
    assert P._vdw_radius("H") == pytest.approx(1.20)
    assert P.CX3_HALOGENS == frozenset({"F", "Cl"}) and P.CX3_EXCLUDED_BONDS == 3
