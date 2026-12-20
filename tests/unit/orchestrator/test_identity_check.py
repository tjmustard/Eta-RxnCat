"""The structure identity rule (v0.10.4, slice 01, mission R1). Engine-free.

Toy graphs cover each reason and each exemption. The three shipped patterns are read from the
promoted fixtures and the case data by path: the NHC TS5RR geometry of ``v0.10.2`` (with and
without the declared H move), the Ru TS_cis geometry of ``v0.10.3`` (metal contacts recorded, not
gated) and the Ru int4atrans pattern of the GFN2 audit record (N75-H79 became Ru0-H79).
"""

from pathlib import Path

import numpy as np
import pytest
from si_data import local_fixture, local_fixture_mark, requires_cpa, requires_nhc

from eta_rxncat.casestudy.si import resolve_case_file
from eta_rxncat.core import MolecularState
from eta_rxncat.mapping import perceive_bonds
from eta_rxncat.orchestrator.topology_audit import IdentityVerdict, identity_check

ROOT = Path(__file__).resolve().parents[3]
CASES = ROOT / "tests" / "e2e" / "data" / "cases"
FIXTURES = ROOT / "tests" / "fixtures"


def read_xyz(path: Path) -> MolecularState:
    """Read a plain xyz file (a count line, a title, then ``symbol x y z`` rows)."""
    lines = path.read_text().splitlines()
    rows = [line.split() for line in lines[2 : 2 + int(lines[0])]]
    return MolecularState.model_validate(
        {
            "symbols": [r[0] for r in rows],
            "coordinates": [[float(x) for x in r[1:4]] for r in rows],
            "charge": 0,
            "spin_multiplicity": 1,
        }
    )


# toy graphs ----------------------------------------------------------------------------------

# 0 C, 1 C, 2 H 3 H on C0, 4 H 5 H on C1, 6 O, 7 H on O6 (bonded to C1)
SYMBOLS = ["C", "C", "H", "H", "H", "H", "O", "H"]
REFERENCE = [(0, 1), (0, 2), (0, 3), (1, 4), (1, 5), (1, 6), (6, 7)]


def toy(**changes: object) -> IdentityVerdict:
    """Run the rule on the toy graph; ``found`` replaces the reference bonds."""
    found = changes.pop("found", REFERENCE)
    return identity_check(SYMBOLS, REFERENCE, found, **changes)  # type: ignore[arg-type]


def test_equal_graphs_pass_with_nothing_recorded() -> None:
    """Equal graphs pass with nothing recorded."""
    assert toy() == IdentityVerdict(passed=True, reason=None)


def test_an_h_swapped_between_carbons_is_a_relabel_and_passes() -> None:
    """An h swapped between carbons is a relabel and passes."""
    found = [(0, 1), (0, 2), (0, 4), (1, 3), (1, 5), (1, 6), (6, 7)]
    verdict = toy(found=found)
    assert verdict.passed and verdict.reason is None
    assert verdict.h_moved == ((3, 0, 1), (4, 1, 0))


def test_a_protected_h_that_moved_fails_protected_h_moved() -> None:
    """A protected h that moved fails protected h moved."""
    found = [(0, 1), (0, 2), (0, 4), (1, 3), (1, 5), (1, 6), (6, 7)]
    verdict = toy(found=found, protected={3})
    assert (verdict.passed, verdict.reason) == (False, "protected_h_moved")


def test_a_non_metal_heavy_bond_change_fails_heavy_bonds_differ() -> None:
    """A non metal heavy bond change fails heavy bonds differ."""
    verdict = toy(found=[*REFERENCE, (0, 6)])
    assert (verdict.passed, verdict.reason) == (False, "heavy_bonds_differ")


def test_a_heavy_change_is_left_to_the_topology_record_when_not_gated() -> None:
    """A heavy change is left to the topology record when not gated."""
    found = [*REFERENCE, (0, 6)]
    assert toy(found=found, gate_heavy=False).passed


def test_a_proton_shift_fails_h_count_differs_even_when_heavy_is_not_gated() -> None:
    """A proton shift fails h count differs even when heavy is not gated."""
    # H7 left O6 for C0: C0 gains an H, O6 loses its one
    shifted = [(0, 1), (0, 2), (0, 3), (0, 7), (1, 4), (1, 5), (1, 6)]
    for gate in (True, False):
        verdict = toy(found=shifted, gate_heavy=gate)
        assert (verdict.passed, verdict.reason) == (False, "h_count_differs")


def test_an_h_with_two_neighbours_fails_h_not_single_parent() -> None:
    """An h with two neighbours fails h not single parent."""
    verdict = toy(found=[*REFERENCE, (1, 7)])
    assert (verdict.passed, verdict.reason) == (False, "h_not_single_parent")


def test_a_forming_pair_is_left_out_of_both_graphs() -> None:
    """A forming pair is left out of both graphs."""
    assert toy(found=[*REFERENCE, (0, 6)], forming=[(0, 6)]).passed
    assert toy(found=[*REFERENCE], forming=[(0, 6)]).passed


def test_a_breaking_pair_is_left_out_of_both_graphs() -> None:
    """A breaking pair is left out of both graphs."""
    found = [b for b in REFERENCE if b != (0, 1)]
    assert not toy(found=found).passed
    assert toy(found=found, breaking=[(0, 1)]).passed


# the H of a declared X-H pair (RT-13) ---------------------------------------------------------


def line(n: int, spacing: float = 1.0) -> list[list[float]]:
    """Line."""
    return [[spacing * i, 0.0, 0.0] for i in range(n)]


def test_an_h_in_a_forming_pair_leaves_the_single_parent_check() -> None:
    """An h in a forming pair leaves the single parent check."""
    # the H7 leaves O6 for C0 (forming C0-H7, which the perceiver sees as C0-H7 only)
    found = [(0, 1), (0, 2), (0, 3), (0, 7), (1, 4), (1, 5), (1, 6)]
    coords = line(8)
    coords[7] = [0.0, 1.1, 0.0]  # 1.1 A from C0 (cutoff 0.31 + 0.76 + 0.45)
    verdict = toy(found=found, forming=[(0, 7)], found_xyz=coords)
    assert verdict.passed


def test_a_flown_off_forming_h_fails_h_not_single_parent() -> None:
    """A flown off forming h fails h not single parent."""
    found = [(0, 1), (0, 2), (0, 3), (1, 4), (1, 5), (1, 6)]
    coords = line(8)
    coords[7] = [0.0, 6.0, 0.0]
    verdict = toy(found=found, forming=[(0, 7)], found_xyz=coords)
    assert (verdict.passed, verdict.reason) == (False, "h_not_single_parent")


def test_a_declared_h_move_counts_either_atom_as_one_state() -> None:
    """A declared h move counts either atom as one state."""
    # H7 moves from O6 to C0 (declared on C0 and O6)
    found = [(0, 1), (0, 2), (0, 3), (0, 7), (1, 4), (1, 5), (1, 6)]
    assert toy(found=found).reason == "h_count_differs"
    verdict = toy(found=found, allowed_h_moves=[(7, 0, 6)])
    assert verdict.passed
    assert verdict.h_move == ((7, 6, 0),)
    assert verdict.h_moved == ((7, 6, 0),)


def test_a_declared_h_that_stays_records_no_move() -> None:
    """A declared h that stays records no move."""
    verdict = toy(allowed_h_moves=[(7, 0, 6)])
    assert verdict.passed and verdict.h_move == ()


def test_a_declared_h_on_a_third_atom_fails_h_count_differs() -> None:
    """A declared h on a third atom fails h count differs."""
    found = [(0, 1), (0, 2), (0, 3), (1, 4), (1, 5), (1, 6), (1, 7)]
    verdict = toy(found=found, allowed_h_moves=[(7, 0, 6)])
    assert (verdict.passed, verdict.reason) == (False, "h_count_differs")


def test_a_declared_h_with_no_neighbour_fails_h_not_single_parent() -> None:
    """A declared h with no neighbour fails h not single parent."""
    found = [(0, 1), (0, 2), (0, 3), (1, 4), (1, 5), (1, 6)]
    verdict = toy(found=found, allowed_h_moves=[(7, 0, 6)])
    assert (verdict.passed, verdict.reason) == (False, "h_not_single_parent")


# the forming-H bound (lead ruling 1): the validator's forming maximum, not the perceiver cutoff ---

FORMING_H_FOUND = [(0, 1), (0, 2), (0, 3), (1, 4), (1, 5), (1, 6)]  # H7 left O6, no parent


def forming_h(distance: float, **kwargs: object) -> IdentityVerdict:
    """The toy with H7 ``distance`` Angstrom from C0, declared as a forming C0-H7 pair."""
    coords = line(8)
    coords[7] = [0.0, distance, 0.0]
    return toy(found=FORMING_H_FOUND, found_xyz=coords, **kwargs)


def test_a_forming_h_beyond_the_perceiver_cutoff_passes_within_the_forming_maximum() -> None:
    """The Cu TS case: H-C forming at 1.667 A is past the 1.52 A cutoff but inside the window."""
    assert forming_h(1.667, forming=[(0, 7)]).reason == "h_not_single_parent"  # the cutoff alone
    assert forming_h(1.667, forming=[(0, 7)], forming_max={(0, 7): 2.9}).passed


def test_a_forming_h_beyond_the_forming_maximum_still_fails() -> None:
    """The bound is the maximum, not unlimited."""
    verdict = forming_h(3.2, forming=[(0, 7)], forming_max={(0, 7): 2.9})
    assert (verdict.passed, verdict.reason) == (False, "h_not_single_parent")


def test_a_breaking_h_beyond_the_perceiver_cutoff_still_fails() -> None:
    """A breaking partner keeps the cutoff, whatever forming maxima are given."""
    verdict = forming_h(2.0, breaking=[(0, 7)], forming_max={(0, 7): 2.9})
    assert (verdict.passed, verdict.reason) == (False, "h_not_single_parent")


# metal contacts: recorded, never gated, and never for an H ----------------------------------

# 0 Ru, 1 C, 2 N, 3 H on N, 4 O
METAL = ["Ru", "C", "N", "H", "O"]
METAL_REFERENCE = [(0, 1), (1, 2), (2, 3), (1, 4)]
METAL_REFERENCE_XYZ = [[0, 0, 0], [2.0, 0, 0], [3.3, 0, 0], [3.9, 0.8, 0], [2.0, 1.2, 0]]


def metal(found: list[tuple[int, int]], xyz: list[list[float]]) -> IdentityVerdict:
    """Metal."""
    return identity_check(
        METAL,
        METAL_REFERENCE,
        found,
        reference_xyz=METAL_REFERENCE_XYZ,
        found_xyz=xyz,
    )


def test_a_gained_and_a_lost_metal_heavy_contact_are_recorded_not_gated() -> None:
    """A gained and a lost metal heavy contact are recorded not gated."""
    xyz = [[0, 0, 0], [2.0, 0, 0], [3.3, 0, 0], [3.9, 0.8, 0], [0.0, 2.1, 0]]
    verdict = metal([(0, 4), (1, 2), (2, 3), (1, 4)], xyz)
    assert verdict.passed
    assert [c[:2] for c in verdict.metal_contacts_formed] == [(0, 4)]
    assert verdict.metal_contacts_formed[0][2:] == pytest.approx((np.sqrt(4 + 1.44), 2.1))
    assert [c[:2] for c in verdict.metal_contacts_lost] == [(0, 1)]


def test_a_metal_h_pair_is_never_exempt() -> None:
    """A metal h pair is never exempt."""
    xyz = [[0, 0, 0], [2.0, 0, 0], [3.3, 0, 0], [1.5, 0.0, 0], [2.0, 1.2, 0]]
    verdict = metal([(0, 1), (1, 2), (0, 3), (1, 4)], xyz)
    assert (verdict.passed, verdict.reason) == (False, "h_count_differs")
    assert verdict.h_moved == ((3, 2, 0),)


# the three shipped patterns --------------------------------------------------------------------


NHC_CASE = CASES / "nhc-michael-wang2020"
NHC_UMA_FIXTURES = {
    "TS5RR": (
        "v0.10.2/nhc-michael-wang2020.uma/ts_review/TS5RR.t1.uma.m0.xyz",
        "69cb487037a2c7e21719b3f33846b08be59b065da1d78d98721054c1e0b30d7c",
    ),
    "TS5SS": (
        "v0.10.2/nhc-michael-wang2020.uma/ts_review/TS5SS.t1.uma.m0.xyz",
        "516cecf62b0d7771d3398a1917d2f164dbee55d2ea8ef77cf2d6a69bb717c9a6",
    ),
}
"""The UMA geometries of v0.10.2 are derived from the SI, so they are not in the repository: they
are read from ``$ETA_RXNCAT_SI_DIR/<case>/local-fixtures/<path under tests/fixtures/>``."""


def nhc(name: str, moves: tuple[tuple[int, int, int], ...]) -> IdentityVerdict:
    """Nhc."""
    found = local_fixture(NHC_CASE, *NHC_UMA_FIXTURES[name])
    assert found is not None
    out = read_xyz(found)
    ref = read_xyz(resolve_case_file(NHC_CASE / "xyz" / f"{name}.xyz"))
    return identity_check(
        ref.symbols,
        perceive_bonds(ref),
        perceive_bonds(out),
        reference_xyz=ref.coordinates,
        found_xyz=out.coordinates,
        forming=[(3, 71)],
        allowed_h_moves=moves,
        protected={3, 69, 71, 85, 86},
    )


@requires_nhc
@local_fixture_mark(NHC_CASE, *NHC_UMA_FIXTURES["TS5RR"])
def test_nhc_ts5rr_fails_without_the_declared_move_and_passes_with_it() -> None:
    """Nhc ts5rr fails without the declared move and passes with it."""
    plain = nhc("TS5RR", ())
    assert (plain.passed, plain.reason) == (False, "h_count_differs")
    assert plain.h_moved == ((86, 69, 85),)
    declared = nhc("TS5RR", ((86, 69, 85),))
    assert declared.passed and declared.h_move == ((86, 69, 85),)


@requires_nhc
@local_fixture_mark(NHC_CASE, *NHC_UMA_FIXTURES["TS5SS"])
def test_nhc_ts5ss_passes_either_way_and_records_no_move() -> None:
    """Nhc ts5ss passes either way and records no move."""
    for moves in ((), ((86, 69, 85),)):
        verdict = nhc("TS5SS", moves)
        assert verdict.passed and verdict.h_move == ()


def test_ru_ts_cis_metal_contacts_pass_and_are_recorded() -> None:
    """Ru ts cis metal contacts pass and are recorded."""
    out = read_xyz(
        FIXTURES
        / "v0.10.3"
        / "ru-metathesis-martinez2022.uma"
        / "ts_review"
        / "TS_cis.t1.uma.m0.xyz"
    )
    ref = read_xyz(CASES / "ru-metathesis-martinez2022" / "xyz" / "TS_cis.xyz")
    verdict = identity_check(
        ref.symbols,
        perceive_bonds(ref),
        perceive_bonds(out),
        reference_xyz=ref.coordinates,
        found_xyz=out.coordinates,
        forming=[(1, 95)],
        protected={0, 1, 94, 95},
    )
    assert verdict.passed
    assert {c[:2] for c in verdict.metal_contacts_formed} == {(0, 25), (0, 33), (0, 40)}
    assert all(0.5 < d < 4.0 for c in verdict.metal_contacts_formed for d in c[2:])


def test_ru_int4atrans_h_leaving_nitrogen_for_ruthenium_fails_h_count_differs() -> None:
    """The GFN2 audit record: N75-H79 lost and Ru0-H79 formed (Ru0-H79 1.485 A)."""
    ref = read_xyz(CASES / "ru-metathesis-martinez2022" / "xyz" / "int4atrans.xyz")
    coords = np.asarray(ref.coordinates, dtype=float)
    direction = coords[79] - coords[0]
    coords[79] = coords[0] + 1.485 * direction / np.linalg.norm(direction)
    found = MolecularState.model_validate({**ref.model_dump(), "coordinates": coords.tolist()})
    assert (75, 79) in perceive_bonds(ref)
    verdict = identity_check(
        ref.symbols,
        perceive_bonds(ref),
        perceive_bonds(found),
        reference_xyz=ref.coordinates,
        found_xyz=found.coordinates,
        gate_heavy=False,  # topology_policy: report
    )
    assert (verdict.passed, verdict.reason) == (False, "h_count_differs")
    assert verdict.h_moved == ((79, 75, 0),)


def test_an_invented_breaking_pair_is_exempt_only_when_declared() -> None:
    """An invented bond list: (0, 1) is the pair that breaks, (0, 2) a second heavy bond."""
    symbols = ["C", "C", "C", "O", "H", "H"]
    reference = [(0, 1), (0, 2), (1, 3), (2, 4), (2, 5)]
    broken = [pair for pair in reference if pair != (0, 1)]
    undeclared = identity_check(symbols, reference, broken)
    assert (undeclared.passed, undeclared.reason) == (False, "heavy_bonds_differ")
    declared = identity_check(symbols, reference, broken, breaking=[(0, 1)])
    assert declared.passed and declared.reason is None
    second = [pair for pair in broken if pair != (0, 2)]
    still = identity_check(symbols, reference, second, breaking=[(0, 1)])
    assert (still.passed, still.reason) == (False, "heavy_bonds_differ")


@requires_cpa
def test_the_cpa_ts_breaking_c0_c1_pair_is_exempt_only_when_declared() -> None:
    """The CPA aza-Cope TS (SI, v0.10.1 case): C0-C1 is the breaking sigma bond (mission R1)."""
    path = CASES / "cpa-aza-cope-falcone2021" / "xyz" / "TS-1-major.xyz"
    ts = read_xyz(resolve_case_file(path))
    reference = perceive_bonds(ts)
    assert (0, 1) in reference  # 1.68 A in the SI geometry
    broken = [pair for pair in reference if pair != (0, 1)]  # the product side of the coordinate
    undeclared = identity_check(ts.symbols, reference, broken)
    assert (undeclared.passed, undeclared.reason) == (False, "heavy_bonds_differ")
    declared = identity_check(ts.symbols, reference, broken, breaking=[(0, 1)])
    assert declared.passed and declared.reason is None
    # the exemption is the one pair: a second heavy bond lost still fails
    second = [pair for pair in broken if pair != (0, 2)]
    still = identity_check(ts.symbols, reference, second, breaking=[(0, 1)])
    assert (still.passed, still.reason) == (False, "heavy_bonds_differ")
