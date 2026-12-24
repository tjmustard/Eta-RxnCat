"""The forming-distance window per element pair: guards and records (v0.9.0 slice 08; ADR-0077).

The window table is a code default no plan can change. Four guards keep it from widening: the
envelope, the containment of the pinned Tier 5 distances, the pinned values (TJ's approval) and the
window recorded per bond.
"""

import copy
import json
import math
from pathlib import Path

import pytest
import yaml
from our_structures import our_xyz

import eta_rxncat.core.ts_models as ts_models
from eta_rxncat.core import TSValidation, TSValidationOptions
from eta_rxncat.core.ts_models import (
    FORMING_DISTANCE_WINDOWS_ANGSTROM,
    check_forming_window_table,
    forming_window_for,
)

E2E9 = Path(__file__).parents[2] / "e2e" / "data" / "e2e9"
PLAN = E2E9 / "t5.uma.plan.yaml"
CONTAINMENT_ANGSTROM = 0.10

# TJ confirmed the C-N and C-O values on 2026-12-14, by approving ADR-0077 (Tier 5 Decision 2 "A:
# Default per element pair"; the values are resolve's proposal from the measured distances).
PINNED_TABLE = {
    ("C", "N"): (1.55, 2.55),
    ("C", "O"): (1.55, 2.55),
    ("C", "H"): (1.15, 1.9),  # TJ 2026-12-13 (ADR-0111); 1.9 is TJ Q-HC1 A
}
PINNED_GLOBAL = (1.90, 2.90)
CU_PLAN = Path(__file__).parents[2] / "e2e" / "data" / "openconf_cu" / "cu_ts.uma.plan.yaml"
IR_C_H_ANGSTROM = {"L2_S": 1.3585, "L2_R": 1.3851, "L1_S": 1.4129, "L1_R": 1.2695}
"""The forming C-H distance in each Ir structure of Faiges et al. 2021 (DOI
10.1021/acs.organomet.1c00450). The structures are outside the repository (ADR-0099), so the numbers
are committed here; ``test_ir_case`` checks them against the structures (ADR-0111).
"""


def test_pinned_values_need_tjs_reapproval() -> None:
    """The shipped table equals the pinned one; a change needs TJ's re-approval."""
    assert FORMING_DISTANCE_WINDOWS_ANGSTROM == PINNED_TABLE, (
        "the forming-distance window table changed: a change needs TJ's re-approval "
        "(ADR-0077; TJ confirmed C-N and C-O, 2026-12-14)"
    )
    options = TSValidationOptions()
    assert (options.forming_distance_min_angstrom, options.forming_distance_max_angstrom) == (
        PINNED_GLOBAL
    ), "the global forming-distance window (ADR-0035) changed: a change needs TJ's re-approval"
    assert ("C", "C") not in FORMING_DISTANCE_WINDOWS_ANGSTROM
    with_h = [pair for pair in FORMING_DISTANCE_WINDOWS_ANGSTROM if "H" in pair]
    assert with_h == [("C", "H")], "C-H is the only entry containing H"


def test_the_shipped_table_is_inside_the_envelope() -> None:
    """Every entry: finite, min >= 1.0, max <= 3.5, width <= 1.0 Angstrom."""
    check_forming_window_table(FORMING_DISTANCE_WINDOWS_ANGSTROM)
    for low, high in FORMING_DISTANCE_WINDOWS_ANGSTROM.values():
        assert math.isfinite(low) and math.isfinite(high)
        assert low >= 1.0 and high <= 3.5 and high - low <= 1.0


@pytest.mark.parametrize(
    "entry",
    [
        (0.99, 1.5),  # below the least minimum
        (1.5, 3.51),  # above the greatest maximum
        (1.5, 2.51),  # width 1.01
        (2.0, 2.0),  # empty
        (2.5, 2.0),  # inverted
        (1.5, math.inf),
        (math.nan, 2.0),
    ],
)
def test_the_envelope_refuses_a_wide_or_bad_entry(entry: tuple[float, float]) -> None:
    """An entry outside the envelope is refused at check time."""
    with pytest.raises(ValueError, match="forming window"):
        check_forming_window_table({("C", "N"): entry})


def test_the_envelope_refuses_an_unsorted_pair_key() -> None:
    """Keys are sorted element pairs, so a lookup cannot miss on order."""
    with pytest.raises(ValueError, match="sorted element pair"):
        check_forming_window_table({("N", "C"): (1.55, 2.55)})


def forming_distances_by_template() -> dict[str, tuple[str, str, float]]:
    """Each Tier 5 template's (element, element, distance) read from the pinned plan and files.

    N_14 shares N_14_prime's forming-bond indices (the same atoms, one structure each).
    """
    plan = yaml.safe_load(PLAN.read_text())
    bonds: dict[str, list[int]] = {}

    def walk(node: object) -> None:
        if isinstance(node, dict):
            if "template_id" in node and "forming_bonds" in node:
                (bond,) = node["forming_bonds"]
                bonds[node["template_id"]] = bond
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)

    walk(plan)
    bonds["N_14"] = bonds["N_14_prime"]
    found: dict[str, tuple[str, str, float]] = {}
    for name, (i, j) in bonds.items():
        try:
            path = our_xyz(name)
        except FileNotFoundError:
            continue  # O_13: TJ dropped it (2026-12-21), so no structure of ours
        atoms = [
            (line.split()[0], [float(x) for x in line.split()[1:4]])
            for line in path.read_text().splitlines()[2:]
        ]
        found[name] = (atoms[i][0], atoms[j][0], math.dist(atoms[i][1], atoms[j][1]))
    return found


def test_the_reference_distances_are_the_measured_ones() -> None:
    """The five pinned Tier 5 forming distances, read from our files, are the documented ones.

    v0.10.7 (slice 07, R30): the pins were measured on the old Tier 5 structures and moved to ours:
    ``O_Anti_10`` 2.163 -> 1.984, ``O_Syn_11`` 2.159 -> 1.9995, ``N_14`` 1.750 -> 1.8082,
    ``N_14_prime`` 1.775 -> 1.8330, ``N_Anti_12`` 1.831 -> 1.8588 (a structure of our own search is
    a different saddle point from the old one). ``O_13`` (old 1.681) has no structure of ours. The
    tolerance and the windows did not move.
    """
    found = forming_distances_by_template()
    expected = {
        "O_Anti_10": 1.984,
        "O_Syn_11": 1.9995,
        "N_14": 1.8082,
        "N_14_prime": 1.8330,
        "N_Anti_12": 1.8588,
    }
    assert set(found) == set(expected)
    for name, value in expected.items():
        assert found[name][2] == pytest.approx(value, abs=5e-4), name


def cu_h_c_reference() -> tuple[str, str, float]:
    """The committed Cu TS H79-C81 distance, read from the pinned UMA plan."""
    plan = yaml.safe_load(CU_PLAN.read_text())
    state = plan["graph"]["nodes"][0]["templates"][0]["components"][0]["state"]
    xyz = state["coordinates"]
    return state["symbols"][79], state["symbols"][81], math.dist(xyz[79], xyz[81])


def test_the_cu_reference_is_the_measured_h_c_forming_bond() -> None:
    """H79-C81 is a forming bond of the committed plan, at 1.667 Angstrom."""
    plan = yaml.safe_load(CU_PLAN.read_text())
    assert [79, 81] in plan["ts"][0]["templates"][0]["forming_bonds"]
    first, second, distance = cu_h_c_reference()
    assert (first, second) == ("H", "C")
    assert distance == pytest.approx(1.667, abs=5e-4)


def test_each_entry_contains_every_reference_distance_by_a_margin() -> None:
    """An entry clears every reference distance of its pair by >= 0.10 Angstrom on both sides."""
    references: dict[tuple[str, str], list[float]] = {}
    for first, second, distance in [*forming_distances_by_template().values(), cu_h_c_reference()]:
        references.setdefault((min(first, second), max(first, second)), []).append(distance)
    references[("C", "H")].extend(IR_C_H_ANGSTROM.values())
    assert set(references) == set(FORMING_DISTANCE_WINDOWS_ANGSTROM)
    for pair, (low, high) in FORMING_DISTANCE_WINDOWS_ANGSTROM.items():
        assert low <= min(references[pair]) - CONTAINMENT_ANGSTROM, pair
        assert high >= max(references[pair]) + CONTAINMENT_ANGSTROM, pair


def test_the_window_lookup_uses_the_table_else_the_global_default() -> None:
    """C-N, C-O and C-H in either order take the table; C-C, O-N, H-N and H-O the options."""
    options = TSValidationOptions()
    for pair in (("C", "N"), ("N", "C"), ("C", "O"), ("O", "C")):
        assert forming_window_for(*pair, options) == (1.55, 2.55, "element_pair")
    for pair in (("C", "H"), ("H", "C")):
        assert forming_window_for(*pair, options) == (1.15, 1.9, "element_pair")
    for pair in (("C", "C"), ("N", "O"), ("H", "N"), ("H", "O")):
        assert forming_window_for(*pair, options) == (1.90, 2.90, "default")
    wide = TSValidationOptions(forming_distance_min_angstrom=1.2, forming_distance_max_angstrom=3.0)
    assert forming_window_for("C", "C", wide) == (1.2, 3.0, "default")
    assert forming_window_for("C", "N", wide) == (1.55, 2.55, "element_pair")


def test_the_lookup_follows_a_replaced_table(monkeypatch: pytest.MonkeyPatch) -> None:
    """A test may swap the table (the export fail case does)."""
    monkeypatch.setattr(ts_models, "FORMING_DISTANCE_WINDOWS_ANGSTROM", {})
    assert forming_window_for("C", "N", TSValidationOptions())[2] == "default"


# --- the record -------------------------------------------------------------------------------


def validation_fields(**changes: object) -> dict[str, object]:
    """The fields of a passing one-bond validation."""
    fields: dict[str, object] = {
        "n_imaginary": 1,
        "imaginary_frequency_cm1": -400.0,
        "active_core_ke_fraction": 0.9,
        "forming_stretch_overlap": 0.9,
        "forming_bonds_in_phase_bool": True,
        "forming_distances_angstrom": {"0-1": 1.8},
        "options": TSValidationOptions(),
        "active_atom_indices": [0, 1],
        "mode_count_passed_bool": True,
        "active_core_passed_bool": True,
        "identity_passed_bool": True,
        "passed_bool": True,
        "reasons": [],
    }
    fields.update(changes)
    return fields


PAIR_FIELDS = {
    "forming_windows_angstrom": {"0-1": (1.55, 2.55)},
    "forming_window_sources": {"0-1": "element_pair"},
}


def test_a_default_validation_serialises_without_window_fields() -> None:
    """Both fields are omitted when empty; the dump equals the v0.8.0 key set."""
    dumped = TSValidation(**validation_fields()).model_dump(mode="json")
    assert "forming_windows_angstrom" not in dumped
    assert "forming_window_sources" not in dumped
    text = TSValidation(**validation_fields()).model_dump_json()
    assert "forming_window" not in text
    assert TSValidation.model_validate_json(text) == TSValidation(**validation_fields())


def test_an_element_pair_validation_records_window_and_source() -> None:
    """The window and its source round-trip, keyed like the distances."""
    record = TSValidation(**validation_fields(**PAIR_FIELDS))
    dumped = json.loads(record.model_dump_json())
    assert dumped["forming_windows_angstrom"] == {"0-1": [1.55, 2.55]}
    assert dumped["forming_window_sources"] == {"0-1": "element_pair"}
    assert TSValidation.model_validate_json(record.model_dump_json()) == record


def test_the_record_refuses_inconsistent_window_fields() -> None:
    """Keys must agree with each other and with the distances; all-default is omitted instead."""
    with pytest.raises(ValueError, match="keys differ"):
        TSValidation(**validation_fields(forming_windows_angstrom={"0-1": (1.55, 2.55)}))
    with pytest.raises(ValueError, match="differ from forming_distances"):
        TSValidation(
            **validation_fields(
                forming_windows_angstrom={"0-2": (1.55, 2.55)},
                forming_window_sources={"0-2": "element_pair"},
            )
        )
    with pytest.raises(ValueError, match="every bond used the default"):
        TSValidation(
            **validation_fields(
                forming_windows_angstrom={"0-1": (1.9, 2.9)},
                forming_window_sources={"0-1": "default"},
            )
        )
    with pytest.raises(ValueError, match="min < max"):
        TSValidation(
            **validation_fields(
                forming_windows_angstrom={"0-1": (2.55, 1.55)},
                forming_window_sources={"0-1": "element_pair"},
            )
        )


def test_the_table_is_not_mutated_by_a_lookup() -> None:
    """A lookup reads the table and never writes it."""
    before = copy.deepcopy(FORMING_DISTANCE_WINDOWS_ANGSTROM)
    forming_window_for("C", "N", TSValidationOptions())
    assert FORMING_DISTANCE_WINDOWS_ANGSTROM == before
