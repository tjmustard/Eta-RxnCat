"""The strict schema 1 models and their loader (v0.10.1 slice 02, requirement 1, A1)."""

import subprocess
import sys
from pathlib import Path

import pytest
from casestudy_helpers import (
    DATA,
    Manifest,
    Mutation,
    comparison,
    copy_data,
    mutated,
    row,
    structure,
)

from eta_rxncat.casestudy import CaseError, load_case


@pytest.mark.parametrize("case", ["formulas", "minimal"])
def test_the_synthetic_cases_load(case: str) -> None:
    """Both data-only cases load, and the models are frozen."""
    spec = load_case(DATA / case / "case.yaml")
    assert spec.schema_version == 1
    with pytest.raises(ValueError, match="frozen"):
        spec.title = "other"  # type: ignore[misc]


def _unknown_field(m: Manifest) -> None:
    m["extra"] = 1


def _bad_family(m: Manifest) -> None:
    m["family"] = "cu"


def _bad_quantity(m: Manifest) -> None:
    row(m, "L1")["quantity"] = "dH"


def _bad_formula(m: Manifest) -> None:
    row(m, "V1")["derivation"]["formula"] = "sum"


def _yaml_number_value(m: Manifest) -> None:
    row(m, "L1")["value"] = 1.26


def _yaml_number_energy(m: Manifest) -> None:
    structure(m, "A")["si_energies"][0]["value_hartree"] = -76.4


def _yaml_number_recomputed(m: Manifest) -> None:
    row(m, "L3")["recomputed_value"] = 28.238


def _broken_checks_id(m: Manifest) -> None:
    row(m, "C1")["checks_id"] = "nope"


def _checks_a_check_row(m: Manifest) -> None:
    row(m, "C1")["checks_id"] = "C2"


def _checks_a_derived_row(m: Manifest) -> None:
    row(m, "C1")["checks_id"] = "V1"


def _input_cycle(m: Manifest) -> None:
    base = row(m, "S2")
    base["derivation"] = {
        "formula": "difference",
        "inputs": ["S3", "R1"],
    }
    row(m, "S3")["derivation"] = {"formula": "difference", "inputs": ["S2", "R2"]}


def _unknown_input(m: Manifest) -> None:
    row(m, "V2")["derivation"]["inputs"][0]["inputs"][1] = "A.e_dft"


def _check_row_as_input(m: Manifest) -> None:
    row(m, "S2")["derivation"]["inputs"] = ["C1"]


def _arity(m: Manifest) -> None:
    row(m, "S4")["derivation"]["inputs"] = ["R3", "R3"]


def _unit(m: Manifest) -> None:
    row(m, "S4")["derivation"]["inputs"] = ["R1"]


def _result_unit(m: Manifest) -> None:
    row(m, "V1")["unit"] = "kj_mol"


def _missing_delta_n(m: Manifest) -> None:
    del row(m, "S2")["derivation"]["delta_n"]


def _stray_delta_n(m: Manifest) -> None:
    row(m, "S4")["derivation"]["delta_n"] = 1


def _missing_constants(m: Manifest) -> None:
    del row(m, "S4")["derivation"]["constants_source"]


def _same_standard_state(m: Manifest) -> None:
    row(m, "S2")["standard_state"] = "1 atm"


def _shift_without_temperature(m: Manifest) -> None:
    row(m, "S2")["temperature_k"] = None


def _er_without_temperature(m: Manifest) -> None:
    row(m, "E1")["temperature_k"] = None
    row(m, "S5")["temperature_k"] = None


def _derived_with_quote(m: Manifest) -> None:
    row(m, "V1")["source"]["quote"] = "28.238"


def _derived_without_derivation(m: Manifest) -> None:
    del row(m, "V2")["derivation"]


def _known_mismatch_without_value(m: Manifest) -> None:
    del row(m, "L3")["recomputed_value"]


def _duplicate_value_id(m: Manifest) -> None:
    row(m, "L2")["id"] = "A.e_opt"


def _duplicate_comparison_id(m: Manifest) -> None:
    comparison(m, "K2")["id"] = "K1"


def _unknown_citation(m: Manifest) -> None:
    row(m, "L1")["source"]["citation_key"] = "nobody"


def _unknown_literature_id(m: Manifest) -> None:
    comparison(m, "K1")["literature_id"] = "V9"


def _compares_a_check_row(m: Manifest) -> None:
    comparison(m, "K1")["literature_id"] = "C1"


def _compares_a_ratio(m: Manifest) -> None:
    comparison(m, "K1")["literature_id"] = "E1"


def _unknown_plan(m: Manifest) -> None:
    comparison(m, "K1")["plan"] = "dft"


def _sign_gate_with_window(m: Manifest) -> None:
    comparison(m, "K2")["gate"]["margin_kcal_mol"] = 1.0


def _window_gate_without_window(m: Manifest) -> None:
    del comparison(m, "K1")["gate"]["window_kcal_mol"]


def _queue_id_confirmation(m: Manifest) -> None:
    row(m, "L1")["confirmation"]["confirmation_ref"] = "qitem-" + "example"


def _unsorted_active_atoms(m: Manifest) -> None:
    structure(m, "T")["active_atoms"] = [2, 0]


def _unreadable_xyz(m: Manifest) -> None:
    structure(m, "A")["file"] = "xyz/absent.xyz"


INVALID: list[Mutation] = [
    _unknown_field,
    _bad_family,
    _bad_quantity,
    _bad_formula,
    _yaml_number_value,
    _yaml_number_energy,
    _yaml_number_recomputed,
    _broken_checks_id,
    _checks_a_check_row,
    _checks_a_derived_row,
    _input_cycle,
    _unknown_input,
    _check_row_as_input,
    _arity,
    _unit,
    _result_unit,
    _missing_delta_n,
    _stray_delta_n,
    _missing_constants,
    _same_standard_state,
    _shift_without_temperature,
    _er_without_temperature,
    _derived_with_quote,
    _derived_without_derivation,
    _known_mismatch_without_value,
    _duplicate_value_id,
    _duplicate_comparison_id,
    _unknown_citation,
    _unknown_literature_id,
    _compares_a_check_row,
    _compares_a_ratio,
    _unknown_plan,
    _sign_gate_with_window,
    _window_gate_without_window,
    _queue_id_confirmation,
    _unsorted_active_atoms,
    _unreadable_xyz,
]


@pytest.mark.parametrize("mutation", INVALID, ids=lambda f: f.__name__.lstrip("_"))
def test_a_load_time_defect_is_manifest_invalid(tmp_path: Path, mutation: Mutation) -> None:
    """Unknown keys, bad enums, broken references, cycles, units: one closed code."""
    with pytest.raises(CaseError) as excinfo:
        load_case(mutated(tmp_path, mutation))
    assert excinfo.value.code == "manifest_invalid"


@pytest.mark.parametrize(
    "old, new",
    [
        ("case_id: synthetic-formulas", "case_id: synthetic-formulas\ncase_id: again"),
        ("schema_version: 1", "schema_version: [1"),
    ],
    ids=["duplicate-key", "syntax"],
)
def test_a_duplicate_key_or_bad_yaml_is_refused(tmp_path: Path, old: str, new: str) -> None:
    """The project's duplicate-key loader reads the manifest."""
    path = copy_data(tmp_path) / "formulas" / "case.yaml"
    path.write_text(path.read_text(encoding="utf-8").replace(old, new, 1), encoding="utf-8")
    with pytest.raises(CaseError):
        load_case(path)


def test_casestudy_never_imports_review() -> None:
    """L-3: importing the package leaves ``eta_rxncat.review`` unloaded."""
    code = (
        "import sys, eta_rxncat.casestudy; "
        "print([m for m in sys.modules if m.startswith('eta_rxncat.review')])"
    )
    done = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, check=True, timeout=120
    )
    assert done.stdout.strip() == "[]"
