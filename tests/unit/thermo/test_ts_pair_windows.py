"""The TS validator's forming-distance window per element pair (v0.9.0 slice 08; ADR-0077).

C-N and C-O take the table window [1.55, 2.55] Angstrom (TJ, 2026-12-14, ADR-0077) and C-H takes
[1.15, 1.9] (TJ Q-HC1 A; lower bound TJ 2026-12-13, ADR-0111); every other pair, C-C included,
takes the global default [1.90, 2.90]. The window decides the distance check only; overlap, phase
and mode count stay global.
"""

import json
from pathlib import Path
from typing import Any

import pytest
import yaml
from test_ts import (
    VIBRATIONS,
    hessian_with_reaction_vector,
    mass_weighted,
    model_state,
    raw_stretch,
    stretch_hessian,
    validate,
)

import eta_rxncat.core.ts_models as ts_models
from eta_rxncat.core import MolecularState, TSValidationOptions
from eta_rxncat.thermo import validate_transition_state

ATOMIC_NUMBER = {"H": 1, "C": 6, "N": 7, "O": 8}


def diatomic(first: str, second: str, distance: float) -> tuple[MolecularState, list[list[float]]]:
    """A two-atom TS at ``distance`` Angstrom with a stretch spring of -0.3 Eh/Bohr^2."""
    state = MolecularState(
        symbols=[first, second],
        coordinates=[[0.0, 0.0, 0.0], [distance, 0.0, 0.0]],
        charge=0,
        spin_multiplicity=2 if sum(ATOMIC_NUMBER[s] for s in (first, second)) % 2 else 1,
        active_atom_indices=[0, 1],
    )
    spring = [[0.0] * 6 for _ in range(6)]
    spring[0][0] = spring[3][3] = -0.3
    spring[0][3] = spring[3][0] = 0.3
    return state, spring


def judge(first: str, second: str, distance: float) -> Any:
    """The validator's verdict on a ``first``-``second`` diatomic forming bond (0, 1)."""
    state, hessian = diatomic(first, second, distance)
    return validate_transition_state(state, hessian, forming_bonds=[(0, 1)])


@pytest.mark.parametrize("pair", [("C", "N"), ("N", "C"), ("C", "O"), ("O", "C")])
def test_c_n_and_c_o_use_the_table_window(pair: tuple[str, str]) -> None:
    """1.80 A is inside the table window and outside the 1.90 A global minimum."""
    verdict = judge(*pair, 1.80)
    assert verdict.passed_bool and verdict.reasons == []
    assert verdict.forming_windows_angstrom == {"0-1": (1.55, 2.55)}
    assert verdict.forming_window_sources == {"0-1": "element_pair"}


@pytest.mark.parametrize("pair", [("C", "N"), ("C", "O")])
def test_the_table_window_edges_are_inclusive(pair: tuple[str, str]) -> None:
    """1.55 and 2.55 pass; just outside either edge fails the distance check."""
    for inside in (1.55, 2.55):
        assert judge(*pair, inside).passed_bool, inside
    for outside in (1.549, 2.551, 1.2, 3.0):
        verdict = judge(*pair, outside)
        assert verdict.reasons == ["forming_distance_out_of_window"], outside
        assert verdict.identity_passed_bool is False


def test_the_same_c_n_bond_fails_without_its_table_entry(monkeypatch: pytest.MonkeyPatch) -> None:
    """The table is what lets 1.80 A pass; with it gone the global minimum rejects it."""
    monkeypatch.setattr(ts_models, "FORMING_DISTANCE_WINDOWS_ANGSTROM", {})
    verdict = judge("C", "N", 1.80)
    assert verdict.reasons == ["forming_distance_out_of_window"]
    assert verdict.forming_windows_angstrom == {} and verdict.forming_window_sources == {}


def test_c_c_keeps_the_global_window_and_records_nothing() -> None:
    """C-C at 1.80 A fails as before; at 2.30 A it passes with no window field."""
    assert judge("C", "C", 1.80).reasons == ["forming_distance_out_of_window"]
    verdict = judge("C", "C", 2.30)
    assert verdict.passed_bool
    assert verdict.forming_windows_angstrom == {} and verdict.forming_window_sources == {}
    assert "forming_window" not in verdict.model_dump_json()


@pytest.mark.parametrize("pair", [("N", "O"), ("H", "N"), ("H", "O")])
def test_other_pairs_keep_the_global_window(pair: tuple[str, str]) -> None:
    """No entry exists for these: 1.80 A fails and 2.30 A passes, as before."""
    assert judge(*pair, 1.80).reasons == ["forming_distance_out_of_window"]
    assert judge(*pair, 2.30).passed_bool


@pytest.mark.parametrize("pair", [("C", "H"), ("H", "C")])
def test_h_c_uses_its_table_window(pair: tuple[str, str]) -> None:
    """1.10 and 1.95 A fail the distance check; 1.17, 1.25, 1.578 and 1.85 A pass, recorded."""
    for outside in (1.10, 1.95):
        verdict = judge(*pair, outside)
        assert verdict.reasons == ["forming_distance_out_of_window"], outside
        assert verdict.identity_passed_bool is False
    for inside in (1.17, 1.25, 1.578, 1.85):
        verdict = judge(*pair, inside)
        assert verdict.passed_bool and verdict.reasons == [], inside
        assert verdict.forming_windows_angstrom == {"0-1": (1.15, 1.9)}
        assert verdict.forming_window_sources == {"0-1": "element_pair"}


def test_the_cu_plans_bonds_look_up_their_own_windows() -> None:
    """The committed Cu plan: 79-81 is H-C (table), 78-80 is C-Cu (global default)."""
    path = Path(__file__).parents[2] / "e2e" / "data" / "openconf_cu" / "cu_ts.uma.plan.yaml"
    plan = yaml.safe_load(path.read_text())
    symbols = plan["graph"]["nodes"][0]["templates"][0]["components"][0]["state"]["symbols"]
    found = {
        f"{i}-{j}": ts_models.forming_window_for(symbols[i], symbols[j], TSValidationOptions())
        for i, j in plan["ts"][0]["templates"][0]["forming_bonds"]
    }
    assert found == {
        "79-81": (1.15, 1.9, "element_pair"),
        "78-80": (1.90, 2.90, "default"),
    }


def test_a_default_run_dump_has_exactly_the_v080_keys() -> None:
    """An all-default verdict serialises with the v0.8.0 key set, nothing added."""
    keys = set(json.loads(judge("C", "C", 2.30).model_dump_json()))
    assert keys == {
        "n_imaginary",
        "imaginary_frequency_cm1",
        "active_core_ke_fraction",
        "forming_stretch_overlap",
        "forming_bonds_in_phase_bool",
        "forming_distances_angstrom",
        "options",
        "active_atom_indices",
        "mode_count_passed_bool",
        "active_core_passed_bool",
        "identity_passed_bool",
        "passed_bool",
        "reasons",
    }


def test_the_global_options_do_not_move_a_table_pair() -> None:
    """A tighter global window does not change a C-N bond: the table decides it."""
    state, hessian = diatomic("C", "N", 1.80)
    tight = TSValidationOptions(
        forming_distance_min_angstrom=2.2, forming_distance_max_angstrom=2.4
    )
    verdict = validate_transition_state(state, hessian, forming_bonds=[(0, 1)], options=tight)
    assert verdict.passed_bool and verdict.forming_window_sources == {"0-1": "element_pair"}
    assert verdict.options == tight


def test_a_mixed_bond_set_records_each_bonds_own_window() -> None:
    """C-N (table) and H-N (default) in one TS: both recorded, each with its own source."""
    bonds = [(0, 3), (2, 3)]
    hessian, _ = stretch_hessian([-400.0, *VIBRATIONS], bonds)
    verdict = validate(hessian, bonds, state=model_state([0, 1, 2, 3]))
    assert verdict.passed_bool, verdict.reasons
    assert verdict.forming_windows_angstrom == {"0-3": (1.55, 2.55), "2-3": (1.90, 2.90)}
    assert verdict.forming_window_sources == {"0-3": "element_pair", "2-3": "default"}


def test_overlap_phase_and_mode_count_stay_global_for_a_table_pair() -> None:
    """A C-N bond inside its table window still fails on overlap, phase and mode count."""
    # overlap: a mode mostly orthogonal to the C-N stretch
    s = mass_weighted(raw_stretch([(0, 3)]))
    other = mass_weighted(raw_stretch([(1, 2)]))
    hessian, _ = hessian_with_reaction_vector(other + 0.1 * s, [-400.0, *VIBRATIONS])
    verdict = validate(hessian)
    assert verdict.reasons == ["forming_overlap_below_threshold"]
    assert verdict.forming_window_sources == {"0-3": "element_pair"}
    # phase: two bonds shortening against each other
    bonds = [(0, 3), (2, 3)]
    signed = mass_weighted(raw_stretch(bonds, [1.0, -1.0]))
    hessian, _ = hessian_with_reaction_vector(signed, [-400.0, *VIBRATIONS])
    assert "forming_bonds_out_of_phase" in validate(hessian, bonds).reasons
    # mode count: an imaginary mode above the cutoff
    hessian, _ = stretch_hessian([-30.0, *VIBRATIONS])
    assert validate(hessian).reasons == ["imaginary_above_cutoff"]
